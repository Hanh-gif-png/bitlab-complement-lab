"""capture_screenshots.py —— 自动生成 README 与文档所需的高清运行截图。

用法（在项目根目录）：
    python tools/capture_screenshots.py

脚本会真实启动 BitLab 主窗口，依次切换到三个页面并模拟关键交互，
然后把窗口区域截图为 PNG 保存到 screenshots/ 目录。
"""

from __future__ import annotations

import ctypes
import ctypes.wintypes
import os
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import tkinter as tk  # noqa: E402

from PIL import ImageGrab  # noqa: E402

from bitlab.ui.app import BitLabApp  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT_DIR = os.path.join(ROOT, "screenshots")

GA_ROOT = 2
SW_RESTORE = 9


def window_rect(root: tk.Tk) -> tuple[int, int, int, int]:
    """取得顶层窗口在屏幕上的物理像素矩形。"""
    hwnd = ctypes.windll.user32.GetAncestor(root.winfo_id(), GA_ROOT)
    rect = ctypes.wintypes.RECT()
    ctypes.windll.user32.GetWindowRect(hwnd, ctypes.byref(rect))
    return rect.left, rect.top, rect.right, rect.bottom


def bring_to_front(root: tk.Tk) -> None:
    hwnd = ctypes.windll.user32.GetAncestor(root.winfo_id(), GA_ROOT)
    ctypes.windll.user32.ShowWindow(hwnd, SW_RESTORE)
    ctypes.windll.user32.SetForegroundWindow(hwnd)
    root.lift()
    root.attributes("-topmost", True)
    root.update()


def grab(root: tk.Tk, name: str) -> None:
    root.update_idletasks()
    root.update()
    time.sleep(0.45)
    x1, y1, x2, y2 = window_rect(root)
    # GetWindowRect 包含不可见的窗口阴影边距，向内裁掉 8px 更像“窗口截图”
    inset = 12
    image = ImageGrab.grab(bbox=(x1 + inset, y1, x2 - inset, y2 - inset))
    path = os.path.join(OUT_DIR, name)
    image.save(path)
    print(f"[截图] {name}  {image.width}×{image.height}")


def main() -> int:
    os.makedirs(OUT_DIR, exist_ok=True)
    root = tk.Tk()
    app = BitLabApp(root)
    bring_to_front(root)

    convert = app._pages["convert"]
    adder = app._pages["adder"]
    floats = app._pages["float32"]

    # 1) 进制转换：-13，选中“补码”这一步
    app.show_page("convert")
    convert.entry.delete(0, tk.END)
    convert.entry.insert(0, "-13")
    convert._apply()
    convert.steps.select(4, notify=False)
    convert._select_step(4)
    grab(root, "01_convert_8bit.png")

    # 2) 进制转换：32 位负数，展示宽位模式
    convert.width_seg.set_value("32")
    convert.entry.delete(0, tk.END)
    convert.entry.insert(0, "-123456789")
    convert._apply()
    convert.steps.select(4, notify=False)
    convert._select_step(4)
    grab(root, "02_convert_32bit.png")

    # 3) 补码加法：100 + 28，执行到第 5 位（展示进位链与全加器面板）
    app.show_page("adder")
    adder.width_seg.set_value("8")
    adder.op_seg.set_value("+", notify=False)
    adder.entry_a.delete(0, tk.END)
    adder.entry_a.insert(0, "100")
    adder.entry_b.delete(0, tk.END)
    adder.entry_b.insert(0, "28")
    adder._apply()
    for _ in range(5):
        adder.step()
    grab(root, "03_adder_step.png")

    # 4) 补码加法：执行完成，展示 OF=1 溢出
    for _ in range(3):
        adder.step()
    grab(root, "04_adder_overflow.png")

    # 5) 减法：7 - 9，展示“减法转加法”
    adder.op_seg.set_value("-")
    adder.entry_b.delete(0, tk.END)
    adder.entry_b.insert(0, "9")
    adder._apply()
    for _ in range(8):
        adder.step()
    grab(root, "05_adder_subtraction.png")

    # 6) 浮点：-6.75
    app.show_page("float32")
    floats.entry.delete(0, tk.END)
    floats.entry.insert(0, "-6.75")
    floats._apply()
    grab(root, "06_float32.png")

    # 7) 浮点：0.1 的舍入误差
    floats.entry.delete(0, tk.END)
    floats.entry.insert(0, "0.1")
    floats._apply()
    grab(root, "07_float32_rounding.png")

    root.attributes("-topmost", False)
    root.destroy()
    print("截图完成，输出目录：", OUT_DIR)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
