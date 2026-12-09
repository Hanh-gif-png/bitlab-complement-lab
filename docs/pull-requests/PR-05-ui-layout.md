# [PR #5] 深色主题、自绘组件与三个功能页面

- **分支**：`feature/ui-layout` → `main`
- **作者**：王子轩、陈阳、孟帅
- **审查者**：孟帅、刘勇闯
- **日期**：2026-12-06
- **关联需求**：FR-01、FR-02、FR-07、FR-09、FR-13、FR-14

## 概要

本项目最大的一个 PR，把核心层的“过程数据”变成看得懂的界面：

- `theme.py`：深色配色、像素字号、DPI 缩放（`S()`）、圆角绘制；
- `widgets.py`：卡片、圆角按钮、分段选择器、标志位卡片、步骤列表、三种位模式画布；
- `app.py`：顶栏、侧边导航、页面栈、快捷键；
- `page_convert.py` / `page_adder.py` / `page_float.py`：三个功能页面；
- `config.py`：窗口参数与演示节奏。

## 变更文件

| 文件 | 说明 |
| --- | --- |
| `bitlab/config.py` | 新增 |
| `bitlab/ui/theme.py` | 新增 |
| `bitlab/ui/widgets.py` | 新增，约 700 行 |
| `bitlab/ui/app.py` | 新增 |
| `bitlab/ui/page_convert.py` | 新增 |
| `bitlab/ui/page_adder.py` | 新增 |
| `bitlab/ui/page_float.py` | 新增 |
| `main.py` | 新增 |

## 界面要点

1. **全部自绘**：不用 ttk，按钮/开关/位格都是 Canvas 绘制，跨机器外观一致；
2. **颜色即语义**：青 = A，紫 = B′，绿 = 结果，琥珀 = 进位，红 = 溢出；
3. **三处联动**：位格画布、全加器面板、执行日志在同一帧刷新；
4. **DPI 适配**：`SetProcessDpiAwareness(2)` + 像素字号 + `S()` 统一缩放。

## 测试

```text
$ python tools/smoke_test.py
[ok] 切换页面 convert / adder / float32
[ok] 进制转换：输入 250 / 32 位 / -128 / 下一步
[ok] 补码：100+28 / 单步 x8 / 减法 7-9 / 32 位
[ok] 浮点：0.1 / -6.75
全部冒烟测试通过
```

## 审查意见

**孟帅**：

> 1. `app.py` 里三个页面用 `pack` 平铺再 `tkraise()`，实际切不过去（截图里状态栏变了、页面没变），必须改成同一 grid 单元格；
> 2. `widgets.py` 的 `ActionButton` 覆盖了 Canvas 的 `self._w`，会报 `invalid command name`，改成 `_canvas_w`；
> 3. 32 位时短除法行数太多把卡片撑破，建议截断并提示总行数。

**王子轩（回复）**：

> 1. 已改为 `content.grid(row=0, column=0)` 叠放，并加注释说明原因；
> 2. 已重命名，四个画布组件都检查过没有覆盖 Tk 内部属性；
> 3. 已截断为 7 行 + “共 N 行”提示。

**刘勇闯**：

> 界面层确认没有出现位运算（`&`、`>>`），全部通过核心层接口拿数据，符合约定。

## 合并

```bash
git merge --no-ff feature/ui-layout -m "Merge pull request #5 from feature/ui-layout"
```
