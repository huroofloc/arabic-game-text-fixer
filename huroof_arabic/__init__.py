# Copyright 2026 Huroof (https://huroofloc.com)
# Licensed under the Apache License, Version 2.0. See LICENSE and NOTICE.
"""Fix Arabic text for game engines that show it broken.

    >>> from huroof_arabic import fix
    >>> fix("حروف")   # letters joined and ordered for left-to-right drawing
    'ﻑﻭﺮﺣ'

Made by Huroof, Arabic localization for games and apps: https://huroofloc.com
"""
import textwrap

from .bidi import has_rtl, reorder_line
from .shaping import shape

__all__ = ["fix", "shape", "reorder_line", "wrap", "has_rtl"]
__version__ = "1.0.0"


def fix(text, keep_harakat=True):
    """Shape Arabic letters and reorder every line for left-to-right drawing.

    Each line (split on ``\\n``) is reordered on its own, so wrap your text
    first (see ``wrap``) and fix it afterwards.
    """
    return "\n".join(reorder_line(shape(line, keep_harakat)) for line in text.split("\n"))


def wrap(text, width):
    """Wrap logical text to at most ``width`` characters per line, on spaces.

    Wrap first, then call ``fix``: reversing first would put the lines in the
    wrong order.
    """
    return "\n".join("\n".join(textwrap.wrap(p, width) or [""]) for p in text.split("\n"))
