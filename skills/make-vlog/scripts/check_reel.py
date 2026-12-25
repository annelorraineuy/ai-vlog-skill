#!/usr/bin/env python3
"""Automatic checks on a finished reel (and, optionally, its plan) before it
goes to the person. Measures the file itself; doesn't trust the plan.

    python3 check_reel.py final.mp4 --plan plan.json [--max-mb 28] [--faces-hidden] [--preview]

Prints one line per check: PASS, WARN (look at it) or FAIL (fix before sending),
then a CHECK_JSON line. Exit code 1 if anything failed.

What it checks, and why:
  format       1080x1920 (540x960 with --preview), about 30 fps, H.264, yuv420p.
               Wrong size or codec gets re-cropped or rejected by the apps.
  size         under --max-mb (Claude chat can't hand over files over 30 MB).
  sound        sound and video end together (within 0.1 s). A short sound
               track was a real bug once: the last seconds played silent.
  loudness     integrated loudness near -14 to -16 LUFS and no clipping peaks,
               so it isn't much quieter or louder than other reels.
  first_frame  frame 1 isn't black or blank, and something moves in the first
               second (the hook has to grab attention immediately).
  black/freeze no black stretch over 0.4 s, no frozen picture over 0.6 s.
  length       matches the plan's total and the 10 to 90 s reel range.
  pacing       (plan) at least 2 shots in the first 4 s, no shot over 5 s
               except slow motion, extras kept light.
  faces        with --faces-hidden: samples 4 frames a second and counts frames
               where a face detector fires (needs OpenCV 4: pip install "opencv-python-headless<5"; otherwise SKIP and
               check the 4 fps review sheet by eye). Detectors miss faces and
               see faces that aren't there, so hits are WARN for a human look.
"""
from __future__ import annotations

import argparse
import json
import os
import re
import subprocess
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import reelkit  # noqa: E402

RESULTS: list[dict] = []


def report(status: str, name: str, detail: str) -> None:
    RESULTS.append({"status": status, "check": name, "detail": detail})
    print(f"{status} {name}: {detail}")


def ff(args: list[str]) -> str:
    exe = reelkit.ffmpeg_exe()
    r = subprocess.run([exe, "-hide_banner", "-nostats"] + args, capture_output=True, text=True)
    return r.stderr


def stream_length(path: str, sel: str) -> float:
    err = subprocess.run([reelkit.ffmpeg_exe(), "-hide_banner", "-i", path, "-map", sel, "-f", "null", "-"],
                         capture_output=True, text=True).stderr
    times = re.findall(r"time=(\d+):(\d+):([\d.]+)", err)
    if not times:
        return 0.0
    h, m, s = times[-1]
    return int(h) * 3600 + int(m) * 60 + float(s)


def check_format(path: str, info: dict, preview: bool) -> None:
    want = (540, 960) if preview else (1080, 1920)
    got = (info.get("width"), info.get("height"))
    err = ff(["-i", path])
    codec_ok = "h264" in err and "yuv420p" in err
    fps = info.get("fps") or 0
    if got != want:
        report("FAIL", "format", f"{got[0]}x{got[1]}, expected {want[0]}x{want[1]}")
    elif not codec_ok:
        report("WARN", "format", "not H.264 yuv420p; some apps may re-encode it badly")
    elif abs(fps - 30) > 1 and abs(fps - 60) > 1:
        report("WARN", "format", f"{fps:.1f} fps; 30 is safest")
    else:
        report("PASS", "format", f"{want[0]}x{want[1]}, {fps:.0f} fps, H.264")


def check_size(path: str, max_mb: float | None) -> None:
    mb = os.path.getsize(path) / 1e6
    if max_mb and mb > max_mb:
        report("FAIL", "size", f"{mb:.1f} MB, over the {max_mb:g} MB limit")
    else:
        report("PASS", "size", f"{mb:.1f} MB")


