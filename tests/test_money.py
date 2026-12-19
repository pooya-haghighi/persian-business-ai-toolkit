import unittest

from persian_business_toolkit.money import format_toman


class FormatTomanTests(unittest.TestCase):
    def test_thousands_separators_and_unit(self):
        self.assertEqual(format_toman(34900000), "34,900,000 تومان")

    def test_zero_and_small_amounts(self):
        self.assertEqual(format_toman(0), "0 تومان")
        self.assertEqual(format_toman(500), "500 تومان")

    def test_persian_digits_option(self):
        self.assertEqual(
            format_toman(34900000, persian_digits=True), "۳۴٬۹۰۰٬۰۰۰ تومان"
        )

    def test_negative_is_rejected(self):
        with self.assertRaises(ValueError):
            format_toman(-1000)

    def test_float_bool_and_string_are_rejected(self):
        for bad in (1000.5, True, "1000", None):
            with self.assertRaises(TypeError):
                format_toman(bad)


if __name__ == "__main__":
    unittest.main()
