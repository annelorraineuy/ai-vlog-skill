"""Shared helpers for the family-vlog-reel skill.

Import from the other scripts, or from your own build script:

    import sys; sys.path.insert(0, "<skill folder>/scripts")
    from reelkit import ffmpeg_exe, probe, font, workspace

Nothing here needs the internet unless FFmpeg is missing and you call
ffmpeg_exe(install=True), which tries `pip install imageio-ffmpeg`
(PyPI is reachable in Claude's sandbox when network access is on).
"""
from __future__ import annotations

import json
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path

SKILL_DIR = Path(__file__).resolve().parent.parent
FONTS_DIR = SKILL_DIR / "assets" / "fonts"

FONT_FILES = {
    "title": "DMSerifDisplay-Regular.ttf",   # editorial serif for titles
    "caption": "Poppins-SemiBold.ttf",       # clean sans for captions
    "small": "Poppins-Medium.ttf",           # small caps lines, location lines
    "doodle": "Caveat-SemiBold.ttf",         # handwritten doodle words
    "retro": "Shrikhand-Regular.ttf",        # 70s retro title
    "typewriter": "SpecialElite-Regular.ttf",# typed POV line
    "chat": "Inter-Medium.ttf",              # text-message bubbles
    "chat_bold": "Inter-SemiBold.ttf",       # chat timestamp / Delivered
}

VIDEO_EXT = {".mp4", ".mov", ".m4v", ".3gp", ".mkv", ".webm", ".avi", ".mts"}
PHOTO_EXT = {".jpg", ".jpeg", ".png", ".heic", ".heif", ".webp"}


# ---------------------------------------------------------------- FFmpeg

def _try_imageio() -> str | None:
    try:
        import imageio_ffmpeg  # type: ignore
        exe = imageio_ffmpeg.get_ffmpeg_exe()
        return exe if exe and os.path.exists(exe) else None
    except Exception:
        return None


def ffmpeg_exe(install: bool = False) -> str | None:
    """Return a working ffmpeg path, or None.

    Order: $FFMPEG, ffmpeg on PATH, the imageio-ffmpeg bundled binary.
    With install=True and nothing found, pip-installs imageio-ffmpeg (about 70 MB).
    """
    env = os.environ.get("FFMPEG")
    if env and os.path.exists(env):
        return env
    if not os.environ.get("REELKIT_IGNORE_SYSTEM_FFMPEG"):
        found = shutil.which("ffmpeg")
        if found:
            return found
    exe = _try_imageio()
    if exe or not install:
        return exe
    subprocess.run([sys.executable, "-m", "pip", "install", "--quiet", "imageio-ffmpeg"],
                   check=False)
    import importlib
    importlib.invalidate_caches()
    return _try_imageio()


def ffprobe_exe() -> str | None:
    """ffprobe if the system has it. The imageio-ffmpeg build has no ffprobe;
    probe() falls back to parsing `ffmpeg -i` when this is None."""
    if os.environ.get("REELKIT_IGNORE_SYSTEM_FFMPEG"):
        return None
    return shutil.which("ffprobe")


def run_ffmpeg(args: list[str], quiet: bool = True) -> subprocess.CompletedProcess:
    exe = ffmpeg_exe()
    if not exe:
        raise RuntimeError("FFmpeg isn't available. Run scripts/preflight.py --fix first.")
    base = [exe, "-hide_banner", "-y"] + (["-loglevel", "error"] if quiet else [])
    return subprocess.run(base + args, capture_output=True, text=True)


def encoder_flags() -> list[str]:
    """H.264 if this build has libx264, else the built-in mpeg4 encoder."""
    exe = ffmpeg_exe()
    out = subprocess.run([exe, "-hide_banner", "-encoders"], capture_output=True, text=True).stdout
    if "libx264" in out:
        return ["-c:v", "libx264", "-pix_fmt", "yuv420p"]
    return ["-c:v", "mpeg4", "-q:v", "3", "-pix_fmt", "yuv420p"]


# ---------------------------------------------------------------- probing

