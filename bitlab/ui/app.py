"""app.py —— 主窗口：顶栏、侧边导航、页面容器与全局快捷键。"""

from __future__ import annotations

import tkinter as tk

from .. import config
from . import theme
from .page_adder import AdderPage
from .page_convert import ConvertPage
from .page_float import FloatPage
from .theme import CO, F, FM, S, rounded_rect


class NavItem(tk.Frame):
    """侧边栏导航项：左侧竖条 + 标题 + 英文副标题，支持 hover / 选中态。"""

    def __init__(self, master, title: str, subtitle: str, command):
        super().__init__(master, bg=CO["surface"], height=S(58), cursor="hand2")
        self.pack_propagate(False)
        self._active = False
        self._command = command
        self._bar = tk.Frame(self, bg=CO["surface"], width=S(3))
        self._bar.pack(side="left", fill="y")
        self._body = tk.Frame(self, bg=CO["surface"])
        self._body.pack(side="left", fill="both", expand=True,
                         padx=(S(13), S(8)), pady=(S(10), S(8)))
        self._title = tk.Label(self._body, text=title, font=F(12, "bold"),
                               fg=CO["text_dim"], bg=CO["surface"], anchor="w")
        self._title.pack(fill="x")
        self._subtitle = tk.Label(self._body, text=subtitle, font=F(9),
                                  fg=CO["text_faint"], bg=CO["surface"], anchor="w")
        self._subtitle.pack(fill="x")
        for widget in (self, self._body, self._title, self._subtitle):
            widget.bind("<Button-1>", self._on_click)
            widget.bind("<Enter>", self._on_enter)
            widget.bind("<Leave>", self._on_leave)

    def _widgets(self):
        return (self, self._body, self._title, self._subtitle)

    def _on_click(self, _event=None):
        self._command()

    def _on_enter(self, _event=None):
        if self._active:
            return
        for widget in self._widgets():
            widget.configure(bg=CO["surface_alt"])
        self._title.configure(fg=CO["text"])

    def _on_leave(self, _event=None):
        if self._active:
            return
        for widget in self._widgets():
            widget.configure(bg=CO["surface"])
        self._title.configure(fg=CO["text_dim"])

    def set_active(self, active: bool) -> None:
        self._active = active
        background = CO["surface_alt"] if active else CO["surface"]
        for widget in self._widgets():
            widget.configure(bg=background)
        self._bar.configure(bg=CO["accent"] if active else background)
        self._title.configure(fg=CO["text"] if active else CO["text_dim"])


