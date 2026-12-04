"""test_adder.py —— 补码加法器的第一版单元测试。"""

import unittest

from bitlab.core.adder import FULL_ADDER_TRUTH, build_trace, full_adder


class FullAdderTest(unittest.TestCase):
    def test_truth_table_matches(self):
        for a, b, cin, expected_sum, expected_carry in FULL_ADDER_TRUTH:
            self.assertEqual(full_adder(a, b, cin), (expected_sum, expected_carry))


class AdditionTest(unittest.TestCase):
    def test_simple_addition(self):
        trace = build_trace(8, 13, 7)
        self.assertEqual(trace.result_signed, 20)
        self.assertEqual(len(trace.steps), 8)

    def test_zero_flag(self):
        self.assertTrue(build_trace(8, 5, -5).flags.zf)

    def test_subtraction_uses_complement(self):
        trace = build_trace(8, 7, 9, "-")
        self.assertEqual(trace.result_signed, -2)
        self.assertEqual(trace.negation.twos_text, "1111 0111")

    def test_out_of_range_operand(self):
        with self.assertRaises(ValueError):
            build_trace(8, 128, 0)


if __name__ == "__main__":
    unittest.main(verbosity=2)
