"""ieee754.py —— IEEE 754 单精度（binary32）浮点数的拆解与还原。

为什么把浮点放进“补码实验室”？
因为教材里“机器数”这一章往往同时讲定点数与浮点数：前者用补码表示整数，
后者用“符号 + 阶码 + 尾数”表示实数。理解两者的共同点（都是“用位模式编码
数值”）与差异（浮点的阶码用移码、尾数用隐含 1），才能真正看懂计算机的
数值表示体系。

本模块只依赖标准库 ``struct``，负责：
    1. 把任意 Python float 舍入成 32 位单精度位模式；
    2. 拆出符号 / 阶码 / 尾数，并给出规格化、偏置、拼位等中文步骤；
    3. 把位模式精确还原成十进制，便于做误差对照。
"""

from __future__ import annotations

import struct
from dataclasses import dataclass, field

from .bitops import format_bits, to_bits

BIAS = 127
FRACTION_BITS = 23
EXPONENT_BITS = 8


@dataclass(frozen=True)
class FloatStep:
    """浮点拆解的一步。"""

    index: int
    title: str
    detail: str
    result: str


@dataclass
class Float32Info:
    """一个 Python float 在单精度下的完整描述。"""

    input_value: float
    bits: list[int]              # 32 位，高位在前
    sign: int
    exponent_field: int
    fraction_field: int
    exponent_unbiased: int | None
    significand: float
    decoded: float
    category: str
    error: float
    steps: list[FloatStep] = field(default_factory=list)

    @property
    def fraction_bits(self) -> list[int]:
        return self.bits[9:]

    @property
    def exponent_bits(self) -> list[int]:
        return self.bits[1:9]

    @property
    def sign_bit(self) -> int:
        return self.bits[0]

    @property
    def binary_text(self) -> str:
        """完整 32 位位模式，按 4 位分组（教材常见的写法）。"""
        return format_bits(self.bits, group=4)

    @property
    def field_text(self) -> str:
        """按字段分段的位模式：1 位符号 | 8 位阶码 | 23 位尾数。"""
        return (f"{self.bits[0]} | {format_bits(self.bits[1:9], group=4)} | "
                f"{format_bits(self.bits[9:], group=4)}")

    @property
    def hex_text(self) -> str:
        value = 0
        for bit in self.bits:
            value = (value << 1) | bit
        return "0x" + format(value, "08X")

    def fields(self) -> list[tuple[str, str, str, str]]:
        """返回 [(字段, 二进制, 数值, 说明), ...]，供界面表格使用。"""
        if self.category.startswith("±∞") or self.category == "NaN":
            exponent_note = "全 1：表示无穷大或 NaN"
        elif self.category == "±0":
            exponent_note = "全 0 且尾数为 0：表示 0"
        elif self.category.startswith("非规格化"):
            exponent_note = "全 0：非规格化数，隐含位为 0"
        else:
            exponent_note = f"实际指数 e = {self.exponent_field} − 127 = {self.exponent_unbiased}"
        return [
            ("符号 S", f"{self.sign}", f"{self.sign}", "1 位，0 表示正数、1 表示负数"),
            ("阶码 E", format_bits(self.exponent_bits, group=4), f"{self.exponent_field}", exponent_note),
            ("尾数 M", format_bits(self.fraction_bits, group=4), f"{self.fraction_field}",
             "23 位小数部分，规格化数隐含最高位 1"),
        ]


def _binary_from_fields(sign: int, exponent_field: int, fraction_field: int) -> str:
    """由三个字段精确还原二进制科学计数的“展开形式”，例如 110.11。"""
    if exponent_field == 0:
        significand = fraction_field                 # 0.xxxx
        exponent = -126 - FRACTION_BITS
    else:
        significand = (1 << FRACTION_BITS) | fraction_field
        exponent = exponent_field - BIAS - FRACTION_BITS

    if significand == 0:
        return "0"

    # 把 significand × 2^exponent 写成整数部分 + 小数部分
    if exponent >= 0:
        value = significand << exponent
        digits = format(value, "b")
        return digits

    shift = -exponent
    integer_part = significand >> shift
    remainder = significand & ((1 << shift) - 1)
    fraction_digits = format(remainder, f"0{shift}b").rstrip("0")
    if not fraction_digits:
        return format(integer_part, "b")
    return f"{format(integer_part, 'b')}.{fraction_digits}"


