import unittest

from persian_business_toolkit.phone import is_valid_iran_mobile, normalize_iran_mobile


class NormalizeIranMobileTests(unittest.TestCase):
    def test_plain_local_number(self):
        self.assertEqual(normalize_iran_mobile("09123456789"), "09123456789")

    def test_international_prefixes(self):
        self.assertEqual(normalize_iran_mobile("+989123456789"), "09123456789")
        self.assertEqual(normalize_iran_mobile("00989123456789"), "09123456789")
        self.assertEqual(normalize_iran_mobile("989123456789"), "09123456789")

    def test_persian_digits_and_separators(self):
        self.assertEqual(normalize_iran_mobile("۰۹۱۲ ۳۴۵-۶۷۸۹"), "09123456789")

    def test_landline_is_rejected(self):
        with self.assertRaises(ValueError):
            normalize_iran_mobile("03152407576")

    def test_short_and_garbage_are_rejected(self):
        for bad in ("09123", "abcdefghijk", "", "091234567890"):
            with self.assertRaises(ValueError):
                normalize_iran_mobile(bad)

    def test_is_valid_never_raises(self):
        self.assertTrue(is_valid_iran_mobile("+98 912 345 6789"))
        self.assertFalse(is_valid_iran_mobile("03152407576"))
        self.assertFalse(is_valid_iran_mobile(None))
        self.assertFalse(is_valid_iran_mobile(9123456789))


if __name__ == "__main__":
    unittest.main()