def check_sound(path: str, info: dict, plan: dict | None) -> None:
    muted = plan is not None and plan.get("audio") == "mute" and not plan.get("sound_effects")
    if not info.get("has_audio"):
        report("WARN" if muted else "FAIL", "sound", "no sound track (some apps reject silent videos; a silent track is safer)")
        return
    v, a = stream_length(path, "0:v:0"), stream_length(path, "0:a:0")
    if abs(v - a) > 0.1:
        report("FAIL", "sound", f"video {v:.2f}s but sound {a:.2f}s; they must end together")
    else:
        report("PASS", "sound", f"video {v:.2f}s, sound {a:.2f}s")
    if muted:
        return
    err = ff(["-i", path, "-map", "0:a:0", "-af", "ebur128=peak=true", "-f", "null", "-"])
    m_i = re.findall(r"I:\s+(-?[\d.]+) LUFS", err)
    m_p = re.findall(r"Peak:\s+(-?[\d.]+) dBFS", err)
    if m_i:
        lufs = float(m_i[-1])
        peak = float(m_p[-1]) if m_p else -99
        if lufs < -24 or lufs > -9:
            report("WARN", "loudness", f"{lufs:.1f} LUFS; aim for about -14 to -16")
        elif peak > -0.1:
            report("WARN", "loudness", f"peaks at {peak:.1f} dBFS, may clip")
        else:
            report("PASS", "loudness", f"{lufs:.1f} LUFS, peak {peak:.1f} dBFS")


def frame_stats(path: str, t: float, size=(108, 192)):
    from PIL import Image, ImageStat
    with tempfile.TemporaryDirectory() as td:
        out = os.path.join(td, "f.png")
        subprocess.run([reelkit.ffmpeg_exe(), "-v", "error", "-y", "-ss", f"{t:.3f}", "-i", path,
                        "-frames:v", "1", "-vf", f"scale={size[0]}:{size[1]}", out], capture_output=True)
        if not os.path.exists(out):
            return None
        im = Image.open(out).convert("L")
        im.load()
        return im, ImageStat.Stat(im)


def check_first_frame(path: str) -> None:
    from PIL import ImageChops, ImageStat
    first = frame_stats(path, 0.0)
    if first is None:
        report("FAIL", "first_frame", "couldn't read the first frame")
        return
    im0, st = first
    if st.mean[0] < 18:
        report("FAIL", "first_frame", "frame 1 is black or nearly black; start on the action")
        return
    if st.stddev[0] < 6:
        report("FAIL", "first_frame", "frame 1 is a flat, blank picture; start on the action")
        return
    later = frame_stats(path, 0.8)
    if later is not None:
        diff = ImageStat.Stat(ImageChops.difference(im0, later[0])).mean[0]
        if diff < 1.5:
            report("WARN", "first_frame", "almost nothing moves in the first second; consider a livelier first shot or a push-in")
            return
    report("PASS", "first_frame", "frame 1 has a picture and something moves in the first second")


def check_black_freeze(path: str) -> None:
    err = ff(["-i", path, "-vf", "blackdetect=d=0.4:pix_th=0.08,freezedetect=n=0.002:d=0.6", "-an", "-f", "null", "-"])
    blacks = re.findall(r"black_start:([\d.]+)", err)
    freezes = re.findall(r"freeze_start: ([\d.]+)", err)
    if blacks:
        report("FAIL", "black", "black stretch at " + ", ".join(f"{float(b):.1f}s" for b in blacks[:4]))
    else:
        report("PASS", "black", "no black stretches")
    if freezes:
        report("WARN", "freeze", "picture freezes at " + ", ".join(f"{float(f):.1f}s" for f in freezes[:4])
               + " (fine for a photo, otherwise check)")
    else:
        report("PASS", "freeze", "no frozen stretches")


