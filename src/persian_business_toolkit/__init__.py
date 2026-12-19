"""Persian Business Toolkit.

Small, dependency-free helpers for Iranian business software:
Persian text normalization, Iranian mobile numbers, Toman formatting,
Jalali dates, and SMS templates with segment counting.
"""

from .jalali import (
    JalaliDate,
    format_jalali,
    gregorian_to_jalali,
    is_leap_jalali_year,
    jalali_month_days,
    jalali_to_gregorian,
)
from .money import format_toman
from .phone import is_valid_iran_mobile, normalize_iran_mobile
from .sms import (
    SmsInfo,
    appointment_reminder,
    payment_reminder,
    registration_confirmation,
    render_sms_template,
    sms_info,
)
from .text import normalize_persian_text, to_english_digits, to_persian_digits

__version__ = "0.2.0"

__all__ = [
    "JalaliDate",
    "SmsInfo",
    "appointment_reminder",
    "format_jalali",
    "format_toman",
    "gregorian_to_jalali",
    "is_leap_jalali_year",
    "is_valid_iran_mobile",
    "jalali_month_days",
    "jalali_to_gregorian",
    "normalize_iran_mobile",
    "normalize_persian_text",
    "payment_reminder",
    "registration_confirmation",
    "render_sms_template",
    "sms_info",
    "to_english_digits",
    "to_persian_digits",
]
