"""test_converter.py —— 机器数（原码/反码/补码）求解的单元测试。"""

import unittest

from bitlab.core.converter import analyse


class NegativeNumberTest(unittest.TestCase):
    def test_minus_thirteen(self):
        result = analyse(-13, 8)
        self.assertEqual(result.text(result.original), "1000 1101")
        self.assertEqual(result.text(result.ones), "1111 0010")
        self.assertEqual(result.text(result.twos), "1111 0011")
        self.assertEqual(result.twos_value, 243)
        self.assertEqual(result.signed_value, -13)
        self.assertEqual(len(result.steps), 6)

    def test_steps_are_numbered(self):
        result = analyse(-13, 8)
        self.assertEqual([step.index for step in result.steps], [1, 2, 3, 4, 5, 6])

    def test_bases(self):
        mapping = {name: text for name, text, _ in analyse(-13, 8).bases()}
        self.assertEqual(mapping["二进制（补码）"], "1111 0011")
        self.assertEqual(mapping["十六进制"], "0xF3")
        self.assertEqual(mapping["十进制（无符号）"], "243")
        self.assertEqual(mapping["十进制（有符号）"], "-13")

    def test_binary_and_hex_short_division(self):
        result = analyse(13, 8)
        self.assertEqual([row.digit for row in result.binary_division], ["1", "0", "1", "1"])
        self.assertEqual(result.hex_division[0].digit, "D")


class PositiveNumberTest(unittest.TestCase):
    def test_thirteen(self):
        result = analyse(13, 8)
        self.assertEqual(result.text(result.original), "0000 1101")
        self.assertEqual(result.text(result.ones), "0000 1101")
        self.assertEqual(result.text(result.twos), "0000 1101")

    def test_max_positive(self):
        result = analyse(127, 8)
        self.assertEqual(result.text(result.twos), "0111 1111")
        self.assertEqual(result.twos_value, 127)

    def test_four_bit(self):
        self.assertEqual(analyse(5, 4).text(analyse(5, 4).twos), "0101")
        self.assertEqual(analyse(-8, 4).text(analyse(-8, 4).twos), "1000")


class ZeroAndEdgesTest(unittest.TestCase):
    def test_zero(self):
        result = analyse(0, 8)
        self.assertEqual(result.text(result.original), "0000 0000")
        self.assertEqual(result.text(result.twos), "0000 0000")
        self.assertEqual(result.bases()[3][1], "0")

    def test_minimum_value_is_only_representable_in_twos_complement(self):
        result = analyse(-128, 8)
        self.assertEqual(result.text(result.twos), "1000 0000")
        self.assertEqual(result.signed_value, -128)
        self.assertTrue(result.warnings)
        self.assertIn("原码", result.warnings[0])

    def test_out_of_range(self):
        with self.assertRaises(ValueError):
            analyse(128, 8)
        with self.assertRaises(ValueError):
            analyse(-129, 8)

    def test_every_value_round_trips(self):
        for width in (4, 8):
            low = -(1 << (width - 1))
            high = (1 << (width - 1)) - 1
            for value in range(low, high + 1):
                result = analyse(value, width)
                self.assertEqual(result.twos_value, value & ((1 << width) - 1))
                self.assertEqual(result.signed_value, value)


if __name__ == "__main__":
    unittest.main(verbosity=2)
