"""Runnable demo. All names/numbers below are fake examples.

Run from the repository root:
    PYTHONPATH=src python3 examples/demo.py
"""

from persian_business_toolkit import (
    format_toman,
    is_valid_iran_mobile,
    normalize_iran_mobile,
    normalize_persian_text,
)

# A customer typed with an Arabic keyboard and extra spaces.
print(normalize_persian_text("  يك  مشتري جديد ، خوش آمديد ! "))
# -> یک مشتری جدید، خوش آمدید!

# The same fake customer wrote their number three different ways.
for raw in ("۰۹۱۲ ۳۴۵ ۶۷۸۹", "+989123456789", "0098-912-345-6789"):
    print(raw, "->", normalize_iran_mobile(raw))
# -> all three become 09123456789, so the customer is stored once.

print(is_valid_iran_mobile("03152407576"))  # landline -> False

print(format_toman(34900000))  # 34,900,000 تومان
print(format_toman(34900000, persian_digits=True))  # ۳۴٬۹۰۰٬۰۰۰ تومان
