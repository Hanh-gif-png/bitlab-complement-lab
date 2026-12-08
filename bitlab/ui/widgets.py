"""widgets.py —— 全部自绘界面组件。

为什么不用 ttk 现成控件？
    不同 Windows 版本的 ttk 主题（vista/xpnative/clam）外观差异很大，
    而“位格 + 进位链”这种演示型界面恰恰最吃视觉一致性。因此这里把按钮、
    分段选择器、标志位卡片、位模式画布全部用 Canvas / Frame 自绘，
    只保留 Entry / Text / Scrollbar 三个原生控件负责输入与滚动。
"""

from __future__ import annotations

import tkinter as tk
import tkinter.font as tkfont
from typing import Callable, Sequence

from .theme import CO, F, FM, FMpx, Fpx, S, mix, rounded_rect, subscript
from ..core.adder import FULL_ADDER_TRUTH


# --------------------------------------------------------------------------- #
# 一、基础容器
# --------------------------------------------------------------------------- #
class Card(tk.Frame):
    """带标题的卡片容器。标题写在左上角，右侧可插入自定义小控件。"""

    def __init__(self, master, title: str = "", hint: str = "",
                 pad: int | None = None, **kwargs):
        super().__init__(master, bg=CO["surface"], bd=0, highlightthickness=1,
                         highlightbackground=CO["line"], **kwargs)
        self._pad = S(16) if pad is None else pad
        self.header: tk.Frame | None = None
        if title:
            self.header = tk.Frame(self, bg=CO["surface"])
            self.header.pack(fill="x", padx=self._pad, pady=(S(12), 0))
            tk.Label(self.header, text=title, font=F(13, "bold"), fg=CO["text"],
                     bg=CO["surface"]).pack(side="left")
            if hint:
                tk.Label(self.header, text=hint, font=F(10), fg=CO["text_faint"],
                         bg=CO["surface"]).pack(side="right", pady=(S(3), 0))
        self.body = tk.Frame(self, bg=CO["surface"])
        self.body.pack(fill="both", expand=True, padx=self._pad,
                       pady=(S(10) if title else self._pad, self._pad))


def divider(master, pady: int = 8, color: str | None = None) -> tk.Frame:
    """一条 1 像素分割线。"""
    line = tk.Frame(master, bg=color or CO["line_soft"], height=1)
    line.pack(fill="x", pady=S(pady))
    return line


# --------------------------------------------------------------------------- #
# 二、按钮与分段选择器
# --------------------------------------------------------------------------- #
class ActionButton(tk.Canvas):
    """圆角按钮（Canvas 自绘，支持 hover / 按下 / 禁用三态）。"""

    _VARIANTS = {
        "primary": (CO["accent"], "#06131C", "#7FD9F7", None),
        "soft": ("#1B2C4A", "#CFE9F8", "#253D61", CO["accent_dim"]),
        "ghost": (CO["surface_alt"], CO["text_dim"], CO["surface_hi"], None),
        "warn": ("#3B2C17", CO["amber"], "#4C3A20", None),
    }

    def __init__(self, master, text: str, command: Callable[[], None] | None = None,
                 variant: str = "soft", width: int | None = None, height: int = 34,
                 font_size: float = 12, radius: int = 9):
        parent_bg = CO["surface"]
        try:
            parent_bg = master.cget("bg")
        except Exception:
            pass
        self._font = F(font_size, "bold")
        measure = tkfont.Font(font=self._font)
        self._label = text
        self._text_w = measure.measure(text)
        canvas_w = S(width) if width else self._text_w + S(34)
        canvas_h = S(height)
        super().__init__(master, width=canvas_w, height=canvas_h, bg=parent_bg,
                         highlightthickness=0, bd=0, cursor="hand2")
        self._canvas_w, self._canvas_h = canvas_w, canvas_h
        self._radius = S(radius)
        self._command = command
        self._variant = variant if variant in self._VARIANTS else "soft"
        self._enabled = True
        self._hovered = False
        self._paint()
        for sequence, handler in (
            ("<Enter>", self._on_enter),
            ("<Leave>", self._on_leave),
            ("<Button-1>", self._on_press),
            ("<ButtonRelease-1>", self._on_release),
        ):
            self.bind(sequence, handler)

    # ---- 绘制 --------------------------------------------------------------
    def _paint(self) -> None:
        base_bg, base_fg, hover_bg, outline = self._VARIANTS[self._variant]
        if not self._enabled:
            base_bg, base_fg, outline = CO["surface_alt"], CO["text_faint"], None
        elif self._hovered:
            base_bg = hover_bg
        self.delete("all")
        rounded_rect(self, 1, 1, self._canvas_w - 1, self._canvas_h - 1, self._radius,
                     fill=base_bg, outline=outline or base_bg)
        self.create_text(self._canvas_w / 2, self._canvas_h / 2 + 1, text=self._label,
                         fill=base_fg, font=self._font)

    # ---- 交互 --------------------------------------------------------------
    def _on_enter(self, _event=None):
        if not self._enabled:
            return
        self._hovered = True
        self._paint()

    def _on_leave(self, _event=None):
        self._hovered = False
        self._paint()

    def _on_press(self, _event=None):
        if not self._enabled:
            return
        self._hovered = False
        self._paint()

    def _on_release(self, event=None):
        if not self._enabled:
            return
        self._hovered = True
        self._paint()
        # 只有松开时鼠标仍在按钮内才触发，避免“按下后拖出去”误触
        if 0 <= event.x <= self._canvas_w and 0 <= event.y <= self._canvas_h and self._command:
            self._command()

    # ---- 对外状态 ----------------------------------------------------------
    def set_enabled(self, enabled: bool) -> None:
        self._enabled = enabled
        self.configure(cursor="hand2" if enabled else "arrow")
        self._paint()

    def set_text(self, text: str) -> None:
        measure = tkfont.Font(font=self._font)
        self._label = text
        self._text_w = measure.measure(text)
        self._paint()

    def set_variant(self, variant: str) -> None:
        self._variant = variant if variant in self._VARIANTS else "soft"
        self._paint()


