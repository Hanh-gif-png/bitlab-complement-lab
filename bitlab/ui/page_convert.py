"""page_convert.py —— 进制转换与机器数（原码/反码/补码）演示页面。

页面把“手算过程”拆成六步，并让位模式图、步骤列表、短除法竖式三者联动：
点某一步，画布上对应的那一行就会高亮，方便课堂上边讲边指。
"""

from __future__ import annotations

import random
import tkinter as tk

from ..core.bitops import format_bits, parse_number, signed_range
from ..core.converter import analyse
from .theme import CO, F, FM, S, mix
from .widgets import ActionButton, Card, ConvertBoard, InfoRow, Segmented, StepList

# 第几步对应画布上的哪一行（0 基）
STEP_TO_ROW = {2: "original", 3: "ones", 4: "twos"}


class ConvertPage(tk.Frame):
    """进制转换页面。"""

    key = "convert"
    nav_title = "进制转换"
    nav_subtitle = "Machine Number"

    def __init__(self, master, app):
        super().__init__(master, bg=CO["bg"])
        self.app = app
        self.width = 8
        self.value = -13
        self.number = None
        self.step_index = 0
        self._demo_running = False
        self._after_id: str | None = None
        self._build()
        self._apply()

    # ------------------------------------------------------------------ 构建
    def _build(self) -> None:
        self.columnconfigure(0, weight=1)
        self.columnconfigure(1, minsize=S(372))
        self.rowconfigure(1, weight=1)
        self.rowconfigure(2, minsize=S(286))

        # ---- 控制条 --------------------------------------------------------
        control = Card(self, pad=S(14))
        control.grid(row=0, column=0, columnspan=2, sticky="ew", pady=(0, S(10)))
        bar = control.body

        tk.Label(bar, text="十进制数值", font=F(11), fg=CO["text_dim"],
                 bg=CO["surface"]).pack(side="left", padx=(0, S(8)))
        self.entry = tk.Entry(
            bar, width=10, font=FM(14, "bold"), bg=CO["surface_alt"], fg=CO["text"],
            insertbackground=CO["accent"], relief="flat", bd=0, highlightthickness=1,
            highlightbackground=CO["line"], highlightcolor=CO["accent"], justify="center",
        )
        self.entry.insert(0, "-13")
        self.entry.bind("<Return>", lambda _e: self._apply())
        self.entry.pack(side="left", ipady=S(4), ipadx=S(4))

        tk.Label(bar, text="位宽", font=F(11), fg=CO["text_dim"],
                 bg=CO["surface"]).pack(side="left", padx=(S(16), S(8)))
        self.width_seg = Segmented(
            bar, [(str(w), f"{w} 位") for w in (4, 8, 16, 32)], value="8",
            command=self._on_width_change,
        )
        self.width_seg.pack(side="left")

        self.btn_apply = ActionButton(bar, "转换", self._apply, variant="primary",
                                      width=92, height=34)
        self.btn_apply.pack(side="left", padx=(S(12), 0))

        self.btn_demo = ActionButton(bar, "逐步演示", self._toggle_demo, variant="soft",
                                     width=104, height=34)
        self.btn_demo.pack(side="left", padx=(S(8), 0))

        self.btn_random = ActionButton(bar, "随机", self._random_value, variant="ghost",
                                       width=72, height=34)
        self.btn_random.pack(side="left", padx=(S(8), 0))

        tk.Label(bar, text="支持 0x / 0b / 0o 前缀", font=F(9), fg=CO["text_faint"],
                 bg=CO["surface"]).pack(side="left", padx=(S(12), 0))

        self.error_label = tk.Label(bar, text="", font=F(10), fg=CO["red"],
                                    bg=CO["surface"], anchor="w")
        self.error_label.pack(side="left", padx=(S(12), 0))

        # ---- 位模式 --------------------------------------------------------
        board_card = Card(self, title="机器数位模式", hint="点选下方步骤可定位到对应行")
        board_card.grid(row=1, column=0, sticky="nsew", padx=(0, S(10)), pady=(0, S(10)))
        self.board = ConvertBoard(board_card.body, height=260)
        self.board.pack(fill="both", expand=True)

        # ---- 进制对照 ------------------------------------------------------
        base_card = Card(self, title="进制对照")
        base_card.grid(row=1, column=1, sticky="nsew", pady=(0, S(10)))
        body = base_card.body

        self.row_value = InfoRow(body, "输入值", "—")
        self.row_value.pack(fill="x", pady=S(2))
        self.row_sign = InfoRow(body, "符号位 S", "—", mono=True)
        self.row_sign.pack(fill="x", pady=S(2))
        self.row_magnitude = InfoRow(body, "绝对值", "—", mono=True)
        self.row_magnitude.pack(fill="x", pady=S(2))

        tk.Frame(body, bg=CO["line_soft"], height=1).pack(fill="x", pady=S(8))

        self.base_rows: dict[str, InfoRow] = {}
        for name in ("二进制（补码）", "八进制", "十进制（无符号）", "十进制（有符号）", "十六进制"):
            row = InfoRow(body, name, "—", mono=True)
            row.pack(fill="x", pady=S(2))
            self.base_rows[name] = row

        self.note_label = tk.Label(
            body, text="", font=F(9), fg=CO["text_faint"], bg=CO["surface"],
            anchor="w", justify="left", wraplength=S(322),
        )
        self.note_label.pack(fill="x", pady=(S(12), 0))

        # ---- 步骤 ----------------------------------------------------------
        step_card = Card(self, title="转换步骤", hint="点击任意一步查看解释")
        step_card.grid(row=2, column=0, sticky="nsew", padx=(0, S(10)))
        self.steps = StepList(step_card.body, on_select=self._on_step_click)
        self.steps.pack(fill="x")

        self.detail = tk.Text(
            step_card.body, height=3, bg=CO["surface_alt"], fg=CO["text_dim"],
            relief="flat", bd=0, font=F(10), wrap="word", padx=S(10), pady=S(6),
            highlightthickness=0,
        )
        self.detail.pack(fill="both", expand=True, pady=(S(8), 0))
        self.detail.configure(state="disabled")

        self.warn_label = tk.Label(step_card.body, text="", font=F(9), fg=CO["amber"],
                                   bg=CO["surface"], anchor="w", justify="left",
                                   wraplength=S(526))
        self.warn_label.pack(fill="x")

        # ---- 短除法 --------------------------------------------------------
        div_card = Card(self, title="除基取余", hint="从下往上读余数")
        div_card.grid(row=2, column=1, sticky="nsew")
        div_body = div_card.body
        div_body.columnconfigure(0, weight=1)
        div_body.columnconfigure(1, weight=1)

        tk.Label(div_body, text="÷ 2 → 二进制", font=F(10, "bold"), fg=CO["accent"],
                 bg=CO["surface"], anchor="w").grid(row=0, column=0, sticky="w")
        tk.Label(div_body, text="÷ 16 → 十六进制", font=F(10, "bold"), fg=CO["violet"],
                 bg=CO["surface"], anchor="w").grid(row=0, column=1, sticky="w", padx=(S(10), 0))

        self.div_bin = tk.Label(div_body, text="", font=FM(9), fg=CO["text_dim"],
                                bg=CO["surface"], anchor="nw", justify="left")
        self.div_bin.grid(row=1, column=0, sticky="nw", pady=(S(6), 0))
        self.div_hex = tk.Label(div_body, text="", font=FM(9), fg=CO["text_dim"],
                                bg=CO["surface"], anchor="nw", justify="left")
        self.div_hex.grid(row=1, column=1, sticky="nw", padx=(S(10), 0), pady=(S(6), 0))

        self.verify_label = tk.Label(
            div_body, text="", font=F(9), fg=CO["text_faint"], bg=CO["surface"],
            anchor="w", justify="left", wraplength=S(320),
        )
        self.verify_label.grid(row=2, column=0, columnspan=2, sticky="w", pady=(S(10), 0))

        tk.Label(
            div_body,
            text="十六进制与二进制可以“每 4 位互换”：\n"
                 "0xF3 = 1111 0011，所以十六进制常用来缩写长位串。",
            font=F(9), fg=CO["text_faint"], bg=CO["surface"], anchor="w",
            justify="left",
        ).grid(row=3, column=0, columnspan=2, sticky="w", pady=(S(10), 0))

    # ------------------------------------------------------------------ 逻辑
    def _apply(self) -> None:
        self._stop_demo()
        try:
            value, base = parse_number(self.entry.get())
        except ValueError as exc:
            self._show_error(str(exc))
            return
        low, high = signed_range(self.width)
        if not (low <= value <= high):
            self._show_error(f"{value} 超出 {self.width} 位补码范围 [{low}, {high}]")
            return
        self._show_error("")
        self.value = value
        self.number = analyse(value, self.width, base)
        self.steps.set_steps(self.number.steps, selected=0)
        self._select_step(0)
        self._render_panels()
        self.warn_label.configure(text="⚠ " + self.number.warnings[0]
                                  if self.number.warnings else "")
        self.app.set_status(
            f"{self.width} 位 · {value} · 补码 "
            f"0x{self.number.twos_value:0{(self.width + 3) // 4}X}"
        )

    def _on_width_change(self, value: str) -> None:
        self.width = int(value)
        low, high = signed_range(self.width)
        try:
            current = int(self.entry.get())
        except ValueError:
            current = 0
        current = max(low, min(high, current))
        self.entry.delete(0, tk.END)
        self.entry.insert(0, str(current))
        self._apply()

    def _random_value(self) -> None:
        low, high = signed_range(self.width)
        value = random.randint(low, high)
        self.entry.delete(0, tk.END)
        self.entry.insert(0, str(value))
        self._apply()

    def _on_step_click(self, index: int) -> None:
        self._select_step(index)

    def _select_step(self, index: int) -> None:
        if self.number is None or not self.number.steps:
            return
        index = max(0, min(index, len(self.number.steps) - 1))
        self.step_index = index
        step = self.number.steps[index]
        self.board.set_state(self.number, STEP_TO_ROW.get(index))
        self.detail.configure(state="normal")
        self.detail.delete("1.0", tk.END)
        self.detail.insert(tk.END, step.detail)
        self.detail.configure(state="disabled")

    # ---- 逐步演示 ----------------------------------------------------------
    def _toggle_demo(self) -> None:
        if self._demo_running:
            self._stop_demo()
            return
        if self.number is None:
            return
        self._demo_running = True
        self.btn_demo.set_text("停止演示")
        self._demo_tick()

    def _demo_tick(self) -> None:
        if not self._demo_running or self.number is None:
            return
        next_index = self.step_index + 1
        if next_index >= len(self.number.steps):
            self._stop_demo()
            self._select_step(len(self.number.steps) - 1)
            return
        self._select_step(next_index)
        self.steps.select(next_index, notify=False)
        self._after_id = self.after(900, self._demo_tick)

    def _stop_demo(self) -> None:
        self._demo_running = False
        if self._after_id is not None:
            try:
                self.after_cancel(self._after_id)
            except Exception:
                pass
            self._after_id = None
        self.btn_demo.set_text("逐步演示")

    # ------------------------------------------------------------------ 渲染
    def _render_panels(self) -> None:
        number = self.number
        if number is None:
            return
        self.board.set_state(number, STEP_TO_ROW.get(self.step_index))
        self.row_value.set_value(f"{number.value}（{number.width} 位）")
        self.row_sign.set_value(
            f"{number.sign}" + ("（负数）" if number.sign else "（非负）"),
            CO["violet"] if number.sign else CO["text"],
        )
        self.row_magnitude.set_value(f"{number.magnitude}")
        for name, text, _note in number.bases():
            self.base_rows[name].set_value(text)

        if number.binary_division:
            self.div_bin.configure(text=self._division_text(number.binary_division, 2))
        else:
            self.div_bin.configure(text="0 无需除法")
        if number.hex_division:
            self.div_hex.configure(text=self._division_text(number.hex_division, 16))
        else:
            self.div_hex.configure(text="0 无需除法")
        self.verify_label.configure(
            text=f"校验：补码按权展开 = {number.signed_value}；"
                 f"当作无符号读 = {number.twos_value}（0x{number.twos_value:0{(number.width + 3) // 4}X}）",
        )
        self.note_label.configure(
            text=f"同一串 {number.width} 位位模式 "
                 f"{format_bits(number.twos)}，按补码读是 {number.signed_value}，"
                 f"按无符号读是 {number.twos_value}；机器本身并不区分，"
                 f"全看你用哪套规则去解释。",
        )

    @staticmethod
    def _division_text(rows, base: int, limit: int = 7) -> str:
        """把短除法竖式压缩成几行文字；位数太多时只展示前几行。"""
        lines = [f"{row.dividend} ÷ {base} = {row.quotient:<3}余 {row.digit}"
                 for row in rows[:limit]]
        if len(rows) > limit:
            lines.append(f"…… 共 {len(rows)} 行，从下往上读")
        return "\n".join(lines)

    # ------------------------------------------------------------------ 对外
    def _show_error(self, message: str) -> None:
        self.error_label.configure(text=message)

    def on_show(self) -> None:
        self._render_panels()
        self._select_step(self.step_index)

    def step(self) -> None:
        """快捷键 →：前进一步。"""
        if self.number is None:
            return
        self._stop_demo()
        self._select_step(min(self.step_index + 1, len(self.number.steps) - 1))
        self.steps.select(self.step_index, notify=False)

    def toggle_auto(self) -> None:
        self._toggle_demo()

    def reset(self) -> None:
        self._stop_demo()
        self._select_step(0)
        self.steps.select(0, notify=False)
