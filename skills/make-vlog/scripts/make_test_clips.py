#!/usr/bin/env python3
"""Make a small set of made-up phone clips for testing the skill (used by the
evals). No real footage: moving patterns, a tagged iPhone-style HDR clip, a
landscape clip, a silent clip and a still photo.

    python3 make_test_clips.py <folder>
"""
from __future__ import annotations

import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import reelkit  # noqa: E402

CLIPS = [
    # name, lavfi source, seconds, extra output flags
    ("IMG_0001.mp4", "mandelbrot=s=720x1280:rate=30", 6, []),
    ("IMG_0002.mp4", "gradients=s=720x1280:speed=0.03:rate=30", 6, []),
    ("IMG_0003.mp4", "testsrc2=s=1280x720:rate=30", 6, []),                  # landscape
    ("IMG_0004.mp4", "life=s=360x640:mold=10:ratio=0.2:rate=30,scale=720:1280:flags=neighbor", 5, ["-an"]),  # silent
    ("IMG_0005.mov", "smptehdbars=s=720x1280:rate=30", 5,                      # iPhone-style HDR (HLG)
     ["-color_primaries", "bt2020", "-color_trc", "arib-std-b67", "-colorspace", "bt2020nc"]),
    ("IMG_0006.mp4", "cellauto=s=720x1280:rule=110:rate=30", 5, []),
]


def main() -> int:
    out = Path(sys.argv[1] if len(sys.argv) > 1 else "clips")
    out.mkdir(parents=True, exist_ok=True)
    exe = reelkit.ffmpeg_exe(install=True)
    if not exe:
        print("FFmpeg not available")
        return 1
    for name, src, secs, extra in CLIPS:
        cmd = [exe, "-v", "error", "-y", "-f", "lavfi", "-i", f"{src}", "-t", str(secs)]
        if "-an" not in extra:
            cmd += ["-f", "lavfi", "-i", f"sine=frequency=330:sample_rate=48000:duration={secs}"]
        cmd += ["-c:v", "libx264", "-preset", "veryfast", "-crf", "28", "-pix_fmt", "yuv420p"]
        cmd += [e for e in extra if e != "-an"]
        cmd += (["-an"] if "-an" in extra else ["-c:a", "aac", "-b:a", "96k", "-shortest"])
        cmd += [str(out / name)]
        subprocess.run(cmd, check=True)
    photo = out / "IMG_0007.jpg"
    subprocess.run([exe, "-v", "error", "-y", "-f", "lavfi", "-i", "testsrc=s=1080x1440", "-frames:v", "1", str(photo)],
                   check=True)
    print(f"{len(CLIPS)} clips and 1 photo in {out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
