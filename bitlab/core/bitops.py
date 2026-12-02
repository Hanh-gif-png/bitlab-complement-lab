"""bitops.py —— 位宽、掩码与二进制格式化工具。

本模块是整个项目的“地基”：它只负责
    * 无符号位模式  <->  有符号整数（补码解释）
    * 位模式        <->  二进制 / 十六进制 / 八进制字符串
    * 数字文本解析（支持 0b / 0o / 0x 前缀）
不包含任何界面或业务逻辑，因此可以被单元测试直接覆盖。
"""

from __future__ import annotations

# 界面允许选择的位宽（4 位专门用来演示“溢出”这种小规模情形）
SUPPORTED_WIDTHS: tuple[int, ...] = (4, 8, 16, 32)


# --------------------------------------------------------------------------- #
# 一、掩码与值域
# --------------------------------------------------------------------------- #
def width_mask(width: int) -> int:
    """返回 width 位全 1 的掩码，例如 8 位 -> 0xFF。"""
    if width <= 0:
        raise ValueError("位宽必须是正整数")
    return (1 << width) - 1


def wrap_to_width(value: int, width: int) -> int:
    """按“寄存器截断”的方式把整数收敛到 width 位范围内（即对 2^width 取模）。"""
    return value & width_mask(width)


def to_unsigned(value: int, width: int) -> int:
    """把整数解释为 width 位的无符号位模式。"""
    return wrap_to_width(value, width)


def to_signed(value: int, width: int) -> int:
    """把 width 位位模式解释为补码有符号整数（最高位是符号位）。"""
    value = wrap_to_width(value, width)
    sign_bit = 1 << (width - 1)
    return value - (1 << width) if value & sign_bit else value


def signed_range(width: int) -> tuple[int, int]:
    """width 位补码能表示的有符号区间，例如 8 位 -> (-128, 127)。"""
    half = 1 << (width - 1)
    return -half, half - 1


def unsigned_range(width: int) -> tuple[int, int]:
    """width 位无符号区间，例如 8 位 -> (0, 255)。"""
    return 0, width_mask(width)


def is_representable(value: int, width: int, signed: bool = True) -> bool:
    """判断 value 是否落在 width 位（有符号/无符号）可表示范围内。"""
    low, high = signed_range(width) if signed else unsigned_range(width)
    return low <= value <= high


# --------------------------------------------------------------------------- #
# 二、位列表与字符串
# --------------------------------------------------------------------------- #
def to_bits(value: int, width: int) -> list[int]:
    """转换为“高位在前”的位列表，例如 to_bits(0b1001, 4) -> [1, 0, 0, 1]。"""
    value = wrap_to_width(value, width)
    return [(value >> shift) & 1 for shift in range(width - 1, -1, -1)]


def bits_to_int(bits: list[int]) -> int:
    """位列表（高位在前）转回整数。"""
    result = 0
    for bit in bits:
        result = (result << 1) | (1 if bit else 0)
    return result


def format_bits(bits: list[int], group: int = 4, sep: str = " ") -> str:
    """把位列表格式化成按 group 位分组、便于人眼阅读的字符串。"""
    digits = "".join(str(1 if bit else 0) for bit in bits)
    if group <= 0:
        return digits
    chunks = [digits[i:i + group] for i in range(0, len(digits), group)]
    return sep.join(chunks)


def to_bit_string(value: int, width: int, group: int = 4, sep: str = " ") -> str:
    """整数 -> 定宽二进制字符串，例如 (0x8D, 8) -> '1000 1101'。"""
    return format_bits(to_bits(value, width), group=group, sep=sep)


def hex_digits_count(width: int) -> int:
    """width 位需要几个十六进制位，例如 8 位 -> 2 位。"""
    return max(1, (width + 3) // 4)


def to_hex_string(value: int, width: int) -> str:
    """整数 -> 定宽十六进制字符串，例如 8 位的 243 -> '0xF3'。"""
    return "0x" + format(wrap_to_width(value, width), f"0{hex_digits_count(width)}X")


def to_oct_string(value: int, width: int) -> str:
    """整数 -> 定宽八进制字符串（每组 3 位二进制对应 1 位八进制）。"""
    digits = max(1, (width + 2) // 3)
    return "0o" + format(wrap_to_width(value, width), f"0{digits}o")


def bit_at(value: int, index: int) -> int:
    """取第 index 位（0 表示最低位），越界返回 0。"""
    if index < 0:
        return 0
    return (value >> index) & 1


def popcount(value: int, width: int) -> int:
    """统计 width 位位模式中 1 的个数（汉明重量）。"""
    return bin(wrap_to_width(value, width)).count("1")


# --------------------------------------------------------------------------- #
# 三、文本解析
# --------------------------------------------------------------------------- #
def parse_number(text: str) -> tuple[int, str]:
    """把用户输入解析成整数，返回 (数值, 进制说明)。

    支持十进制、0b 二进制、0o 八进制、0x 十六进制，允许下划线与正负号。
    解析失败时抛出带中文提示的 ValueError，界面可直接展示该提示。
    """
    raw = (text or "").strip().replace("_", "").replace(" ", "")
    if not raw:
        raise ValueError("输入不能为空")

    sign = 1
    if raw[0] in "+-":
        if raw[0] == "-":
            sign = -1
        raw = raw[1:]
    if not raw:
        raise ValueError("符号后面缺少数字")

    lowered = raw.lower()
    try:
        if lowered.startswith("0x"):
            return sign * int(lowered[2:], 16), "十六进制"
        if lowered.startswith("0b"):
            return sign * int(lowered[2:], 2), "二进制"
        if lowered.startswith("0o"):
            return sign * int(lowered[2:], 8), "八进制"
        if any(ch not in "0123456789" for ch in raw):
            raise ValueError
        return sign * int(raw, 10), "十进制"
    except ValueError as exc:  # 统一成中文错误
        raise ValueError(f"无法识别的数字：{text!r}") from exc


def short_division_rows(value: int, base: int, limit: int = 16) -> list[tuple[int, int, int]]:
    """短除法（除基取余）的竖式数据。

    返回 [(被除数, 商, 余数), ...]，按“从下往上读余数”的顺序即得到结果。
    value 必须是非负整数。
    """
    if value < 0:
        raise ValueError("短除法只处理非负整数")
    rows: list[tuple[int, int, int]] = []
    current = value
    while True:
        quotient, remainder = divmod(current, base)
        rows.append((current, quotient, remainder))
        if quotient == 0:
            break
        current = quotient
        if len(rows) > limit:  # 防御：异常宽的值不至于卡死界面
            break
    return rows
