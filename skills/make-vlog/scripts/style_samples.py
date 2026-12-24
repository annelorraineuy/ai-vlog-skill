#!/usr/bin/env python3
"""Make two small sample pictures from the person's own clip, to help them
choose a look and an opening style. Nothing from anyone else's footage.

    python3 style_samples.py <clip> <out_dir> [--at 2.0] [--title "Summer" --title2 "at the lake"]

Writes <out_dir>/looks.jpg (natural, a touch warmer, warm film, no change)
and <out_dir>/openers.jpg (title over the moment, 70s retro title,
text-message chat, typed POV line). Each about 1,500 tokens to look at.
"""
from __future__ import annotations

import argparse
import os
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import build_reel as br  # noqa: E402
import overlays as ov  # noqa: E402
import reelkit  # noqa: E402


def grab(clip, at, look, out):
    info = reelkit.probe(clip)
    pre = br.HDR_TO_SDR.get(info.get("transfer", ""), "")
    chain = ",".join(x for x in [pre, "scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920",
                                 br.LOOKS[look]] if x)
    r = reelkit.run_ffmpeg(["-ss", str(at), "-i", clip, "-vf", chain, "-frames:v", "1", out])
    if r.returncode:
        sys.exit(r.stderr[-600:])


def strip(images, labels, out, tw=300):
    from PIL import Image, ImageDraw
    th = tw * 16 // 9
    lab = 44
    sheet = Image.new("RGB", (len(images) * (tw + 12) + 12, th + lab + 24), (24, 24, 24))
    d = ImageDraw.Draw(sheet)
    f = reelkit.font("caption", 24)
    for i, (im, label) in enumerate(zip(images, labels)):
        x = 12 + i * (tw + 12)
        sheet.paste(im.convert("RGB").resize((tw, th)), (x, 12))
        d.text((x + 6, th + 22), label, fill=(245, 245, 245), font=f)
    sheet.save(out, quality=85)


def main():
    from PIL import Image
    ap = argparse.ArgumentParser()
    ap.add_argument("clip")
    ap.add_argument("out_dir")
    ap.add_argument("--at", type=float, default=None)
    ap.add_argument("--title", default="Our summer")
    ap.add_argument("--title2", default="")
    a = ap.parse_args()
    os.makedirs(a.out_dir, exist_ok=True)
    at = a.at if a.at is not None else reelkit.probe(a.clip)["duration"] / 2
    with tempfile.TemporaryDirectory() as td:
        looks = [("natural", "1 Natural"), ("warmer", "2 A touch warmer"), ("film", "3 Warm film"), ("none", "4 No change")]
        ims = []
        for key, _ in looks:
            p = os.path.join(td, key + ".png")
            grab(a.clip, at, key, p)
            ims.append(Image.open(p))
        strip(ims, [l for _, l in looks], os.path.join(a.out_dir, "looks.jpg"))
        base = ims[1].convert("RGBA")
        chat = ov.Chat([{"from": "them", "text": "where are you guys??"},
                        {"from": "me", "text": "you won't believe this"}], stamp="Today 9:41 AM")
        typed = ov.Typed("POV: the best day of summer")
        layers = [ov.title_serif(a.title, a.title2), ov.title_retro(a.title.lower(), a.title2.lower()),
                  chat.frame(chat.end - 0.5), typed.frame(typed.end - 0.5)]
        outs = []
        for L in layers:
            im = base.copy()
            im.alpha_composite(L)
            outs.append(im)
        strip(outs, ["1 Title over a moment", "2 70s retro title", "3 Text-message chat", "4 Typed POV line"],
              os.path.join(a.out_dir, "openers.jpg"))
    print(f"Wrote {a.out_dir}/looks.jpg and {a.out_dir}/openers.jpg")


if __name__ == "__main__":
    main()