def decode(value: float) -> Float32Info:
    """把 float 舍入为单精度并拆解，返回完整信息（含中文步骤）。"""
    if isinstance(value, bool):
        raise TypeError("请输入数值，而不是布尔值")

    packed = struct.pack(">f", float(value))
    raw = struct.unpack(">I", packed)[0]
    bits = to_bits(raw, 32)
    sign = bits[0]
    exponent_field = int("".join(str(b) for b in bits[1:9]), 2)
    fraction_field = int("".join(str(b) for b in bits[9:]), 2)
    decoded = struct.unpack(">f", packed)[0]

    # 分类
    if exponent_field == 255:
        if fraction_field == 0:
            category = "±∞（无穷大）"
        else:
            category = "NaN（非数字）"
    elif exponent_field == 0:
        category = "±0" if fraction_field == 0 else "非规格化数（subnormal）"
    else:
        category = "规格化数（normal）"

    if exponent_field == 0:
        exponent_unbiased = None if fraction_field == 0 else -126
        significand = fraction_field / (1 << FRACTION_BITS)
    else:
        exponent_unbiased = exponent_field - BIAS
        significand = 1.0 + fraction_field / (1 << FRACTION_BITS)

    binary_digits = _binary_from_fields(sign, exponent_field, fraction_field)

    steps: list[FloatStep] = []
    sign_text = "负数" if sign else "非负"
    steps.append(FloatStep(
        1,
        "① 取符号",
        f"{value} 是{sign_text}，因此符号位 S = {sign}。",
        f"S = {sign}",
    ))

    steps.append(FloatStep(
        2,
        "② 写成二进制",
        f"按位展开后，绝对值的二进制形式为 {binary_digits}"
        + ("（0.000… 形式的非规格化数）" if category.startswith("非规格化") else "。"),
        f"{binary_digits}₂",
    ))

    if category.startswith("规格化"):
        steps.append(FloatStep(
            3,
            "③ 规格化为 1.M × 2^e",
            f"把小数点左移到第一个 1 之后，得到 1.{format(fraction_field, '023b')} × 2^{exponent_unbiased}"
            f"（尾数部分只展示前若干位），实际指数 e = {exponent_unbiased}。",
            f"e = {exponent_unbiased}",
        ))
        steps.append(FloatStep(
            4,
            "④ 求阶码（移码）",
            f"IEEE 754 的阶码使用偏置（bias = {BIAS}）：E = e + {BIAS} = "
            f"{exponent_unbiased} + {BIAS} = {exponent_field}，二进制 {format_bits(bits[1:9], group=4)}。",
            f"E = {exponent_field}",
        ))
        steps.append(FloatStep(
            5,
            "⑤ 取尾数 23 位",
            "规格化数的最高位 1 被隐含（省掉不存），只保留小数点后的 23 位；"
            "不足 23 位在右侧补 0，超出则按“四舍六入五成双”舍入。",
            f"M = {format_bits(bits[9:], group=4)}",
        ))
    elif category.startswith("非规格化"):
        steps.append(FloatStep(
            3,
            "③ 非规格化数",
            "阶码字段为全 0：实际指数固定为 −126，尾数不再隐含前导 1，"
            "用来表示比最小规格化数还小的数值。",
            "e = −126，隐含位 0",
        ))
        steps.append(FloatStep(4, "④ 阶码字段", "阶码字段全 0。", "E = 0"))
        steps.append(FloatStep(5, "⑤ 取尾数 23 位", "尾数即全部有效位，没有隐含的 1。",
                               f"M = {format_bits(bits[9:], group=4)}"))
    else:
        steps.append(FloatStep(3, "③ 特殊值", f"{value} 属于 {category}，"
                                              "阶码字段全 1 或全 0，需要按特殊规则解释。", category))
        steps.append(FloatStep(4, "④ 阶码字段", format_bits(bits[1:9], group=4), f"{exponent_field}"))
        steps.append(FloatStep(5, "⑤ 尾数字段", format_bits(bits[9:], group=4), f"{fraction_field}"))

    steps.append(FloatStep(
        6,
        "⑥ 拼接 32 位",
        "按“1 位符号 + 8 位阶码 + 23 位尾数”的顺序拼接，得到最终位模式。",
        f"{bits[0]} {format_bits(bits[1:9], group=4)} {format_bits(bits[9:], group=4)}",
    ))

    restored = (significand) * (2.0 ** exponent_unbiased) if exponent_unbiased is not None else 0.0
    if sign:
        restored = -restored
    steps.append(FloatStep(
        7,
        "⑦ 还原校验",
        f"把符号、隐含位与尾数代入公式：±(1.M) × 2^e = {decoded!r}，"
        f"与原始输入相差 {abs(decoded - float(value)):.3e}。",
        f"{decoded!r}",
    ))

    return Float32Info(
        input_value=float(value),
        bits=bits,
        sign=sign,
        exponent_field=exponent_field,
        fraction_field=fraction_field,
        exponent_unbiased=exponent_unbiased,
        significand=significand,
        decoded=decoded,
        category=category,
        error=decoded - float(value),
        steps=steps,
    )
