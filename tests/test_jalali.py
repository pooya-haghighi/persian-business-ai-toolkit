import unittest
from datetime import date, timedelta

from persian_business_toolkit.jalali import (
    JalaliDate,
    format_jalali,
    gregorian_to_jalali,
    is_leap_jalali_year,
    jalali_month_days,
    jalali_to_gregorian,
)


class GregorianToJalaliTests(unittest.TestCase):
    def test_nowruz_1403(self):
        self.assertEqual(gregorian_to_jalali(date(2024, 3, 20)), JalaliDate(1403, 1, 1))

    def test_day_before_nowruz_is_esfand_29_in_non_leap_year(self):
        self.assertEqual(gregorian_to_jalali(date(2024, 3, 19)), JalaliDate(1402, 12, 29))

    def test_leap_year_esfand_has_30_days(self):
        self.assertEqual(gregorian_to_jalali(date(2025, 3, 20)), JalaliDate(1403, 12, 30))
        self.assertEqual(gregorian_to_jalali(date(2025, 3, 21)), JalaliDate(1404, 1, 1))

    def test_known_historical_date(self):
        self.assertEqual(gregorian_to_jalali(date(1979, 2, 11)), JalaliDate(1357, 11, 22))

    def test_millennium(self):
        self.assertEqual(gregorian_to_jalali(date(2000, 1, 1)), JalaliDate(1378, 10, 11))

    def test_non_date_raises_type_error(self):
        with self.assertRaises(TypeError):
            gregorian_to_jalali("2024-03-20")


class JalaliToGregorianTests(unittest.TestCase):
    def test_nowruz_1403(self):
        self.assertEqual(jalali_to_gregorian(1403, 1, 1), date(2024, 3, 20))

    def test_round_trip_over_a_leap_and_a_plain_year(self):
        start = date(2024, 1, 1)
        for offset in range(0, 731, 7):
            gregorian = start + timedelta(days=offset)
            jalali = gregorian_to_jalali(gregorian)
            self.assertEqual(jalali.to_gregorian(), gregorian)

    def test_esfand_30_rejected_in_non_leap_year(self):
        with self.assertRaises(ValueError):
            JalaliDate(1402, 12, 30)

    def test_invalid_month_and_day_rejected(self):
        for args in [(1403, 13, 1), (1403, 0, 1), (1403, 1, 0), (1403, 7, 31)]:
            with self.assertRaises(ValueError):
                JalaliDate(*args)

    def test_bool_is_not_a_year(self):
        with self.assertRaises(TypeError):
            JalaliDate(True, 1, 1)


class LeapAndMonthTests(unittest.TestCase):
    def test_leap_years(self):
        self.assertTrue(is_leap_jalali_year(1403))
        self.assertFalse(is_leap_jalali_year(1402))
        self.assertFalse(is_leap_jalali_year(1404))

    def test_month_lengths(self):
        self.assertEqual(jalali_month_days(1403, 1), 31)
        self.assertEqual(jalali_month_days(1403, 6), 31)
        self.assertEqual(jalali_month_days(1403, 7), 30)
        self.assertEqual(jalali_month_days(1403, 11), 30)
        self.assertEqual(jalali_month_days(1403, 12), 30)  # leap Esfand
        self.assertEqual(jalali_month_days(1402, 12), 29)


class FormatTests(unittest.TestCase):
    def test_format_fa_with_persian_digits(self):
        self.assertEqual(format_jalali(date(2024, 3, 20)), "۱ فروردین ۱۴۰۳")

    def test_format_fa_with_english_digits(self):
        self.assertEqual(
            format_jalali(JalaliDate(1403, 9, 28), persian_digits=False),
            "28 آذر 1403",
        )

    def test_iso_like_str(self):
        self.assertEqual(str(JalaliDate(1403, 1, 5)), "1403-01-05")


if __name__ == "__main__":
    unittest.main()
