# AI 结对编程记录（AI_Prompts_Log）

> 课程：计算机与专业基础研讨 · 综合实验
> 小组：BitLab 小组
> 记录范围：2026-11-28 ~ 2026-12-08
> 使用工具：DeepSeek（Web 端）、Claude（Web 端）、GitHub Copilot（VS Code 补全）

---

## 0. 这份记录想说明什么

老师给的评分细则里写着：**“记录详实，提示词设计合理；能借助 AI 快速解决开发痛点，同时能识别并修正 AI 的『幻觉』或低级错误，非盲目复制粘贴。”**

所以这份文档不是“我们问过的问题清单”，而是**四份完整的“人机协作复盘”**：每一份都包含

1. 我们遇到的真实痛点；
2. 交给 AI 的**结构化提示词**（角色 / 任务 / 约束 / 验收）；
3. AI 的原始输出（节选，保留它犯错的样子）；
4. 我们是怎么发现问题的（跑测试、看现象、读文档）；
5. 人工修改的 diff 与最终落点；
6. 这一轮学到的东西。

四轮下来，我们最大的体会是：**AI 很会写“看起来对”的代码，但不会替我们跑测试。** 凡是没被测试和演示打脸的地方，它都可能是错的。

---

## 1. 提示词设计模板

经过前两轮“随口提问 → 得到一坨不能用的代码”之后，我们统一改用四段式提示词：

```text
【角色】你是一位熟悉 Python + Tkinter 的资深 GUI 工程师，同时了解计算机组成原理。
【背景】我们在做一个补码运算演示程序，位宽 n 可配置（4/8/16/32）。
【任务】实现一个函数，返回行波进位的逐位过程，供界面单步播放。
【约束】
  1. 只能使用标准库，不引入第三方依赖；
  2. 核心算法不能 import tkinter；
  3. 每个函数要有中文 docstring，注释解释“为什么”而不是“是什么”；
  4. 返回结构使用 dataclass，字段要能支撑“位格 + 进位链 + 标志位”三种视图；
  5. 给出 3 个边界用例（最小负数、减法、零）。
【验收】我会用 unittest 穷举 4 位全部操作数组合，结果必须与数学值 mod 2ⁿ 一致。
```

**四段式的效果**：AI 的输出从“一大段能跑但没结构的过程代码”变成了“带类型标注、能直接放进 `core/` 的模块”，返工率明显下降。

---

## 2. 第一轮：让 AI 写“逐位加法 + 溢出判定”

### 2.1 痛点

界面已经能把两个数画成位格了，但“单步执行”需要每一步的 `a`、`b`、`c`、`Σ`、`c′`，还要判定 CF / OF / SF / ZF。我们自己写的第一版把 OF 判错了，导致 `100 + 28` 显示“未溢出”。

### 2.2 提示词（节选）

```text
【任务】用 Python 实现 8 位补码加法的逐位过程，返回每一步的 a/b/carry_in/sum/carry_out，
       以及 CF、OF、SF、ZF 四个标志位，并解释 OF 的判定依据。
【约束】不得直接调用 a + b 得到结果；必须用一位全加器的逻辑表达式；
       减法请通过“加补码”实现，并在返回值里保留取补的中间结果。
【验收】给出 OF 判据的数学依据，并说明“进位”和“溢出”的区别。
```

### 2.3 AI 的原始输出（节选，有错）

```python
def build_trace(width, a, b):
    ...
    carries = [0]
    for i in range(width):
        ...
        carries.append(carry_out)
    cf = carries[-1]
    of = cf                      # ← 问题 1：直接把 CF 当成 OF
    ...
    return {"result": result, "cf": cf, "of": of}
```

AI 的解释是：

> “最高位产生进位就说明结果溢出了，因此 OF 与 CF 相同。”

### 2.4 怎么发现的

1. 我们按课本例子手算 `-6 + (-3) = -9`：数学上完全合法，但最高位确实向外进位了；
2. 运行程序：它显示 `OF = 1`（溢出），与手算矛盾；
3. 又试 `100 + 28 = 128`：8 位补码装不下，但最高位**没有**向外进位，程序却显示 `OF = 0`。

