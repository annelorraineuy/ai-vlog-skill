#!/usr/bin/env python3
"""Check text/doodle overlay PNGs (1080x1920, transparent background) against
the safe area that Reels, TikTok and Shorts leave free of buttons and captions.

    python3 scripts/safe_area.py overlay1.png overlay2.png ...

Reads each overlay's visible pixels (not a guess by eye) and reports any that
spill outside: top 220 px, bottom 480 px (below y 1440), and the right-hand
button column (x over 930 between y 800 and 1500).
"""
from __future__ import annotations

import sys


def check(path: str) -> list[str]:
    from PIL import Image
    im = Image.open(path).convert("RGBA")
    W, H = im.size
    sx, sy = W / 1080, H / 1920
    alpha = im.getchannel("A").point(lambda v: 255 if v > 40 else 0)
    box = alpha.getbbox()
    if not box:
        return []
    x0, y0, x1, y1 = box
    problems = []
    if y0 < 220 * sy:
        problems.append(f"starts at y {y0 / sy:.0f}, above the top limit 220")
    if y1 > 1440 * sy:
        problems.append(f"ends at y {y1 / sy:.0f}, below the bottom limit 1440")
    if x0 < 40 * sx or x1 > 1040 * sx:
        problems.append("touches the left or right edge")
    col = alpha.crop((int(930 * sx), int(800 * sy), W, int(1500 * sy))).getbbox()
    if col:
        problems.append("runs into the right-hand button column (x over 930, y 800 to 1500)")
    return problems


if __name__ == "__main__":
    bad = 0
    for p in sys.argv[1:]:
        issues = check(p)
        print(f"{'ok  ' if not issues else 'FIX '} {p}" + ("" if not issues else ": " + "; ".join(issues)))
        bad += bool(issues)
    sys.exit(1 if bad else 0)
