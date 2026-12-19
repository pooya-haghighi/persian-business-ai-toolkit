"""Persian Business Toolkit.

Small, dependency-free helpers for Iranian business software:
Persian text normalization, Iranian mobile numbers, and Toman formatting.
"""

from .money import format_toman
from .phone import is_valid_iran_mobile, normalize_iran_mobile
from .text import normalize_persian_text, to_english_digits, to_persian_digits

__version__ = "0.1.0"

__all__ = [
    "format_toman",
    "is_valid_iran_mobile",
    "normalize_iran_mobile",
    "normalize_persian_text",
    "to_english_digits",
    "to_persian_digits",
]
