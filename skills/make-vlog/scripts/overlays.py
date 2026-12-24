"""Text and sound layers for make-vlog reels: titles, captions, place lines,
text-message chat bubbles, a typed POV line, and small original sound effects.

Everything draws on a transparent 1080x1920 RGBA image so build_reel.py can
lay it over the video. All fonts are bundled in assets/fonts.
"""
from __future__ import annotations

import math
import random
import wave

from PIL import Image, ImageChops, ImageDraw, ImageFilter

import reelkit

W, H = 1080, 1920


def _f(role: str, size: int):
    return reelkit.font(role, size)


def ease(x: float) -> float:
    x = max(0.0, min(1.0, x))
    return 1 - (1 - x) ** 3


def spaced(s: str) -> str:
    return " ".join(s.upper()).replace("   ", "     ")


def fit_font(role: str, text: str, size: int, max_w: int, min_size: int = 40):
    d = ImageDraw.Draw(Image.new("L", (4, 4)))
    while size > min_size and d.textlength(text, font=_f(role, size)) > max_w:
        size -= 4
    return _f(role, size)


def shadow_text(im, cy, lines, fonts, gaps, blur=7, salpha=180, fill=(255, 255, 255)):
    """Centered lines with a soft drop shadow, vertically centred on cy."""
    d = ImageDraw.Draw(im)
    boxes = [d.textbbox((0, 0), t, font=f) for t, f in zip(lines, fonts)]
    hs = [b[3] - b[1] for b in boxes]
    y = cy - (sum(hs) + sum(gaps[: len(lines) - 1])) // 2
    sh = Image.new("RGBA", im.size, (0, 0, 0, 0))
    sd = ImageDraw.Draw(sh)
    pos = []
    for i, (t, b, h, f) in enumerate(zip(lines, boxes, hs, fonts)):
        x = (W - (b[2] - b[0])) // 2 - b[0]
        pos.append((x, y - b[1], t, f))
        y += h + (gaps[i] if i < len(gaps) else 0)
    for x, yy, t, f in pos:
        sd.text((x + 2, yy + 4), t, font=f, fill=(0, 0, 0, salpha))
    im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(blur)))
    for x, yy, t, f in pos:
        d.text((x, yy), t, font=f, fill=fill + (255,))


# Vertical anchors inside the safe area (top 220, bottom 1440).
POS_Y = {"top": 420, "middle": 880, "bottom": 1290}


# ------------------------------------------------------------------ captions

def caption(text: str, pos: str = "bottom", sub: str = "") -> Image.Image:
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    if not text:
        return im
    lines, fonts, gaps = [text], [fit_font("caption", text, 58, 860)], []
    if sub:
        lines.append(spaced(sub))
        fonts.append(fit_font("small", spaced(sub), 34, 860, 24))
        gaps.append(16)
    shadow_text(im, POS_Y.get(pos, 1290), lines, fonts, gaps, blur=8, salpha=200)
    return im


def place_line(name: str, sub: str = "", pos: str = "top") -> Image.Image:
    """'Old Town' / 'LISBON' style location title."""
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    lines = [name] + ([spaced(sub)] if sub else [])
    fonts = [fit_font("title", name, 92, 860)] + ([fit_font("small", spaced(sub), 36, 860, 24)] if sub else [])
    for blur, a in ((6, 230), (16, 140)):
        shadow_text(im, POS_Y.get(pos, 420) - 80, lines, fonts, [22], blur=blur, salpha=a)
    return im


# ------------------------------------------------------------------ titles

def title_serif(line1: str, line2: str = "", sub: str = "", pos: str = "middle") -> Image.Image:
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    lines = [l for l in (line1, line2) if l]
    fonts = [fit_font("title", l, 150, 900, 70) for l in lines]
    gaps = [6] * (len(lines) - 1)
    if sub:
        lines.append(spaced(sub))
        fonts.append(fit_font("small", spaced(sub), 42, 900, 24))
        gaps.append(26)
    shadow_text(im, POS_Y.get(pos, 880), lines, fonts, gaps, blur=9, salpha=185)
    return im


CREAM = (242, 228, 198)
ORANGE = (196, 98, 48)
MUSTARD = (222, 166, 66)
TEAL = (54, 98, 96)
INK = (46, 30, 22)
_GRAIN = None