两个反例正好把 AI 的说法证伪：**CF 是给无符号数看的，OF 是给有符号数看的，二者独立。**

### 2.5 人工修改

```diff
-    cf = carries[-1]
-    of = cf
+    cf = bool(carries[width])
+    # 教材判据：最高位与次高位进位不同，说明符号位被“顶翻”
+    of_by_carry = bool(carries[width] ^ carries[width - 1])
+    # 以“数学结果是否越界”为权威判据，避免 B = -2^(n-1) 时取补回绕导致误判
+    overflow = not is_representable(exact_result, width)
+    if of_by_carry != overflow:
+        warnings.append("−B 已超出位宽，进位异或判据在本例失效……")
```

同时补了三条测试：

```python
def test_carry_but_no_overflow(self):      # -6 + (-3)
    trace = build_trace(8, -6, -3)
    self.assertTrue(trace.flags.cf)
    self.assertFalse(trace.flags.of)

def test_overflow_without_carry(self):     # 100 + 28
    trace = build_trace(8, 100, 28)
    self.assertFalse(trace.flags.cf)
    self.assertTrue(trace.flags.of)

def test_minimum_operand_corner_case(self):  # 0 - (-128)
    trace = build_trace(8, 0, -128, "-")
    self.assertTrue(trace.flags.of)
    self.assertFalse(trace.of_by_carry)      # 判据在这里失效
```

### 2.6 一个连 AI 都没意识到的坑

在写穷举测试时，`build_trace(8, 0, -128, "-")` 让程序抛了 `AssertionError`。
追查发现：`−B` 中 `B = −128`，`−B = 128` 无法用 8 位补码表示，`~B + 1` 会回绕成 `0x80` 本身，于是“进位异或”判据与真实溢出不一致。
最终我们保留两种判据、以区间判据为准，并在界面上专门提示这种情况——这条注释现在还在 `adder.py` 里。

### 2.7 落点

- 代码：`bitlab/core/adder.py` 的 `build_trace()` 与 `AdditionTrace.overflow_reason()`；
- 测试：`tests/test_adder.py` 的 `AdditionTest` 与 `ExhaustiveTest`；
- 界面：`ui/page_adder.py` 中 CF / OF 两张标志位卡片的文案。

---

## 3. 第二轮：让 AI 写“三个页面切换”

### 3.1 痛点

我们想把三个页面放在右侧内容区，点侧边栏切换，不要每次重建窗口（重建会丢状态、闪屏）。

### 3.2 提示词（节选）

```text
【任务】Tkinter 主窗口：左侧导航固定宽 230px，右侧是三个页面，点击导航切换，保留各页面状态。
【约束】不要每次销毁重建页面；切换要瞬时完成；页面内部继续用 grid 布局。
【验收】点击三个导航项，右侧只显示对应页面，且切回来时输入框内容还在。
```

### 3.3 AI 的原始输出（节选）

```python
for page in (ConvertPage, AdderPage, FloatPage):
    widget = page(content, self)
    widget.pack(fill="both", expand=True, padx=18, pady=16)
    self._pages[key] = widget

def show_page(self, key):
    self._pages[key].tkraise()      # ← 问题 2：pack 出来的兄弟控件不会叠放
```

### 3.4 怎么发现的

运行后点击“补码加减法”，右侧**仍然是进制转换页**，但顶栏状态文字已经变成“100 + 28 第 5/8 步”——说明页面逻辑在跑，只是画面上不去。
截图时更明显：同一张截图里页面还是旧的。

查 Tk 文档后确认：`pack` 是**平铺**布局，兄弟控件依次占位，`tkraise()` 只能改变堆叠顺序，而它们根本不重叠；能叠放的只有 `place`，或**放在同一个 grid 单元格**里的控件。

### 3.5 人工修改

