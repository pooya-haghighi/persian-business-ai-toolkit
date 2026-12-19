import unittest

from persian_business_toolkit.text import (
    normalize_persian_text,
    to_english_digits,
    to_persian_digits,
)


class NormalizePersianTextTests(unittest.TestCase):
    def test_arabic_yeh_and_kaf_become_persian(self):
        self.assertEqual(normalize_persian_text("يك كتاب"), "یک کتاب")

    def test_teh_marbuta_becomes_heh(self):
        self.assertEqual(normalize_persian_text("مدرسة"), "مدرسه")

    def test_tatweel_and_diacritics_are_removed(self):
        self.assertEqual(normalize_persian_text("ســلامٌ"), "سلام")

    def test_extra_whitespace_is_collapsed(self):
        self.assertEqual(normalize_persian_text("  سلام   دنیا \n"), "سلام دنیا")

    def test_space_before_punctuation_is_removed(self):
        self.assertEqual(normalize_persian_text("سلام ، دنیا !"), "سلام، دنیا!")

    def test_zwnj_is_preserved(self):
        self.assertEqual(normalize_persian_text("می‌خواهم"), "می‌خواهم")

    def test_empty_and_blank_text(self):
        self.assertEqual(normalize_persian_text(""), "")
        self.assertEqual(normalize_persian_text("   "), "")

    def test_non_string_raises_type_error(self):
        with self.assertRaises(TypeError):
            normalize_persian_text(None)


class DigitConversionTests(unittest.TestCase):
    def test_to_persian_digits(self):
        self.assertEqual(to_persian_digits("0912"), "۰۹۱۲")

    def test_to_english_digits_from_persian_and_arabic(self):
        self.assertEqual(to_english_digits("۰۹۱۲"), "0912")
        self.assertEqual(to_english_digits("٠٩١٢"), "0912")

    def test_non_digits_are_untouched(self):
        self.assertEqual(to_persian_digits("a1b"), "a۱b")


if __name__ == "__main__":
    unittest.main()
