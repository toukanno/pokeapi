import unittest

from data.markup import scrub_str


class MarkupTests(unittest.TestCase):
    def test_plain_text(self):
        for value in ("", "わざ", "100%", "[incomplete]{"):
            with self.subTest(value=value):
                self.assertEqual(scrub_str(value), value)

    def test_explicit_label(self):
        self.assertEqual(scrub_str("[HP]{mechanic:hit-points}"), "HP")

    def test_fallback_label(self):
        self.assertEqual(scrub_str("[]{no-label}"), "no label")

    def test_multiple_replacements(self):
        text = "[]{move:dragon-tail} → [体力]{mechanic:hp}"
        self.assertEqual(scrub_str(text), "dragon tail → 体力")
