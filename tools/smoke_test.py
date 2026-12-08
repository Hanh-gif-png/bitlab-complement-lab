"""smoke_test.py —— 无交互的界面冒烟测试。

构造完整主窗口、依次切换三个页面、模拟若干交互，确认没有异常抛出。
这个脚本也会被 CI 使用（见 README 的“测试”章节）。
"""

from __future__ import annotations

import os
import sys
import traceback

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import tkinter as tk  # noqa: E402

from bitlab.ui.app import BitLabApp  # noqa: E402


def main() -> int:
    root = tk.Tk()
    app = BitLabApp(root)
    root.update()

    failures: list[str] = []

    def check(label: str, callback) -> None:
        try:
            callback()
            root.update()
            print(f"[ok] {label}")
        except Exception:
            failures.append(label)
            print(f"[fail] {label}")
            traceback.print_exc()

    for key in ("convert", "adder", "float32"):
        check(f"切换页面 {key}", lambda k=key: app.show_page(k))

    convert = app._pages["convert"]
    check("进制转换：输入 250", lambda: (convert.entry.delete(0, tk.END),
                                          convert.entry.insert(0, "250"),
                                          convert._apply()))
    check("进制转换：32 位", lambda: convert.width_seg.set_value("32"))
    check("进制转换：负数 -128", lambda: (convert.width_seg.set_value("8"),
                                          convert.entry.delete(0, tk.END),
                                          convert.entry.insert(0, "-128"),
                                          convert._apply()))
    check("进制转换：下一步", convert.step)

    adder = app._pages["adder"]
    check("补码：8 位 100+28", lambda: (adder.entry_a.delete(0, tk.END),
                                        adder.entry_a.insert(0, "100"),
                                        adder.entry_b.delete(0, tk.END),
                                        adder.entry_b.insert(0, "28"),
                                        adder._apply()))
    check("补码：单步 x8", lambda: [adder.step() for _ in range(8)])
    check("补码：减法 7-9", lambda: (adder.op_seg.set_value("-"),
                                     adder.entry_b.delete(0, tk.END),
                                     adder.entry_b.insert(0, "9"),
                                     adder._apply(),
                                     [adder.step() for _ in range(8)]))
    check("补码：32 位", lambda: (adder.width_seg.set_value("32"),
                                  adder.entry_a.delete(0, tk.END),
                                  adder.entry_a.insert(0, "123456"),
                                  adder.entry_b.delete(0, tk.END),
                                  adder.entry_b.insert(0, "-7"),
                                  adder._apply()))

    floats = app._pages["float32"]
    check("浮点：0.1", lambda: (floats.entry.delete(0, tk.END),
                                floats.entry.insert(0, "0.1"),
                                floats._apply()))
    check("浮点：-6.75", lambda: (floats.entry.delete(0, tk.END),
                                  floats.entry.insert(0, "-6.75"),
                                  floats._apply()))

    root.destroy()
    if failures:
        print(f"\n{len(failures)} 项失败：{failures}")
        return 1
    print("\n全部冒烟测试通过")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