class Segmented(tk.Frame):
    """分段选择器（类似 iOS 的 Segmented Control），用于位宽、运算符、速度。"""

    def __init__(self, master, options: Sequence[tuple[str, str]],
                 value: str | None = None, command: Callable[[str], None] | None = None,
                 font_size: float = 11, pad_x: int = 10, pad_y: int = 5, gap: int = 2):
        super().__init__(master, bg=CO["surface_alt"])
        self._command = command
        self._items: dict[str, tk.Label] = {}
        self._value: str | None = None
        for position, (key, label) in enumerate(options):
            widget = tk.Label(self, text=label, font=F(font_size, "bold"),
                              padx=S(pad_x), pady=S(pad_y), bd=0,
                              bg=CO["surface_alt"], fg=CO["text_dim"], cursor="hand2")
            widget.pack(side="left", padx=(S(gap) if position else 0, 0))
            widget.bind("<Button-1>", lambda _e, k=key: self.set_value(k))
            widget.bind("<Enter>", lambda _e, k=key: self._on_hover(k, True))
            widget.bind("<Leave>", lambda _e, k=key: self._on_hover(k, False))
            self._items[key] = widget
        self.set_value(value if value is not None else options[0][0], notify=False)

    def _on_hover(self, key: str, entering: bool) -> None:
        if key == self._value:
            return
        self._items[key].configure(bg=CO["surface_hi"] if entering else CO["surface_alt"])

    def set_value(self, value: str, notify: bool = True) -> None:
        if value not in self._items:
            return
        self._value = value
        for key, widget in self._items.items():
            if key == value:
                widget.configure(bg=CO["accent"], fg="#06131C")
            else:
                widget.configure(bg=CO["surface_alt"], fg=CO["text_dim"])
        if notify and self._command:
            self._command(value)

    def get(self) -> str | None:
        return self._value


# --------------------------------------------------------------------------- #
# 三、信息展示
# --------------------------------------------------------------------------- #
class FlagCard(tk.Frame):
    """标志位卡片：CF / OF / SF / ZF 各占一格。"""

    def __init__(self, master, name: str, meaning: str, color: str):
        super().__init__(master, bg=CO["surface_alt"], bd=0,
                         highlightthickness=1, highlightbackground=CO["line"])
        self._color = color
        top = tk.Frame(self, bg=CO["surface_alt"])
        top.pack(fill="x", padx=S(10), pady=(S(7), 0))
        tk.Label(top, text=name, font=FM(11, "bold"), fg=CO["text_dim"],
                 bg=CO["surface_alt"]).pack(side="left")
        self._value = tk.Label(top, text="0", font=FM(16, "bold"),
                               fg=CO["text_faint"], bg=CO["surface_alt"])
        self._value.pack(side="right")
        self._meaning = tk.Label(self, text=meaning, font=F(9), fg=CO["text_faint"],
                                 bg=CO["surface_alt"], wraplength=S(132),
                                 justify="left", anchor="w")
        self._meaning.pack(fill="x", padx=S(10), pady=(0, S(7)))

    def set_pending(self) -> None:
        """尚未计算完成时显示占位符，避免误读为 0。"""
        self._value.configure(text="·", fg=CO["text_faint"])
        self.configure(highlightbackground=CO["line"])

    def set(self, value: bool, meaning: str | None = None) -> None:
        self._value.configure(text="1" if value else "0",
                              fg=self._color if value else CO["text_faint"])
        self.configure(highlightbackground=self._color if value else CO["line"])
        if meaning:
            self._meaning.configure(text=meaning)


