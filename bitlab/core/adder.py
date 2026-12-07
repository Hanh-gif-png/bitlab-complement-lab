"""adder.py —— 补码加减法的逐位（行波进位）求解器。

核心思想
--------
计算机里没有“减法器”：``A − B`` 会被改写成 ``A + (−B)``，而 ``−B`` 就是
``B`` 的补码（按位取反再加一）。于是加法与减法共用同一条“行波进位”电路：

    第 i 位：  Σ_i = a_i ⊕ b_i ⊕ c_i        （本位和）
              c_{i+1} = a_i·b_i + c_i·(a_i ⊕ b_i)   （向高位的进位）

本模块按位生成每一步的“算式”，供界面逐帧播放；同时给出
CF / OF / SF / ZF 四个标志位的判定依据，帮助初学者理解“进位 ≠ 溢出”。
"""

from __future__ import annotations

from dataclasses import dataclass, field

from .bitops import (
    format_bits,
    is_representable,
    popcount,
    signed_range,
    to_bits,
    to_bit_string,
    to_hex_string,
    to_signed,
    to_unsigned,
    wrap_to_width,
)

# 一位全加器的真值表（供界面展示，本模块保证与算法实现一致）
FULL_ADDER_TRUTH: tuple[tuple[int, int, int, int, int], ...] = (
    (0, 0, 0, 0, 0),
    (0, 0, 1, 1, 0),
    (0, 1, 0, 1, 0),
    (0, 1, 1, 0, 1),
    (1, 0, 0, 1, 0),
    (1, 0, 1, 0, 1),
    (1, 1, 0, 0, 1),
    (1, 1, 1, 1, 1),
)


def full_adder(a: int, b: int, carry_in: int) -> tuple[int, int]:
    """一位全加器：返回 (本位和, 向高位的进位)。

    这里刻意不写 ``a + b + carry_in`` 的整数加法，而是用逻辑门形式，
    与硬件教材中的表达式一一对应：
        Σ = a ⊕ b ⊕ c
        C = a·b + c·(a ⊕ b)
    """
    total = a ^ b ^ carry_in
    carry_out = (a & b) | (carry_in & (a ^ b))
    return total, carry_out


@dataclass(frozen=True)
class Negation:
    """对 B 取补码（用于减法）的中间结果。"""

    value: int
    ones_bits: list[int]
    twos_bits: list[int]

    @property
    def ones_text(self) -> str:
        return format_bits(self.ones_bits)

    @property
    def twos_text(self) -> str:
        return format_bits(self.twos_bits)


@dataclass(frozen=True)
class AdderStep:
    """行波进位加法中的一位。"""

    index: int          # 位数索引，0 表示最低位
    a: int              # A 在该位的值
    b: int              # 实际参与相加的 B 位（减法时取的是 −B 的补码位）
    b_raw: int          # B 原始位（便于界面同时显示“原值 / 取补后”）
    carry_in: int       # c_i
    total: int          # Σ_i
    carry_out: int      # c_{i+1}
    note: str           # 中文说明

    @property
    def weight(self) -> str:
        return f"2^{self.index}"


@dataclass
class Flags:
    """四个状态标志位。"""

    cf: bool   # Carry Flag    无符号进位/借位
    of: bool   # Overflow Flag 有符号溢出
    sf: bool   # Sign Flag     结果符号位
    zf: bool   # Zero Flag     结果为零

    def items(self) -> list[tuple[str, bool, str]]:
        """返回 [(名字, 是否置位, 一句话含义), ...]。"""
        return [
            ("CF", self.cf, "无符号溢出：最高位向外产生了进位"),
            ("OF", self.of, "有符号溢出：结果超出了补码表示范围"),
            ("SF", self.sf, "结果符号位：1 表示结果为负"),
            ("ZF", self.zf, "结果为零标志：结果的所有位都是 0"),
        ]


