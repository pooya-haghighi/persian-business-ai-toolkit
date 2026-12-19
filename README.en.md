# Persian Business Toolkit

[README فارسی](README.md)

Small, dependency-free helpers for Iranian business software — where a
customer types with an Arabic keyboard, sends their mobile number three
different ways, and expects money to read cleanly in a message.

## What it does

- **Persian text normalization** — Arabic ي/ك become Persian ی/ک, tatweel and
  vowel marks are removed, extra whitespace collapses, and the zero-width
  non-joiner (نیم‌فاصله) is preserved.
- **Iranian mobile numbers** — `0912…`, `+98…`, `0098…` and Persian-digit
  forms all normalize to one canonical `09xxxxxxxxx`, so a customer is never
  stored twice. Landlines are rejected, not silently rewritten.
- **Toman formatting** — `34900000` becomes `34,900,000 تومان`, or with
  Persian digits: `۳۴٬۹۰۰٬۰۰۰ تومان`.

## Run the demo

```bash
PYTHONPATH=src python3 examples/demo.py
```

```python
from persian_business_toolkit import (
    format_toman,
    normalize_iran_mobile,
    normalize_persian_text,
)

normalize_persian_text("  يك  مشتري جديد ، خوش آمديد ! ")
# "یک مشتری جدید، خوش آمدید!"

normalize_iran_mobile("+989123456789")   # "09123456789"  (fake example)
normalize_iran_mobile("۰۹۱۲ ۳۴۵ ۶۷۸۹")  # "09123456789"

format_toman(34900000)                    # "34,900,000 تومان"
format_toman(34900000, persian_digits=True)  # "۳۴٬۹۰۰٬۰۰۰ تومان"
```

## Tests

```bash
PYTHONPATH=src python3 -m unittest discover -s tests -v
```

## Honest limits

- This is version 0.1: Jalali dates and SMS templates are the next step, not
  included yet.
- Mobile validation checks the shape of the number only. It does not know
  whether a number is active or who owns it, and it makes no lookup.
- Money is whole Toman only; Rial, decimals and negatives are rejected on
  purpose.
- Normalization does not fix spelling and does not guess missing ZWNJ.

## License

MIT — see [LICENSE](LICENSE).
