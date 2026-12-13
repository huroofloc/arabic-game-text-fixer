# Copyright 2026 Huroof (https://huroofloc.com)
# Licensed under the Apache License, Version 2.0. See LICENSE and NOTICE.
"""Arabic letter shaping: pick the right contextual form of each letter.

Game engines that draw one glyph per character (TextMeshPro without a plugin,
GameMaker, older engines) show Arabic letters in their isolated form. This
module converts logical Arabic text to Unicode presentation forms
(U+FB50-U+FDFF, U+FE70-U+FEFF) so the letters join when drawn one by one.
"""

# letter: (isolated, final, initial, medial); None = form does not exist
FORMS = {
    "ء": ("ﺀ", None, None, None),          # ء
    "آ": ("ﺁ", "ﺂ", None, None),      # آ
    "أ": ("ﺃ", "ﺄ", None, None),      # أ
    "ؤ": ("ﺅ", "ﺆ", None, None),      # ؤ
    "إ": ("ﺇ", "ﺈ", None, None),      # إ
    "ئ": ("ﺉ", "ﺊ", "ﺋ", "ﺌ"),  # ئ
    "ا": ("ﺍ", "ﺎ", None, None),      # ا
    "ب": ("ﺏ", "ﺐ", "ﺑ", "ﺒ"),  # ب
    "ة": ("ﺓ", "ﺔ", None, None),      # ة
    "ت": ("ﺕ", "ﺖ", "ﺗ", "ﺘ"),  # ت
    "ث": ("ﺙ", "ﺚ", "ﺛ", "ﺜ"),  # ث
    "ج": ("ﺝ", "ﺞ", "ﺟ", "ﺠ"),  # ج
    "ح": ("ﺡ", "ﺢ", "ﺣ", "ﺤ"),  # ح
    "خ": ("ﺥ", "ﺦ", "ﺧ", "ﺨ"),  # خ
    "د": ("ﺩ", "ﺪ", None, None),      # د
    "ذ": ("ﺫ", "ﺬ", None, None),      # ذ
    "ر": ("ﺭ", "ﺮ", None, None),      # ر
    "ز": ("ﺯ", "ﺰ", None, None),      # ز
    "س": ("ﺱ", "ﺲ", "ﺳ", "ﺴ"),  # س
    "ش": ("ﺵ", "ﺶ", "ﺷ", "ﺸ"),  # ش
    "ص": ("ﺹ", "ﺺ", "ﺻ", "ﺼ"),  # ص
    "ض": ("ﺽ", "ﺾ", "ﺿ", "ﻀ"),  # ض
    "ط": ("ﻁ", "ﻂ", "ﻃ", "ﻄ"),  # ط
    "ظ": ("ﻅ", "ﻆ", "ﻇ", "ﻈ"),  # ظ
    "ع": ("ﻉ", "ﻊ", "ﻋ", "ﻌ"),  # ع
    "غ": ("ﻍ", "ﻎ", "ﻏ", "ﻐ"),  # غ
    "ف": ("ﻑ", "ﻒ", "ﻓ", "ﻔ"),  # ف
    "ق": ("ﻕ", "ﻖ", "ﻗ", "ﻘ"),  # ق
    "ك": ("ﻙ", "ﻚ", "ﻛ", "ﻜ"),  # ك
    "ل": ("ﻝ", "ﻞ", "ﻟ", "ﻠ"),  # ل
    "م": ("ﻡ", "ﻢ", "ﻣ", "ﻤ"),  # م
    "ن": ("ﻥ", "ﻦ", "ﻧ", "ﻨ"),  # ن
    "ه": ("ﻩ", "ﻪ", "ﻫ", "ﻬ"),  # ه
    "و": ("ﻭ", "ﻮ", None, None),      # و
    "ى": ("ﻯ", "ﻰ", None, None),      # ى
    "ي": ("ﻱ", "ﻲ", "ﻳ", "ﻴ"),  # ي
    # letters used in Persian / Urdu loanwords
    "پ": ("ﭖ", "ﭗ", "ﭘ", "ﭙ"),  # پ
    "چ": ("ﭺ", "ﭻ", "ﭼ", "ﭽ"),  # چ
    "ژ": ("ﮊ", "ﮋ", None, None),      # ژ
    "ک": ("ﮎ", "ﮏ", "ﮐ", "ﮑ"),  # ک
    "گ": ("ﮒ", "ﮓ", "ﮔ", "ﮕ"),  # گ
    "ی": ("ﯼ", "ﯽ", "ﯾ", "ﯿ"),  # ی
}

TATWEEL = "ـ"
LAM = "ل"
# alef variant after lam: (isolated ligature, final ligature)
LAM_ALEF = {
    "آ": ("ﻵ", "ﻶ"),
    "أ": ("ﻷ", "ﻸ"),
    "إ": ("ﻹ", "ﻺ"),
    "ا": ("ﻻ", "ﻼ"),
}


def is_harakah(ch):
    """Short vowels and other marks that sit on a letter and don't affect joining."""
    o = ord(ch)
    return 0x064B <= o <= 0x065F or o == 0x0670 or 0x06D6 <= o <= 0x06ED


def _joins(ch):
    return ch in FORMS and FORMS[ch][1] is not None or ch == TATWEEL


def _dual(ch):
    return ch in FORMS and FORMS[ch][2] is not None or ch == TATWEEL


def _neighbor(text, i, step):
    """Nearest non-mark character before (step=-1) or after (step=1) index i."""
    j = i + step
    while 0 <= j < len(text) and is_harakah(text[j]):
        j += step
    return text[j] if 0 <= j < len(text) else ""


def shape(text, keep_harakat=True):
    """Return text with Arabic letters replaced by their contextual presentation forms.

    The result is still in logical (reading) order. Use ``fix`` to also reorder
    it for engines that draw left to right.
    """
    out = []
    i, n = 0, len(text)
    while i < n:
        ch = text[i]
        if is_harakah(ch):
            if keep_harakat:
                out.append(ch)
            i += 1
            continue
        if ch not in FORMS and ch != TATWEEL:
            out.append(ch)
            i += 1
            continue
        prev = _neighbor(text, i, -1)
        join_prev = _dual(prev) and _joins(ch)
        # lam + alef -> one ligature
        if ch == LAM and i + 1 < n and text[i + 1] in LAM_ALEF:
            iso, fin = LAM_ALEF[text[i + 1]]
            out.append(fin if join_prev else iso)
            i += 2
            continue
        if ch == TATWEEL:
            out.append(ch)
            i += 1
            continue
        nxt = _neighbor(text, i, 1)
        join_next = _dual(ch) and _joins(nxt)
        iso, fin, ini, med = FORMS[ch]
        if join_prev and join_next:
            out.append(med)
        elif join_prev:
            out.append(fin)
        elif join_next:
            out.append(ini)
        else:
            out.append(iso)
        i += 1
    return "".join(out)
