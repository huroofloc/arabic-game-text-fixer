# Copyright 2026 Huroof (https://huroofloc.com)
# Licensed under the Apache License, Version 2.0. See LICENSE and NOTICE.
"""Command line: python -m huroof_arabic [--wrap N] [--no-harakat] [IN] [OUT]

Reads UTF-8 text (a file or standard input) and writes the fixed text.
"""
import argparse
import sys

from . import fix, wrap


def main(argv=None):
    p = argparse.ArgumentParser(prog="huroof_arabic",
                                description="Join Arabic letters and order them for game engines that draw left to right.")
    p.add_argument("input", nargs="?", help="UTF-8 text file (default: standard input)")
    p.add_argument("output", nargs="?", help="output file (default: standard output)")
    p.add_argument("--wrap", type=int, default=0, metavar="N", help="wrap lines to N characters before fixing")
    p.add_argument("--no-harakat", action="store_true", help="remove short vowel marks")
    a = p.parse_args(argv)
    text = open(a.input, encoding="utf-8-sig").read() if a.input else sys.stdin.read()
    if a.wrap:
        text = wrap(text, a.wrap)
    result = fix(text, keep_harakat=not a.no_harakat)
    if a.output:
        open(a.output, "w", encoding="utf-8", newline="").write(result)
    else:
        sys.stdout.reconfigure(encoding="utf-8")
        sys.stdout.write(result)


if __name__ == "__main__":
    main()
