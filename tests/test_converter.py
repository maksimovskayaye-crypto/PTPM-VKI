import unittest

from src.converter import Converter


class TestConverter(unittest.TestCase):


    # 1: x ∈ [100.7; +∞) -> 1000

    def test_returns_1000_at_lower_boundary_100_7(self):
        """ 100.7 должно вернуть 1000 """
        self.assertEqual(Converter.do(100.7), 1000)

    def test_returns_1000_for_large_positive_number(self):
        """ большое положительное число """
        self.assertEqual(Converter.do(500.3), 1000)

    def test_returns_1000_for_very_large_number(self):
        """Очень большое число тоже должно вернуть 1000 """
        self.assertEqual(Converter.do(10000.0), 1000)

    # 2: x ∈ (0; 100.7) -> int(x)

    def test_returns_integer_part_for_typical_positive(self):
        """ положительное число: 65.7 -> 65 """
        self.assertEqual(Converter.do(65.7), 65)

    def test_returns_integer_part_near_upper_boundary(self):
        """ 100.6 -> 100 """
        self.assertEqual(Converter.do(100.6), 100)

    def test_returns_integer_part_near_zero(self):
        """ 0.1 -> 0."""
        self.assertEqual(Converter.do(0.1), 0)


    # 3: x == 0.0 -> ValueError

    def test_raises_value_error_for_zero(self):
        """При x == 0.0 должно быть ValueError."""
        with self.assertRaises(ValueError):
            Converter.do(0.0)

    # 4: x ∈ [-30.4; 0) -> int(x) - 5

    def test_returns_int_minus_5_at_lower_boundary(self):
        """ -30.4 -> int(-30.4) - 5 = -30 - 5 = -35."""
        self.assertEqual(Converter.do(-30.4), -35)

    def test_returns_int_minus_5_for_typical_negative(self):
        """ -15.3 -> int(-15.3) - 5 = -15 - 5 = -20."""
        self.assertEqual(Converter.do(-15.3), -20)

    def test_returns_int_minus_5_near_zero(self):
        """ -0.1 -> int(-0.1) - 5 = -1."""
        self.assertEqual(Converter.do(-0.1), -5)

    # 5: x ∈ (-∞; -30.5] -> -2000

    def test_returns_minus_2000_at_upper_boundary(self):
        """ -30.5 должно вернуть -2000."""
        self.assertEqual(Converter.do(-30.5), -2000)

    def test_returns_minus_2000_for_large_negative(self):
        """большое отрицательное число."""
        self.assertEqual(Converter.do(-94.5), -2000)

    def test_returns_minus_2000_for_very_large_negative(self):
        """Очень большое отрицательное число должно вернуть -2000."""
        self.assertEqual(Converter.do(-10000.0), -2000)

    def test_1(self):
        self.assertEqual(Converter.do(2000.0), 1000)


if __name__ == '__main__':
    unittest.main()