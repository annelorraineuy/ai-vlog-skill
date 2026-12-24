#!/usr/bin/env python3
"""Setup check for the family-vlog-reel skill. Run it before anything else.

    python3 scripts/preflight.py          # check only
    python3 scripts/preflight.py --fix    # also install what's missing (FFmpeg, Pillow)

It prints a short report for Claude to turn into plain words for the person,
then one JSON line (starting with PREFLIGHT_JSON) with the details.
Exit code 0 = ready, 1 = something must be fixed first.
"""
from __future__ import annotations

import argparse
import json
import os
import shutil
import subprocess
import sys
import tempfile
import urllib.error
import urllib.request
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import reelkit  # noqa: E402

OK, WARN, FAIL = "OK", "WARN", "FAIL"
results: list[dict] = []


def add(check: str, status: str, detail: str, fix: str = "") -> None:
    results.append({"check": check, "status": status, "detail": detail, "fix": fix})


def reachable(url: str, timeout: float = 6.0) -> tuple[bool, str]:
    req = urllib.request.Request(url, method="HEAD", headers={"User-Agent": "reel-preflight"})
    try:
        with urllib.request.urlopen(req, timeout=timeout) as r:
            return True, str(r.status)
    except urllib.error.HTTPError as e:
        # The site answered (even 4xx from the site itself means the network path works),
        # unless it's the sandbox proxy refusing the host.
        if e.code in (403, 407) and "proxy" in str(e.headers).lower():
            return False, f"blocked ({e.code})"
        return True, str(e.code)
    except Exception as e:  # URLError, tunnel refused, timeout
        msg = str(getattr(e, "reason", e))
        return False, ("blocked" if "403" in msg or "Tunnel" in msg else msg)[:80]


def check_ffmpeg(fix: bool) -> None:
    exe = reelkit.ffmpeg_exe(install=fix)
    if not exe:
        add("FFmpeg (the video editor)", FAIL, "not installed",
            "Run this check again with --fix. If that fails too, network access is "
            "probably off: in Claude, open Settings > Capabilities and turn on code "
            "execution and network access, then start a new chat.")
        return
    ver = subprocess.run([exe, "-version"], capture_output=True, text=True).stdout.split("\n")[0]
    # Real test: make a 1-second clip with picture and sound.
    with tempfile.TemporaryDirectory() as td:
        out = os.path.join(td, "t.mp4")
        r = reelkit.run_ffmpeg(["-f", "lavfi", "-i", "testsrc2=size=540x960:rate=30",
                                "-f", "lavfi", "-i", "sine=frequency=440",
                                "-t", "1", *reelkit.encoder_flags(), "-c:a", "aac",
                                "-shortest", out])
        if r.returncode != 0 or not os.path.exists(out):
            add("FFmpeg (the video editor)", FAIL, f"found but a test render failed: {r.stderr[-200:]}",
                "Try --fix to install the bundled FFmpeg build instead.")
            return
    h264 = "libx264" in " ".join(reelkit.encoder_flags())
    add("FFmpeg (the video editor)", OK if h264 else WARN,
        f"{ver} at {exe}" + ("" if h264 else " (no H.264 encoder, quality will be lower)"))
    if not reelkit.ffprobe_exe():
        add("ffprobe", OK, "not present; the scripts read clip details through ffmpeg instead")


def check_pillow(fix: bool) -> None:
    try:
        import PIL  # noqa: F401
        add("Pillow (for text and doodles)", OK, f"version {PIL.__version__}")
    except ImportError:
        if fix:
            subprocess.run([sys.executable, "-m", "pip", "install", "--quiet", "pillow"], check=False)
            try:
                import importlib
                importlib.invalidate_caches()
                import PIL  # noqa: F401,F811
                add("Pillow (for text and doodles)", OK, "installed just now")
                return
            except ImportError:
                pass
        add("Pillow (for text and doodles)", FAIL, "not installed",
            "Run again with --fix (needs network access to PyPI).")


