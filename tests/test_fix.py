# Copyright 2026 Huroof (https://huroofloc.com)
# Licensed under the Apache License, Version 2.0.
import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from huroof_arabic import fix, shape, wrap  # noqa: E402


class ShapeTests(unittest.TestCase):
    def test_word(self):
        # ح initial, ر final, و isolated, ف isolated
        self.assertEqual(shape("حروف"), "ﺣﺮﻭﻑ")

    def test_medial(self):
        # ب initial, ي medial, ت final
        self.assertEqual(shape("بيت"), "ﺑﻴﺖ")

    def test_lam_alef(self):
        self.assertEqual(shape("لا"), "ﻻ")
        self.assertEqual(shape("سلام"), "ﺳﻼﻡ")

    def test_hamza_does_not_join(self):
        self.assertEqual(shape("سماء"), "ﺳﻤﺎﺀ")

    def test_harakat_are_transparent(self):
        # the fatha must not stop ب from joining ي
        self.assertEqual(shape("بَيت"), "ﺑَﻴﺖ")
        self.assertEqual(shape("بَيت", keep_harakat=False), "ﺑﻴﺖ")

    def test_latin_untouched(self):
        self.assertEqual(shape("Level 12"), "Level 12")


class FixTests(unittest.TestCase):
    def test_word_reversed(self):
        self.assertEqual(fix("حروف"), "ﻑﻭﺮﺣ")

    def test_number_keeps_order(self):
        out = fix("المستوى 12")
        self.assertTrue(out.startswith("12 "), out)

    def test_number_with_comma(self):
        out = fix("الذهب 3,450")
        self.assertTrue(out.startswith("3,450 "), out)

    def test_latin_word_in_middle(self):
        out = fix("اضغط E للتفاعل")
        self.assertIn(" E ", out)
        # Arabic part order: last word drawn first (leftmost)
        self.assertTrue(out.endswith(shape("اضغط")[::-1]), out)

    def test_two_latin_words_stay_together(self):
        out = fix("افتح Steam Deck الآن")
        self.assertIn("Steam Deck", out)

    def test_brackets_mirrored(self):
        out = fix("(حروف)")
        self.assertEqual(out[0], "(")
        self.assertEqual(out[-1], ")")

    def test_marks_stay_after_their_letter(self):
        out = fix("بَيت")
        i = out.index("َ")
        self.assertEqual(out[i - 1], "ﺑ")

    def test_lines_fixed_separately(self):
        out = fix("سطر أول\nسطر ثاني").split("\n")
        self.assertEqual(len(out), 2)
        self.assertEqual(out[0], fix("سطر أول"))

    def test_no_arabic_unchanged(self):
        self.assertEqual(fix("Hello, world 42"), "Hello, world 42")

    def test_wrap_then_fix(self):
        w = wrap("هذه جملة طويلة جدا تحتاج إلى سطرين", 18).split("\n")
        self.assertGreater(len(w), 1)
        self.assertTrue(all(len(x) <= 18 for x in w))


if __name__ == "__main__":
    unittest.main()
