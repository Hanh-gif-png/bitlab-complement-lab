"""bitlab.core —— 核心算法层（纯 Python，无界面依赖）。"""

from .adder import FULL_ADDER_TRUTH, AdditionTrace, build_trace, full_adder
from .bitops import (
    SUPPORTED_WIDTHS,
    bits_to_int,
    format_bits,
    parse_number,
    signed_range,
    to_bits,
    to_bit_string,
    to_hex_string,
    to_signed,
    to_unsigned,
    unsigned_range,
    width_mask,
    wrap_to_width,
)
from .converter import MachineNumber, Step, analyse
from .ieee754 import Float32Info, decode

__all__ = [
    "FULL_ADDER_TRUTH",
    "Float32Info",
    "MachineNumber",
    "SUPPORTED_WIDTHS",
    "Step",
    "AdditionTrace",
    "analyse",
    "bits_to_int",
    "build_trace",
    "decode",
    "format_bits",
    "full_adder",
    "parse_number",
    "signed_range",
    "to_bits",
    "to_bit_string",
    "to_hex_string",
    "to_signed",
    "to_unsigned",
    "unsigned_range",
    "width_mask",
    "wrap_to_width",
]
