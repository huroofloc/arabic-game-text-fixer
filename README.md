# Arabic Game Text Fixer

**Fix broken Arabic text in games: join the letters and put them in the right order, for engines that draw text left to right.**

By [Huroof](https://huroofloc.com), Arabic localization for games and apps.

![Before and after: Arabic text drawn by a basic left-to-right engine](docs/before-after.png)

If your game shows Arabic as separate letters (`ﺡ ﺭ ﻭ ﻑ` instead of `حروف`), backwards, or with numbers flipped (`21` instead of `12`), your engine draws one glyph per character from left to right. This small library converts Arabic text so it displays correctly in those engines:

- **Shaping:** each letter gets its correct joined form (initial, middle, final, isolated), including the lam-alef ligature (لا).
- **Right-to-left order:** each line is reordered for left-to-right drawing.
- **Numbers and English stay readable:** `المستوى 12` keeps `12`, `اضغط E للتفاعل` keeps the `E` in place, and `Steam Deck` stays in one piece.
- **Short vowel marks (harakat)** stay on their letter, or can be removed.
- **Brackets are mirrored** so `(مرحبا)` still opens and closes the right way.

**Try it online, no install:** [huroofloc.com/tools/arabic-text-fixer](https://huroofloc.com/tools/arabic-text-fixer/), with a live before/after preview. Your text never leaves the browser.

Available as:

| | File | Use it in |
|---|---|---|
| **Python** | `huroof_arabic/` | build scripts, localization pipelines, command line |
| **Unity C#** | [`unity/HuroofArabic.cs`](unity/HuroofArabic.cs) | Unity (TextMeshPro, UGUI), any .NET project |
| **JavaScript** | [`js/huroof-arabic.js`](js/huroof-arabic.js) | web games, Node, Phaser, Construct, RPG Maker MV/MZ plugins |

All three give identical results; the test vectors in `tests/vectors.json` are checked against every version. No dependencies.

## When do you need this?

| Engine / text system | Needs this? |
|---|---|
| Unity TextMeshPro without an Arabic plugin | Yes |
| GameMaker `draw_text` | Yes |
| Older or custom engines, bitmap fonts, pre-rendered text | Yes |
| RPG Maker MV/MZ message window | Usually yes |
| Godot 4, Unreal Engine (Slate/UMG), web browsers | **No.** They shape Arabic themselves. Use the original text, or it will be reversed twice. |

Not sure? Our free guide explains how to tell: [Why Arabic text looks broken in your game](https://huroofloc.com/guides/arabic-text-broken-in-game/).

## Usage

```python
from huroof_arabic import fix, wrap

fix("حروف")                 # joined and reordered for left-to-right drawing
fix("المستوى 12")           # the number stays 12
fix(wrap(long_text, 30))    # wrap FIRST, then fix, so the lines stay in order
fix("بَيت", keep_harakat=False)  # drop short vowel marks
```

Unity (drop `HuroofArabic.cs` into your Assets folder):

```csharp
myText.text = HuroofArabic.Fix(arabicString);   // TextMeshProUGUI, TextMeshPro or UI.Text
```

JavaScript:

```js
const { fix } = require("./huroof-arabic.js");   // or <script src="huroof-arabic.js"> → HuroofArabic.fix()
fix("اضغط E للتفاعل");
```

Command line (UTF-8 in, UTF-8 out):

```
python -m huroof_arabic strings_ar.txt strings_ar_fixed.txt
python -m huroof_arabic --wrap 40 dialogue_ar.txt dialogue_ar_fixed.txt
```

### Important

- **Fix the text right before display**, not in your source translation files. Keep the original Arabic for translators and for engines that shape text themselves.
- **Wrap first, then fix.** If you reverse first, a two-line sentence ends up with its lines swapped. `wrap()` counts characters; if your engine wraps by pixel width, split the lines with your engine's measurement and fix each line.
- **Your font must contain the Arabic presentation forms** (`U+FB50–U+FDFF` and `U+FE70–U+FEFF`), because that is what the fixed text uses. Free fonts that work for games: [Free Arabic fonts for games](https://huroofloc.com/guides/free-arabic-fonts-for-games/).
- In a TextMeshPro font asset, include those ranges in the character set (or use a dynamic font asset).

## Tests

```
python -m unittest discover -s tests
```

`tests/vectors.json` holds the expected output for a set of tricky strings (lam-alef, hamza, harakat, numbers, Latin words, brackets, Persian letters, tatweel). The JavaScript (`tests/js-test.html`) and C# versions are checked against the same vectors.

## Need the whole game in Arabic?

This tool fixes how Arabic is displayed. The translation itself, checking every screen in your build, and fitting text into your UI is what we do at **Huroof**. We offer a free 500-word sample from your own files.

- Website: [huroofloc.com](https://huroofloc.com)
- Free guides: [huroofloc.com/guides](https://huroofloc.com/guides/)
- Email: hello@huroofloc.com

---

## بالعربي

أداة مجانية من **[حروف](https://huroofloc.com/ar/)** تصلح مشكلة الحروف العربية المقطعة أو المعكوسة في الألعاب. تصل الحروف ببعضها وترتبها من اليمين لليسار، مع بقاء الأرقام والكلمات الإنجليزية في مكانها الصحيح. تفيدك في Unity (TextMeshPro بدون إضافة عربية) وGameMaker والمحركات التي ترسم النص حرفاً حرفاً من اليسار لليمين. أما Godot 4 وUnreal فيدعمان العربية بنفسهما ولا يحتاجان الأداة.

## License

Copyright 2026 Huroof (https://huroofloc.com).
Licensed under the [Apache License 2.0](LICENSE). If you redistribute this code, keep the [NOTICE](NOTICE) file and the copyright lines.
