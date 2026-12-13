// Arabic Game Text Fixer (C# / Unity) 1.0.0
// Copyright 2026 Huroof (https://huroofloc.com)
// Licensed under the Apache License, Version 2.0. See LICENSE and NOTICE.
//
// Drop this file anywhere in your Unity project's Assets folder, then:
//     myTmpText.text = HuroofArabic.Fix(arabicString);
// It joins Arabic letters (presentation forms) and orders each line for
// TextMeshPro and other renderers that draw left to right.
// Your TMP font asset must include U+FB50-U+FDFF and U+FE70-U+FEFF.
// Don't use it where text is already shaped (Unity UI Toolkit with complex
// script support, Godot 4, Unreal): the text would be reversed twice.
using System.Collections.Generic;
using System.Globalization;
using System.Text;

public static class HuroofArabic
{
    // letter -> isolated, final, initial, medial (0 = form does not exist)
    static readonly Dictionary<char, char[]> Forms = new Dictionary<char, char[]>
    {
        {'ء', new[]{'ﺀ','\0','\0','\0'}}, {'آ', new[]{'ﺁ','ﺂ','\0','\0'}},
        {'أ', new[]{'ﺃ','ﺄ','\0','\0'}}, {'ؤ', new[]{'ﺅ','ﺆ','\0','\0'}},
        {'إ', new[]{'ﺇ','ﺈ','\0','\0'}}, {'ئ', new[]{'ﺉ','ﺊ','ﺋ','ﺌ'}},
        {'ا', new[]{'ﺍ','ﺎ','\0','\0'}}, {'ب', new[]{'ﺏ','ﺐ','ﺑ','ﺒ'}},
        {'ة', new[]{'ﺓ','ﺔ','\0','\0'}}, {'ت', new[]{'ﺕ','ﺖ','ﺗ','ﺘ'}},
        {'ث', new[]{'ﺙ','ﺚ','ﺛ','ﺜ'}}, {'ج', new[]{'ﺝ','ﺞ','ﺟ','ﺠ'}},
        {'ح', new[]{'ﺡ','ﺢ','ﺣ','ﺤ'}}, {'خ', new[]{'ﺥ','ﺦ','ﺧ','ﺨ'}},
        {'د', new[]{'ﺩ','ﺪ','\0','\0'}}, {'ذ', new[]{'ﺫ','ﺬ','\0','\0'}},
        {'ر', new[]{'ﺭ','ﺮ','\0','\0'}}, {'ز', new[]{'ﺯ','ﺰ','\0','\0'}},
        {'س', new[]{'ﺱ','ﺲ','ﺳ','ﺴ'}}, {'ش', new[]{'ﺵ','ﺶ','ﺷ','ﺸ'}},
        {'ص', new[]{'ﺹ','ﺺ','ﺻ','ﺼ'}}, {'ض', new[]{'ﺽ','ﺾ','ﺿ','ﻀ'}},
        {'ط', new[]{'ﻁ','ﻂ','ﻃ','ﻄ'}}, {'ظ', new[]{'ﻅ','ﻆ','ﻇ','ﻈ'}},
        {'ع', new[]{'ﻉ','ﻊ','ﻋ','ﻌ'}}, {'غ', new[]{'ﻍ','ﻎ','ﻏ','ﻐ'}},
        {'ف', new[]{'ﻑ','ﻒ','ﻓ','ﻔ'}}, {'ق', new[]{'ﻕ','ﻖ','ﻗ','ﻘ'}},
        {'ك', new[]{'ﻙ','ﻚ','ﻛ','ﻜ'}}, {'ل', new[]{'ﻝ','ﻞ','ﻟ','ﻠ'}},
        {'م', new[]{'ﻡ','ﻢ','ﻣ','ﻤ'}}, {'ن', new[]{'ﻥ','ﻦ','ﻧ','ﻨ'}},
        {'ه', new[]{'ﻩ','ﻪ','ﻫ','ﻬ'}}, {'و', new[]{'ﻭ','ﻮ','\0','\0'}},
        {'ى', new[]{'ﻯ','ﻰ','\0','\0'}}, {'ي', new[]{'ﻱ','ﻲ','ﻳ','ﻴ'}},
        {'پ', new[]{'ﭖ','ﭗ','ﭘ','ﭙ'}}, {'چ', new[]{'ﭺ','ﭻ','ﭼ','ﭽ'}},
        {'ژ', new[]{'ﮊ','ﮋ','\0','\0'}}, {'ک', new[]{'ﮎ','ﮏ','ﮐ','ﮑ'}},
        {'گ', new[]{'ﮒ','ﮓ','ﮔ','ﮕ'}}, {'ی', new[]{'ﯼ','ﯽ','ﯾ','ﯿ'}},
    };
    static readonly Dictionary<char, char[]> LamAlef = new Dictionary<char, char[]>
    {
        {'آ', new[]{'ﻵ','ﻶ'}}, {'أ', new[]{'ﻷ','ﻸ'}},
        {'إ', new[]{'ﻹ','ﻺ'}}, {'ا', new[]{'ﻻ','ﻼ'}},
    };
    static readonly Dictionary<char, char> Mirror = new Dictionary<char, char>
    {
        {'(', ')'}, {')', '('}, {'[', ']'}, {']', '['}, {'{', '}'}, {'}', '{'}, {'<', '>'}, {'>', '<'}, {'«', '»'}, {'»', '«'},
    };
    const char Tatweel = 'ـ', Lam = 'ل';

