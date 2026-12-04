"""test_bitops.py —— 位运算工具的单元测试。"""

import unittest

from bitlab.core import bitops


class MaskAndRangeTest(unittest.TestCase):
    def test_width_mask(self):
        self.assertEqual(bitops.width_mask(4), 0b1111)
        self.assertEqual(bitops.width_mask(8), 0xFF)
        self.assertEqual(bitops.width_mask(32), 0xFFFFFFFF)

    def test_width_mask_rejects_bad_width(self):
        with self.assertRaises(ValueError):
            bitops.width_mask(0)

    def test_signed_unsigned_ranges(self):
        self.assertEqual(bitops.signed_range(8), (-128, 127))
        self.assertEqual(bitops.unsigned_range(8), (0, 255))
        self.assertEqual(bitops.signed_range(4), (-8, 7))

    def test_wrap_behaviour(self):
        self.assertEqual(bitops.wrap_to_width(130, 8), 130)
        self.assertEqual(bitops.wrap_to_width(300, 8), 44)
        self.assertEqual(bitops.wrap_to_width(-1, 8), 255)


class SignedInterpretationTest(unittest.TestCase):
    def test_high_bit_is_negative(self):
        self.assertEqual(bitops.to_signed(0b10000000, 8), -128)
        self.assertEqual(bitops.to_signed(0b11111111, 8), -1)
        self.assertEqual(bitops.to_signed(0b01111111, 8), 127)

    def test_round_trip_all_8bit_patterns(self):
        for value in range(256):
            signed = bitops.to_signed(value, 8)
            self.assertEqual(bitops.to_unsigned(signed, 8), value)

    def test_representable(self):
        self.assertTrue(bitops.is_representable(-128, 8))
        self.assertTrue(bitops.is_representable(127, 8))
        self.assertFalse(bitops.is_representable(128, 8))
        self.assertFalse(bitops.is_representable(-129, 8))


class BitStringTest(unittest.TestCase):
    def test_to_bits_is_msb_first(self):
        self.assertEqual(bitops.to_bits(0b1001, 4), [1, 0, 0, 1])
        self.assertEqual(bitops.to_bits(1, 8), [0] * 7 + [1])
        self.assertEqual(bitops.to_bits(255, 4), [1, 1, 1, 1])  # 自动截断

    def test_bits_to_int_round_trip(self):
        for value in range(256):
            self.assertEqual(bitops.bits_to_int(bitops.to_bits(value, 8)), value)

    def test_bit_string_grouping(self):
        self.assertEqual(bitops.to_bit_string(0x8D, 8), "1000 1101")
        self.assertEqual(bitops.to_bit_string(0x8D, 8, group=0), "10001101")
        self.assertEqual(bitops.to_hex_string(243, 8), "0xF3")
        self.assertEqual(bitops.to_hex_string(1, 16), "0x0001")
        self.assertEqual(bitops.to_oct_string(8, 8), "0o010")

    def test_bit_at_and_popcount(self):
        self.assertEqual(bitops.bit_at(0b1010, 3), 1)
        self.assertEqual(bitops.bit_at(0b1010, 0), 0)
        self.assertEqual(bitops.popcount(0b1011, 4), 3)


class ParseNumberTest(unittest.TestCase):
    def test_decimal(self):
        self.assertEqual(bitops.parse_number("42"), (42, "十进制"))
        self.assertEqual(bitops.parse_number("-13"), (-13, "十进制"))
        self.assertEqual(bitops.parse_number(" 1_000 "), (1000, "十进制"))

    def test_prefixed(self):
        self.assertEqual(bitops.parse_number("0xFF"), (255, "十六进制"))
        self.assertEqual(bitops.parse_number("0b1010"), (10, "二进制"))
        self.assertEqual(bitops.parse_number("0o17"), (15, "八进制"))
        self.assertEqual(bitops.parse_number("-0x10"), (-16, "十六进制"))

    def test_invalid(self):
        for text in ("", "  ", "abc", "0xZZ", "-"):
            with self.assertRaises(ValueError):
                bitops.parse_number(text)


class ShortDivisionTest(unittest.TestCase):
    def test_binary_rows(self):
        rows = bitops.short_division_rows(13, 2)
        self.assertEqual(rows[0], (13, 6, 1))
        self.assertEqual(rows[-1][1], 0)
        self.assertEqual([r[2] for r in rows], [1, 0, 1, 1])

    def test_hex_rows(self):
        rows = bitops.short_division_rows(243, 16)
        self.assertEqual(rows[0], (243, 15, 3))
        self.assertEqual(rows[1], (15, 0, 15))

    def test_zero(self):
        self.assertEqual(bitops.short_division_rows(0, 2), [(0, 0, 0)])


if __name__ == "__main__":
    unittest.main(verbosity=2)
