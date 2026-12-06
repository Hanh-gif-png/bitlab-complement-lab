"""page_adder.py —— 补码加减法（行波进位）演示页面。

页面的信息流是“输入 → 逐位执行 → 观察标志位”：
    上方：操作数、位宽、加减法与执行控制
    左中：位级可视化（A / B′ / 进位链 / 结果），右侧嵌一位全加器面板
    右中：CF / OF / SF / ZF 四个标志位与结果数值
    下方：逐位执行日志 + 溢出判据讲解
"""

from __future__ import annotations

import tkinter as tk

from .. import config
from ..core.adder import build_trace
from ..core.bitops import parse_number, signed_range
from .theme import CO, F, FM, S
from .widgets import ActionButton, AdderBoard, Card, FlagCard, InfoRow, Segmented, TextLog

FLAG_META = (
    ("CF", "无符号进位：最高位向外进位", CO["amber"]),
    ("OF", "有符号溢出：结果越界", CO["red"]),
    ("SF", "结果符号位：1 表示负数", CO["violet"]),
    ("ZF", "零标志：结果全为 0", CO["green"]),
)


class AdderPage(tk.Frame):
    """补码加减法页面。"""

    key = "adder"
    nav_title = "补码加减法"
    nav_subtitle = "Two's Complement"

    def __init__(self, master, app):
        super().__init__(master, bg=CO["bg"])
        self.app = app
        self.width = 8
        self.trace = None
        self.done = 0
        self.auto = False
        self._after_id: str | None = None
        self._speed_ms = config.SPEED_PRESETS[config.DEFAULT_SPEED]
        self._build()
        self._apply()

    # ------------------------------------------------------------------ 构建
    def _build(self) -> None:
        self.columnconfigure(0, weight=1)
        self.columnconfigure(1, minsize=S(360))
        self.rowconfigure(1, weight=1)
        self.rowconfigure(2, minsize=S(250))

        pad = {"padx": S(2), "pady": S(2)}

        # ---- 控制条 --------------------------------------------------------
        control = Card(self, pad=S(14))
        control.grid(row=0, column=0, columnspan=2, sticky="ew", pady=(0, S(10)))
        bar = control.body

        left = tk.Frame(bar, bg=CO["surface"])
        left.pack(side="left", fill="x", expand=True)
        right = tk.Frame(bar, bg=CO["surface"])
        right.pack(side="right")

        tk.Label(left, text="位宽", font=F(11), fg=CO["text_dim"],
                 bg=CO["surface"]).pack(side="left", padx=(0, S(8)))
        self.width_seg = Segmented(
            left,
            [(str(w), f"{w} 位") for w in (4, 8, 16, 32)],
            value="8",
            command=self._on_width_change,
        )
        self.width_seg.pack(side="left")

        tk.Label(left, text="A =", font=F(11, "bold"), fg=CO["accent"],
                 bg=CO["surface"]).pack(side="left", padx=(S(18), S(6)))
        self.entry_a = self._make_entry(left, "13")
        self.entry_a.pack(side="left", ipady=S(4), ipadx=S(4))

        self.op_seg = Segmented(
            left, [("+", " A + B "), ("-", " A − B ")], value="+",
            command=lambda _v: self._apply(),
        )
        self.op_seg.pack(side="left", padx=S(10))

        tk.Label(left, text="B =", font=F(11, "bold"), fg=CO["violet"],
                 bg=CO["surface"]).pack(side="left", padx=(0, S(6)))
        self.entry_b = self._make_entry(left, "7")
        self.entry_b.pack(side="left", ipady=S(4), ipadx=S(4))

        self.btn_reset = ActionButton(right, "重置", self._reset, variant="ghost",
                                      width=76, height=34)
        self.btn_reset.pack(side="left", padx=(0, S(6)))
        self.btn_step = ActionButton(right, "单步执行 →", self.step, variant="soft",
                                     width=116, height=34)
        self.btn_step.pack(side="left", padx=(0, S(6)))
        self.btn_auto = ActionButton(right, "自动播放", self.toggle_auto,
                                     variant="primary", width=104, height=34)
        self.btn_auto.pack(side="left", padx=(0, S(10)))

        tk.Label(right, text="速度", font=F(10), fg=CO["text_faint"],
                 bg=CO["surface"]).pack(side="left", padx=(0, S(6)))
        self.speed_seg = Segmented(
            right, [("slow", "慢"), ("normal", "中"), ("fast", "快")],
            value=config.DEFAULT_SPEED, command=self._on_speed_change,
            font_size=10, pad_x=8, pad_y=4,
        )
        self.speed_seg.pack(side="left")

        self.error_label = tk.Label(bar, text="", font=F(10), fg=CO["red"],
                                    bg=CO["surface"], anchor="w")
        self.error_label.pack(side="left", padx=(S(14), 0))

        # ---- 位级可视化 ----------------------------------------------------
        board_card = Card(self, title="位级运算过程", hint="从最低位向最高位逐位相加")
        board_card.grid(row=1, column=0, sticky="nsew", padx=(0, S(10)), pady=(0, S(10)))
        self.board = AdderBoard(board_card.body, height=300)
        self.board.pack(fill="both", expand=True)

        # ---- 标志位与结果 --------------------------------------------------
        flag_card = Card(self, title="标志位与结果", hint="状态寄存器视角")
        flag_card.grid(row=1, column=1, sticky="nsew", pady=(0, S(10)))

        grid = tk.Frame(flag_card.body, bg=CO["surface"])
        grid.pack(fill="x")
        grid.columnconfigure(0, weight=1)
        grid.columnconfigure(1, weight=1)
        self.flags: dict[str, FlagCard] = {}
        for position, (name, meaning, color) in enumerate(FLAG_META):
            widget = FlagCard(grid, name, meaning, color)
            widget.grid(row=position // 2, column=position % 2, sticky="nsew",
                        padx=(0 if position % 2 == 0 else S(8), 0),
                        pady=(0, S(8)))
            self.flags[name] = widget

        tk.Frame(flag_card.body, bg=CO["line_soft"], height=1).pack(fill="x", pady=(S(2), S(8)))

        self.row_signed = InfoRow(flag_card.body, "结果（有符号）", "—", mono=True)
        self.row_signed.pack(fill="x", pady=S(3))
        self.row_unsigned = InfoRow(flag_card.body, "结果（无符号）", "—", mono=True)
        self.row_unsigned.pack(fill="x", pady=S(3))
        self.row_hex = InfoRow(flag_card.body, "十六进制", "—", mono=True)
        self.row_hex.pack(fill="x", pady=S(3))
        self.row_exact = InfoRow(flag_card.body, "数学结果", "—", mono=True)
        self.row_exact.pack(fill="x", pady=S(3))

        self.lbl_story = tk.Label(flag_card.body, text="", font=F(9), fg=CO["text_faint"],
                                  bg=CO["surface"], anchor="w", justify="left",
                                  wraplength=S(300))
        self.lbl_story.pack(fill="x", pady=(S(10), 0))

        # ---- 日志 ----------------------------------------------------------
        log_card = Card(self, title="执行日志", hint="每一步的全加器输入输出")
        log_card.grid(row=2, column=0, sticky="nsew", padx=(0, S(10)))
        self.log = TextLog(log_card.body, height=8)
        self.log.pack(fill="both", expand=True)

        # ---- 判据与提示 ----------------------------------------------------
        tip_card = Card(self, title="判据与提示", hint="为什么 1 + 1 会变负数？")
        tip_card.grid(row=2, column=1, sticky="nsew")
        body = tip_card.body

        tk.Label(body, text="溢出判据", font=F(10, "bold"), fg=CO["amber"],
                 bg=CO["surface"], anchor="w").pack(fill="x")
        self.lbl_rule = tk.Label(body, text="OF = c₈ ⊕ c₇", font=FM(10),
                                 fg=CO["text_dim"], bg=CO["surface"], anchor="w")
        self.lbl_rule.pack(fill="x", pady=(S(2), S(6)))

        self.lbl_reason = tk.Label(
            body, text="", font=F(10), fg=CO["text_dim"], bg=CO["surface"],
            anchor="w", justify="left", wraplength=S(310),
        )
        self.lbl_reason.pack(fill="x")

        tk.Label(body, text="CF 与 OF 不是一回事", font=F(10, "bold"),
                 fg=CO["violet"], bg=CO["surface"], anchor="w").pack(fill="x",
                                                                     pady=(S(10), S(2)))
        tk.Label(
            body,
            text="CF 看“最高位有没有向外进位”，是给无符号数准备的；"
                 "OF 看“符号位有没有被顶翻”，是给有符号数准备的。"
                 "所以 -6 + (-3) 会置 CF 却不溢出，而 100 + 28 溢出却不置 CF。",
            font=F(9), fg=CO["text_faint"], bg=CO["surface"], anchor="w",
            justify="left", wraplength=S(310),
        ).pack(fill="x")

        self.lbl_warn = tk.Label(body, text="", font=F(9), fg=CO["amber"],
                                 bg=CO["surface"], anchor="w", justify="left",
                                 wraplength=S(310))
        self.lbl_warn.pack(fill="x", pady=(S(8), 0))

    # ------------------------------------------------------------------ 控件
    def _make_entry(self, master, value: str) -> tk.Entry:
        entry = tk.Entry(
            master, width=7, font=FM(13, "bold"), bg=CO["surface_alt"], fg=CO["text"],
            insertbackground=CO["accent"], relief="flat", bd=0, highlightthickness=1,
            highlightbackground=CO["line"], highlightcolor=CO["accent"], justify="center",
        )
        entry.insert(0, value)
        entry.bind("<Return>", lambda _e: self._apply())
        entry.bind("<FocusOut>", lambda _e: self._apply())
        return entry

    def _on_width_change(self, value: str) -> None:
        self.width = int(value)
        # 位宽变化后原操作数可能越界，这里自动收敛到合法范围内
        low, high = signed_range(self.width)
        try:
            a = int(self.entry_a.get() or 0)
            b = int(self.entry_b.get() or 0)
        except ValueError:
            a, b = 0, 0
        a = max(low, min(high, a))
        b = max(low, min(high, b))
        self.entry_a.delete(0, tk.END)
        self.entry_a.insert(0, str(a))
        self.entry_b.delete(0, tk.END)
        self.entry_b.insert(0, str(b))
        self._apply()

    def _on_speed_change(self, value: str) -> None:
        self._speed_ms = config.SPEED_PRESETS.get(value, 700)

    # ------------------------------------------------------------------ 逻辑
    def _apply(self) -> None:
        """读取输入并重新构造运算记录（会重置到第 0 步）。"""
        self._stop_auto()
        operator = self.op_seg.get() or "+"
        try:
            a, _ = parse_number(self.entry_a.get())
            b, _ = parse_number(self.entry_b.get())
        except ValueError as exc:
            self._show_error(str(exc))
            return
        low, high = signed_range(self.width)
        if not (low <= a <= high) or not (low <= b <= high):
            self._show_error(f"操作数需在 {low} ~ {high} 之间")
            return
        self._show_error("")
        try:
            self.trace = build_trace(self.width, a, b, operator)
        except ValueError as exc:
            self._show_error(str(exc))
            return
        self.done = 0
        self.log.clear()
        self.log.write(f"◆ {self.width} 位补码 · {self.trace.expression()}"
                       f"（可表示区间 [{low}, {high}]）", "title")
        if self.trace.negation is not None:
            self.log.write(
                f"  减法转换为加法：B = {b} → −B = {self.trace.negation.value}"
                f"（{self.trace.negation.twos_text}），即 A + (−B)", "dim")
        self._render()
        self._write_warnings()
        self.app.set_status(f"{self.width} 位 · 补码 · {self.trace.expression()}")

    def step(self) -> None:
        """执行一位加法。"""
        if self.trace is None or self.done >= self.width:
            return
        step = self.trace.steps[self.done]
        self.done += 1
        self.log.write(f"[{step.index:02d}] a={step.a} b={step.b} c={step.carry_in} → "
                       f"Σ={step.total} c={step.carry_out}", "step")
        self._render()
        if self.done >= self.width:
            self._stop_auto()
            self._finish()

    def toggle_auto(self) -> None:
        if self.auto:
            self._stop_auto()
            return
        if self.trace is None or self.done >= self.width:
            return
        self.auto = True
        self.btn_auto.set_text("暂停播放")
        self.btn_auto.set_variant("warn")
        self._schedule()

    def _schedule(self) -> None:
        if not self.auto:
            return
        self._after_id = self.after(self._speed_ms, self._tick)

    def _tick(self) -> None:
        self._after_id = None
        if not self.auto:
            return
        self.step()
        if self.auto and self.trace is not None and self.done < self.width:
            self._schedule()

    def _stop_auto(self) -> None:
        self.auto = False
        if self._after_id is not None:
            try:
                self.after_cancel(self._after_id)
            except Exception:
                pass
            self._after_id = None
        self.btn_auto.set_text("自动播放")
        self.btn_auto.set_variant("primary")

    def _reset(self) -> None:
        self._stop_auto()
        self.done = 0
        self.log.clear()
        if self.trace is not None:
            low, high = signed_range(self.width)
            self.log.write(f"◆ {self.width} 位补码 · {self.trace.expression()}"
                           f"（可表示区间 [{low}, {high}]）", "title")
            self._write_warnings()
        self._render()

    def _finish(self) -> None:
        trace = self.trace
        flags = trace.flags
        prefix = "⚠ 发生溢出" if trace.overflow else "✓ 完成"
        self.log.write(
            f"{prefix} {self.width} 步：结果 {trace.result_signed}（{trace.result_hex}）  "
            f"CF={int(flags.cf)} OF={int(flags.of)} SF={int(flags.sf)} ZF={int(flags.zf)}",
            "err" if trace.overflow else "ok",
        )
        self.log.write(f"  {trace.decimal_story()}", "dim")

    def _write_warnings(self) -> None:
        if self.trace is None:
            return
        for warning in self.trace.warnings:
            self.log.write(f"⚠ {warning}", "warn")

    def _show_error(self, message: str) -> None:
        self.error_label.configure(text=message)

    # ------------------------------------------------------------------ 渲染
    def _render(self) -> None:
        trace = self.trace
        if trace is None:
            return
        active = self.done - 1 if self.done else None
        self.board.set_state(trace, self.done, active)

        complete = self.done >= self.width
        if complete:
            flags = trace.flags
            self.flags["CF"].set(flags.cf, "最高位向外进位了" if flags.cf else "最高位没有向外进位")
            self.flags["OF"].set(flags.of, "结果越界，已回绕" if flags.of else "结果在可表示范围内")
            self.flags["SF"].set(flags.sf, "结果最高位为 1" if flags.sf else "结果最高位为 0")
            self.flags["ZF"].set(flags.zf, "结果所有位都是 0" if flags.zf else "结果不为 0")
            self.row_signed.set_value(f"{trace.result_signed}",
                                      CO["red"] if trace.overflow else CO["green"])
            self.row_unsigned.set_value(f"{trace.result_unsigned}")
            self.row_hex.set_value(trace.result_hex)
            self.row_exact.set_value(f"{trace.exact_result}",
                                     CO["text_dim"] if not trace.overflow else CO["amber"])
            self.lbl_story.configure(text=trace.decimal_story(),
                                     fg=CO["amber"] if trace.overflow else CO["text_faint"])
        else:
            for card in self.flags.values():
                card.set_pending()
            for row in (self.row_signed, self.row_unsigned, self.row_hex, self.row_exact):
                row.set_value("—")
            self.lbl_story.configure(
                text="执行到第 w 步后，这里会给出四个标志位的取值与十进制对照。",
                fg=CO["text_faint"],
            )

        width = trace.width
        if complete:
            self.lbl_rule.configure(
                text=f"OF = c{width} ⊕ c{width - 1} = "
                     f"{int(trace.carries[width])} ⊕ {int(trace.carries[width - 1])} = "
                     f"{int(trace.of_by_carry)}",
            )
        else:
            self.lbl_rule.configure(
                text=f"OF = c{width} ⊕ c{width - 1}（执行完成后给出取值）",
            )
        self.lbl_reason.configure(text=trace.overflow_reason())
        if trace.warnings:
            self.lbl_warn.configure(text="⚠ " + trace.warnings[0])
        else:
            self.lbl_warn.configure(text="")
        self.btn_step.set_enabled(not complete)
        self.app.set_status(f"{self.width} 位 · 补码 · {trace.expression()}"
                            f" · 第 {self.done}/{self.width} 步")

    # ------------------------------------------------------------------ 快捷键
    def reset(self) -> None:
        """供主窗口快捷键调用。"""
        self._reset()
