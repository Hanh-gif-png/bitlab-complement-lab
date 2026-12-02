"""converter.py —— 进制转换与机器数（原码 / 反码 / 补码）求解器。

对外只暴露一个纯函数 :func:`analyse`：给定十进制整数与位宽，返回
一份完整的“求解过程”数据（每一步都有中文文字说明），界面层只负责
把这些数据画出来。这样做的好处是：
    1. 算法与界面彻底解耦，核心逻辑可以被单元测试逐项断言；
    2. 演示过程可复现——同样的输入永远得到同样的步骤。
"""

from __future__ import annotations

from dataclasses import dataclass, field

from .bitops import (
    format_bits,
    hex_digits_count,
    short_division_rows,
    signed_range,
    to_bits,
    to_bit_string,
    to_hex_string,
    to_oct_string,
    to_unsigned,
    wrap_to_width,
)


@dataclass(frozen=True)
class Step:
    """一条求解步骤。"""

    index: int
    title: str
    detail: str
    result: str


@dataclass(frozen=True)
class DivisionRow:
    """短除法竖式的一行：被除数 ÷ 基 = 商 …… 余数。"""

    dividend: int
    quotient: int
    remainder: int
    digit: str


@dataclass
class MachineNumber:
    """一个整数在某个位宽下的完整机器数描述。"""

    value: int
    width: int
    sign: int                       # 符号位：0 非负 / 1 负
    magnitude: int                  # 绝对值
    magnitude_bits: list[int]       # 数值位（width-1 位）
    original: list[int]             # 原码位列表
    ones: list[int]                 # 反码位列表
    twos: list[int]                 # 补码位列表
    steps: list[Step] = field(default_factory=list)
    warnings: list[str] = field(default_factory=list)
    binary_division: list[DivisionRow] = field(default_factory=list)
    hex_division: list[DivisionRow] = field(default_factory=list)

    # ---- 便捷展示 ----------------------------------------------------------
    @property
    def twos_value(self) -> int:
        """补码位模式对应的无符号整数。"""
        result = 0
        for bit in self.twos:
            result = (result << 1) | bit
        return result

    def text(self, bits: list[int]) -> str:
        """把位列表格式化成带分组的字符串。"""
        return format_bits(bits)

    @property
    def signed_value(self) -> int:
        """补码位模式按有符号解释得到的值（应当等于输入值）。"""
        unsigned = self.twos_value
        sign_bit = 1 << (self.width - 1)
        return unsigned - (1 << self.width) if unsigned & sign_bit else unsigned

    def bases(self) -> list[tuple[str, str, str]]:
        """返回 [(名称, 字符串, 说明), ...]，供“进制对照”面板使用。"""
        unsigned_value = to_unsigned(self.value, self.width)
        return [
            ("二进制（补码）", to_bit_string(unsigned_value, self.width), f"{self.width} 位"),
            ("八进制", to_oct_string(unsigned_value, self.width), f"每 3 位一组"),
            ("十进制（无符号）", f"{unsigned_value}", "把补码当成无符号数读"),
            ("十进制（有符号）", f"{self.signed_value}", "补码的真实数值"),
            ("十六进制", to_hex_string(unsigned_value, self.width),
             f"{hex_digits_count(self.width)} 个十六进制位"),
        ]


