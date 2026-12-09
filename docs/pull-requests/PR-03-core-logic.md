# [PR #3] 位运算、机器数六步推导与行波进位加法器

- **分支**：`feature/core-logic` → `main`
- **作者**：刘勇闯
- **审查者**：孟帅、雷佳望
- **日期**：2026-12-04
- **关联需求**：FR-03 ~ FR-08、FR-10、FR-11

## 概要

核心算法层的第一个 PR，建立“界面不碰位运算”的地基：

- `bitops.py`：位宽掩码、补码解释、位串格式化、数字文本解析、短除法；
- `converter.py`：原码 / 反码 / 补码六步推导，每步带中文说明；
- `adder.py`：一位全加器、行波进位逐步记录、CF/OF/SF/ZF 判定、减法转加法；
- `core/__init__.py`：统一导出接口，避免界面层直接 import 深层模块。

## 变更文件

| 文件 | 行数 | 说明 |
| --- | --- | --- |
| `bitlab/__init__.py` | 18 | 包说明与版本号 |
| `bitlab/core/bitops.py` | 190 | 位运算工具 |
| `bitlab/core/converter.py` | 270 | 机器数求解 |
| `bitlab/core/adder.py` | 290 | 加法器 |
| `bitlab/core/__init__.py` | 40 | 导出接口 |
| `tests/test_bitops.py` | 90 | 17 项 |
| `tests/test_converter.py` | 80 | 11 项 |
| `tests/test_adder.py` | 100 | 14 项 |

## 测试

```text
$ python -m unittest discover -s tests -v
Ran 42 tests in 0.031s
OK
```

其中 `tests/test_adder.py` 包含 4 位全部 `-8..7` 两两加减的穷举（512 组）。

## 设计要点

1. **过程数据而非结果**：`build_trace()` 返回 `AdditionTrace`，界面靠 `steps` 回放，不自己算；
2. **减法统一成加法**：`operator="-"` 时先把 `B` 取补，并把 `Negation` 中间结果留给界面展示；
3. **边界防御**：超范围操作数抛中文 `ValueError`，界面可直接展示。

## 审查意见

**孟帅**：

> 1. `bitops.py` 里 `to_signed()` 和 `to_unsigned()` 的命名容易误解成“转换成有符号”，建议 docstring 写清“按补码解释”；
> 2. `converter.py` 的 `analyse()` 有 6 个 step，但第 6 步“按权展开”用了 `−2^{n−1}` 的写法，界面上要能显示负号，确认字体没问题；
> 3. `adder.py` 里 OF 直接用 `carries[width] ^ carries[width-1]`，这个判据在 `B = -128` 做减法时会失效，能不能先加个断言？

**刘勇闯（回复）**：

> 1、2 已改；第 3 点确认存在，但断言会让程序崩溃。本 PR 先按教材判据实现，边界处理拆到 `fix/overflow-rule` 分支单独修（包含回归测试），避免阻塞 UI 分支。

**雷佳望**：

> 建议补一条“零标志”的用例（`5 + (-5)`），已在小结里补上。

## 合并

```bash
git merge --no-ff feature/core-logic -m "Merge pull request #3 from feature/core-logic"
```

## 遗留

- `B = -128` 的取补回绕问题 → 由 PR-07 处理。
