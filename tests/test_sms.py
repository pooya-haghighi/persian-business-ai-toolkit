import unittest
from datetime import date

from persian_business_toolkit.sms import (
    appointment_reminder,
    payment_reminder,
    registration_confirmation,
    render_sms_template,
    sms_info,
)


class RenderTemplateTests(unittest.TestCase):
    def test_renders_named_placeholders(self):
        self.assertEqual(
            render_sms_template("{name} عزیز، نوبت شما {day} است.", name="سارا", day="شنبه"),
            "سارا عزیز، نوبت شما شنبه است.",
        )

    def test_accepts_a_mapping_and_numbers(self):
        self.assertEqual(
            render_sms_template("مبلغ: {amount}", {"amount": 490000}),
            "مبلغ: 490000",
        )

    def test_missing_value_raises_instead_of_sending_a_hole(self):
        with self.assertRaises(ValueError):
            render_sms_template("سلام {name}", {})

    def test_unused_value_raises_so_typos_surface(self):
        with self.assertRaises(ValueError):
            render_sms_template("سلام {name}", name="سارا", nmae="علی")

    def test_escaped_braces_are_literal(self):
        self.assertEqual(render_sms_template("{{name}} = {name}", name="سارا"), "{name} = سارا")

    def test_stray_brace_raises(self):
        with self.assertRaises(ValueError):
            render_sms_template("سلام {name", name="سارا")

    def test_none_value_raises(self):
        with self.assertRaises(ValueError):
            render_sms_template("سلام {name}", name=None)


class SmsInfoTests(unittest.TestCase):
    def test_short_english_is_one_gsm_segment(self):
        info = sms_info("Hello")
        self.assertEqual(info.encoding, "GSM-7")
        self.assertEqual(info.segments, 1)
        self.assertEqual(info.segment_capacity, 160)
        self.assertEqual(info.remaining, 155)

    def test_gsm_boundary_160_then_153_per_segment(self):
        self.assertEqual(sms_info("a" * 160).segments, 1)
        info = sms_info("a" * 161)
        self.assertEqual(info.segments, 2)
        self.assertEqual(info.segment_capacity, 153)
        self.assertEqual(info.remaining, 2 * 153 - 161)

    def test_gsm_extension_characters_count_double(self):
        self.assertEqual(sms_info("€" * 80).units, 160)
        self.assertEqual(sms_info("€" * 80).segments, 1)
        self.assertEqual(sms_info("€" * 81).segments, 2)

    def test_persian_is_ucs2_with_70_then_67(self):
        self.assertEqual(sms_info("س" * 70).encoding, "UCS-2")
        self.assertEqual(sms_info("س" * 70).segments, 1)
        info = sms_info("س" * 71)
        self.assertEqual(info.segments, 2)
        self.assertEqual(info.segment_capacity, 67)

    def test_emoji_counts_as_two_ucs2_units(self):
        self.assertEqual(sms_info("😀").units, 2)

    def test_empty_text_is_zero_segments(self):
        info = sms_info("")
        self.assertEqual(info.segments, 0)
        self.assertEqual(info.units, 0)


class BuiltInTemplateTests(unittest.TestCase):
    def test_appointment_reminder_uses_jalali_date(self):
        text = appointment_reminder("سارا محمدی", "آموزشگاه نمونه", date(2024, 3, 20), "۱۰:۰۰")
        self.assertIn("سارا محمدی", text)
        self.assertIn("۱ فروردین ۱۴۰۳", text)
        self.assertIn("۱۰:۰۰", text)

    def test_payment_reminder_formats_toman_in_persian_digits(self):
        text = payment_reminder("علی رضایی", 490000, date(2024, 3, 20))
        self.assertIn("۴۹۰٬۰۰۰ تومان", text)
        self.assertIn("۱ فروردین ۱۴۰۳", text)

    def test_registration_confirmation(self):
        text = registration_confirmation("مریم کریمی", "دورهٔ نمونه", date(2024, 3, 20))
        self.assertIn("مریم کریمی", text)
        self.assertIn("دورهٔ نمونه", text)

    def test_blank_name_is_rejected(self):
        with self.assertRaises(ValueError):
            appointment_reminder("  ", "آموزشگاه نمونه", date(2024, 3, 20), "۱۰:۰۰")

    def test_built_in_messages_fit_a_known_segment_count(self):
        text = payment_reminder("علی رضایی", 490000, date(2024, 3, 20))
        info = sms_info(text)
        self.assertEqual(info.encoding, "UCS-2")
        # Built-ins are kept short on purpose: a typical message is 1 segment.
        self.assertEqual(info.segments, 1)


if __name__ == "__main__":
    unittest.main()
