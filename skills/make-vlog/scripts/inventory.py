#!/usr/bin/env python3
"""List every clip in a folder, grab one frame per second, and make a
contact sheet per clip so Claude can watch each clip properly.

    python3 scripts/inventory.py <media folder> <work folder> [--every 1.0]

Writes:
    <work>/inventory.md          one row per clip: name, length, size, orientation, date, audio
    <work>/inventory.json        the same, for scripts
    <work>/sheets/<clip>.jpg     a grid of frames with timestamps (look at every one)
"""
from __future__ import annotations

import argparse
import json
import math
import re
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import reelkit  # noqa: E402


MAX_PX = 1_150_000   # Claude shrinks bigger images, so stay under ~1.15 MP and 1568 px a side
MAX_SIDE = 1568


def sheet(clip: Path, info: dict, out: Path, every: float) -> int:
    """Contact sheets sized so each image costs about the same as one normal
    picture (~1.5k tokens) without being shrunk. Long clips get several sheets."""
    from PIL import Image, ImageDraw
    portrait = info["height"] > info["width"]
    tile_w, cols = (180, 6) if portrait else (240, 6)
    with tempfile.TemporaryDirectory() as td:
        r = reelkit.run_ffmpeg(["-i", str(clip), "-vf", f"fps=1/{every},scale={tile_w}:-2",
                                "-q:v", "4", f"{td}/f_%04d.jpg"])
        frames = sorted(Path(td).glob("f_*.jpg"))
        if r.returncode != 0 or not frames:
            return 0
        tw, th = Image.open(frames[0]).size
        label_h = 22
        rows_fit = max(1, min(MAX_PX // (cols * tw * (th + label_h)), MAX_SIDE // (th + label_h)))
        per = rows_fit * cols
        try:
            f = reelkit.font("small", 16)
        except Exception:
            f = None
        out.parent.mkdir(parents=True, exist_ok=True)
        chunks = [frames[i:i + per] for i in range(0, len(frames), per)]
        for n, chunk in enumerate(chunks):
            rows = math.ceil(len(chunk) / cols)
            img = Image.new("RGB", (cols * tw, rows * (th + label_h)), (20, 20, 20))
            d = ImageDraw.Draw(img)
            for i, fp in enumerate(chunk):
                x, y = (i % cols) * tw, (i // cols) * (th + label_h)
                img.paste(Image.open(fp), (x, y + label_h))
                d.text((x + 4, y + 2), f"{(n * per + i) * every:.{0 if every >= 1 else (1 if every >= 0.5 else 2)}f}s", fill=(255, 255, 255), font=f)
            name = out if len(chunks) == 1 else out.with_name(f"{out.stem}_{n + 1}{out.suffix}")
            img.save(name, quality=82)
        return len(frames)


def is_still(clip: Path) -> bool:
    """True when the picture hardly changes (a static shot): keep it short or add a push-in."""
    r = reelkit.run_ffmpeg(["-i", str(clip), "-t", "8", "-vf", "scale=180:-2,freezedetect=n=0.003:d=1.5",
                            "-an", "-f", "null", "-"], quiet=False)
    starts = re.findall(r"freeze_start: ([\d.]+)", r.stderr)
    return bool(starts) and float(starts[0]) < 0.5


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("media")
    ap.add_argument("work")
    ap.add_argument("--every", type=float, default=1.0, help="seconds between frames")
    ap.add_argument("--clip", help="only this clip (file name); writes a sheet to <work>/sheets/close/ "
                    "and leaves inventory.md alone. Use with --every 0.25 for the faces check.")
    a = ap.parse_args()
    if a.clip:
        if not reelkit.ffmpeg_exe():
            print("FFmpeg missing: run scripts/preflight.py --fix first.")
            return 1
        v = Path(a.media) / a.clip
        out = Path(a.work) / "sheets" / "close" / f"{v.stem}_every{a.every:g}.jpg"
        n = sheet(v, reelkit.probe(v), out, a.every)
        files = [out] if out.exists() else sorted(out.parent.glob(f"{out.stem}_*{out.suffix}"))
        print(f"{n} frames of {a.clip}: " + ", ".join(str(f) for f in files))
        return 0
    if not reelkit.ffmpeg_exe():
        print("FFmpeg missing: run scripts/preflight.py --fix first.")
        return 1
    work = Path(a.work)
    work.mkdir(parents=True, exist_ok=True)
    vids, pics = reelkit.list_media(a.media)
    rows = []
    for v in vids:
        info = reelkit.probe(v)
        mb = v.stat().st_size / 1e6
        n = sheet(v, info, work / "sheets" / f"{v.stem}.jpg", a.every)
        rows.append({"file": str(v), "name": v.name, "seconds": round(info["duration"], 1),
                     "mb": round(mb, 1), "size": f"{info['width']}x{info['height']}",
                     "orientation": info["orientation"], "fps": info["fps"],
                     "audio": info["has_audio"], "created": info["created"], "frames": n,
                     "hdr": info.get("hdr", False), "still": is_still(v),
                     "who": "", "place": "", "notes": ""})
    for p in pics:
        rows.append({"file": str(p), "name": p.name, "photo": True, "mb": round(p.stat().st_size / 1e6, 1)})
    (work / "inventory.json").write_text(json.dumps(rows, indent=1))
    lines = ["| # | clip | length | MB | shape | date | sound | who | place | notes |",
             "|---|---|---|---|---|---|---|---|---|---|"]
    for i, r in enumerate(rows, 1):
        if r.get("photo"):
            lines.append(f"| {i} | {r['name']} | photo | {r['mb']} | | | | | | |")
        else:
            shape = r["orientation"] + (", HDR (auto-fixed)" if r.get("hdr") else "") + (", barely moves" if r.get("still") else "")
            lines.append(f"| {i} | {r['name']} | {r['seconds']}s | {r['mb']} | {shape} "
                         f"| {(r['created'] or '')[:10]} | {'yes' if r['audio'] else 'no'} | | | |")
    (work / "inventory.md").write_text("\n".join(lines) + "\n")
    total = sum(r.get("seconds", 0) for r in rows)
    print(f"{len(vids)} videos ({total / 60:.1f} min) and {len(pics)} photos. "
          f"Contact sheets in {work / 'sheets'}. Fill in who/place/notes in inventory.md as you watch.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