class InfoRow(tk.Frame):
    """一行“标签 —— 数值”，用于进制对照、结果面板。"""

    def __init__(self, master, label: str, value: str = "", note: str = "",
                 mono: bool = True, value_color: str | None = None,
                 label_width: int | None = None):
        super().__init__(master, bg=CO["surface"])
        text = tk.Label(self, text=label, font=F(11), fg=CO["text_dim"],
                        bg=CO["surface"], anchor="w",
                        width=0 if label_width is None else label_width)
        text.pack(side="left")
        self._value = tk.Label(self, text=value,
                               font=FM(12, "bold") if mono else F(12, "bold"),
                               fg=value_color or CO["text"], bg=CO["surface"], anchor="e")
        self._value.pack(side="right")
        if note:
            tk.Label(self, text=note, font=F(9), fg=CO["text_faint"],
                     bg=CO["surface"], anchor="e").pack(side="right", padx=(0, S(8)))

    def set_value(self, value: str, color: str | None = None) -> None:
        self._value.configure(text=value, fg=color or CO["text"])


class TextLog(tk.Frame):
    """只读日志区（带滚动条与语义化配色）。"""

    def __init__(self, master, height: int = 6, wrap: str = "word"):
        super().__init__(master, bg=CO["surface"])
        self.text = tk.Text(self, height=height, bg=CO["surface_alt"], fg=CO["text"],
                            relief="flat", bd=0, font=FM(10), wrap=wrap,
                            padx=S(10), pady=S(8), highlightthickness=0,
                            insertbackground=CO["accent"], spacing1=S(2), spacing3=S(2),
                            selectbackground=CO["surface_hi"])
        self.scroll = tk.Scrollbar(self, command=self.text.yview, width=S(9),
                                   bg=CO["surface_alt"], troughcolor=CO["surface"],
                                   activebackground=CO["line"], relief="flat", bd=0,
                                   highlightthickness=0)
        self.text.configure(yscrollcommand=self.scroll.set)
        self.scroll.pack(side="right", fill="y", padx=(S(2), 0))
        self.text.pack(side="left", fill="both", expand=True)

        self.text.tag_configure("normal", foreground=CO["text"])
        self.text.tag_configure("dim", foreground=CO["text_faint"])
        self.text.tag_configure("step", foreground=CO["accent"])
        self.text.tag_configure("ok", foreground=CO["green"])
        self.text.tag_configure("warn", foreground=CO["amber"])
        self.text.tag_configure("err", foreground=CO["red"])
        self.text.tag_configure("title", foreground=CO["text"], font=F(10, "bold"))
        self.text.configure(state="disabled")

    def clear(self) -> None:
        self.text.configure(state="normal")
        self.text.delete("1.0", tk.END)
        self.text.configure(state="disabled")

    def write(self, message: str, tag: str = "normal") -> None:
        self.text.configure(state="normal")
        self.text.insert(tk.END, message + "\n", tag)
        self.text.see(tk.END)
        self.text.configure(state="disabled")


