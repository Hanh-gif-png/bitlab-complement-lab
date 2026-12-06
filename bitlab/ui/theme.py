"""theme.py —— 全局配色、字体、DPI 缩放与自绘小工具。

设计要点
--------
1. 深色“实验室”风格：深蓝黑底 + 青色主色 + 紫/绿/琥珀作为语义色，
   让“0/1 位、进位、结果、溢出”四类信息在同一屏幕内可以靠颜色区分。
2. 全部尺寸都以 96 DPI 下的“设计像素”书写，再乘以 :data:`SCALE`，
   这样在 100%、125%、150% 缩放的笔记本上都不会出现文字挤在一起。
3. 不使用 ttk 主题（不同系统的 ttk 外观差异太大），按钮、开关、滑杆、
   位格全部用 Canvas 自绘，保证任何机器上都是同一副样子。
"""

from __future__ import annotations

import ctypes
import tkinter.font as tkfont
from typing import Sequence


# --------------------------------------------------------------------------- #
# 一、DPI 缩放
# --------------------------------------------------------------------------- #
def _detect_scale() -> float:
    """检测系统 DPI 缩放比例（96 DPI 记为 1.0）。

    先调用 SetProcessDpiAwareness(2) 让进程按物理像素绘制，避免 Windows
    把整个窗口当作位图拉伸（那会让截图和文字都发虚）；再读取 LOGPIXELSY
    计算真实比例。
    """
    try:  # Windows 8.1+
        ctypes.windll.shcore.SetProcessDpiAwareness(2)  # type: ignore[attr-defined]
    except Exception:  # pragma: no cover - 非 Windows 或旧系统
        try:
            ctypes.windll.user32.SetProcessDPIAware()
        except Exception:
            pass
    try:
        hdc = ctypes.windll.user32.GetDC(0)
        dpi = ctypes.windll.gdi32.GetDeviceCaps(hdc, 90)  # LOGPIXELSY
        ctypes.windll.user32.ReleaseDC(0, hdc)
        if dpi:
            return max(1.0, min(2.0, dpi / 96.0))
    except Exception:
        pass
    return 1.0


SCALE: float = _detect_scale()


def S(value: float) -> int:
    """设计像素 -> 当前屏幕像素。所有间距、圆角、画布坐标都应经过它。"""
    return int(round(value * SCALE))


# --------------------------------------------------------------------------- #
# 二、配色
# --------------------------------------------------------------------------- #
CO: dict[str, str] = {
    "bg": "#0B1020",
    "surface": "#111A2C",
    "surface_alt": "#182238",
    "surface_hi": "#22304C",
    "line": "#233049",
    "line_soft": "#1A2438",
    "text": "#E9EFFA",
    "text_dim": "#93A2BE",
    "text_faint": "#5F6D89",
    "accent": "#4CC9F0",
    "accent_dim": "#2A7F9E",
    "violet": "#A78BFA",
    "green": "#3DDC97",
    "amber": "#FFC857",
    "red": "#FF6B6B",
    "bit_a": "#17435B",      # A 行 1 的底色
    "bit_b": "#332B58",      # B 行 1 的底色
    "bit_s": "#15402F",      # 结果行 1 的底色
    "bit_c": "#22304C",      # 0 的底色
}


def mix(color_a: str, color_b: str, ratio: float) -> str:
    """按比例混合两个 #RRGGBB 颜色（ratio=0 返回 a，1 返回 b）。"""
    ratio = max(0.0, min(1.0, ratio))
    a = tuple(int(color_a[i:i + 2], 16) for i in (1, 3, 5))
    b = tuple(int(color_b[i:i + 2], 16) for i in (1, 3, 5))
    mixed = tuple(int(round(x + (y - x) * ratio)) for x, y in zip(a, b))
    return "#{:02X}{:02X}{:02X}".format(*mixed)


# --------------------------------------------------------------------------- #
# 三、字体
# --------------------------------------------------------------------------- #
FAMILY_UI = "Microsoft YaHei UI"
FAMILY_MONO = "Cascadia Mono"


def F(size: float, weight: str = "normal") -> tuple[str, int, str]:
    """界面字体（像素字号，保证跨机器一致）。"""
    return (FAMILY_UI, -S(size), weight)


def FM(size: float, weight: str = "normal") -> tuple[str, int, str]:
    """等宽字体，用于位串、数值、公式。"""
    return (FAMILY_MONO, -S(size), weight)


def Fpx(pixels: float, weight: str = "normal") -> tuple[str, int, str]:
    """直接以“屏幕像素”指定界面字体（画布内自绘时使用）。"""
    return (FAMILY_UI, -max(6, int(round(pixels))), weight)


def FMpx(pixels: float, weight: str = "bold") -> tuple[str, int, str]:
    """直接以“屏幕像素”指定等宽字体（画布内自绘时使用）。"""
    return (FAMILY_MONO, -max(6, int(round(pixels))), weight)


def init(root) -> None:
    """在创建根窗口后调用：挑选可用字体并固定 Tk 的缩放基准。"""
    global FAMILY_UI, FAMILY_MONO
    families = set(tkfont.families(root))
    for candidate in ("Microsoft YaHei UI", "Microsoft YaHei", "PingFang SC",
                      "Noto Sans CJK SC", "Source Han Sans SC", "SimHei", "Segoe UI"):
        if candidate in families:
            FAMILY_UI = candidate
            break
    else:
        FAMILY_UI = "TkDefaultFont"
    for candidate in ("Cascadia Mono", "JetBrains Mono", "Consolas", "Sarasa Mono SC",
                      "DejaVu Sans Mono", "Courier New"):
        if candidate in families:
            FAMILY_MONO = candidate
            break
    else:
        FAMILY_MONO = "TkFixedFont"

    # 全部字号都按像素给出，把 scaling 固定为 1.0 可避免 Tk 再按 DPI 二次换算
    try:
        root.tk.call("tk", "scaling", 1.0)
    except Exception:
        pass


# --------------------------------------------------------------------------- #
# 四、自绘工具
# --------------------------------------------------------------------------- #
def rounded_rect(canvas, x1: float, y1: float, x2: float, y2: float,
                 radius: float, **kwargs) -> int:
    """在 Canvas 上画圆角矩形，返回图形 id。"""
    radius = max(0, min(radius, (x2 - x1) / 2, (y2 - y1) / 2))
    points: Sequence[float] = (
        x1 + radius, y1,
        x2 - radius, y1,
        x2, y1,
        x2, y1 + radius,
        x2, y2 - radius,
        x2, y2,
        x2 - radius, y2,
        x1 + radius, y2,
        x1, y2,
        x1, y2 - radius,
        x1, y1 + radius,
        x1, y1,
    )
    return canvas.create_polygon(points, smooth=True, **kwargs)


def subscript(number: int) -> str:
    """把整数转成下标写法，例如 12 -> '₁₂'，用于 a₃、c₄ 这类记号。"""
    table = str.maketrans("0123456789", "₀₁₂₃₄₅₆₇₈₉")
    return str(number).translate(table)


def truncate(text: str, limit: int = 64) -> str:
    """过长的文字截断并加省略号（日志/提示用）。"""
    return text if len(text) <= limit else text[: limit - 1] + "…"