def check_numpy(fix: bool) -> None:
    try:
        import numpy  # noqa: F401
        add("NumPy (for sound effects)", OK, f"version {numpy.__version__}")
    except ImportError:
        if fix:
            subprocess.run([sys.executable, "-m", "pip", "install", "--quiet", "numpy"], check=False)
        try:
            import importlib
            importlib.invalidate_caches()
            import numpy  # noqa: F401,F811
            add("NumPy (for sound effects)", OK, "installed just now")
        except ImportError:
            add("NumPy (for sound effects)", WARN, "missing; sound effects will be skipped",
                "Run again with --fix, or skip sound effects.")


def check_heic() -> None:
    try:
        import pillow_heif  # noqa: F401
        add("iPhone photos (HEIC)", OK, "pillow-heif present")
    except ImportError:
        add("iPhone photos (HEIC)", WARN, "can't open .HEIC stills yet",
            "Only matters if they share iPhone photos: pip install pillow-heif, "
            "or ask them to share as JPEG ('Most Compatible').")


def check_fonts() -> None:
    try:
        from PIL import ImageFont
        bad = []
        for role in reelkit.FONT_FILES:
            try:
                ImageFont.truetype(reelkit.font_path(role), 40)
            except Exception:
                bad.append(role)
        if bad:
            add("Fonts", FAIL, f"missing bundled fonts: {', '.join(bad)}",
                "Re-upload the skill ZIP; the assets/fonts folder is incomplete.")
        else:
            add("Fonts", OK, "bundled title, caption and doodle fonts load")
    except ImportError:
        add("Fonts", WARN, "skipped until Pillow is installed")


def check_disk(ws: dict) -> None:
    target = ws["work"] or str(Path.cwd())
    probe_dir = target if os.path.isdir(target) else str(Path(target).parent)
    if not os.path.isdir(probe_dir):
        probe_dir = str(Path.cwd())
    free_gb = shutil.disk_usage(probe_dir).free / 1e9
    status = OK if free_gb >= 4 else WARN if free_gb >= 1.5 else FAIL
    add("Free space", status, f"{free_gb:.1f} GB free",
        "" if status == OK else "Work in smaller batches: one day or one outing per reel, "
        "and delete frame grabs once picks are made.")


def check_network(album: bool) -> None:
    ok, why = reachable("https://pypi.org/simple/imageio-ffmpeg/")
    add("Network: installs (PyPI)", OK if ok else WARN, why,
        "" if ok else "Installs won't work. Turn on network access in Settings > Capabilities.")
    if not album:
        return
    # Only when the person chose a Google Photos or Drive link: can the files be downloaded here?
    ok, why = reachable("https://lh3.googleusercontent.com/")
    add("Network: Google Photos / Drive file downloads", OK if ok else WARN, why,
        "" if ok else "Clips can't be pulled from a shared album link here. Use uploads "
        "instead, or allow *.googleusercontent.com (see references/getting-clips-in.md).")


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--fix", action="store_true", help="install FFmpeg and Pillow if missing")
    ap.add_argument("--offline", action="store_true", help="skip network checks")
    ap.add_argument("--album", action="store_true",
                    help="also check that Google Photos / Drive files can be downloaded")
    args = ap.parse_args()

    ws = reelkit.workspace()
    add("Where we're working", OK,
        f"{ws['surface']}: uploads {ws['uploads'] or '-'}, work {ws['work']}, finished files {ws['outputs']}"
        + (f"; each finished file must be under {ws['output_limit_mb']} MB" if ws["output_limit_mb"] else ""))
    check_ffmpeg(args.fix)
    check_pillow(args.fix)
    check_fonts()
    check_numpy(args.fix)
    check_heic()
    check_disk(ws)
    if not args.offline:
        check_network(args.album)

    ready = not any(r["status"] == FAIL for r in results)
    mark = {OK: "[ok]  ", WARN: "[note]", FAIL: "[fix] "}
    print("Reel setup check:", "READY" if ready else "NOT READY YET")
    for r in results:
        print(f"{mark[r['status']]} {r['check']}: {r['detail']}")
        if r["fix"]:
            print(f"        -> {r['fix']}")
    print("PREFLIGHT_JSON " + json.dumps({"ready": ready, "workspace": ws, "checks": results}))
    return 0 if ready else 1


if __name__ == "__main__":
    sys.exit(main())
