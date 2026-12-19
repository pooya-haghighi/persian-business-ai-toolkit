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
- **Jalali dates** — Gregorian ⇄ Jalali conversion with correct leap years
  (Esfand 1403 has 30 days, Esfand 1402 does not) and Persian display such
  as «۱ فروردین ۱۴۰۳».
- **SMS templates + segment counting** — a `{name}` template with a missing
  or unused value raises instead of sending a broken message. You know the
  segment count before paying: Persian text is UCS-2, so 70 characters in
  the first segment and 67 per part after that. Three ready templates
  (appointment reminder, payment due, registration confirmation) are kept
  short so a typical message fits one segment.

## Run the demo

```bash
PYTHONPATH=src python3 examples/demo.py
```

```python
from datetime import date

from persian_business_toolkit import (
    format_jalali,
    format_toman,
    normalize_iran_mobile,
    normalize_persian_text,
    payment_reminder,
    sms_info,
)

normalize_persian_text("  يك  مشتري جديد ، خوش آمديد ! ")
# "یک مشتری جدید، خوش آمدید!"

normalize_iran_mobile("+989123456789")   # "09123456789"  (fake example)
normalize_iran_mobile("۰۹۱۲ ۳۴۵ ۶۷۸۹")  # "09123456789"

format_toman(34900000)                    # "34,900,000 تومان"
format_toman(34900000, persian_digits=True)  # "۳۴٬۹۰۰٬۰۰۰ تومان"

format_jalali(date(2024, 3, 20))          # "۱ فروردین ۱۴۰۳"

msg = payment_reminder("علی رضایی", 490000, date(2024, 3, 20))  # fake name
sms_info(msg).segments                    # 1 — cost known before sending
```

## Tests

```bash
PYTHONPATH=src python3 -m unittest discover -s tests -v
```

## Honest limits

- Version 0.2. The Jalali calendar is arithmetic and matches the official
  Iranian calendar for present-day dates; in far-future years it can differ
  by a day from the astronomical calendar. Dates only — no time or timezone.
- SMS templates only build text; nothing is sent. Segment counting follows
  the GSM/UCS-2 standard; a specific SMS panel may add its own rules.
- Mobile validation checks the shape of the number only. It does not know
  whether a number is active or who owns it, and it makes no lookup.
- Money is whole Toman only; Rial, decimals and negatives are rejected on
  purpose.
- Normalization does not fix spelling and does not guess missing ZWNJ.

## License

MIT — see [LICENSE](LICENSE).