    /// <summary>Join Arabic letters and reorder every line for left-to-right drawing.</summary>
    public static string Fix(string text, bool keepHarakat = true)
    {
        if (string.IsNullOrEmpty(text)) return text;
        var lines = text.Split('\n');
        for (int i = 0; i < lines.Length; i++) lines[i] = ReorderLine(Shape(lines[i], keepHarakat));
        return string.Join("\n", lines);
    }

    public static bool IsHarakah(char c) { return (c >= 'ً' && c <= 'ٟ') || c == 'ٰ' || (c >= 'ۖ' && c <= 'ۭ'); }
    static bool Joins(char c) { char[] f; return (Forms.TryGetValue(c, out f) && f[1] != '\0') || c == Tatweel; }
    static bool Dual(char c) { char[] f; return (Forms.TryGetValue(c, out f) && f[2] != '\0') || c == Tatweel; }
    static char Neighbor(string t, int i, int step)
    {
        int j = i + step;
        while (j >= 0 && j < t.Length && IsHarakah(t[j])) j += step;
        return (j >= 0 && j < t.Length) ? t[j] : '\0';
    }

    /// <summary>Replace Arabic letters with their contextual forms (still in reading order).</summary>
    public static string Shape(string t, bool keepHarakat = true)
    {
        var sb = new StringBuilder(t.Length);
        int i = 0, n = t.Length;
        while (i < n)
        {
            char c = t[i];
            if (IsHarakah(c)) { if (keepHarakat) sb.Append(c); i++; continue; }
            char[] f;
            bool known = Forms.TryGetValue(c, out f);
            if (!known && c != Tatweel) { sb.Append(c); i++; continue; }
            bool joinPrev = Dual(Neighbor(t, i, -1)) && Joins(c);
            char[] la;
            if (c == Lam && i + 1 < n && LamAlef.TryGetValue(t[i + 1], out la)) { sb.Append(joinPrev ? la[1] : la[0]); i += 2; continue; }
            if (c == Tatweel) { sb.Append(c); i++; continue; }
            bool joinNext = Dual(c) && Joins(Neighbor(t, i, 1));
            sb.Append(joinPrev && joinNext ? f[3] : joinPrev ? f[1] : joinNext ? f[2] : f[0]);
            i++;
        }
        return sb.ToString();
    }

    static bool IsArabicLetter(char c)
    {
        if ((c >= '٠' && c <= '٩') || (c >= '۰' && c <= '۹')) return false;
        return (c >= '؀' && c <= 'ۿ') || (c >= 'ݐ' && c <= 'ݿ') || (c >= 'ࢠ' && c <= 'ࣿ')
            || (c >= 'ﭐ' && c <= '﷿') || (c >= 'ﹰ' && c <= '﻿');
    }
    static char Kind(char c)
    {
        if (IsArabicLetter(c)) return 'R';
        var cat = CharUnicodeInfo.GetUnicodeCategory(c);
        bool letter = cat == UnicodeCategory.UppercaseLetter || cat == UnicodeCategory.LowercaseLetter || cat == UnicodeCategory.TitlecaseLetter
            || cat == UnicodeCategory.ModifierLetter || cat == UnicodeCategory.OtherLetter || cat == UnicodeCategory.DecimalDigitNumber;
        return letter ? 'L' : 'N';
    }

    /// <summary>Reorder one logical line (right-to-left paragraph) into left-to-right drawing order.</summary>
    public static string ReorderLine(string line)
    {
        bool rtl = false;
        foreach (char ch in line) if (IsArabicLetter(ch)) { rtl = true; break; }
        if (!rtl) return line;
        var cl = new List<string>();
        foreach (char ch in line)
        {
            if (cl.Count > 0 && IsHarakah(ch)) cl[cl.Count - 1] += ch; else cl.Add(ch.ToString());
        }
        var kinds = new char[cl.Count];
        for (int i = 0; i < cl.Count; i++) kinds[i] = Kind(cl[i][0]);
        var res = (char[])kinds.Clone();
        for (int i = 0; i < kinds.Length; i++)
        {
            if (kinds[i] != 'N') continue;
            char before = 'R', after = 'R';
            for (int j = i - 1; j >= 0; j--) if (kinds[j] != 'N') { before = kinds[j]; break; }
            for (int j = i + 1; j < kinds.Length; j++) if (kinds[j] != 'N') { after = kinds[j]; break; }
            res[i] = (before == 'L' && after == 'L') ? 'L' : 'R';
        }
        var runs = new List<KeyValuePair<char, List<string>>>();
        for (int i = 0; i < cl.Count; i++)
        {
            if (runs.Count > 0 && runs[runs.Count - 1].Key == res[i]) runs[runs.Count - 1].Value.Add(cl[i]);
            else runs.Add(new KeyValuePair<char, List<string>>(res[i], new List<string> { cl[i] }));
        }
        var sb = new StringBuilder(line.Length);
        for (int r = runs.Count - 1; r >= 0; r--)
        {
            var items = runs[r].Value;
            if (runs[r].Key == 'R')
            {
                for (int q = items.Count - 1; q >= 0; q--)
                    foreach (char ch in items[q]) { char m; sb.Append(Mirror.TryGetValue(ch, out m) ? m : ch); }
            }
            else foreach (var s in items) sb.Append(s);
        }
        return sb.ToString();
    }
}