class StepList(tk.Frame):
    """可点击的步骤列表：一行一步，选中行用主色高亮。"""

    def __init__(self, master, on_select: Callable[[int], None] | None = None):
        super().__init__(master, bg=CO["surface"])
        self._on_select = on_select
        self._rows: list[dict] = []
        self._selected: int | None = None

    def set_steps(self, steps: Sequence, selected: int = 0) -> None:
        for child in self.winfo_children():
            child.destroy()
        self._rows = []
        for position, step in enumerate(steps):
            row = tk.Frame(self, bg=CO["surface_alt"], height=S(30))
            row.pack(fill="x", pady=(0, S(4)))
            row.pack_propagate(False)
            bar = tk.Frame(row, bg=CO["surface_alt"], width=S(3))
            bar.pack(side="left", fill="y")
            title = tk.Label(row, text=step.title, font=F(11, "bold"),
                             fg=CO["text"], bg=CO["surface_alt"], anchor="w")
            title.pack(side="left", padx=(S(8), 0), fill="y")
            result = tk.Label(row, text=step.result, font=FM(10, "bold"),
                              fg=CO["accent"], bg=CO["surface_alt"], anchor="e")
            result.pack(side="right", padx=(0, S(10)))
            for widget in (row, bar, title, result):
                widget.bind("<Button-1>", lambda _e, idx=position: self._click(idx))
                widget.bind("<Enter>", lambda _e, idx=position: self._on_hover(idx, True))
                widget.bind("<Leave>", lambda _e, idx=position: self._on_hover(idx, False))
            self._rows.append({"frame": row, "bar": bar, "title": title, "result": result})
        if steps:
            self.select(selected, notify=False)

    def _on_hover(self, index: int, entering: bool) -> None:
        if index == self._selected or index >= len(self._rows):
            return
        row = self._rows[index]
        color = CO["surface_hi"] if entering else CO["surface_alt"]
        row["frame"].configure(bg=color)
        row["title"].configure(bg=color)
        row["result"].configure(bg=color)

    def _click(self, index: int) -> None:
        self.select(index)
        if self._on_select:
            self._on_select(index)

    def select(self, index: int, notify: bool = True) -> None:
        if index >= len(self._rows):
            return
        self._selected = index
        highlight = mix(CO["surface_alt"], CO["accent"], 0.18)
        for position, row in enumerate(self._rows):
            if position == index:
                row["frame"].configure(bg=highlight)
                row["title"].configure(bg=highlight, fg=CO["text"])
                row["result"].configure(bg=highlight)
                row["bar"].configure(bg=CO["accent"])
            else:
                row["frame"].configure(bg=CO["surface_alt"])
                row["title"].configure(bg=CO["surface_alt"], fg=CO["text_dim"])
                row["result"].configure(bg=CO["surface_alt"])
                row["bar"].configure(bg=CO["surface_alt"])
        if notify and self._on_select:
            self._on_select(index)


