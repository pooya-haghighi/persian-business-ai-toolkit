"""Iranian mobile number validation and normalization.

Customers write their number as ``0912…``, ``+98 912…``, ``0098…`` or with
Persian digits. A business system should store exactly one canonical form
(``09xxxxxxxxx``) so the same customer is never duplicated.
"""

from __future__ import annotations

import re

from .text import to_english_digits

_SEPARATORS = re.compile(r"[\s\-()]+")
_MOBILE = re.compile(r"^09\d{9}$")


def normalize_iran_mobile(value: str) -> str:
    """Return the canonical ``09xxxxxxxxx`` form of an Iranian mobile.

    Accepts local (``0912…``), ``+98…``, ``0098…`` and bare ``98…`` forms,
    Persian/Arabic digits, and spaces or dashes as separators.

    Raises:
        TypeError: if ``value`` is not a string.
        ValueError: if it is not a valid Iranian mobile number
            (landlines are rejected, never silently rewritten).
    """
    if not isinstance(value, str):
        raise TypeError(f"value must be str, got {type(value).__name__}")
    digits = _SEPARATORS.sub("", to_english_digits(value.strip()))
    if digits.startswith("+98"):
        digits = "0" + digits[3:]
    elif digits.startswith("0098"):
        digits = "0" + digits[4:]
    elif digits.startswith("98") and len(digits) == 12:
        digits = "0" + digits[2:]
    if not _MOBILE.match(digits):
        raise ValueError(f"not a valid Iranian mobile number: {value!r}")
    return digits


def is_valid_iran_mobile(value: object) -> bool:
    """Return True when ``value`` is a valid Iranian mobile. Never raises."""
    try:
        normalize_iran_mobile(value)  # type: ignore[arg-type]
    except (TypeError, ValueError):
        return False
    return True