def _mask(lines):
    m = Image.new("L", (W, H), 0)
    d = ImageDraw.Draw(m)
    for t, f, cx, y, tr in lines:
        widths = [d.textlength(ch, font=f) for ch in t]
        tw = sum(widths) + tr * (len(t) - 1)
        x = cx - tw / 2
        for ch, w in zip(t, widths):
            d.text((x, y), ch, font=f, fill=255)
            x += w + tr
    return m


def title_retro(line1: str, line2: str = "", sub: str = "", pos: str = "top") -> Image.Image:
    """70s retro lockup: cream letters with stacked orange, mustard and teal depth."""
    global _GRAIN
    if _GRAIN is None:
        random.seed(7)
        _GRAIN = Image.effect_noise((W, H), 40).convert("L")
    y0 = {"top": 260, "middle": 700, "bottom": 1000}.get(pos, 260)
    longest = max([line1, line2], key=len)
    big = fit_font("retro", longest, 132, 820, 70)
    rows = [(line1, big, 545, y0, 2)] + ([(line2, big, 540, y0 + int(big.size * 1.08), 2)] if line2 else [])
    m = _mask(rows)
    L = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    sh = ImageChops.offset(m, 36, 40).filter(ImageFilter.GaussianBlur(14)).point(lambda v: v * 110 // 255)
    L.paste(Image.new("RGBA", (W, H), (20, 10, 5, 255)), (0, 0), sh)
    for col, dep in ((TEAL, 30), (MUSTARD, 20), (ORANGE, 10)):
        for k in range(dep, 0, -1):
            L.paste(Image.new("RGBA", (W, H), col + (255,)), (0, 0), ImageChops.offset(m, k, k))
    face = Image.new("RGBA", (W, H), CREAM + (255,))
    g = _GRAIN.point(lambda v: 235 + v * 20 // 255)
    face = Image.merge("RGBA", [ImageChops.multiply(c, g) for c in face.split()[:3]] + [face.split()[3]])
    L.paste(face, (0, 0), m)
    if sub:
        last_y = rows[-1][3] + big.size + 60
        sm = _mask([(sub.upper(), fit_font("caption", sub.upper(), 34, 700, 22), 550, last_y, 9)])
        L.paste(Image.new("RGBA", (W, H), (20, 10, 5, 150)), (0, 0),
                ImageChops.offset(sm, 2, 3).filter(ImageFilter.GaussianBlur(3)))
        L.paste(Image.new("RGBA", (W, H), CREAM + (255,)), (0, 0), sm)
        bb = sm.getbbox()
        if bb:
            d = ImageDraw.Draw(L)
            y = (bb[1] + bb[3]) // 2
            d.line([(bb[0] - 70, y), (bb[0] - 22, y)], fill=MUSTARD + (255,), width=4)
            d.line([(bb[2] + 22, y), (bb[2] + 70, y)], fill=MUSTARD + (255,), width=4)
    return L.rotate(3, resample=Image.BICUBIC, center=(540, y0 + 200))


def title_layer(style: str, line1: str, line2: str = "", sub: str = "", pos: str | None = None):
    if style == "retro":
        return title_retro(line1, line2, sub, pos or "top")
    if style == "serif":
        return title_serif(line1, line2, sub, pos or "middle")
    return Image.new("RGBA", (W, H), (0, 0, 0, 0))


def with_alpha(im: Image.Image, a: float) -> Image.Image:
    if a >= 1:
        return im
    out = im.copy()
    out.putalpha(out.split()[3].point(lambda v: int(v * max(0.0, a))))
    return out


# ------------------------------------------------------------------ chat bubbles

GRAY = (233, 233, 235, 255)
BLUE = (10, 132, 255, 255)


def _wrap(d, text, f, maxw):
    out, cur = [], ""
    for w in text.split(" "):
        t = (cur + " " + w).strip()
        if d.textlength(t, font=f) > maxw and cur:
            out.append(cur)
            cur = w
        else:
            cur = t
    out.append(cur)
    return out


def _bubble(text: str, mine: bool, f):
    d = ImageDraw.Draw(Image.new("RGBA", (10, 10)))
    lines = _wrap(d, text, f, 640)
    lh = int(f.size * 1.28)
    bw = int(max(d.textlength(l, font=f) for l in lines)) + 64
    bh = lh * len(lines) + 40
    im = Image.new("RGBA", (bw + 40, bh + 40), (0, 0, 0, 0))
    dd = ImageDraw.Draw(im)
    col = BLUE if mine else GRAY
    x0 = 20
    dd.rounded_rectangle((x0, 10, x0 + bw, 10 + bh), min(46, bh // 2), fill=col)
    if mine:
        dd.polygon([(x0 + bw - 34, 10 + bh - 30), (x0 + bw + 14, 10 + bh + 4), (x0 + bw - 60, 10 + bh - 4)], fill=col)
    else:
        dd.polygon([(x0 + 34, 10 + bh - 30), (x0 - 14, 10 + bh + 4), (x0 + 60, 10 + bh - 4)], fill=col)
    for i, l in enumerate(lines):
        dd.text((x0 + 32, 30 + i * lh), l, font=f, fill=(255, 255, 255) if mine else (0, 0, 0))
    return im


def _pill(canvas, txt, f, x, y, alpha=1.0):
    d = ImageDraw.Draw(canvas)
    w = d.textlength(txt, font=f)
    h = f.size
    d.rounded_rectangle((x - 18, y - 6, x + w + 18, y + h + 10), (h + 16) // 2, fill=(0, 0, 0, int(120 * alpha)))
    d.text((x, y), txt, font=f, fill=(255, 255, 255, int(255 * alpha)))


def _pop(canvas, b, mine, y, t0, t):
    if t < t0:
        return
    p = min(1.0, (t - t0) / 0.28)
    s = max(0.01, ease(p) * (1 + 0.08 * math.sin(math.pi * p)))
    a = min(1.0, (t - t0) / 0.12)
    bw, bh = b.size
    nb = b.resize((max(1, int(bw * s)), max(1, int(bh * s))), Image.BICUBIC)
    if a < 1:
        nb.putalpha(nb.split()[3].point(lambda v: int(v * a)))
    sh = Image.new("RGBA", nb.size, (0, 0, 0, 0))
    sh.paste((0, 0, 0, 90), (0, 0), nb.split()[3])
    sh = sh.filter(ImageFilter.GaussianBlur(10))
    x = (W - 60 - nb.width) if mine else 60
    yy = int(y + (bh - nb.height)) + int(14 * (1 - p))
    canvas.alpha_composite(sh, (x + 2, yy + 6))
    canvas.alpha_composite(nb, (x, yy))


class Chat:
    """Two-message text chat that pops in over the opening shot.

    messages: list of {"from": "them"|"me", "text": "..."}; 1 to 3 messages.
    Times are seconds from the start of the reel.
    """

    def __init__(self, messages, stamp="Today", start=0.0, gap=1.1, hold=1.6, y=300):
        self.f = _f("chat", 50)
        self.fs = _f("chat_bold", 34)
        self.stamp = stamp
        self.msgs = [(m.get("from", "them") == "me", _bubble(m["text"], m.get("from") == "me", self.f))
                     for m in messages[:3]]
        self.times = [start + 0.35 + i * gap for i in range(len(self.msgs))]
        self.start, self.y = start, y
        self.end = self.times[-1] + hold

    def frame(self, t: float) -> Image.Image:
        im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        if t >= self.end:
            return im
        fade = 1.0 if t < self.end - 0.3 else (self.end - t) / 0.3
        if t >= self.start and self.stamp:
            d = ImageDraw.Draw(im)
            w = d.textlength(self.stamp, font=self.fs)
            _pill(im, self.stamp, self.fs, int((W - w) / 2), self.y, min(1.0, (t - self.start) / 0.25))
        y = self.y + 70
        for (mine, b), t0 in zip(self.msgs, self.times):
            _pop(im, b, mine, y, t0, t)
            y += b.size[1] + 10
        last_mine = self.msgs[-1][0]
        if last_mine and t >= self.times[-1] + 0.6:
            d = ImageDraw.Draw(im)
            w = d.textlength("Delivered", font=self.fs)
            _pill(im, "Delivered", self.fs, int(W - 84 - w), y, min(1.0, (t - self.times[-1] - 0.6) / 0.2))
        return with_alpha(im, fade)

    def sounds(self):
        return [(t0, "sent" if mine else "ding") for (mine, _), t0 in zip(self.msgs, self.times)]


class Typed:
    """A typed line ('POV: ...') that appears letter by letter with a cursor."""

    def __init__(self, text, start=0.2, per=0.07, hold=1.4, pos="top"):
        self.text, self.start, self.per = text, start, per
        self.end = start + per * len(text) + hold
        self.y = POS_Y.get(pos, 420)
        self.f = fit_font("typewriter", max(text.split("\n"), key=len), 72, 900, 40)

    def frame(self, t: float) -> Image.Image:
        im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        if t < self.start or t >= self.end:
            return im
        n = min(len(self.text), int((t - self.start) / self.per) + 1)
        shown = self.text[:n]
        cursor = "|" if (n < len(self.text) or int(t * 2.5) % 2 == 0) else " "
        lines = [x.strip() for x in shown.split("\n")]
        lines[-1] += cursor
        for blur, a in ((5, 235), (16, 150)):
            shadow_text(im, self.y, lines, [self.f] * len(lines), [18] * len(lines), blur=blur, salpha=a)
        out = 1.0 if t < self.end - 0.25 else max(0.0, (self.end - t) / 0.25)
        return with_alpha(im, out)

    def sounds(self):
        rng = random.Random(3)
        return [(self.start + i * self.per * rng.uniform(0.8, 1.2), "key")
                for i, ch in enumerate(self.text) if ch.strip()]


# ------------------------------------------------------------------ sound effects

SR = 48000


def _sfx(kind: str):
    import numpy as np
    rng = np.random.default_rng(abs(hash(kind)) % 1000)

    def env(n, a=0.001, d=0.03):
        t = np.arange(n) / SR
        return np.minimum(1, t / a) * np.exp(-t / d)

    def bp(x, lo, hi):
        X = np.fft.rfft(x)
        fr = np.fft.rfftfreq(len(x), 1 / SR)
        X[(fr < lo) | (fr > hi)] = 0
        return np.fft.irfft(X, len(x))

    if kind == "key":
        n = int(0.06 * SR)
        t = np.arange(n) / SR
        return bp(rng.standard_normal(n), 1800, 7000) * env(n, 0.0005, 0.006) * 0.8 + \
            np.sin(2 * np.pi * rng.uniform(180, 260) * t) * env(n, 0.001, 0.012) * 0.5
    if kind == "ding":
        n = int(0.5 * SR)
        t = np.arange(n) / SR
        x = np.zeros(n)
        for f0, st in ((1318.5, 0.0), (1760.0, 0.09)):
            i = int(st * SR)
            tt = t[: n - i]
            x[i:] += np.sin(2 * np.pi * f0 * tt) * np.exp(-tt / 0.16) * 0.6
        return x
    if kind == "sent":
        n = int(0.22 * SR)
        t = np.arange(n) / SR
        f = 600 + 2600 * (t / t[-1]) ** 1.5
        x = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.sin(np.pi * t / t[-1]) ** 2 * 0.25
        return x + bp(rng.standard_normal(n), 1500, 7000) * np.sin(np.pi * t / t[-1]) ** 3 * 0.25
    return np.zeros(1)


def write_sfx(events, total: float, path: str, gain_db: float = -16) -> None:
    """Mix (time, kind) events into a stereo WAV the length of the reel."""
    import numpy as np
    out = np.zeros(int(total * SR) + SR)
    for t, kind in events:
        s = _sfx(kind)
        i = int(t * SR)
        if i < len(out):
            out[i:i + len(s)] += s[: len(out) - i]
    out = out[: int(total * SR)]
    pk = np.abs(out).max() or 1
    out = out / pk * 10 ** (gain_db / 20)
    pcm = (np.stack([out, out], 1) * 32767).astype("<i2")
    w = wave.open(path, "wb")
    w.setnchannels(2)
    w.setsampwidth(2)
    w.setframerate(SR)
    w.writeframes(pcm.tobytes())
    w.close()
