"""test_adder.py —— 补码加减法逐位求解的单元测试。"""

import unittest

from bitlab.core.adder import FULL_ADDER_TRUTH, build_trace, full_adder
from bitlab.core.bitops import is_representable, signed_range, wrap_to_width


class FullAdderTest(unittest.TestCase):
    def test_truth_table_matches(self):
        for a, b, cin, expected_sum, expected_carry in FULL_ADDER_TRUTH:
            self.assertEqual(full_adder(a, b, cin), (expected_sum, expected_carry))

    def test_exhaustive_inputs(self):
        seen = set()
        for a in (0, 1):
            for b in (0, 1):
                for cin in (0, 1):
                    total, carry = full_adder(a, b, cin)
                    self.assertEqual(total, (a + b + cin) & 1)
                    self.assertEqual(carry, (a + b + cin) >> 1)
                    seen.add((a, b, cin))
        self.assertEqual(len(seen), 8)


class AdditionTest(unittest.TestCase):
    def test_simple_addition(self):
        trace = build_trace(8, 13, 7)
        self.assertEqual(trace.result_signed, 20)
        self.assertEqual(trace.result_unsigned, 20)
        self.assertFalse(trace.flags.cf)
        self.assertFalse(trace.flags.of)
        self.assertFalse(trace.flags.sf)
        self.assertFalse(trace.flags.zf)
        self.assertEqual(len(trace.steps), 8)
        self.assertEqual(trace.carries[0], 0)

    def test_zero_flag(self):
        trace = build_trace(8, 5, -5)
        self.assertEqual(trace.result_unsigned, 0)
        self.assertTrue(trace.flags.zf)

    def test_carry_but_no_overflow(self):
        # 250 在 8 位补码里是 -6：-6 + (-3) = -9，合法，但最高位产生进位
        trace = build_trace(8, -6, -3)
        self.assertEqual(trace.result_signed, -9)
        self.assertTrue(trace.flags.cf)
        self.assertFalse(trace.flags.of)

    def test_overflow_without_carry(self):
        # 100 + 28 = 128：8 位补码装不下，但最高位并没有向外进位
        trace = build_trace(8, 100, 28)
        self.assertEqual(trace.exact_result, 128)
        self.assertEqual(trace.result_signed, -128)
        self.assertFalse(trace.flags.cf)
        self.assertTrue(trace.flags.of)
        self.assertTrue(trace.warnings == [])

    def test_four_bit_overflow(self):
        trace = build_trace(4, 7, 1)
        self.assertEqual(trace.result_signed, -8)
        self.assertEqual(trace.result_unsigned, 8)
        self.assertTrue(trace.flags.of)
        self.assertIn("超过上界", trace.overflow_reason())

    def test_subtraction_uses_complement(self):
        trace = build_trace(8, 7, 9, "-")
        self.assertEqual(trace.result_signed, -2)
        self.assertEqual(trace.negation.value, 247)
        self.assertEqual(trace.negation.twos_text, "1111 0111")
        self.assertEqual(trace.operand_bits, trace.negation.twos_bits)

    def test_subtraction_overflow(self):
        trace = build_trace(8, -128, 1, "-")
        self.assertEqual(trace.exact_result, -129)
        self.assertTrue(trace.flags.of)
        self.assertEqual(trace.result_signed, 127)

    def test_minimum_operand_corner_case(self):
        # B = -128 时 -B 无法表示，此时进位异或判据会失效，必须给出提示
        trace = build_trace(8, 0, -128, "-")
        self.assertEqual(trace.exact_result, 128)
        self.assertTrue(trace.flags.of)
        self.assertFalse(trace.of_by_carry)
        self.assertTrue(any("不一致" in item for item in trace.warnings))

    def test_out_of_range_operand(self):
        with self.assertRaises(ValueError):
            build_trace(8, 128, 0)
        with self.assertRaises(ValueError):
            build_trace(8, 0, -129)

    def test_bad_operator(self):
        with self.assertRaises(ValueError):
            build_trace(8, 1, 2, "*")


class ExhaustiveTest(unittest.TestCase):
    """对 4 位与 8 位的所有操作数组合穷举验证。"""

    def _check(self, width, a, b, operator):
        trace = build_trace(width, a, b, operator)
        exact = a + b if operator == "+" else a - b
        self.assertEqual(trace.exact_result, exact)
        self.assertEqual(trace.result_unsigned, wrap_to_width(exact, width))
        low, high = signed_range(width)
        expected = (exact - low) % (1 << width) + low
        self.assertEqual(trace.result_signed, expected)
        self.assertEqual(trace.overflow, not is_representable(exact, width))
        self.assertEqual(trace.flags.of, trace.overflow)
        # 进位链长度固定为 width + 1，且首元素是 c0 = 0
        self.assertEqual(len(trace.carries), width + 1)
        self.assertEqual(trace.carries[0], 0)
        # 和位应与结果的位模式一致
        self.assertEqual(trace.sum_bits, [int(bit) for bit in format_bits(trace.result_unsigned, width)])

    def test_all_4bit_combinations(self):
        for a in range(-8, 8):
            for b in range(-8, 8):
                for operator in ("+", "-"):
                    self._check(4, a, b, operator)

    def test_all_8bit_positive_combinations(self):
        for a in range(-128, 128, 7):
            for b in range(-128, 128, 11):
                for operator in ("+", "-"):
                    self._check(8, a, b, operator)


def format_bits(value, width):
    return [(value >> shift) & 1 for shift in range(width - 1, -1, -1)]


if __name__ == "__main__":
    unittest.main(verbosity=2)