@dataclass
class AdditionTrace:
    """一次加减法运算的完整过程记录。"""

    width: int
    operator: str               # "+" 或 "-"
    a_value: int
    b_value: int
    a_bits: list[int]
    b_bits: list[int]           # B 的原始补码位
    operand_bits: list[int]     # 实际参与相加的位（减法时为 −B）
    steps: list[AdderStep]
    carries: list[int]          # 长度 width+1，carries[0] = c0
    sum_bits: list[int]         # 高位在前
    flags: Flags
    result_unsigned: int
    result_signed: int
    exact_result: int
    overflow: bool
    of_by_carry: bool = False   # 进位异或判据给出的 OF（一般为教材写法）
    negation: Negation | None = None
    warnings: list[str] = field(default_factory=list)

    # ---- 展示辅助 ----------------------------------------------------------
    @property
    def result_bits(self) -> list[int]:
        return list(self.sum_bits)

    @property
    def result_hex(self) -> str:
        return to_hex_string(self.result_unsigned, self.width)

    @property
    def result_bin(self) -> str:
        return to_bit_string(self.result_unsigned, self.width)

    @property
    def operand_hex(self) -> str:
        return to_hex_string(self.result_unsigned, self.width)

    @property
    def carries_text(self) -> str:
        return " → ".join(f"c{i}={bit}" for i, bit in enumerate(self.carries))

    def signed_bounds(self) -> tuple[int, int]:
        return signed_range(self.width)

    def expression(self) -> str:
        """用于界面标题的算式，例如 '13 + 7'。"""
        return f"{self.a_value} {'+' if self.operator == '+' else '−'} {self.b_value}"

    def overflow_reason(self) -> str:
        """用人的语言解释溢出是怎么发生的。"""
        low, high = self.signed_bounds()
        if not self.overflow:
            return f"结果 {self.result_signed} 落在 {self.width} 位补码区间 [{low}, {high}] 内，未溢出。"
        if self.operator == "+":
            if self.a_value >= 0 and self.b_value >= 0:
                return (f"两个非负数相加得到负数：{self.a_value} + {self.b_value} = {self.exact_result}，"
                        f"超过上界 {high}，符号位被进位“顶”成了 1。")
            return (f"两个负数相加得到非负数：{self.a_value} + {self.b_value} = {self.exact_result}，"
                    f"低于下界 {low}，符号位被“冲掉”了。")
        if self.a_value >= 0 and self.b_value < 0:
            return (f"正数减负数相当于正数加正数：{self.a_value} − ({self.b_value}) = {self.exact_result}，"
                    f"超过上界 {high}。")
        return (f"负数减正数相当于负数加负数：{self.a_value} − {self.b_value} = {self.exact_result}，"
                f"低于下界 {low}。")

    def decimal_story(self) -> str:
        """把“数学结果”和“机器结果”放在一句话里对照。"""
        if self.overflow:
            return (f"数学上 {self.expression()} = {self.exact_result}，机器只有 {self.width} 位，"
                    f"按模 2^{self.width} 回绕得到 {self.result_signed}（无符号 {self.result_unsigned}）。")
        return f"数学上 {self.expression()} = {self.exact_result}，机器结果同样是 {self.result_signed}。"