# --------------------------------------------------------------------------- #
# 四、位模式画布
# --------------------------------------------------------------------------- #
class AdderBoard(tk.Canvas):
    """补码加减法的位级可视化：进位链 + A/B/和 + 当前全加器。"""

    LABEL_W = 96
    PANEL_W = 250

    def __init__(self, master, height: int = 320):
        super().__init__(master, bg=CO["surface"], highlightthickness=0, bd=0,
                         height=S(height))
        self._trace = None
        self._done = 0
        self._active: int | None = None       # 当前处理的“位序号”（0=最低位）
        self.bind("<Configure>", lambda _e: self.redraw())

    # ---- 对外接口 ----------------------------------------------------------
    def set_state(self, trace, done: int = 0, active: int | None = None) -> None:
        self._trace = trace
        self._done = max(0, done)
        self._active = active
        self.redraw()

    # ---- 绘制 --------------------------------------------------------------
    def redraw(self) -> None:
        self.delete("all")
        trace = self._trace
        width_px = self.winfo_width()
        height_px = self.winfo_height()
        if width_px < 80 or height_px < 80:
            return
        if trace is None:
            self.create_text(width_px / 2, height_px / 2,
                             text="输入 A、B 后点击「单步执行」，即可看到逐位进位过程",
                             fill=CO["text_faint"], font=F(12))
            return

        width = len(trace.a_bits)
        left = S(self.LABEL_W)
        right = S(16)
        show_panel = width_px >= S(600)
        panel_w = S(224) if show_panel else 0
        grid_right = width_px - right - (panel_w + S(36) if show_panel else 0)
        gap = S(3)
        cell_w = max(S(9), (grid_right - left - gap * (width - 1)) / width)
        cell_h = S(36)

        content_h = S(32) + 3 * cell_h + S(12) + S(14) + S(26)
        top = max(S(12), (height_px - content_h) / 2 - S(6))
        y_carry = top
        y_a = y_carry + S(34)
        y_b = y_a + cell_h + S(12)
        y_sum = y_b + cell_h + S(14)
        y_index = y_sum + cell_h + S(8)

        def cell_x(position: int) -> float:
            """position = 0 表示最高位（画在最左边）。"""
            return left + position * (cell_w + gap)

        def cell_center(position: int) -> float:
            return cell_x(position) + cell_w / 2

        def step_of(position: int) -> int:
            return width - 1 - position

        # 1) 每 4 位一条分组虚线，帮助“按半字节/字节”读数
        for position in range(width):
            if position % 4 == 0 and position:
                x = cell_x(position) - gap / 2
                self.create_line(x, y_carry - S(6), x, y_index + S(6),
                                 fill=CO["line"], dash=(S(2), S(3)))

        # 2) 位格
        def draw_cell(position: int, y: float, bit: int, on_bg: str, on_fg: str) -> None:
            x = cell_x(position)
            fill = on_bg if bit else CO["bit_c"]
            fg = on_fg if bit else CO["text_faint"]
            rounded_rect(self, x, y, x + cell_w, y + cell_h, S(5),
                         fill=fill, outline=CO["line_soft"])
            self.create_text(cell_center(position), y + cell_h / 2 + 1,
                             text=str(bit), fill=fg,
                             font=FMpx(max(9, cell_w * 0.52)))

        for position in range(width):
            step = step_of(position)
            finished = step < self._done
            draw_cell(position, y_a, trace.a_bits[position], CO["bit_a"], CO["accent"])
            draw_cell(position, y_b, trace.operand_bits[position], CO["bit_b"], CO["violet"])
            if finished:
                draw_cell(position, y_sum, trace.sum_bits[position], CO["bit_s"], CO["green"])
            else:
                rounded_rect(self, cell_x(position), y_sum, cell_x(position) + cell_w,
                             y_sum + cell_h, S(5), fill=mix(CO["surface"], CO["bg"], 0.5),
                             outline=CO["line_soft"])
                self.create_text(cell_center(position), y_sum + cell_h / 2,
                                 text="·", fill=CO["text_faint"], font=FMpx(max(10, cell_w * 0.5)))

        # 3) 当前列高亮
        if self._active is not None and 0 <= self._active < width:
            position = width - 1 - self._active
            x = cell_x(position)
            self.create_rectangle(x - S(2), y_carry + S(6), x + cell_w + S(2), y_index - S(2),
                                  outline=CO["amber"], width=2)
            self.create_text(cell_center(position), y_carry - S(4), text="▼",
                             fill=CO["amber"], font=Fpx(max(8, cell_w * 0.55)))

        # 4) 进位链
        carry_size = S(18)
        for position in range(width):
            step = step_of(position)
            cx = cell_center(position)
            if step < self._done:
                value = trace.carries[step]
                fill = mix(CO["surface"], CO["amber"], 0.22) if value else CO["surface_alt"]
                fg = CO["amber"] if value else CO["text_faint"]
                rounded_rect(self, cx - carry_size / 2, y_carry, cx + carry_size / 2,
                             y_carry + carry_size, S(6), fill=fill, outline=CO["line"])
                self.create_text(cx, y_carry + carry_size / 2 + 1, text=str(value),
                                 fill=fg, font=FMpx(max(9, carry_size * 0.55)))
                if width <= 8:
                    self.create_text(cx, y_carry + carry_size + S(4),
                                     text=f"c{subscript(step)}", fill=CO["text_faint"],
                                     font=Fpx(max(7, S(8))))
            else:
                self.create_text(cx, y_carry + carry_size / 2, text="·",
                                 fill=CO["text_faint"], font=FMpx(max(9, carry_size * 0.5)))

        # 最高位的最终进位 c_n 单独画在网格右侧
        if self._done >= width:
            cx = grid_right + S(14)
            value = trace.carries[width]
            fill = mix(CO["surface"], CO["amber"], 0.22) if value else CO["surface_alt"]
            fg = CO["amber"] if value else CO["text_faint"]
            rounded_rect(self, cx - carry_size / 2, y_carry, cx + carry_size / 2,
                         y_carry + carry_size, S(6), fill=fill, outline=CO["line"])
            self.create_text(cx, y_carry + carry_size / 2 + 1, text=str(value),
                             fill=fg, font=FMpx(max(9, carry_size * 0.55)))
            self.create_text(cx, y_carry + carry_size + S(4), text=f"c{subscript(width)}",
                             fill=CO["amber"], font=Fpx(max(7, S(8))))

        # 5) 行标签
        def row_label(y: float, name: str, value: str, color: str) -> None:
            self.create_text(left - S(12), y + cell_h / 2 - S(6), text=name,
                             anchor="e", fill=color, font=F(11, "bold"))
            self.create_text(left - S(12), y + cell_h / 2 + S(8), text=value,
                             anchor="e", fill=CO["text_faint"], font=FM(9))

        row_label(y_a, "A", f"{trace.a_value}", CO["accent"])
        row_label(y_b, "B" if trace.operator == "+" else "B′", f"{trace.b_value}",
                  CO["violet"])
        row_label(y_sum, "Σ", "结果", CO["green"])
        self.create_text(left - S(12), y_carry + S(8), text="进位链", anchor="e",
                         fill=CO["amber"], font=F(10, "bold"))
        self.create_text(left - S(12), y_carry + S(24), text="← 低位方向", anchor="e",
                         fill=CO["text_faint"], font=F(8))

        # 6) 位号（半字节边界 + 最高/最低位）
        for position in range(width):
            step = step_of(position)
            if position % 4 == 0 or position == width - 1 or step == 0:
                self.create_text(cell_center(position), y_index,
                                 text=f"{step}", fill=CO["text_faint"], font=FM(9))

        # 符号位：用一根紫色虚线与一行小字标注，避免和进位链挤在一起
        self.create_line(cell_x(1) - gap / 2, y_a - S(8), cell_x(1) - gap / 2,
                         y_index + S(8), fill=CO["violet"], dash=(S(2), S(2)))
        self.create_text(cell_center(0), y_index + S(20), text="符号位 S",
                         fill=CO["violet"], font=F(8))

        # 底部提示：未完成时说明配色，完成后给出十进制对照
        hint_y = height_px - S(12)
        if hint_y > y_index + S(40):
            if self._done >= width:
                hint = (f"{trace.expression()} = {trace.exact_result} → "
                        f"机器结果 {trace.result_signed}（{trace.result_hex}）")
            else:
                hint = "蓝 = A　紫 = B′（减法时为 −B 的补码）　绿 = 结果　进位从低位向高位传递"
            self.create_text((left + grid_right) / 2, hint_y, text=hint,
                             fill=CO["text_faint"], font=F(9))

        # 7) 右侧“当前全加器”面板
        if show_panel:
            self._draw_panel(width_px - right - panel_w, S(10), panel_w, height_px - S(20))

    def _draw_panel(self, x: float, y: float, width: float, height: float) -> None:
        trace = self._trace
        rounded_rect(self, x, y, x + width, y + height, S(10),
                     fill=CO["surface_alt"], outline=CO["line"])
        pad = S(14)
        self.create_text(x + pad, y + S(16), anchor="w", text="当前全加器",
                         fill=CO["text"], font=F(11, "bold"))
        self.create_text(x + width - pad, y + S(16), anchor="e", text="一位全加器 FA",
                         fill=CO["text_faint"], font=F(9))
        self.create_line(x + pad, y + S(30), x + width - pad, y + S(30), fill=CO["line"])

        if self._active is None or not self._done:
            self.create_text(x + width / 2, y + height / 2,
                             text="尚未开始\n点击「单步执行」",
                             fill=CO["text_faint"], font=F(11), justify="center")
            return

        step = trace.steps[self._active]
        cursor = y + S(42)
        self.create_text(x + pad, cursor, anchor="w",
                         text=f"第 {step.index} 位 · 权重 2^{step.index}",
                         fill=CO["text_dim"], font=F(10))
        cursor += S(20)
        self.create_text(x + pad, cursor, anchor="w",
                         text=f"a = {step.a}   b = {step.b}   c = {step.carry_in}",
                         fill=CO["text"], font=FM(11))
        cursor += S(18)
        self.create_text(x + pad, cursor, anchor="w",
                         text=f"1 的个数 = {step.a + step.b + step.carry_in}",
                         fill=CO["text_dim"], font=F(9))
        cursor += S(14)
        self.create_line(x + pad, cursor, x + width - pad, cursor, fill=CO["line_soft"])
        cursor += S(12)
        self.create_text(x + pad, cursor, anchor="w", text="位和 Σ", fill=CO["text_faint"], font=F(9))
        self.create_text(x + pad + S(46), cursor, anchor="w",
                         text=f"{step.a} ⊕ {step.b} ⊕ {step.carry_in} = {step.total}",
                         fill=CO["green"], font=FM(11))
        cursor += S(22)
        self.create_text(x + pad, cursor, anchor="w", text="进位 C", fill=CO["text_faint"], font=F(9))
        self.create_text(x + pad + S(46), cursor, anchor="w",
                         text=f"{step.carry_out}  (c{subscript(step.index + 1)})",
                         fill=CO["amber"], font=FM(11))
        cursor += S(20)
        self.create_text(x + pad, cursor, anchor="w",
                         text="C = a·b + c·(a⊕b)", fill=CO["text_faint"], font=FM(9))

        # 迷你真值表：把当前这一位的输入组合高亮出来
        table_top = y + S(170)
        if y + height - table_top < S(118):
            return
        self.create_text(x + pad, table_top, anchor="w", text="一位全加器真值表",
                         fill=CO["text_dim"], font=F(9, "bold"))
        header_y = table_top + S(16)
        self.create_text(x + width / 2, header_y, text="a  b  c  |  Σ  C",
                         fill=CO["text_faint"], font=FM(8))
        for row_index, (ta, tb, tc, ts, tcout) in enumerate(FULL_ADDER_TRUTH):
            row_y = header_y + S(14) + row_index * S(13)
            active = (ta, tb, tc) == (step.a, step.b, step.carry_in)
            if active:
                rounded_rect(self, x + pad - S(4), row_y - S(6), x + width - pad + S(4),
                             row_y + S(7), S(4),
                             fill=mix(CO["surface_alt"], CO["amber"], 0.22),
                             outline=mix(CO["surface_alt"], CO["amber"], 0.6))
            self.create_text(
                x + width / 2, row_y, anchor="center",
                text=f"{ta}  {tb}  {tc}  |  {ts}  {tcout}",
                fill=CO["amber"] if active else CO["text_faint"],
                font=FM(8),
            )


