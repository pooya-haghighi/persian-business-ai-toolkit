"""Money formatting for Iranian business text.

Amounts are handled as whole Toman integers. Floats are rejected on
purpose: money in a message to a customer must never come from a binary
floating-point value that can print as ``34900000.000001``.
"""

from __future__ import annotations

from .text import to_persian_digits


def format_toman(amount: int, *, persian_digits: bool = False) -> str:
    """Format a whole-Toman amount, e.g. ``34,900,000 تومان``.

    With ``persian_digits=True`` the result is ``۳۴٬۹۰۰٬۰۰۰ تومان``
    (Persian digits and the Persian thousands separator ٬).

    Raises:
        TypeError: for booleans, floats, strings or anything not ``int``.
        ValueError: for negative amounts.
    """
    if isinstance(amount, bool) or not isinstance(amount, int):
        raise TypeError(f"amount must be int, got {type(amount).__name__}")
    if amount < 0:
        raise ValueError("amount must not be negative")
    grouped = f"{amount:,}"
    if persian_digits:
        grouped = to_persian_digits(grouped).replace(",", "٬")
    return f"{grouped} تومان"