def build_trace(width: int, a: int, b: int, operator: str = "+") -> AdditionTrace:
    """构造一次补码加减法的逐步执行记录。

    参数
    ----
    width    : 位宽
    a, b     : 两个操作数（十进制，必须落在 width 位补码区间内）
    operator : '+' 或 '-'
    """
    if operator not in ("+", "-"):
        raise ValueError("运算符只能是 '+' 或 '-'")
    if width < 2:
        raise ValueError("位宽至少为 2 位")

    low, high = signed_range(width)
    warnings: list[str] = []
    for name, value in (("A", a), ("B", b)):
        if not is_representable(value, width):
            raise ValueError(f"操作数 {name} = {value} 超出 {width} 位补码范围 [{low}, {high}]")

    a_bits = to_bits(a, width)
    b_bits = to_bits(b, width)

    # 减法：A − B = A + (−B)，其中 −B 由“按位取反再加一”得到
    negation: Negation | None = None
    if operator == "-":
        negated_value = wrap_to_width(-b, width)
        ones = [1 - bit for bit in b_bits]
        twos = to_bits(negated_value, width)
        negation = Negation(negated_value, ones, twos)
        operand_bits = twos
        if b == -low:
            warnings.append(f"−B 即 {-b} 超出 {width} 位补码范围，取补后发生回绕。")
    else:
        operand_bits = b_bits

    carries: list[int] = [0]
    sum_lsb_first: list[int] = []
    steps: list[AdderStep] = []

    for i in range(width):
        position = width - 1 - i          # 从最低位开始向高位推进
        a_bit = a_bits[position]
        b_bit = operand_bits[position]
        b_raw = b_bits[position]
        carry_in = carries[-1]
        total, carry_out = full_adder(a_bit, b_bit, carry_in)
        sum_lsb_first.append(total)
        carries.append(carry_out)

        ones_count = a_bit + b_bit + carry_in
        if ones_count == 0:
            detail = "三个输入都是 0，本位写 0，不产生进位。"
        elif ones_count == 1:
            detail = "只有一个输入是 1，本位写 1，不产生进位。"
        elif ones_count == 2:
            detail = "有两个输入是 1，本位写 0，向高位进位 1。"
        else:
            detail = "三个输入都是 1，本位写 1，同时向高位进位 1。"
        note = (
            f"第 {i} 位（权重 {2 ** i}）：{a_bit} + {b_bit} + {carry_in} = {ones_count}，"
            f"本位 Σ{i} = {total}，c{i + 1} = {carry_out}。{detail}"
        )
        steps.append(AdderStep(i, a_bit, b_bit, b_raw, carry_in, total, carry_out, note))

    sum_bits = list(reversed(sum_lsb_first))
    result_unsigned = 0
    for bit in sum_bits:
        result_unsigned = (result_unsigned << 1) | bit
    result_signed = to_signed(result_unsigned, width)

    exact_result = a + b if operator == "+" else a - b
    overflow = not is_representable(exact_result, width)

    cf = bool(carries[width])
    of_by_carry = bool(carries[width] ^ carries[width - 1])
    sf = bool(sum_bits[0])
    zf = result_unsigned == 0

    # 教材上的溢出判据 “OF = c_n ⊕ c_{n-1}” 在 −B 本身不可表示时会失效
    # （只有 B = −2^(w−1) 这一种情况：−B = 2^(w−1) 只能回绕成它自己）。
    # 因此这里以“数学结果是否越界”为准，并把两种判据的差异写进提示，避免误判。
    if operator == "+":
        of_by_sign = (a < 0) == (b < 0) and (result_signed < 0) != (a < 0)
    else:
        of_by_sign = (a < 0) != (b < 0) and (result_signed < 0) != (a < 0)
    if of_by_carry != overflow:
        warnings.append(
            f"特别注意：此时 OF 的进位异或判据（c{width} ⊕ c{width - 1} = "
            f"{int(of_by_carry)}）与真实溢出（{int(overflow)}）不一致，"
            f"因为 −B = {negation.value if negation else 0} 已经超出 {width} 位补码范围，"
            f"“B 取补再相加”这条路径在这一组操作数上失效。"
        )
    if of_by_sign != overflow:  # 自检：符号判据同样应与数学结果一致
        raise AssertionError("溢出符号判据与数值区间判据不一致，请检查实现")

    return AdditionTrace(
        width=width,
        operator=operator,
        a_value=a,
        b_value=b,
        a_bits=a_bits,
        b_bits=b_bits,
        operand_bits=operand_bits,
        steps=steps,
        carries=carries,
        sum_bits=sum_bits,
        flags=Flags(cf=cf, of=overflow, sf=sf, zf=zf),
        result_unsigned=result_unsigned,
        result_signed=result_signed,
        exact_result=exact_result,
        overflow=overflow,
        negation=negation,
        of_by_carry=of_by_carry,
        warnings=warnings,
    )


def explain_additive_inverse(width: int, values: list[int]) -> list[tuple[int, int, int]]:
    """演示“一个数和它的补码相加等于 0”的小工具（供测试/教学使用）。

    返回 [(x, 补码(x), (x + 补码(x)) mod 2^w), ...]。
    """
    rows: list[tuple[int, int, int]] = []
    for value in values:
        negated = wrap_to_width(-value, width)
        rows.append((value, negated, wrap_to_width(value + negated, width)))
    return rows


__all__ = [
    "FULL_ADDER_TRUTH",
    "AdderStep",
    "AdditionTrace",
    "Flags",
    "Negation",
    "build_trace",
    "explain_additive_inverse",
    "full_adder",
    "popcount",
]
