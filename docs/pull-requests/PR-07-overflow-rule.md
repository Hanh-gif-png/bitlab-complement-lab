# [PR #7] 修正 OF 判据并补充边界回归测试

- **分支**：`fix/overflow-rule` → `main`
- **作者**：刘勇闯
- **审查者**：孟帅、雷佳望
- **日期**：2026-12-07
- **关联**：PR-03 的遗留问题、`AI_Prompts_Log.md` 第 2 节

## 问题

`adder.py` 最初按教材写法实现溢出判据：

```python
of = bool(carries[width] ^ carries[width - 1])
```

对绝大多数操作数正确，但在 **`B = −2ⁿ⁻¹` 做减法**时失效：
`−B = 2ⁿ⁻¹` 无法用 n 位补码表示，`~B + 1` 会回绕成 `0x80` 本身，
此时“最高两位进位异或”与真实溢出不一致。

复现：

```text
>>> build_trace(8, 0, -128, "-")
数学结果 128 超出 [-128, 127] → 溢出
进位异或判据 c8 ⊕ c7 = 0 ⊕ 0 = 0 → 未溢出   ← 矛盾
```

## 修改

1. 以“数学结果是否越界”作为权威判据：

```python
exact_result = a + b if operator == "+" else a - b
overflow = not is_representable(exact_result, width)
```

2. 保留 `of_by_carry` 作为“教材判据”，供界面展示与教学对照；
3. 两种判据不一致时，把原因写进 `warnings`，界面用琥珀色提示：

```python
if of_by_carry != overflow:
    warnings.append(
        "特别注意：此时 OF 的进位异或判据与真实溢出不一致，因为 −B 已经超出位宽……"
    )
```

4. 增加符号判据自检，任何不一致直接 `AssertionError`，防止以后改坏：

```python
if operator == "+":
    of_by_sign = (a < 0) == (b < 0) and (result_signed < 0) != (a < 0)
else:
    of_by_sign = (a < 0) != (b < 0) and (result_signed < 0) != (a < 0)
if of_by_sign != overflow:
    raise AssertionError("溢出符号判据与数值区间判据不一致")
```

## 新增测试

| 用例 | 断言 |
| --- | --- |
| `test_carry_but_no_overflow`（-6 + -3） | CF=1、OF=0 |
| `test_overflow_without_carry`（100 + 28） | CF=0、OF=1 |
| `test_minimum_operand_corner_case`（0 − (-128)） | OF=1、`of_by_carry=False`、带警告 |
| `ExhaustiveTest`（4 位全部组合） | 结果、溢出、进位链长度逐项断言 |

## 测试

```text
$ python -m unittest discover -s tests -v
Ran 53 tests in 0.038s
OK
```

## 审查意见

**孟帅**：

> 1. 界面上的“溢出判据”标签在未执行完时会把最终值显出来，等于剧透。能不能执行完再显示取值？
> 2. 警告文案 40 多个字，界面上会不会溢出？`wraplength` 设了吗？

**刘勇闯（回复）**：

> 1. 已改：未完成时只显示符号式 `OF = cₙ ⊕ cₙ₋₁`，完成后才带数值；
> 2. `page_adder.py` 的 `lbl_warn` 设了 `wraplength=S(310)`，并且只取第一条警告显示。

**雷佳望**：

> 建议把“进位不等于溢出”的两个反例写进测试报告 TC-04 / TC-05，已经补了。

## 合并

```bash
git merge --no-ff fix/overflow-rule -m "Merge pull request #7 from fix/overflow-rule"
```

## 影响

- 修复了 `-6 + (-3)` 误报溢出、`100 + 28` 不报溢出的两个教学反例；
- 补上了 4 位全组合穷举，成为后续改动的回归网。
