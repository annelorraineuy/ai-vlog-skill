#!/usr/bin/env python3
"""Re-encode a finished reel so it fits under a size limit, at the best
quality that fits. Use it for the final file when the place you deliver to
caps file size (Claude chat downloads: 30 MB per file).

    python3 scripts/fit_size.py <in.mp4> <out.mp4> [--max-mb 28] [--size 1080x1920]

Two-pass H.264 at a bitrate worked out from the reel's length. Instagram,
TikTok and YouTube re-compress uploads anyway, so a 60 to 90 s reel at
roughly 2.5 to 3.5 Mbps looks the same once posted.
"""
from __future__ import annotations

import argparse
import os
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import reelkit  # noqa: E402


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("src")
    ap.add_argument("dst")
    ap.add_argument("--max-mb", type=float, default=28.0)
    ap.add_argument("--size", default="1080x1920")
    ap.add_argument("--audio-kbps", type=int, default=128)
    a = ap.parse_args()

    dur = reelkit.probe(a.src)["duration"]
    if dur <= 0:
        print("Couldn't read the reel's length.")
        return 1
    budget_kbit = a.max_mb * 8000 * 0.96           # 4% for container overhead
    v_kbps = int(budget_kbit / dur - a.audio_kbps)
    v_kbps = min(v_kbps, 8000)
    if v_kbps < 900:
        print(f"A {dur:.0f}s reel can't fit in {a.max_mb} MB at a watchable quality. "
              "Split it in two or shorten it.")
        return 1
    w, h = a.size.split("x")
    vf = f"scale={w}:{h}:force_original_aspect_ratio=decrease,pad={w}:{h}:(ow-iw)/2:(oh-ih)/2,setsar=1"
    enc = reelkit.encoder_flags()
    with tempfile.TemporaryDirectory() as td:
        log = os.path.join(td, "pass")
        common = ["-i", a.src, "-vf", vf, *enc, "-b:v", f"{v_kbps}k",
                  "-maxrate", f"{int(v_kbps * 1.5)}k", "-bufsize", f"{v_kbps * 2}k"]
        if "libx264" in enc:
            common += ["-preset", "slow", "-passlogfile", log]
            r1 = reelkit.run_ffmpeg(common + ["-pass", "1", "-an", "-f", "mp4", os.devnull])
            if r1.returncode != 0:
                print(r1.stderr[-400:])
                return 1
            common += ["-pass", "2"]
        r2 = reelkit.run_ffmpeg(common + ["-c:a", "aac", "-b:a", f"{a.audio_kbps}k",
                                          "-movflags", "+faststart", a.dst])
        if r2.returncode != 0:
            print(r2.stderr[-400:])
            return 1
    mb = os.path.getsize(a.dst) / 1e6
    print(f"{a.dst}: {mb:.1f} MB, {dur:.0f}s at {v_kbps} kbps video"
          + ("" if mb <= a.max_mb else f" (still over {a.max_mb} MB: run again with a lower --max-mb)"))
    return 0 if mb <= a.max_mb else 2


if __name__ == "__main__":
    sys.exit(main())
