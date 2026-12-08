"""make_diagrams.py —— 生成文档用的架构图与协作流程图。

用 Pillow 直接绘制，保证图片与程序配色一致（深色实验室风格），
不依赖任何绘图软件，任何成员都能用一条命令重新生成。
"""

from __future__ import annotations

import os
import sys

from PIL import Image, ImageDraw, ImageFont

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "docs", "images")

BG = "#0B1020"
SURFACE = "#111A2C"
SURFACE_ALT = "#182238"
LINE = "#2A3A57"
TEXT = "#E9EFFA"
DIM = "#93A2BE"
FAINT = "#5F6D89"
ACCENT = "#4CC9F0"
VIOLET = "#A78BFA"
GREEN = "#3DDC97"
AMBER = "#FFC857"
RED = "#FF6B6B"

FONT_PATH = r"C:\Windows\Fonts\msyh.ttc"
FONT_BOLD_PATH = r"C:\Windows\Fonts\msyhbd.ttc"


def font(size: int, bold: bool = False) -> ImageFont.FreeTypeFont:
    path = FONT_BOLD_PATH if bold and os.path.exists(FONT_BOLD_PATH) else FONT_PATH
    return ImageFont.truetype(path, size)


def rounded(draw, box, radius=18, fill=SURFACE, outline=LINE, width=2):
    draw.rounded_rectangle(box, radius=radius, fill=fill, outline=outline, width=width)


def text(draw, xy, content, size=22, color=TEXT, bold=False, anchor="la"):
    draw.text(xy, content, font=font(size, bold), fill=color, anchor=anchor)


def arrow(draw, start, end, color=ACCENT, width=3):
    draw.line([start, end], fill=color, width=width)
    # 简单箭头（三角形）
    import math

    angle = math.atan2(end[1] - start[1], end[0] - start[0])
    length = 14
    left = (end[0] - length * math.cos(angle - 0.4), end[1] - length * math.sin(angle - 0.4))
    right = (end[0] - length * math.cos(angle + 0.4), end[1] - length * math.sin(angle + 0.4))
    draw.polygon([end, left, right], fill=color)


def architecture() -> None:
    width, height = 1600, 1020
    image = Image.new("RGB", (width, height), BG)
    draw = ImageDraw.Draw(image)

    text(draw, (60, 40), "BitLab 分层架构", 40, TEXT, bold=True)
    text(draw, (60, 96), "界面只负责“画”，核心算法只负责“算”，两层之间用纯数据对象传递", 20, DIM)

    # 入口
    rounded(draw, (60, 150, 1540, 220), 14, "#132238", ACCENT)
    text(draw, (84, 166), "main.py", 24, ACCENT, bold=True)
    text(draw, (200, 170), "创建根窗口 → BitLabApp(root) → mainloop()", 19, DIM)

    # 界面层
    rounded(draw, (60, 250, 1540, 470), 16, SURFACE, LINE)
    text(draw, (84, 268), "界面层  bitlab/ui", 24, VIOLET, bold=True)
    text(draw, (360, 272), "全部使用 Tkinter 标准控件 + Canvas 自绘，无第三方 GUI 依赖", 18, FAINT)

    ui_boxes = [
        ("app.py", "顶栏 / 侧边导航 / 页面切换 / 快捷键"),
        ("theme.py", "配色、字体、DPI 缩放、圆角绘制"),
        ("widgets.py", "卡片 / 按钮 / 位格画布 / 日志 / 步骤列表"),
        ("page_convert.py", "进制转换页：原码 / 反码 / 补码"),
        ("page_adder.py", "补码加减法页：逐位加法 + 标志位"),
        ("page_float.py", "IEEE 754 页：符号 / 阶码 / 尾数"),
    ]
    for index, (name, desc) in enumerate(ui_boxes):
        row, column = divmod(index, 3)
        x = 84 + column * 480
        y = 310 + row * 76
        rounded(draw, (x, y, x + 450, y + 62), 10, SURFACE_ALT)
        text(draw, (x + 16, y + 10), name, 20, TEXT, bold=True)
        text(draw, (x + 16, y + 36), desc, 15, DIM)

    # 核心层
    rounded(draw, (60, 500, 1540, 720), 16, SURFACE, LINE)
    text(draw, (84, 518), "核心算法层  bitlab/core", 24, GREEN, bold=True)
    text(draw, (430, 522), "纯 Python，无界面依赖，可被单元测试 100% 覆盖", 18, FAINT)

    core_boxes = [
        ("bitops.py", "位宽 / 掩码 / 补码解释\n二进制与十六进制格式化"),
        ("converter.py", "原码、反码、补码求解\n六步中文推导过程"),
        ("adder.py", "一位全加器 / 行波进位\nCF、OF、SF、ZF 判定"),
        ("ieee754.py", "单精度位域拆解\n偏置、规格化、舍入误差"),
    ]
    for index, (name, desc) in enumerate(core_boxes):
        x = 84 + index * 362
        rounded(draw, (x, 566, x + 338, 686), 10, SURFACE_ALT)
        text(draw, (x + 16, 578), name, 20, TEXT, bold=True)
        for line_index, line in enumerate(desc.split("\n")):
            text(draw, (x + 16, 612 + line_index * 26), line, 15, DIM)

    # 测试与工具
    rounded(draw, (60, 750, 1540, 918), 16, SURFACE, LINE)
    text(draw, (84, 768), "质量保障", 24, AMBER, bold=True)
    checks = [
        ("tests/", "53 项单元测试：穷举 4 位全部加减法、8 位抽样、IEEE 754 边界值"),
        ("tools/smoke_test.py", "界面冒烟测试：三个页面、全部交互路径逐一唤醒"),
        ("tools/capture_screenshots.py", "自动截图，README 与文档配图可一键重建"),
    ]
    for index, (name, desc) in enumerate(checks):
        y = 814 + index * 32
        text(draw, (84, y), name, 18, TEXT, bold=True)
        text(draw, (430, y), desc, 17, DIM)

    # 箭头
    arrow(draw, (800, 222), (800, 248), ACCENT, 3)
    arrow(draw, (800, 472), (800, 498), ACCENT, 3)
    text(draw, (812, 474), "调用：analyse() / build_trace() / decode()", 15, FAINT)
    arrow(draw, (800, 722), (800, 748), ACCENT, 3)
    text(draw, (812, 724), "import 测试", 15, FAINT)

    # 右侧数据流说明
    rounded(draw, (60, 936, 1540, 996), 10, "#132238", ACCENT)
    text(draw, (84, 954),
         "数据流：用户输入 → 数字解析 → 核心算法生成“过程数据对象” → 画布逐帧渲染 → 日志与结论",
         18, ACCENT)

    image.save(os.path.join(OUT, "architecture.png"))
    print("已生成 docs/images/architecture.png")


