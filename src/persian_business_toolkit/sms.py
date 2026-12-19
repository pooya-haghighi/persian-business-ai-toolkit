"""Persian SMS templates with segment counting.

Two expensive mistakes in business SMS: sending a message with an unfilled
``{name}`` hole, and a template that quietly costs three segments instead
of one. Persian text is UCS-2, so one segment holds 70 characters and each
part of a longer message holds 67 — a single emoji or a long name can push
a message into the next segment.

``render_sms_template`` is strict: a missing value or an unused value
(usually a typo) raises instead of sending. ``sms_info`` tells you the
encoding and segment count before you pay for the send. The built-in
templates are plain text builders kept short on purpose, so a typical
message fits one UCS-2 segment; they send nothing.
"""

from __future__ import annotations

import re
from dataclasses import dataclass
from datetime import date
from typing import Mapping

from .jalali import JalaliDate, format_jalali
from .money import format_toman
from .text import normalize_persian_text

_PLACEHOLDER = re.compile(r"\{([A-Za-z_][A-Za-z0-9_]*)\}")

# GSM 03.38 basic character set (1 unit each) and extension set (2 units).
_GSM_BASIC = frozenset(
    "@£$¥èéùìòÇ\nØø\rÅåΔ_ΦΓΛΩΠΨΣΘΞÆæßÉ !\"#¤%&'()*+,-./"
    "0123456789:;<=>?¡ABCDEFGHIJKLMNOPQRSTUVWXYZÄÖÑÜ§"
    "¿abcdefghijklmnopqrstuvwxyzäöñüà"
)
_GSM_EXTENSION = frozenset("^{}\\[~]|€\f")


@dataclass(frozen=True)
class SmsInfo:
    """Encoding and segment math for one message text."""

    encoding: str  # "GSM-7" or "UCS-2"
    units: int  # GSM septets or UTF-16 code units actually used
    segments: int
    segment_capacity: int  # units per segment at this length
    remaining: int  # free units in the last segment


def sms_info(text: str) -> SmsInfo:
    """Return encoding, unit count and segment count for ``text``.

    GSM-7 text fits 160 units in one segment, 153 per part when longer.
    Anything else (including all Persian) is UCS-2: 70, then 67 per part.
    Empty text is 0 segments.
    """
    if not isinstance(text, str):
        raise TypeError(f"text must be str, got {type(text).__name__}")
    if all(ch in _GSM_BASIC or ch in _GSM_EXTENSION for ch in text):
        encoding = "GSM-7"
        units = sum(2 if ch in _GSM_EXTENSION else 1 for ch in text)
        single, multi = 160, 153
    else:
        encoding = "UCS-2"
        units = len(text.encode("utf-16-be")) // 2
        single, multi = 70, 67
    if units == 0:
        return SmsInfo(encoding, 0, 0, single, single)
    if units <= single:
        return SmsInfo(encoding, units, 1, single, single - units)
    segments = -(-units // multi)
    return SmsInfo(encoding, units, segments, multi, segments * multi - units)


def render_sms_template(
    template: str,
    values: Mapping[str, object] | None = None,
    **kwargs: object,
) -> str:
    """Fill ``{placeholder}`` holes in ``template`` — strictly.

    Every placeholder needs a value and every value must be used, so a typo
    like ``nmae=`` raises instead of sending a broken message. ``{{`` and
    ``}}`` produce literal braces. Values are converted with ``str()``;
    ``None`` is rejected because it is almost always a missing field.
    """
    if not isinstance(template, str):
        raise TypeError(f"template must be str, got {type(template).__name__}")
    supplied: dict[str, object] = dict(values or {})
    supplied.update(kwargs)

    # Park escaped braces, then any brace left over must be a placeholder.
    parked = template.replace("{{", "\x00").replace("}}", "\x01")
    names = _PLACEHOLDER.findall(parked)
    residue = _PLACEHOLDER.sub("", parked)
    if "{" in residue or "}" in residue:
        raise ValueError(f"malformed placeholder in template: {template!r}")
    missing = sorted(set(names) - supplied.keys())
    unused = sorted(supplied.keys() - set(names))
    if missing:
        raise ValueError(f"missing template values: {', '.join(missing)}")
    if unused:
        raise ValueError(f"unused template values (typo?): {', '.join(unused)}")
    for name in names:
        if supplied[name] is None:
            raise ValueError(f"template value {name!r} is None")

    rendered = _PLACEHOLDER.sub(lambda m: str(supplied[m.group(1)]), parked)
    return rendered.replace("\x00", "{").replace("\x01", "}")


def _clean(value: str, name: str) -> str:
    if not isinstance(value, str):
        raise TypeError(f"{name} must be str, got {type(value).__name__}")
    cleaned = normalize_persian_text(value)
    if not cleaned:
        raise ValueError(f"{name} must not be blank")
    return cleaned


def appointment_reminder(
    name: str, business: str, when: date | JalaliDate, time_text: str
) -> str:
    """Reminder text, e.g. for a class or clinic appointment (fake data)."""
    return render_sms_template(
        "{name} عزیز، یادآوری نوبت {business}: {day} ساعت {time}.",
        name=_clean(name, "name"),
        business=_clean(business, "business"),
        day=format_jalali(when),
        time=_clean(time_text, "time_text"),
    )


def payment_reminder(name: str, amount_toman: int, due: date | JalaliDate) -> str:
    """Payment-due text with the amount in Persian digits."""
    return render_sms_template(
        "{name} عزیز، مبلغ {amount} تا {day} سررسید است.",
        name=_clean(name, "name"),
        amount=format_toman(amount_toman, persian_digits=True),
        day=format_jalali(due),
    )


def registration_confirmation(
    name: str, course: str, start: date | JalaliDate
) -> str:
    """Registration confirmation text with the Jalali start date."""
    return render_sms_template(
        "{name} عزیز، ثبت‌نام «{course}» تأیید شد. شروع: {day}.",
        name=_clean(name, "name"),
        course=_clean(course, "course"),
        day=format_jalali(start),
    )
