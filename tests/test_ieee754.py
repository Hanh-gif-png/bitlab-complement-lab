"""test_ieee754.py —— IEEE 754 单精度拆解的单元测试。"""

import math
import struct
import unittest

from bitlab.core.ieee754 import decode


class NormalNumberTest(unittest.TestCase):
    def test_six_point_seven_five(self):
        info = decode(6.75)
        self.assertEqual(info.sign, 0)
        self.assertEqual(info.exponent_field, 129)
        self.assertEqual(info.fraction_field, 0b1011 << 19)
        self.assertEqual(info.exponent_unbiased, 2)
        self.assertEqual(info.decoded, 6.75)
        self.assertEqual(info.error, 0.0)
        self.assertIn("规格化", info.category)
        self.assertEqual(len(info.steps), 7)

    def test_negative_number(self):
        info = decode(-6.75)
        self.assertEqual(info.sign, 1)
        self.assertEqual(info.decoded, -6.75)
        self.assertEqual(info.bits[0], 1)

    def test_one_point_zero(self):
        info = decode(1.0)
        self.assertEqual(info.exponent_field, 127)
        self.assertEqual(info.fraction_field, 0)
        self.assertEqual(info.binary_text, "0011 1111 1000 0000 0000 0000 0000 0000")
        self.assertEqual(info.field_text, "0 | 0111 1111 | 0000 0000 0000 0000 0000 000")

    def test_half(self):
        info = decode(0.5)
        self.assertEqual(info.exponent_unbiased, -1)
        self.assertEqual(info.fraction_field, 0)


class RoundingTest(unittest.TestCase):
    def test_decimal_fraction_rounding(self):
        info = decode(0.1)
        self.assertNotEqual(info.error, 0.0)
        self.assertAlmostEqual(info.decoded, 0.1, places=8)
        self.assertLess(abs(info.error), 1e-8)

    def test_round_trip_matches_struct(self):
        for value in (0.1, 1 / 3, 3.14159, -2.5e-7, 1e20, 123456.789):
            info = decode(value)
            expected = struct.unpack(">f", struct.pack(">f", value))[0]
            self.assertEqual(info.decoded, expected)


class SpecialValuesTest(unittest.TestCase):
    def test_zero(self):
        info = decode(0.0)
        self.assertEqual(info.category, "±0")
        self.assertEqual(info.bits, [0] * 32)

    def test_negative_zero(self):
        info = decode(-0.0)
        self.assertEqual(info.sign, 1)
        self.assertEqual(info.bits[0], 1)
        self.assertEqual(info.bits[1:], [0] * 31)

    def test_infinity(self):
        info = decode(float("inf"))
        self.assertIn("∞", info.category)
        self.assertEqual(info.exponent_field, 255)
        self.assertEqual(info.fraction_field, 0)

    def test_smallest_subnormal(self):
        info = decode(2.0 ** -149)
        self.assertIn("非规格化", info.category)
        self.assertEqual(info.exponent_field, 0)
        self.assertEqual(info.fraction_field, 1)

    def test_bits_length(self):
        for value in (0.0, 1.0, -1.0, 3.5):
            self.assertEqual(len(decode(value).bits), 32)
            self.assertEqual(len(decode(value).fraction_bits), 23)
            self.assertEqual(len(decode(value).exponent_bits), 8)


if __name__ == "__main__":
    unittest.main(verbosity=2)