class ConvertBoard(tk.Canvas):
    """原码 / 反码 / 补码三行位模式对照画布。"""

    LABEL_W = 62
    VALUE_W = 96

    def __init__(self, master, height: int = 250):
        super().__init__(master, bg=CO["surface"], highlightthickness=0, bd=0,
                         height=S(height))
        self._number = None
        self._highlight: str | None = None
        self.bind("<Configure>", lambda _e: self.redraw())

    def set_state(self, number, highlight: str | None = None) -> None:
        self._number = number
        self._highlight = highlight
        self.redraw()

    def redraw(self) -> None:
        self.delete("all")
        number = self._number
        width_px = self.winfo_width()
        height_px = self.winfo_height()
        if width_px < 80 or height_px < 80:
            return
        if number is None:
            self.create_text(width_px / 2, height_px / 2, text="等待输入数值",
                             fill=CO["text_faint"], font=F(12))
            return

        width = number.width
        cell_h = S(38)
        gap = S(26)
        left = S(self.LABEL_W)
        right = S(self.VALUE_W)
        available = width_px - left - right - S(20)
        cell_gap = S(3)
        cell_w = max(S(10), (available - cell_gap * (width - 1)) / width)
        total_h = 3 * cell_h + 2 * gap
        y0 = max(S(46), (height_px - total_h) / 2)

        self.create_text(S(16), S(16), anchor="w",
                         text=f"{width} 位 · 最高位为符号位（最左侧）",
                         fill=CO["text_faint"], font=F(9))
        self.create_text(width_px - S(16), S(16), anchor="e",
                         text="同一串位模式，用不同规则解读就是不同的数",
                         fill=CO["text_faint"], font=F(9))

        rows = [
            ("原码", number.original, "#8FB3FF", "符号位 + 绝对值", "original"),
            ("反码", number.ones, CO["violet"], "负数数值位取反", "ones"),
            ("补码", number.twos, CO["green"], "反码末位加 1", "twos"),
        ]

        for row_index, (name, bits, color, note, highlight_key) in enumerate(rows):
            y = y0 + row_index * (cell_h + gap)
            active = self._highlight == highlight_key
            if active:
                grid_right = left + width * (cell_w + cell_gap) - cell_gap
                rounded_rect(self, S(6), y - S(8), grid_right + S(8), y + cell_h + S(8),
                             S(8), fill=mix(CO["surface"], color, 0.10),
                             outline=mix(CO["surface"], color, 0.55))
            # 行标签
            self.create_text(left - S(12), y + cell_h / 2 - S(7), text=name,
                             anchor="e", fill=color, font=F(11, "bold"))
            self.create_text(left - S(12), y + cell_h / 2 + S(8), text=note,
                             anchor="e", fill=CO["text_faint"], font=F(8))

            # 位格
            for position, bit in enumerate(bits):
                x = left + position * (cell_w + cell_gap)
                fill = mix(CO["surface"], color, 0.32) if bit else CO["bit_c"]
                fg = color if bit else CO["text_faint"]
                rounded_rect(self, x, y, x + cell_w, y + cell_h, S(5),
                             fill=fill, outline=CO["line_soft"])
                self.create_text(x + cell_w / 2, y + cell_h / 2 + 1, text=str(bit),
                                 fill=fg, font=FMpx(max(9, cell_w * 0.5)))

            # 符号位虚线
            sign_x = left + cell_w + cell_gap / 2
            self.create_line(sign_x, y - S(4), sign_x, y + cell_h + S(4),
                             fill=mix(CO["surface"], color, 0.5), dash=(S(2), S(2)))
            self.create_text(left + cell_w / 2, y - S(9), text="S",
                             fill=CO["text_faint"], font=FM(8, "bold"))

            # 右侧十六进制（把该行位模式按无符号解释）
            value = 0
            for bit in bits:
                value = (value << 1) | bit
            self.create_text(width_px - S(16), y + cell_h / 2,
                             anchor="e", text=f"0x{value:0{(width + 3) // 4}X}",
                             fill=CO["text_faint"], font=FM(9))

        # 行间操作提示
        for row_index, label in ((0, "数值位取反"), (1, "末位 +1")):
            y = y0 + row_index * (cell_h + gap) + cell_h + gap / 2
            self.create_text(left + S(6), y, anchor="w", text=f"↓ {label}",
                             fill=CO["amber"], font=F(8))

        # 底部小结：把三行的关系用一句话讲清楚
        self.create_text(width_px / 2, min(height_px - S(14), y0 + total_h + S(26)),
                         text="正数：原码 = 反码 = 补码　|　负数：补码 = 反码 + 1 = 2ⁿ − |x|　|　"
                              "补码的符号位同时参与运算",
                         fill=CO["text_faint"], font=F(9))