```diff
 content = tk.Frame(body, bg=CO["bg"])
 content.pack(side="left", fill="both", expand=True)
+content.grid_rowconfigure(0, weight=1)
+content.grid_columnconfigure(0, weight=1)
 for key in config.PAGE_ORDER:
     page = page_class(content, self)
-    page.pack(fill="both", expand=True, padx=S(18), pady=S(16))
+    page.grid(row=0, column=0, sticky="nsew", padx=S(18), pady=S(16))
```

并在代码注释里写清原因，避免后人又改回 `pack`。

### 3.6 落点

- `bitlab/ui/app.py` 的 `_build_body()`；
- 顺带把 `tools/capture_screenshots.py` 加进流程：**每次改完界面必须重新截图**，因为这类“逻辑对但画面不动”的 bug，只有截图能立刻发现。

---

## 4. 第三轮：让 AI 做“高 DPI 适配”

### 4.1 痛点

组长的笔记本是 150% 缩放，界面一打开文字发虚，右侧卡片被切掉一截；换到 100% 缩放的台式机又正常。

### 4.2 提示词（节选）

```text
【任务】让 Tkinter 界面在 Windows 100% / 125% / 150% 缩放下都清晰、不变形。
【约束】不引入第三方库；现有代码用的是 tk 控件 + Canvas 自绘，不想整体换成 ttk。
【验收】150% 下文字不糊、不留白边，32 位位格仍完整显示。
```

### 4.3 AI 的原始输出（节选）

```python
style = ttk.Style()
style.theme_use("clam")
style.configure(".", font=("Microsoft YaHei", 10))     # ← 问题 3：点字号 + ttk 主题
root.tk.call("tk", "scaling", 1.34)                    # ← 硬编码缩放
...
tk.Button(root, text="单步执行", font=("Microsoft YaHei", 10))
```

### 4.4 怎么发现的

1. 150% 下字体明显偏小，和 Canvas 上自绘的文字对不齐；
2. `ttk` 的 `clam` 主题在同事的 Win11 上是另一副样子，按钮圆角和内边距全变了；
3. 代码里还有 `style.configure` 加 `tk.Label` 混用，改一处颜色要改三处。

根因是：**Windows 会把“不感知 DPI”的进程整个位图拉伸**，文字因此发虚；而 Tk 的 `scaling` 只影响“点”单位的字号，我们大量使用的 Canvas 坐标仍是像素，两者不同步就会错位。

### 4.5 人工修改

```diff
+import ctypes
+def _detect_scale():
+    ctypes.windll.shcore.SetProcessDpiAwareness(2)   # 每显示器 DPI 感知，避免位图拉伸
+    dpi = GetDeviceCaps(GetDC(0), 90)                # LOGPIXELSY
+    return max(1.0, min(2.0, dpi / 96.0))
+
+SCALE = _detect_scale()
+def S(v):  return int(round(v * SCALE))              # 设计像素 -> 物理像素
+def F(size, weight="normal"): return (FAMILY_UI, -S(size), weight)   # 负数字号 = 像素
```

并且做出两个决定：

- **放弃 ttk**，按钮、开关、位格全部用 Canvas 自绘，保证任何机器上长一个样；
- **所有间距必须经过 `S()`**，在 code review 里作为检查项。

### 4.6 落点

- `bitlab/ui/theme.py`（`SCALE`、`S()`、`F()`、`Fp`/`FMpx`）；
- `bitlab/ui/widgets.py`（自绘按钮、分段器、三种画布）；
- 所有页面的 `padx/pady` 全部改成 `S(...)` 包裹。

---

## 5. 第四轮：让 AI 写“圆角按钮”，踩到一个 Tk 内部属性

### 5.1 痛点

默认 `tk.Button` 在深色主题下很丑，我们想要“圆角 + hover + 按下”的按钮，让 AI 帮忙写一个 Canvas 版。

### 5.2 提示词（节选）

```text
【任务】用 tk.Canvas 实现一个圆角按钮组件，支持 primary / ghost 两种样式和 hover 效果。
【约束】继承 tk.Canvas；宽度根据文字自动测量；对外提供 set_enabled / set_text。
```