class BitLabApp:
    """应用主类：负责组装窗口、切换页面、转发快捷键。"""

    def __init__(self, root: tk.Tk):
        self.root = root
        theme.init(root)
        root.title(config.APP_TITLE)
        root.configure(bg=CO["bg"])
        root.minsize(S(config.WINDOW_MIN_WIDTH), S(config.WINDOW_MIN_HEIGHT))

        self._pages: dict[str, tk.Frame] = {}
        self._nav: dict[str, NavItem] = {}
        self._current = ""

        self._build_header()
        self._build_body()
        self._center_window()
        self.show_page(config.START_PAGE)
        self._bind_shortcuts()

    # ------------------------------------------------------------------ 构建
    def _build_header(self) -> None:
        header = tk.Frame(self.root, bg=CO["surface"], height=S(68))
        header.pack(fill="x")
        header.pack_propagate(False)

        logo = tk.Canvas(header, width=S(38), height=S(38), bg=CO["surface"],
                         highlightthickness=0)
        logo.pack(side="left", padx=(S(20), S(12)), pady=(S(15), S(15)))
        rounded_rect(logo, 1, 1, S(37), S(37), S(10), fill=CO["accent"],
                     outline=CO["accent"])
        logo.create_text(S(19), S(20), text="01", fill="#06131C", font=FM(15, "bold"))

        titles = tk.Frame(header, bg=CO["surface"])
        titles.pack(side="left", pady=(S(13), S(11)))
        tk.Label(titles, text=config.APP_NAME, font=F(17, "bold"), fg=CO["text"],
                 bg=CO["surface"], anchor="w").pack(fill="x")
        tk.Label(titles, text=config.APP_SUBTITLE, font=F(9), fg=CO["text_faint"],
                 bg=CO["surface"], anchor="w").pack(fill="x")

        right = tk.Frame(header, bg=CO["surface"])
        right.pack(side="right", padx=(0, S(22)))
        self.status_label = tk.Label(right, text="就绪", font=FM(10), fg=CO["accent"],
                                     bg=CO["surface"])
        self.status_label.pack(side="right")
        tk.Label(right, text=f"v{config.VERSION}", font=FM(9), fg=CO["text_faint"],
                 bg=CO["surface"]).pack(side="right", padx=(0, S(14)))

        tk.Frame(self.root, bg=CO["line"], height=1).pack(fill="x")

    def _build_body(self) -> None:
        body = tk.Frame(self.root, bg=CO["bg"])
        body.pack(fill="both", expand=True)

        sidebar = tk.Frame(body, bg=CO["surface"], width=S(230))
        sidebar.pack(side="left", fill="y")
        sidebar.pack_propagate(False)
        tk.Frame(body, bg=CO["line"], width=1).pack(side="left", fill="y")

        # 侧边栏底部说明（先 pack 底部，避免被导航项挤掉）
        footer = tk.Frame(sidebar, bg=CO["surface"])
        footer.pack(side="bottom", fill="x", padx=S(16), pady=(0, S(16)))
        tk.Frame(footer, bg=CO["line_soft"], height=1).pack(fill="x", pady=(0, S(10)))
        tk.Label(footer, text="快捷键", font=F(9, "bold"), fg=CO["text_faint"],
                 bg=CO["surface"], anchor="w").pack(fill="x")
        tk.Label(footer, text="→ 单步  空格 播放  R 重置", font=F(9),
                 fg=CO["text_faint"], bg=CO["surface"], anchor="w").pack(fill="x",
                                                                        pady=(S(2), S(10)))
        tk.Label(footer, text=f"课程：{config.COURSE_NAME}", font=F(9),
                 fg=CO["text_faint"], bg=CO["surface"], anchor="w").pack(fill="x")
        tk.Label(footer, text=f"小组：{config.TEAM_NAME}", font=F(9),
                 fg=CO["text_faint"], bg=CO["surface"], anchor="w").pack(fill="x")

        tk.Label(sidebar, text="功能模块", font=F(9, "bold"), fg=CO["text_faint"],
                 bg=CO["surface"], anchor="w").pack(fill="x", padx=S(19),
                                                    pady=(S(18), S(4)))

        content = tk.Frame(body, bg=CO["bg"])
        content.pack(side="left", fill="both", expand=True)
        # 三个页面必须放在同一个网格单元里叠起来，tkraise() 才能切换；
        # 如果用 pack 平铺，页面会被依次排开而不是覆盖。
        content.grid_rowconfigure(0, weight=1)
        content.grid_columnconfigure(0, weight=1)

        page_classes = {
            "convert": ConvertPage,
            "adder": AdderPage,
            "float32": FloatPage,
        }
        for key in config.PAGE_ORDER:
            page_class = page_classes[key]
            page = page_class(content, self)
            page.grid(row=0, column=0, sticky="nsew", padx=S(18), pady=S(16))
            self._pages[key] = page

            nav = NavItem(sidebar, page_class.nav_title, page_class.nav_subtitle,
                          lambda k=key: self.show_page(k))
            nav.pack(fill="x")
            self._nav[key] = nav

    def _center_window(self) -> None:
        self.root.update_idletasks()
        width = S(config.WINDOW_WIDTH)
        height = S(config.WINDOW_HEIGHT)
        screen_w = self.root.winfo_screenwidth()
        screen_h = self.root.winfo_screenheight()
        x = max(0, (screen_w - width) // 2)
        y = max(0, (screen_h - height) // 2 - S(16))
        self.root.geometry(f"{width}x{height}+{x}+{y}")

    # ------------------------------------------------------------------ 行为
    def show_page(self, key: str) -> None:
        page = self._pages.get(key)
        if page is None:
            return
        page.tkraise()
        self._current = key
        for name, nav in self._nav.items():
            nav.set_active(name == key)
        on_show = getattr(page, "on_show", None)
        if callable(on_show):
            on_show()

    def set_status(self, text: str) -> None:
        """页面更新顶栏状态文字。"""
        self.status_label.configure(text=text)

    def _bind_shortcuts(self) -> None:
        for sequence, action in (("<Right>", "step"), ("<space>", "toggle_auto"),
                                 ("<Key-r>", "reset"), ("<Key-R>", "reset")):
            self.root.bind(sequence, lambda _e, a=action: self._run_shortcut(a))

    def _run_shortcut(self, action: str) -> None:
        focus = self.root.focus_get()
        # 正在输入框里打字时，方向键/空格属于输入框，不要抢
        if isinstance(focus, (tk.Entry, tk.Text)):
            return
        page = self._pages.get(self._current)
        handler = getattr(page, action, None) if page is not None else None
        if callable(handler):
            handler()