class FloatBoard(tk.Canvas):
    """IEEE 754 单精度位域图：符号 / 阶码 / 尾数 三段着色。"""

    def __init__(self, master, height: int = 190):
        super().__init__(master, bg=CO["surface"], highlightthickness=0, bd=0,
                         height=S(height))
        self._info = None
        self.bind("<Configure>", lambda _e: self.redraw())

    def set_info(self, info) -> None:
        self._info = info
        self.redraw()

    def redraw(self) -> None:
        self.delete("all")
        width_px = self.winfo_width()
        height_px = self.winfo_height()
        if width_px < 120 or height_px < 90:
            return
        info = self._info
        if info is None:
            return

        groups = (
            ("符号 S", 1, CO["amber"], str(info.sign)),
            ("阶码 E", 8, CO["violet"], str(info.exponent_field)),
            ("尾数 M", 23, CO["accent"], f"{info.fraction_field}"),
        )
        left = S(18)
        right = S(18)
        group_gap = S(26)
        total_cells = sum(count for _name, count, _color, _value in groups)
        cell_gap = S(2)
        available = width_px - left - right - group_gap * (len(groups) - 1)
        cell_w = max(S(6), (available - cell_gap * (total_cells - 1)) / total_cells)
        cell_h = S(34)
        y = max(S(42), (height_px - S(104)) / 2 + S(2))

        x = left
        bit_offset = 0
        geometry: list[tuple[str, int, str, str, float, float, int]] = []
        for name, count, color, value in groups:
            group_w = count * cell_w + (count - 1) * cell_gap
            # 先画分组底板，保证后画的标签不会被下一组底板盖住
            rounded_rect(self, x - S(6), y - S(30), x + group_w + S(6), y + cell_h + S(26),
                         S(8), fill=mix(CO["surface"], color, 0.06), outline=CO["line_soft"])
            geometry.append((name, count, color, value, x, group_w, bit_offset))
            bit_offset += count
            x += group_w + group_gap

        for name, count, color, value, start_x, group_w, offset_start in geometry:
            label = name if count == 1 else f"{name} · {count} 位"
            self.create_text(start_x, y - S(13), anchor="w", text=label,
                             fill=color, font=F(9, "bold"))
            for offset in range(count):
                bit = info.bits[offset_start + offset]
                cell_x = start_x + offset * (cell_w + cell_gap)
                fill = mix(CO["surface"], color, 0.34) if bit else CO["bit_c"]
                rounded_rect(self, cell_x, y, cell_x + cell_w, y + cell_h, S(4),
                             fill=fill, outline=CO["line_soft"])
                self.create_text(cell_x + cell_w / 2, y + cell_h / 2 + 1, text=str(bit),
                                 fill=color if bit else CO["text_faint"],
                                 font=FMpx(max(8, cell_w * 0.5)))
            self.create_text(start_x + group_w / 2, y + cell_h + S(14), text=value,
                             fill=CO["text_dim"], font=FM(10))

        formula = f"值 = (−1)^{info.sign} × {info.significand:.6f} × 2^{info.exponent_unbiased}"
        formula_y = y + cell_h + S(48)
        self.create_text(width_px / 2, formula_y, text=formula,
                         fill=CO["text_faint"], font=FM(10))
        if height_px - formula_y > S(26):
            self.create_text(
                width_px / 2, height_px - S(12),
                text="阶码 0 ~ 255（实际指数 −126 ~ 127）· 尾数 24 位有效数字 ≈ 7 位十进制有效数字",
                fill=CO["text_faint"], font=F(9),
            )
