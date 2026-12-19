"""Jalali (Persian) calendar conversion, dependency-free.

Iranian business software stores Gregorian dates but shows Jalali ones:
appointment reminders, payment deadlines, course start dates. This module
converts both ways with the arithmetic Persian calendar (the break-year
table that pins leap years), validates Jalali dates, and formats them with
Persian month names.

Supported range is the table's range (Jalali years -61 to 3177), far beyond
any business use. The arithmetic calendar can differ by a day from the
astronomical calendar in rare far-future years; for present-day dates it
matches the official Iranian calendar.
"""

from __future__ import annotations

from dataclasses import dataclass
from datetime import date, datetime

from .text import to_persian_digits

MONTH_NAMES_FA = (
    "فروردین", "اردیبهشت", "خرداد", "تیر", "مرداد", "شهریور",
    "مهر", "آبان", "آذر", "دی", "بهمن", "اسفند",
)

# Jalali years where the 33-year leap cycle breaks; the standard table for
# the arithmetic Persian calendar.
_BREAKS = (
    -61, 9, 38, 199, 426, 686, 756, 818, 1111, 1181, 1210, 1635, 2060,
    2097, 2192, 2262, 2324, 2394, 2456, 3178,
)


def _div(a: int, b: int) -> int:
    """Integer division truncated toward zero (calendar math needs this)."""
    q = abs(a) // abs(b)
    return -q if (a < 0) != (b < 0) else q


def _mod(a: int, b: int) -> int:
    return a - _div(a, b) * b


def _jalali_year_info(jy: int) -> tuple[int, int]:
    """Return ``(years_since_leap, march_day)`` for Jalali year ``jy``.

    ``years_since_leap == 0`` means ``jy`` itself is a leap year;
    ``march_day`` is the March day in Gregorian year ``jy + 621`` on which
    1 Farvardin falls.
    """
    if jy < _BREAKS[0] or jy >= _BREAKS[-1]:
        raise ValueError(f"Jalali year out of supported range: {jy}")
    gy = jy + 621
    leap_j = -14
    jp = _BREAKS[0]
    jump = 0
    for jm in _BREAKS[1:]:
        jump = jm - jp
        if jy < jm:
            break
        leap_j += _div(jump, 33) * 8 + _div(_mod(jump, 33), 4)
        jp = jm
    n = jy - jp
    leap_j += _div(n, 33) * 8 + _div(_mod(n, 33) + 3, 4)
    if _mod(jump, 33) == 4 and jump - n == 4:
        leap_j += 1
    leap_g = _div(gy, 4) - _div((_div(gy, 100) + 1) * 3, 4) - 150
    march = 20 + leap_j - leap_g
    if jump - n < 6:
        n = n - jump + _div(jump + 4, 33) * 33
    leap = _mod(_mod(n + 1, 33) - 1, 4)
    if leap == -1:
        leap = 4
    return leap, march


def _gregorian_to_jdn(gy: int, gm: int, gd: int) -> int:
    """Julian day number for a Gregorian date."""
    d = (
        _div((gy + _div(gm - 8, 6) + 100100) * 1461, 4)
        + _div(153 * _mod(gm + 9, 12) + 2, 5)
        + gd
        - 34840408
    )
    return d - _div(_div(gy + 100100 + _div(gm - 8, 6), 100) * 3, 4) + 752


def _jdn_to_gregorian(jdn: int) -> tuple[int, int, int]:
    j = 4 * jdn + 139361631
    j += _div(_div(4 * jdn + 183187720, 146097) * 3, 4) * 4 - 3908
    i = _div(_mod(j, 1461), 4) * 5 + 308
    gd = _div(_mod(i, 153), 5) + 1
    gm = _mod(_div(i, 153), 12) + 1
    gy = _div(j, 1461) - 100100 + _div(8 - gm, 6)
    return gy, gm, gd