def analyse(value: int, width: int, base: int = 10) -> MachineNumber:
    """分析整数 ``value`` 在 ``width`` 位下的原码 / 反码 / 补码与转换步骤。

    参数
    ----
    value : 十进制整数（调用方负责先解析成整数）
    width : 位宽，必须 >= 2
    base  : 输入时使用的进制（仅用于在步骤文字里说明来源，可为 2/8/10/16）
    """
    if width < 2:
        raise ValueError("位宽至少为 2 位")
    low, high = signed_range(width)
    if not (low <= value <= high):
        raise ValueError(f"{value} 超出 {width} 位补码的表示范围 [{low}, {high}]")

    sign = 1 if value < 0 else 0
    magnitude = abs(value)
    mag_width = width - 1

    # 数值位的二进制（负数取绝对值后再求二进制，这是“符号-数值”表示的思路）
    magnitude_bits = to_bits(magnitude, mag_width)

    # 短除法竖式数据（十进制 → 二进制 / 十六进制），供界面展示“除基取余”过程
    binary_rows: list[DivisionRow] = []
    hex_rows: list[DivisionRow] = []
    if magnitude:
        binary_rows = [
            DivisionRow(dividend, quotient, remainder, format(remainder, "b"))
            for dividend, quotient, remainder in short_division_rows(magnitude, 2)
        ]
        hex_rows = [
            DivisionRow(dividend, quotient, remainder, format(remainder, "X"))
            for dividend, quotient, remainder in short_division_rows(magnitude, 16)
        ]

    warnings: list[str] = []
    # 原码：符号位 + 绝对值。若绝对值占满数值位（即最小负数），原码无法表示。
    original = [sign] + magnitude_bits
    if sign and magnitude == (1 << mag_width):
        warnings.append(
            f"{width} 位原码/反码无法表示 {value}："
            f"原码的取值范围是 {-((1 << mag_width) - 1)} ~ {(1 << mag_width) - 1}"
            f"（1000…0 在原码里表示 −0），只有补码能表示 {value}。"
        )
        original = [1] + [0] * mag_width

    if sign:
        ones = [1] + [1 - bit for bit in magnitude_bits]
    else:
        ones = list(original)

    # 补码 = 反码 + 1；用模运算一句话即可实现，且天然处理了进位穿透
    twos = to_bits(wrap_to_width(-magnitude, width) if sign else magnitude, width)

    steps: list[Step] = []
    index = 1

    # ① 绝对值与二进制
    if magnitude == 0:
        detail = "0 的绝对值仍是 0，二进制表示为 0，补零到全部数值位。"
        result = "0 → " + format_bits(magnitude_bits)
    else:
        rows_text = "；".join(
            f"{row.dividend} ÷ 2 = {row.quotient} 余 {row.remainder}" for row in reversed(binary_rows)
        )
        detail = (
            f"|{value}| = {magnitude}。用短除法反复除以 2 取余数（{rows_text}），"
            f"把余数从下往上读出得到 {format_bits(magnitude_bits, group=0)}，"
            f"再在左侧补 0 补足 {mag_width} 位数值位。"
        )
        result = f"{magnitude} → {format_bits(magnitude_bits)}"
    steps.append(Step(index, "① 取绝对值并转二进制", detail, result))
    index += 1

    # ② 符号位
    steps.append(Step(
        index,
        "② 确定符号位",
        "最高位作为符号位：输入为非负时 S = 0，为负数时 S = 1。符号位不参与数值大小计算。",
        f"S = {sign}",
    ))
    index += 1

    # ③ 原码
    if sign:
        detail = (
            f"原码 = 符号位 1 拼接数值位 {format_bits(magnitude_bits)}，"
            f"即“符号 + 绝对值”。"
        )
    else:
        detail = f"非负数：符号位 0 拼接数值位 {format_bits(magnitude_bits)}。"
    steps.append(Step(index, "③ 写出原码", detail, format_bits(original)))
    index += 1

    # ④ 反码
    if sign:
        detail = (
            f"负数的反码：符号位保持 1，数值位逐位取反（0 变 1、1 变 0）："
            f"{format_bits(magnitude_bits)} → {format_bits(ones[1:])}。"
        )
        result = format_bits(ones)
    else:
        detail = "非负数的反码与原码完全相同。"
        result = format_bits(ones)
    steps.append(Step(index, "④ 求反码", detail, result))
    index += 1

    # ⑤ 补码
    if sign:
        detail = (
            f"补码 = 反码 + 1：{format_bits(ones)} + 1 = {format_bits(twos)}。"
            f"按模运算校验：2^{width} − {magnitude} = {1 << width} − {magnitude} = "
            f"{wrap_to_width(-magnitude, width)}，其二进制正是 {format_bits(twos)}。"
        )
    else:
        detail = "非负数的补码与原码相同，无需再加 1。"
    steps.append(Step(index, "⑤ 求补码（反码加一）", detail, format_bits(twos)))
    index += 1

    # ⑥ 按权展开校验
    terms: list[str] = []
    total = 0
    for position, bit in enumerate(twos):
        if not bit:
            continue
        power = width - 1 - position
        if position == 0:
            terms.append(f"−2^{power}")
            total -= 1 << power
        else:
            terms.append(f"2^{power}")
            total += 1 << power
    expansion = " ".join(terms) if terms else "0"
    check_detail = (
        f"补码的各位按权展开：最高位权重为 −2^{width - 1}，其余位为 +2^k。"
        f"因此 {expansion} = {total}。"
        f"同时 {value} 位于 {width} 位补码区间 [{low}, {high}] 内，不存在溢出。"
    )
    steps.append(Step(index, "⑥ 按权展开校验", check_detail, f"= {total} ✓"))

    return MachineNumber(
        value=value,
        width=width,
        sign=sign,
        magnitude=magnitude,
        magnitude_bits=magnitude_bits,
        original=original,
        ones=ones,
        twos=twos,
        steps=steps,
        warnings=warnings,
        binary_division=binary_rows,
        hex_division=hex_rows,
    )