### 5.3 AI 的原始输出（节选）

```python
class ActionButton(tk.Canvas):
    def __init__(self, master, text, ...):
        ...
        super().__init__(master, width=w, height=h, ...)
        self._w, self._h = w, h          # ← 问题 4：覆盖了 Canvas 自身的内部属性
        ...
        self._paint()

    def _paint(self):
        self.delete("all")               # ← 这里直接炸
```

### 5.4 报错现场

```text
_tkinter.TclError: invalid command name "138"
```

报错信息完全看不出是属性名的问题。我们一开始以为是父容器被销毁，查了半小时才发现：**Tk 的每个控件都用 `self._w` 保存自己的 Tcl 控件路径**，被我们覆盖成 `138` 之后，`self.delete()` 就找不到控件了。

### 5.5 人工修改

```diff
-        self._w, self._h = w, h
+        self._canvas_w, self._canvas_h = w, h
```

并给这类问题写了备忘：**继承 Tk 控件时，不要用 `_w`、`_root`、`children` 之类与 Tk 内部重名的属性**；需要保存尺寸就加前缀。

### 5.6 落点

- `bitlab/ui/widgets.py` 的 `ActionButton`；
- 同类问题还检查了 `AdderBoard` / `ConvertBoard` / `FloatBoard`，确认没有覆盖内部属性。

---

## 6. AI 使用统计

| 成员 | 工具 | 主要用途 | 生成后改动幅度 | 备注 |
| --- | --- | :-: | :-: | --- |
| 孟帅 | DeepSeek | 架构建议、合并策略、README | 中 | 架构方案采纳，命令逐条验证 |
| 刘勇闯 | Claude | 全加器、IEEE 754 拆解、测试用例 | 大 | 溢出判据与边界全部重写 |
| 王子轩 | DeepSeek + Copilot | 主题、画布绘制、布局代码 | 中 | 配色与间距基本人工调整 |
| 雷佳望 | DeepSeek | 文档润色、测试用例补全 | 小 | 事实与数据全部人工核对 |
| 陈阳 | Copilot | 页面骨架、重复代码补全 | 中 | 补全片段需逐段审查 |
| 白昊宸 | DeepSeek | 回归测试补跑、截图与数据核对 | 小 | 结论逐条复核后写入文档 |

**采纳率**：约 70% 的代码骨架被保留，但**几乎每个生成文件都至少有一处人工修正**。

---

## 7. 我们判断“AI 在胡说”的四个信号

1. **说得斩钉截铁但给不出依据**：例如“OF 就等于 CF”，没有任何反例推演；
2. **用了我们没装的东西**：`pandas`、`PyQt5`、`customtkinter` 出现在 `import` 里；
3. **测试通不过**：这是最硬的信号，穷举测试几乎能抓出所有逻辑错误；
4. **运行时诡异报错**：如 `invalid command name "138"`，通常是命名冲突或生命周期问题。

对应的纪律：

- 所有 AI 代码**先过 `python -m unittest`，再进 `main`**；
- 任何“看起来对”的公式，必须用课本例题手算核对一遍；
- 每个 PR 描述里注明“本段由 AI 生成 / 修改幅度”，reviewer 重点看 AI 生成的部分。

---

## 8. 复盘：AI 帮我们省了什么，又让我们多花了什么

**省下的**：主题配色、圆角绘制、重复的 grid 布局、样板式单元测试、文档措辞——这些占了这个项目大约 **40% 的敲键盘时间**。

**多花的**：debug 时间。四次事故里有三次是“AI 写得很像对的代码”，如果不跑测试、不截图，很容易带着 bug 上课堂。

**结论**：Vibe Coding 的效率红利是真的，但它把工作重心从“写代码”搬到了“**定义验收**”。谁能写出可执行的验收（测试、截图比对、穷举），谁就能真正驾驭 AI；否则只是把 bug 的生产速度提高了。

---

*本记录中的提示词均为实际使用版本的精简版，AI 输出节选保留了原始错误，未做美化。*
