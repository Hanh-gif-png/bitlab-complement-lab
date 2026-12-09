"""config.py —— 应用级配置（窗口参数、演示节奏、小组信息）。

这个文件故意保持“只有一个地方能改”的风格：主窗口尺寸、自动演示的
间隔、默认启动页都集中在这里。多人协作时，谁改了窗口参数都能在 diff
里一眼看到——我们在 Git 实验中正是用这个文件“制造”了一次合并冲突。
"""

from __future__ import annotations

APP_NAME = "BitLab"
APP_TITLE = "BitLab · 计算机基础概念可视化实验室"
APP_SUBTITLE = "补码运算 · 进制转换 · IEEE 754 单精度浮点"
VERSION = "1.0.0"

# ---- 主窗口 ----------------------------------------------------------------
# 注：窗口尺寸曾经在 feature/ui-layout（1320×820）与 fix/window-params（1360×850）
# 两条分支上被同时修改，合并时在下面两行发生冲突。最终采用 1360×850：
# 在 150% 缩放的笔记本上刚好不超出可用高度，投影时也不会被任务栏裁切。
WINDOW_WIDTH = 1360
WINDOW_HEIGHT = 850
WINDOW_MIN_WIDTH = 1180
WINDOW_MIN_HEIGHT = 720

# ---- 自动演示节奏 ----------------------------------------------------------
# 三档速度对应“自动播放”时每一步之间的毫秒数（冲突时一并协商为 1200/700/320）
SPEED_PRESETS: dict[str, int] = {
    "slow": 1200,
    "normal": 700,
    "fast": 320,
}
DEFAULT_SPEED = "normal"

# ---- 页面 ------------------------------------------------------------------
START_PAGE = "convert"
PAGE_ORDER: tuple[str, ...] = ("convert", "adder", "float32")

# ---- 小组信息（用于界面页脚与 README） ------------------------------------
COURSE_NAME = "计算机与专业基础研讨"
TEAM_NAME = "BitLab 小组"
REPO_URL = "https://github.com/Hanh-gif-png/bitlab-complement-lab"