def git_flow() -> None:
    width, height = 1600, 960
    image = Image.new("RGB", (width, height), BG)
    draw = ImageDraw.Draw(image)

    text(draw, (60, 40), "Git 协作流程与冲突解决", 40, TEXT, bold=True)
    text(draw, (60, 96), "5 个功能分支并行开发 → Pull Request 代码审查 → 合并到 main → 人工制造并解决一次冲突", 20, DIM)

    lanes = [
        ("main", 180, TEXT),
        ("docs/feature-proposal", 320, VIOLET),
        ("feature/core-logic", 450, GREEN),
        ("feature/ui-layout", 580, ACCENT),
        ("feature/ieee754", 710, AMBER),
        ("fix/window-params", 840, RED),
    ]
    left, right = 260, 1520
    for name, y, color in lanes:
        draw.line([(left, y), (right, y)], fill="#243049", width=2)
        text(draw, (60, y - 12), name, 19, color, bold=True)

    def commit(x, y, color=TEXT, radius=11):
        draw.ellipse([x - radius, y - radius, x + radius, y + radius], fill=color,
                     outline=BG, width=3)

    # main 分支
    main_commits = [("init", 330, "mb"), ("docs v1", 500, "mb"), ("Merge core", 720, "mb"),
                    ("Merge ui", 900, "mb"), ("Merge ieee", 1042, "rb"),
                    ("fix conflict", 1132, "lb"), ("v1.0.0", 1380, "mb")]
    for label, x, anchor in main_commits:
        commit_x = {"rb": x + 8, "lb": x - 8}.get(anchor, x)
        commit(commit_x, 180, TEXT, 11)
        text(draw, (x, 166), label, 14, DIM, anchor=anchor)

    # docs 分支
    draw.line([(330, 180), (330, 320), (500, 320), (500, 180)], fill=VIOLET, width=3)
    commit(330, 320, VIOLET)
    commit(500, 320, VIOLET)

    # feature/core-logic
    draw.line([(500, 180), (500, 450), (720, 450), (720, 180)], fill=GREEN, width=3)
    for x in (500, 580, 650, 720):
        commit(x, 450, GREEN)

    # feature/ui-layout
    draw.line([(720, 180), (720, 580), (900, 580), (900, 180)], fill=ACCENT, width=3)
    for x in (720, 810, 900):
        commit(x, 580, ACCENT)

    # feature/ieee754
    draw.line([(900, 180), (900, 710), (1050, 710), (1050, 180)], fill=AMBER, width=3)
    for x in (900, 975, 1050):
        commit(x, 710, AMBER)

    # fix/window-params（与 main 在 config.py 上产生冲突）
    draw.line([(1050, 180), (1050, 840), (1120, 840), (1120, 180)], fill=RED, width=3)
    commit(1050, 840, RED)
    commit(1085, 840, RED)
    text(draw, (1050, 866), "与 main 同时修改 config.py 的窗口初始化参数 → 合并冲突", 15, RED)

    # 合并说明
    rounded(draw, (1180, 560, 1520, 700), 12, "#2A1A20", RED)
    text(draw, (1196, 574), "冲突解决记录", 18, RED, bold=True)
    text(draw, (1196, 606), "1. git merge feature/ui-layout", 14, DIM)
    text(draw, (1196, 628), "2. 手工合并 <<<<<<< 标记", 14, DIM)
    text(draw, (1196, 650), "3. 运行 tests/ 全绿后提交", 14, DIM)
    text(draw, (1196, 672), "4. PR 合并回 main", 14, DIM)

    text(draw, (60, 918),
         "说明：每个功能分支都对应一个 Pull Request；main 只接受经过审查的合并，且始终保持可运行。",
         18, FAINT)

    image.save(os.path.join(OUT, "git-flow.png"))
    print("已生成 docs/images/git-flow.png")


def main() -> int:
    os.makedirs(OUT, exist_ok=True)
    architecture()
    git_flow()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
