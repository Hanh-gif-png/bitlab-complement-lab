"""page_float.py —— IEEE 754 单精度浮点数拆解页面。

补码解决“整数怎么存”，IEEE 754 解决“小数怎么存”。把两者放在同一个
实验室里，学生就能看到：机器数 = 位模式 + 一套解释规则，规则不同，
同一串 0/1 读出来的值就完全不同。
"""

from __future__ import annotations

import random
import tkinter as tk

from ..core.ieee754 import decode
from .theme import CO, F, FM, S
from .widgets import ActionButton, Card, FloatBoard, InfoRow, StepList

EXAMPLES = ("6.75", "0.1", "-6.75", "3.14159", "1e-40")


class FloatPage(tk.Frame):
    """IEEE 754 页面。"""

    key = "float32"
    nav_title = "IEEE 754"
    nav_subtitle = "Float32"

    def __init__(self, master, app):
        super().__init__(master, bg=CO["bg"])
        self.app = app
        self.info = None
        self.step_index = 0
        self._build()
        self._apply()

    # ------------------------------------------------------------------ 构建
    def _build(self) -> None:
        self.columnconfigure(0, weight=1)
        self.columnconfigure(1, minsize=S(372))
        self.rowconfigure(1, weight=1)
        self.rowconfigure(2, minsize=S(320))

        # ---- 控制条 --------------------------------------------------------
        control = Card(self, pad=S(14))
        control.grid(row=0, column=0, columnspan=2, sticky="ew", pady=(0, S(10)))
        bar = control.body

        tk.Label(bar, text="十进制浮点数", font=F(11), fg=CO["text_dim"],
                 bg=CO["surface"]).pack(side="left", padx=(0, S(8)))
        self.entry = tk.Entry(
            bar, width=14, font=FM(14, "bold"), bg=CO["surface_alt"], fg=CO["text"],
            insertbackground=CO["accent"], relief="flat", bd=0, highlightthickness=1,
            highlightbackground=CO["line"], highlightcolor=CO["accent"], justify="center",
        )
        self.entry.insert(0, "6.75")
        self.entry.bind("<Return>", lambda _e: self._apply())
        self.entry.pack(side="left", ipady=S(4), ipadx=S(4))

        ActionButton(bar, "拆解", self._apply, variant="primary", width=88,
                     height=34).pack(side="left", padx=(S(12), 0))

        tk.Label(bar, text="示例", font=F(10), fg=CO["text_faint"],
                 bg=CO["surface"]).pack(side="left", padx=(S(16), S(6)))
        for text in EXAMPLES:
            ActionButton(bar, text, lambda t=text: self._load_example(t),
                         variant="ghost", width=76, height=30,
                         font_size=10).pack(side="left", padx=(0, S(6)))

        ActionButton(bar, "随机", self._random_value, variant="ghost", width=68,
                     height=30, font_size=10).pack(side="left", padx=(0, S(6)))

        self.error_label = tk.Label(bar, text="", font=F(10), fg=CO["red"],
                                    bg=CO["surface"], anchor="w")
        self.error_label.pack(side="left", padx=(S(12), 0))

        # ---- 位域图 --------------------------------------------------------
        board_card = Card(self, title="单精度位域（32 位）",
                          hint="符号 1 位 · 阶码 8 位 · 尾数 23 位")
        board_card.grid(row=1, column=0, sticky="nsew", padx=(0, S(10)), pady=(0, S(10)))
        self.board = FloatBoard(board_card.body, height=210)
        self.board.pack(fill="both", expand=True)

        # ---- 字段明细 ------------------------------------------------------
        field_card = Card(self, title="字段明细")
        field_card.grid(row=1, column=1, sticky="nsew", pady=(0, S(10)))
        body = field_card.body

        self.row_binary = InfoRow(body, "位模式", "—")
        self.row_binary.pack(fill="x", pady=S(2))
        self.row_hex = InfoRow(body, "十六进制", "—")
        self.row_hex.pack(fill="x", pady=S(2))
        self.row_category = InfoRow(body, "数值分类", "—", mono=False)
        self.row_category.pack(fill="x", pady=S(2))
        self.row_sign = InfoRow(body, "符号 S", "—")
        self.row_sign.pack(fill="x", pady=S(2))
        self.row_exponent = InfoRow(body, "阶码 E", "—")
        self.row_exponent.pack(fill="x", pady=S(2))
        self.row_mantissa = InfoRow(body, "尾数 1.M", "—")
        self.row_mantissa.pack(fill="x", pady=S(2))

        tk.Frame(body, bg=CO["line_soft"], height=1).pack(fill="x", pady=S(8))

        self.row_decoded = InfoRow(body, "位模式还原值", "—")
        self.row_decoded.pack(fill="x", pady=S(2))
        self.row_error = InfoRow(body, "舍入误差", "—")
        self.row_error.pack(fill="x", pady=S(2))

        # ---- 步骤 ----------------------------------------------------------
        step_card = Card(self, title="拆解步骤", hint="点击任意一步查看解释")
        step_card.grid(row=2, column=0, sticky="nsew", padx=(0, S(10)))
        self.steps = StepList(step_card.body, on_select=self._select_step)
        self.steps.pack(fill="x")

        self.detail = tk.Text(
            step_card.body, height=3, bg=CO["surface_alt"], fg=CO["text_dim"],
            relief="flat", bd=0, font=F(10), wrap="word", padx=S(10), pady=S(6),
            highlightthickness=0,
        )
        self.detail.pack(fill="both", expand=True, pady=(S(8), 0))
        self.detail.configure(state="disabled")

        # ---- 讲解 ----------------------------------------------------------
        tip_card = Card(self, title="为什么 0.1 存不准？")
        tip_card.grid(row=2, column=1, sticky="nsew")
        tip = tip_card.body
        tk.Label(
            tip,
            text="十进制小数在二进制里可能是无限循环小数。例如 0.1 = 0.0001100110011…₂，"
                 "单精度只有 23 位尾数，只能截断并舍入，于是存进去的其实是一个"
                 "非常接近 0.1 的另一个数。",
            font=F(9), fg=CO["text_dim"], bg=CO["surface"], anchor="w",
            justify="left", wraplength=S(312),
        ).pack(fill="x")

        tk.Frame(tip, bg=CO["line_soft"], height=1).pack(fill="x", pady=S(8))

        tk.Label(tip, text="还原公式", font=F(10, "bold"), fg=CO["accent"],
                 bg=CO["surface"], anchor="w").pack(fill="x")
        tk.Label(tip, text="值 = (−1)^S × (1.M) × 2^(E − 127)", font=FM(10),
                 fg=CO["text"], bg=CO["surface"], anchor="w").pack(fill="x", pady=(S(2), S(6)))
        tk.Label(
            tip,
            text="阶码用“移码”（加偏置 127），尾数用“隐含最高位 1”的规格化形式，"
                 "这两点让浮点数的比较和运算电路更简单，也是它与补码最大的不同。",
            font=F(9), fg=CO["text_faint"], bg=CO["surface"], anchor="w",
            justify="left", wraplength=S(312),
        ).pack(fill="x")

        self.status_label = tk.Label(tip, text="", font=F(9), fg=CO["amber"],
                                     bg=CO["surface"], anchor="w", justify="left",
                                     wraplength=S(312))
        self.status_label.pack(fill="x", pady=(S(8), 0))

    # ------------------------------------------------------------------ 逻辑
    def _apply(self) -> None:
        text = self.entry.get().strip()
        try:
            value = float(text)
        except ValueError:
            self.error_label.configure(text="请输入合法的十进制数，如 -6.75、1e-40")
            return
        self.error_label.configure(text="")
        try:
            self.info = decode(value)
        except Exception as exc:  # 极端值（超出单精度范围）也给出提示
            self.error_label.configure(text=f"无法拆解：{exc}")
            return
        self.steps.set_steps(self.info.steps, selected=0)
        self._select_step(0)
        self._render_panels()
        self.app.set_status(f"Float32 · {value} · {self.info.category}")

    def _load_example(self, text: str) -> None:
        self.entry.delete(0, tk.END)
        self.entry.insert(0, text)
        self._apply()

    def _random_value(self) -> None:
        value = round(random.uniform(-100, 100), random.randint(0, 3))
        self._load_example(str(value))

    def _select_step(self, index: int) -> None:
        if self.info is None or not self.info.steps:
            return
        index = max(0, min(index, len(self.info.steps) - 1))
        self.step_index = index
        step = self.info.steps[index]
        self.detail.configure(state="normal")
        self.detail.delete("1.0", tk.END)
        self.detail.insert(tk.END, step.detail)
        self.detail.configure(state="disabled")

    def _render_panels(self) -> None:
        info = self.info
        if info is None:
            return
        self.board.set_info(info)
        self.row_binary.set_value(info.binary_text)
        self.row_hex.set_value(info.hex_text)
        self.row_category.set_value(info.category,
                                    CO["red"] if "NaN" in info.category or "∞" in info.category
                                    else CO["text"])
        self.row_sign.set_value(f"{info.sign}")
        self.row_exponent.set_value(
            f"{info.exponent_field}（实际指数 {info.exponent_unbiased}）"
            if info.exponent_unbiased is not None else f"{info.exponent_field}"
        )
        self.row_mantissa.set_value(f"{info.significand:.10f}")
        self.row_decoded.set_value(f"{info.decoded!r}")
        if info.error:
            self.row_error.set_value(f"{info.error:+.3e}", CO["amber"])
        else:
            self.row_error.set_value("0（可精确表示）", CO["green"])

        if abs(info.error) > 0:
            self.status_label.configure(
                text=f"⚠ 单精度无法精确表示 {info.input_value}，舍入差 {info.error:+.3e}；"
                     f"这就是浮点数比较不能直接用 == 的原因。")
        else:
            self.status_label.configure(text="")

    # ------------------------------------------------------------------ 对外
    def on_show(self) -> None:
        self._render_panels()

    def step(self) -> None:
        if self.info is None:
            return
        self._select_step(min(self.step_index + 1, len(self.info.steps) - 1))
        self.steps.select(self.step_index, notify=False)

    def toggle_auto(self) -> None:
        self.step()

    def reset(self) -> None:
        self._select_step(0)
        self.steps.select(0, notify=False)
