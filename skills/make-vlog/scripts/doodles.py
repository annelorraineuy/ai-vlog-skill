"""Hand-drawn doodles for make-vlog: stars, sparkles, hearts, arrows, a sun,
a paper plane, sound waves, dashes and handwritten words.

Each doodle is drawn with a slightly shaky hand. render(items, seed) gives one
1080x1920 transparent frame; build_reel.py draws three frames with different
seeds and cycles them at 8 per second, so the doodles gently "boil" like a
hand-drawn cartoon.

Item format (positions in a 1080x1920 frame):
  {"kind": "star",    "x": 820, "y": 520, "size": 46, "color": "yellow"}
  {"kind": "sparkle", "x": 300, "y": 400, "size": 30, "color": "white"}
  {"kind": "heart",   "x": 540, "y": 1200, "size": 40, "color": "pink"}
  {"kind": "arrow",   "x": 300, "y": 900, "to_x": 480, "to_y": 1050, "color": "white"}
  {"kind": "sun",     "x": 880, "y": 380, "size": 44}
  {"kind": "plane",   "x": 760, "y": 340, "size": 70}
  {"kind": "waves",   "x": 640, "y": 700, "side": "right", "color": "aqua"}
  {"kind": "word",    "text": "whoa!", "x": 540, "y": 420, "size": 120, "color": "yellow"}
"""
from __future__ import annotations

import math
import random

from PIL import Image, ImageDraw, ImageFilter

import reelkit

W, H = 1080, 1920
COLORS = {
    "yellow": (255, 214, 64, 255), "pink": (255, 120, 170, 255), "white": (255, 255, 255, 255),
    "coral": (255, 140, 100, 255), "aqua": (120, 230, 230, 255), "green": (150, 225, 120, 255),
}
OUTLINE = (60, 40, 30, 200)


def _c(name, default="white"):
    return COLORS.get(name or default, COLORS[default])


def _jit(p, j, r):
    return (p[0] + r.uniform(-j, j), p[1] + r.uniform(-j, j))


