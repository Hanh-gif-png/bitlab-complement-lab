"""main.py —— BitLab 启动入口。

运行方式：
    python main.py
"""

from __future__ import annotations

import sys
import tkinter as tk

from bitlab.ui.app import BitLabApp


def main() -> int:
    """创建根窗口并进入事件循环。"""
    try:
        root = tk.Tk()
    except tk.TclError as exc:  # 没有图形环境时的友好提示
        print(f"[BitLab] 无法启动图形界面：{exc}", file=sys.stderr)
        print("[BitLab] 请在有桌面环境的系统中运行，或检查 Tk 是否安装。", file=sys.stderr)
        return 1

    BitLabApp(root)
    root.mainloop()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