def check_plan(plan: dict, duration: float, skip_length: bool = False) -> None:
    shots = plan.get("shots", [])
    t, starts, longest, extras = 0.0, [], [], 0
    for i, s in enumerate(shots):
        d = s.get("dur", 2.5) / s.get("speed", 1.0)
        starts.append(t)
        if d > 5.0 and s.get("speed", 1.0) >= 1.0:
            longest.append(f"shot {i + 1} ({d:.1f}s)")
        if s.get("doodles"):
            extras += 1
            if len(s["doodles"]) > 4:
                report("WARN", "doodles", f"shot {i + 1} has {len(s['doodles'])} doodles; 2 or 3 reads better")
        if s.get("push", 0) > 0.2:
            report("WARN", "push", f"shot {i + 1} push {s['push']} is strong; 0.08 to 0.15 looks natural")
        t += d
    if skip_length:
        pass
    elif abs(t - duration) > 0.2:
        report("FAIL", "length", f"video is {duration:.1f}s but the plan adds up to {t:.1f}s")
    elif not 8 <= duration <= 90:
        report("WARN", "length", f"{duration:.1f}s; reels between about 15 and 60 s work best")
    else:
        report("PASS", "length", f"{duration:.1f}s, matches the plan")
    in_hook = sum(1 for st in starts if st < 4.0)
    if in_hook < 2:
        report("WARN", "pacing", "only one shot in the first 4 s; put two or three of the best clips up front")
    elif longest:
        report("WARN", "pacing", "long shots: " + ", ".join(longest) + "; a new angle every 2 to 4 s keeps people watching")
    else:
        report("PASS", "pacing", f"{in_hook} shots in the first 4 s, no shot over 5 s")
    if shots and extras > max(3, len(shots) // 3):
        report("WARN", "doodles", f"doodles on {extras} of {len(shots)} shots; keep them to a few moments")


def check_faces(path: str, duration: float) -> None:
    try:
        import cv2  # type: ignore
        cascade = cv2.CascadeClassifier(cv2.data.haarcascades + "haarcascade_frontalface_default.xml")
        if cascade.empty():
            raise RuntimeError
    except Exception:
        report("SKIP", "faces", "no face detector here; check every frame of the 4 fps review sheet by eye")
        return
    hits = []
    with tempfile.TemporaryDirectory() as td:
        subprocess.run([reelkit.ffmpeg_exe(), "-v", "error", "-i", path, "-vf", "fps=4,scale=540:960",
                        os.path.join(td, "f%04d.png")], capture_output=True)
        for f in sorted(Path(td).glob("f*.png")):
            g = cv2.cvtColor(cv2.imread(str(f)), cv2.COLOR_BGR2GRAY)
            if len(cascade.detectMultiScale(g, 1.1, 6, minSize=(36, 36))):
                hits.append((int(f.stem[1:]) - 1) / 4)
    if hits:
        report("WARN", "faces", "possible faces at " + ", ".join(f"{h:.2f}s" for h in hits[:12])
               + "; look at these moments before sending")
    else:
        report("PASS", "faces", "no faces detected at 4 frames a second (still glance at the review sheet)")


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("video")
    ap.add_argument("--plan")
    ap.add_argument("--max-mb", type=float)
    ap.add_argument("--faces-hidden", action="store_true")
    ap.add_argument("--preview", action="store_true", help="expect 540x960")
    ap.add_argument("--hook", action="store_true", help="a --hook preview: expect 540x960 and skip the length check")
    a = ap.parse_args()
    if not reelkit.ffmpeg_exe():
        print("FAIL setup: FFmpeg not found; run preflight.py --fix")
        return 1
    plan = json.loads(Path(a.plan).read_text()) if a.plan else None
    info = reelkit.probe(a.video)
    check_format(a.video, info, a.preview or a.hook)
    check_size(a.video, a.max_mb)
    check_sound(a.video, info, plan)
    check_first_frame(a.video)
    check_black_freeze(a.video)
    if plan:
        check_plan(plan, info.get("duration") or 0, skip_length=a.hook)
    if a.faces_hidden:
        check_faces(a.video, info.get("duration") or 0)
    fails = [r for r in RESULTS if r["status"] == "FAIL"]
    print("CHECK_JSON " + json.dumps({"ok": not fails, "fail": len(fails),
                                      "warn": sum(r["status"] == "WARN" for r in RESULTS), "results": RESULTS}))
    return 1 if fails else 0


if __name__ == "__main__":
    sys.exit(main())
