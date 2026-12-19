"""Persian text normalization helpers.

Businesses in Iran receive text typed on Arabic keyboards, pasted from
messengers, or copied from PDFs. The same word can arrive with Arabic
ي/ك, stretched with tatweel, or carrying vowel marks. Normalizing first
makes search, deduplication and templating behave predictably.
"""

from __future__ import annotations

import re
import unicodedata

# Arabic-script variants that Persian text should not keep.
_CHAR_MAP = {
    "\u064a": "\u06cc",  # ي -> ی
    "\u0643": "\u06a9",  # ك -> ک
    "\u0629": "\u0647",  # ة -> ه
    "\u0624": "\u0648",  # ؤ -> و
    "\u0625": "\u0627",  # إ -> ا
    "\u0623": "\u0627",  # أ -> ا
    "\u0671": "\u0627",  # ٱ -> ا
    "\u0640": "",  # tatweel (kashida) is decoration, not content
}

# Arabic vowel marks / tanwin: U+064B..U+0652 and superscript alef U+0670.
_DIACRITICS = re.compile(r"[\u064b-\u0652\u0670]")

_PERSIAN_DIGITS = "۰۱۲۳۴۵۶۷۸۹"
_ARABIC_DIGITS = "٠١٢٣٤٥٦٧٨٩"
_TO_PERSIAN = str.maketrans("0123456789", _PERSIAN_DIGITS)
_TO_ENGLISH = str.maketrans(_PERSIAN_DIGITS + _ARABIC_DIGITS, "0123456789" * 2)

_SPACE_BEFORE_PUNCT = re.compile(r"\s+([،؛؟.!:»])")
_WHITESPACE = re.compile(r"\s+")


def _require_str(value: object, name: str = "text") -> str:
    if not isinstance(value, str):
        raise TypeError(f"{name} must be str, got {type(value).__name__}")
    return value


def normalize_persian_text(text: str) -> str:
    """Return a clean Persian form of ``text``.

    - Arabic ي/ك/ة and friends become their Persian equivalents.
    - Tatweel and vowel marks are removed.
    - Runs of whitespace collapse to one space; the ends are trimmed.
    - A space before Persian punctuation (، ؛ ؟) is removed.
    - Zero-width non-joiner (نیم‌فاصله) is preserved on purpose: it is
      meaningful in Persian orthography.
    """
    _require_str(text)
    text = unicodedata.normalize("NFC", text)
    text = "".join(_CHAR_MAP.get(ch, ch) for ch in text)
    text = _DIACRITICS.sub("", text)
    text = _SPACE_BEFORE_PUNCT.sub(r"\1", text)
    text = _WHITESPACE.sub(" ", text)
    return text.strip()


def to_persian_digits(text: str) -> str:
    """Convert ASCII digits in ``text`` to Persian digits (۰۱۲۳…)."""
    return _require_str(text).translate(_TO_PERSIAN)


def to_english_digits(text: str) -> str:
    """Convert Persian and Arabic-Indic digits in ``text`` to ASCII digits."""
    return _require_str(text).translate(_TO_ENGLISH)