def _poly(d, pts, fill, w, r, j=2.5):
    d.polygon([_jit(p, j, r) for p in pts], fill=fill, outline=OUTLINE, width=max(3, w // 3))


def _stroke(d, pts, c, w, r, j=2.5):
    pts = [_jit(p, j, r) for p in pts]
    d.line(pts, fill=OUTLINE, width=w + 6, joint="curve")
    d.line(pts, fill=c, width=w, joint="curve")
    for p in (pts[0], pts[-1]):
        d.ellipse([p[0] - w / 2, p[1] - w / 2, p[0] + w / 2, p[1] + w / 2], fill=c)


def star(d, it, r):
    cx, cy, R = it["x"], it["y"], it.get("size", 46)
    pts = []
    for i in range(10):
        a = math.radians(it.get("rotate", 0) - 90 + i * 36 + r.uniform(-3, 3))
        rr = R if i % 2 == 0 else R * 0.45
        pts.append((cx + rr * math.cos(a), cy + rr * math.sin(a)))
    _poly(d, pts, _c(it.get("color"), "yellow"), 8, r)


def sparkle(d, it, r):
    cx, cy, R = it["x"], it["y"], it.get("size", 30)
    pts = []
    for i in range(8):
        a = math.radians(-90 + i * 45)
        rr = R if i % 2 == 0 else R * 0.22
        pts.append((cx + rr * math.cos(a), cy + rr * math.sin(a)))
    _poly(d, pts, _c(it.get("color")), 6, r)


def heart(d, it, r):
    cx, cy, s = it["x"], it["y"], it.get("size", 40)
    pts = []
    for k in range(40):
        t = 2 * math.pi * k / 40
        x = 16 * math.sin(t) ** 3
        y = 13 * math.cos(t) - 5 * math.cos(2 * t) - 2 * math.cos(3 * t) - math.cos(4 * t)
        pts.append((cx + x * s / 16, cy - y * s / 16))
    _poly(d, pts, _c(it.get("color"), "pink"), 6, r, 1.5)


def arrow(d, it, r):
    x0, y0, x1, y1 = it["x"], it["y"], it["to_x"], it["to_y"]
    c = _c(it.get("color"))
    bend = it.get("bend", 60)
    mx, my = (x0 + x1) / 2, (y0 + y1) / 2
    nx, ny = -(y1 - y0), (x1 - x0)
    L = math.hypot(nx, ny) or 1
    cx, cy = mx + nx / L * bend, my + ny / L * bend
    pts = [((1 - t) ** 2 * x0 + 2 * (1 - t) * t * cx + t * t * x1,
            (1 - t) ** 2 * y0 + 2 * (1 - t) * t * cy + t * t * y1) for t in [i / 20 for i in range(21)]]
    _stroke(d, pts, c, 10, r)
    a = math.atan2(y1 - pts[-3][1], x1 - pts[-3][0])
    for s in (-1, 1):
        b = a + math.pi + s * 0.5
        _stroke(d, [(x1, y1), (x1 + 40 * math.cos(b), y1 + 40 * math.sin(b))], c, 10, r)


def sun(d, it, r):
    cx, cy, R = it["x"], it["y"], it.get("size", 44)
    y = COLORS["yellow"]
    d.ellipse([cx - R + r.uniform(-2, 2), cy - R, cx + R, cy + R + r.uniform(-2, 2)], fill=y, outline=OUTLINE, width=4)
    for i in range(10):
        a = math.radians(i * 36 + r.uniform(-4, 4))
        _stroke(d, [(cx + (R + 16) * math.cos(a), cy + (R + 16) * math.sin(a)),
                    (cx + (R + 52) * math.cos(a), cy + (R + 52) * math.sin(a))], y, 10, r, 1.5)


def plane(d, it, r):
    x, y, s = it["x"], it["y"], it.get("size", 70)
    _poly(d, [(x, y), (x - s, y - s * 0.35), (x - s * 0.75, y), (x - s, y + s * 0.35)], COLORS["white"], 6, r, 1.5)


def waves(d, it, r):
    cx, cy = it["x"], it["y"]
    c = _c(it.get("color"), "aqua")
    for R in (34, 58, 82):
        a0, a1 = (140, 220) if it.get("side") == "left" else (-40, 40)
        bb = [cx - R + r.uniform(-2, 2), cy - R, cx + R, cy + R + r.uniform(-2, 2)]
        d.arc(bb, a0, a1, fill=OUTLINE, width=16)
        d.arc(bb, a0, a1, fill=c, width=10)


def dashes(d, it, r):
    pts = it["points"]
    c = _c(it.get("color"))
    for i in range(0, len(pts) - 1, 2):
        _stroke(d, [tuple(pts[i]), tuple(pts[i + 1])], c, 8, r, 1)


def word(im, it, r):
    size = it.get("size", 110)
    f = reelkit.font("doodle", size)
    text = it["text"]
    tmp = Image.new("RGBA", (int(f.getbbox(text)[2]) + 80, int(size * 1.6)), (0, 0, 0, 0))
    ImageDraw.Draw(tmp).text((40, 10), text, font=f, fill=_c(it.get("color"), "yellow"),
                             stroke_width=5, stroke_fill=OUTLINE)
    tmp = tmp.rotate(it.get("angle", -6) + r.uniform(-1.5, 1.5), resample=Image.BICUBIC, expand=True)
    im.alpha_composite(tmp, (int(it["x"] - tmp.width / 2), int(it["y"] - tmp.height / 2)))


DRAW = {"star": star, "sparkle": sparkle, "heart": heart, "arrow": arrow, "sun": sun,
        "plane": plane, "waves": waves, "dash": dashes}


def render(items, seed: int) -> Image.Image:
    r = random.Random(seed)
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    for it in items:
        k = it.get("kind")
        if k == "word":
            word(im, it, r)
        elif k in DRAW:
            DRAW[k](d, it, r)
    sh = Image.new("RGBA", im.size, (0, 0, 0, 0))
    sh.paste((0, 0, 0, 90), mask=im.split()[3])
    sh = sh.filter(ImageFilter.GaussianBlur(5))
    out = Image.new("RGBA", im.size, (0, 0, 0, 0))
    out.alpha_composite(sh, (3, 5))
    out.alpha_composite(im)
    return out


def frames(items, base_seed: int = 0, n: int = 3):
    """Three slightly different drawings of the same doodles, for the gentle wiggle."""
    return [render(items, base_seed * 7 + k) for k in range(n)]
