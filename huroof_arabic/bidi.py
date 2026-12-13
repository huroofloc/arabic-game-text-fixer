# Copyright 2026 Huroof (https://huroofloc.com)
# Licensed under the Apache License, Version 2.0. See LICENSE and NOTICE.
"""Reorder a right-to-left line for engines that only draw left to right.

This is a compact, display-only version of the Unicode bidirectional
algorithm for one line in a right-to-left paragraph: Arabic runs are
reversed, while numbers and Latin words keep their left-to-right order
(so "Level 12" stays 12, not 21).
"""
import unicodedata

from .shaping import is_harakah

MIRROR = {"(": ")", ")": "(", "[": "]", "]": "[", "{": "}", "}": "{", "<": ">", ">": "<", "«": "»", "»": "«"}


def _is_arabic_letter(ch):
    o = ord(ch)
    if 0x0660 <= o <= 0x0669 or 0x06F0 <= o <= 0x06F9:  # Arabic-Indic digits
        return False
    return (0x0600 <= o <= 0x06FF or 0x0750 <= o <= 0x077F or 0x08A0 <= o <= 0x08FF
            or 0xFB50 <= o <= 0xFDFF or 0xFE70 <= o <= 0xFEFF)


def _kind(ch):
    if _is_arabic_letter(ch):
        return "R"
    if ch.isdigit() or unicodedata.category(ch).startswith("L"):
        return "L"
    return "N"


def _clusters(text):
    """Split into base character + following marks, so marks stay on their letter."""
    out = []
    for ch in text:
        if out and is_harakah(ch):
            out[-1] += ch
        else:
            out.append(ch)
    return out


def has_rtl(text):
    return any(_is_arabic_letter(c) for c in text)


def reorder_line(line):
    """Return one logical line in visual left-to-right order (RTL paragraph)."""
    if not has_rtl(line):
        return line
    cl = _clusters(line)
    kinds = [_kind(c[0]) for c in cl]
    # neutrals between two left-to-right items stay left to right ("3,450", "Press E key")
    resolved = list(kinds)
    for i, k in enumerate(kinds):
        if k != "N":
            continue
        before = next((kinds[j] for j in range(i - 1, -1, -1) if kinds[j] != "N"), "R")
        after = next((kinds[j] for j in range(i + 1, len(kinds)) if kinds[j] != "N"), "R")
        resolved[i] = "L" if before == "L" and after == "L" else "R"
    # group into runs
    runs = []
    for c, k in zip(cl, resolved):
        if runs and runs[-1][0] == k:
            runs[-1][1].append(c)
        else:
            runs.append([k, [c]])
    out = []
    for k, items in reversed(runs):
        if k == "R":
            out.extend("".join(MIRROR.get(ch, ch) for ch in c) for c in reversed(items))
        else:
            out.extend(items)
    return "".join(out)