def _probe_ffprobe(path: str) -> dict:
    out = subprocess.run([ffprobe_exe(), "-v", "error", "-print_format", "json",
                          "-show_format", "-show_streams", path],
                         capture_output=True, text=True)
    data = json.loads(out.stdout or "{}")
    info = {"duration": float(data.get("format", {}).get("duration", 0) or 0),
            "width": 0, "height": 0, "rotation": 0, "fps": 0.0, "has_audio": False,
            "created": data.get("format", {}).get("tags", {}).get("creation_time"),
            "transfer": ""}
    for s in data.get("streams", []):
        if s.get("codec_type") == "video" and not info["width"]:
            info["width"], info["height"] = s.get("width", 0), s.get("height", 0)
            info["transfer"] = s.get("color_transfer", "") or ""
            rot = s.get("tags", {}).get("rotate")
            for sd in s.get("side_data_list", []) or []:
                if "rotation" in sd:
                    rot = sd["rotation"]
            info["rotation"] = int(float(rot or 0)) % 360
            num, _, den = (s.get("avg_frame_rate") or "0/1").partition("/")
            try:
                info["fps"] = round(float(num) / float(den or 1), 2)
            except ZeroDivisionError:
                pass
        elif s.get("codec_type") == "audio":
            info["has_audio"] = True
    return info


def _probe_ffmpeg_i(path: str) -> dict:
    err = subprocess.run([ffmpeg_exe(), "-hide_banner", "-i", path],
                         capture_output=True, text=True).stderr
    info = {"duration": 0.0, "width": 0, "height": 0, "rotation": 0, "fps": 0.0,
            "has_audio": "Audio:" in err, "created": None, "transfer": ""}
    vline = next((l for l in err.splitlines() if "Video:" in l), "")
    for tr in ("arib-std-b67", "smpte2084"):
        if tr in vline:
            info["transfer"] = tr
    m = re.search(r"Duration: (\d+):(\d+):([\d.]+)", err)
    if m:
        h, mi, s = m.groups()
        info["duration"] = int(h) * 3600 + int(mi) * 60 + float(s)
    m = re.search(r"Video:.*?(\d{2,5})x(\d{2,5})", err)
    if m:
        info["width"], info["height"] = int(m.group(1)), int(m.group(2))
    m = re.search(r"([\d.]+) fps", err)
    if m:
        info["fps"] = float(m.group(1))
    m = re.search(r"rotate\s*:\s*(-?\d+)", err) or re.search(r"rotation of (-?[\d.]+)", err)
    if m:
        info["rotation"] = int(float(m.group(1))) % 360
    m = re.search(r"creation_time\s*:\s*(\S+)", err)
    if m:
        info["created"] = m.group(1)
    return info


def probe(path: str | Path) -> dict:
    """Duration (s), width/height as shown (rotation applied), fps, audio, date."""
    path = str(path)
    info = _probe_ffprobe(path) if ffprobe_exe() else _probe_ffmpeg_i(path)
    if info["rotation"] in (90, 270):
        info["width"], info["height"] = info["height"], info["width"]
    info["hdr"] = info.get("transfer") in ("arib-std-b67", "smpte2084")
    info["orientation"] = ("portrait" if info["height"] > info["width"]
                           else "landscape" if info["width"] > info["height"] else "square")
    return info


# ---------------------------------------------------------------- fonts

def font_path(role: str) -> str:
    """Path of a bundled font: title, caption, small or doodle."""
    return str(FONTS_DIR / FONT_FILES[role])


def font(role: str, size: int):
    from PIL import ImageFont
    return ImageFont.truetype(font_path(role), size)


# ---------------------------------------------------------------- folders

def workspace() -> dict:
    """Where to read uploads from and where to save work and finished files.

    claude.ai chat: uploads in /mnt/user-data/uploads, deliverables in
    /mnt/user-data/outputs. Other sandboxes: a project folder or the cwd.
    """
    ws = {"surface": "other", "uploads": None, "work": None, "outputs": None,
          "output_limit_mb": None}
    if Path("/mnt/user-data").exists():
        ws.update(surface="claude.ai chat", uploads="/mnt/user-data/uploads",
                  outputs="/mnt/user-data/outputs", output_limit_mb=30)
        ws["work"] = str(Path.home() / "reel-work")
    elif Path("/mnt/project-files").exists():
        ws.update(surface="project folder", uploads="/mnt/project-files/uploads",
                  outputs="/mnt/project-files/reels")
        ws["work"] = "/mnt/project-files/reels"
    else:
        ws["work"] = str(Path.cwd() / "reel-work")
        ws["outputs"] = ws["work"]
    return ws


def list_media(folder: str | Path) -> tuple[list[Path], list[Path]]:
    vids, pics = [], []
    for p in sorted(Path(folder).rglob("*")):
        if p.is_file():
            ext = p.suffix.lower()
            if ext in VIDEO_EXT:
                vids.append(p)
            elif ext in PHOTO_EXT:
                pics.append(p)
    return vids, pics