def _jalali_to_jdn(jy: int, jm: int, jd: int) -> int:
    _, march = _jalali_year_info(jy)
    return (
        _gregorian_to_jdn(jy + 621, 3, march)
        + (jm - 1) * 31
        - _div(jm, 7) * (jm - 7)
        + jd
        - 1
    )


def _jdn_to_jalali(jdn: int) -> tuple[int, int, int]:
    gy = _jdn_to_gregorian(jdn)[0]
    jy = gy - 621
    leap, march = _jalali_year_info(jy)
    jdn_1f = _gregorian_to_jdn(gy, 3, march)
    k = jdn - jdn_1f
    if k >= 0:
        if k <= 185:  # first six months, 31 days each
            return jy, 1 + _div(k, 31), _mod(k, 31) + 1
        k -= 186
    else:
        jy -= 1
        k += 179
        if leap == 1:  # previous year was leap: Esfand had 30 days
            k += 1
    return jy, 7 + _div(k, 30), _mod(k, 30) + 1


def _require_int(value: object, name: str) -> int:
    if isinstance(value, bool) or not isinstance(value, int):
        raise TypeError(f"{name} must be int, got {type(value).__name__}")
    return value


def is_leap_jalali_year(year: int) -> bool:
    """Return True when Jalali ``year`` is a leap year (Esfand has 30 days)."""
    return _jalali_year_info(_require_int(year, "year"))[0] == 0


def jalali_month_days(year: int, month: int) -> int:
    """Return the number of days in Jalali ``month`` of ``year``."""
    _require_int(year, "year")
    _require_int(month, "month")
    if not 1 <= month <= 12:
        raise ValueError(f"month must be 1..12, got {month}")
    if month <= 6:
        return 31
    if month <= 11:
        return 30
    return 30 if is_leap_jalali_year(year) else 29


@dataclass(frozen=True)
class JalaliDate:
    """A validated Jalali date, e.g. ``JalaliDate(1403, 1, 1)``."""

    year: int
    month: int
    day: int

    def __post_init__(self) -> None:
        _require_int(self.year, "year")
        _require_int(self.month, "month")
        _require_int(self.day, "day")
        days = jalali_month_days(self.year, self.month)  # validates month
        if not 1 <= self.day <= days:
            raise ValueError(
                f"day must be 1..{days} for {self.year}-{self.month:02d}, "
                f"got {self.day}"
            )

    def to_gregorian(self) -> date:
        """Return the matching Gregorian ``datetime.date``."""
        gy, gm, gd = _jdn_to_gregorian(
            _jalali_to_jdn(self.year, self.month, self.day)
        )
        return date(gy, gm, gd)

    def format_fa(self, *, persian_digits: bool = True) -> str:
        """``"۱ فروردین ۱۴۰۳"`` (or with ASCII digits when asked)."""
        text = f"{self.day} {MONTH_NAMES_FA[self.month - 1]} {self.year}"
        return to_persian_digits(text) if persian_digits else text

    def __str__(self) -> str:
        return f"{self.year:04d}-{self.month:02d}-{self.day:02d}"


def gregorian_to_jalali(value: date) -> JalaliDate:
    """Convert a Gregorian ``datetime.date`` to a :class:`JalaliDate`."""
    if isinstance(value, datetime):
        value = value.date()
    if not isinstance(value, date):
        raise TypeError(f"value must be date, got {type(value).__name__}")
    jy, jm, jd = _jdn_to_jalali(_gregorian_to_jdn(value.year, value.month, value.day))
    return JalaliDate(jy, jm, jd)


def jalali_to_gregorian(year: int, month: int, day: int) -> date:
    """Convert a Jalali year/month/day to a Gregorian ``datetime.date``."""
    return JalaliDate(year, month, day).to_gregorian()


def format_jalali(
    value: date | JalaliDate, *, persian_digits: bool = True
) -> str:
    """Format a Gregorian or Jalali date as ``"۱ فروردین ۱۴۰۳"``."""
    jalali = value if isinstance(value, JalaliDate) else gregorian_to_jalali(value)
    return jalali.format_fa(persian_digits=persian_digits)
