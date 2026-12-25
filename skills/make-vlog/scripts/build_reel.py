#!/usr/bin/env python3
"""Build a vertical reel from a plan file. Claude edits the plan (JSON),
this script does all the FFmpeg work.

    python3 build_reel.py plan.json --storyboard out.jpg     # stills, one per shot
    python3 build_reel.py plan.json --hook out.mp4           # first 4 s, low-res
    python3 build_reel.py plan.json --preview out.mp4        # whole reel, low-res
    python3 build_reel.py plan.json --final out.mp4 [--max-mb 28]
    python3 build_reel.py plan.json --sheet draft.mp4 --fps 2   # review sheet of a render

Plan format (all keys optional except clips_dir and shots):
{
  "clips_dir": "/path/to/uploads",
  "look": "natural" | "warmer" | "film" | "none",          default "warmer" (files in assets/looks)
  "audio": "keep" | "mute",                                  default "keep"
  "sound_effects": true,                                     clicks/dings under chat or typed openers
  "end": "loop" | "fade",                                    default "loop": end on the action, no fade to black
  "hook": {"type": "title" | "chat" | "pov" | "none",
           "messages": [{"from": "them", "text": "where are you??"},
                        {"from": "me", "text": "you won't believe this"}],
           "stamp": "Today 9:41 AM",                          for chat
           "text": "POV: the kids found the pool"},           for pov
  "title": {"style": "serif" | "retro" | "none", "line1": "Summer", "line2": "at the lake",
            "sub": "July 2026", "pos": "top" | "middle" | "bottom"},
  "shots": [
    {"clip": "IMG_0101.MOV", "in": 2.0, "dur": 2.5,
     "frame": "fill" | "blur",  "x": 0.5, "y": 0.5, "zoom": 1.0,   fill = crop to fill 9:16
     "speed": 1.0,                       0.5 = half-speed slow-mo (clip sound is muted)
     "caption": "lots of dessert", "sub": "", "text_pos": "bottom",
     "place": "Old Town", "place_sub": "Lisbon",
     "gain_db": 0,
     "push": 0.12,                      gentle push-in zoom over the first 0.6 s (fill shots)
     "doodles": [{"kind": "star", "x": 820, "y": 520, "size": 46}, {"kind": "word", "text": "whoa!", "x": 540, "y": 420}]},
    {"collage": [{"clip": "a.mp4", "in": 3}, {"clip": "b.mp4", "in": 1}, {"clip": "c.mp4", "in": 0}],
     "dur": 3.0, "caption": "beach day"}
  ]
}
"""
from __future__ import annotations

import argparse
import json
import math
import os
import re
import subprocess
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import overlays as ov  # noqa: E402
import reelkit  # noqa: E402

FPS = 30
LOOKS_DIR = Path(__file__).resolve().parent.parent / "assets" / "looks"


def _load(name: str) -> str:
    p = LOOKS_DIR / f"{name}.txt"
    return p.read_text().strip() if p.exists() else ""


# Color looks live as plain FFmpeg filter files in assets/looks (see references/looks.md).
LOOKS = {name: _load(name) for name in ("none", "natural", "warmer", "film")}
# Phone HDR (iPhone HLG / Dolby Vision, some Android HDR10) looks grey and washed out
# unless it is tone-mapped to normal video first.
HDR_TO_SDR = {"arib-std-b67": _load("hdr-hlg-to-sdr"), "smpte2084": _load("hdr-pq-to-sdr")}


def run(args):
    r = reelkit.run_ffmpeg(args)
    if r.returncode:
        sys.exit("FFmpeg failed: " + r.stderr[-1500:])
    return r


def words(s: str) -> int:
    return len([w for w in re.split(r"\s+", s or "") if w])


def read_time(*texts) -> float:
    """Our rule: 1.5 s + 0.3 s per word, never under 2.5 s."""
    return max(2.5, 1.5 + 0.3 * sum(words(t) for t in texts))


class Plan:
    def __init__(self, path):
        self.p = json.loads(Path(path).read_text())
        self.dir = Path(self.p.get("clips_dir", "."))
        look = self.p.get("look", "warmer")
        self.look = LOOKS[look] if look in LOOKS else (_load(look) or LOOKS["warmer"])
        self.keep_audio = self.p.get("audio", "keep") != "mute"
        self.shots = self.p["shots"]
        self._probe = {}
        t = 0.0
        for s in self.shots:
            s["_start"] = t
            s["_out"] = s.get("dur", 2.5) / s.get("speed", 1.0)
            t += s["_out"]
        self.total = t

    def src(self, name):
        p = self.dir / name
        if not p.exists():
            sys.exit(f"Clip not found: {name}")
        return str(p)

    def info(self, name):
        if name not in self._probe:
            self._probe[name] = reelkit.probe(self.src(name))
        return self._probe[name]

    # ---------------------------------------------------------- video filters
    def pre(self, name):
        tr = self.info(name).get("transfer", "")
        return (HDR_TO_SDR[tr] + ",") if tr in HDR_TO_SDR else ""

    def grade(self):
        return (self.look + ",") if self.look else ""

    def shot_filter(self, s, W, H):
        """Return (extra_inputs, filter_complex video part ending in [v])."""
        sp = s.get("speed", 1.0)
        slow = f"setpts=PTS/{sp}," if sp != 1 else ""
        if "collage" in s:
            panels = s["collage"][:3]
            n = len(panels)
            ph = H // n
            extra, parts = [], []
            for j, p in enumerate(panels):
                if j:
                    extra += ["-ss", str(p.get("in", 0)), "-t", str(s["dur"]), "-i", self.src(p["clip"])]
                idx = 0 if j == 0 else j + 1  # input 1 is the audio source
                parts.append(f"[{idx}:v]{slow}fps={FPS},{self.pre(p['clip'])}scale={W}:{ph}:force_original_aspect_ratio=increase,"
                             f"crop={W}:{ph},{self.grade()}setsar=1,format=yuv420p,setparams=range=tv:color_primaries=bt709:color_trc=bt709:colorspace=bt709[p{j}]")
            stack = "".join(f"[p{j}]" for j in range(n))
            fh = ph * n
            pad = f",pad={W}:{H}:0:{(H - fh) // 2}" if fh != H else ""
            return extra, ";".join(parts) + f";{stack}vstack={n}{pad}[v]"
        name = s["clip"]
        z = s.get("zoom", 1.0)
        fx, fy = s.get("x", 0.5), s.get("y", 0.5)
        base = f"[0:v]{slow}fps={FPS},{self.pre(name)}"
        if s.get("frame") == "blur":
            v = (f"{base}split[a][b];[a]scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},"
                 f"boxblur=40:2,eq=brightness=-0.08[bg];[b]scale={W}:-2[fg];[bg][fg]overlay=0:(H-h)/2,"
                 f"{self.grade()}setsar=1,format=yuv420p,setparams=range=tv:color_primaries=bt709:color_trc=bt709:colorspace=bt709[v]")
        else:
            push = s.get("push", 0)
            pz = (f"scale=w='trunc(iw*(1+{push}*min(t/0.6\\,1))/2)*2':h=-2:eval=frame," if push else "")
            v = (f"{base}scale={int(W * z)}:{int(H * z)}:force_original_aspect_ratio=increase,{pz}"
                 f"crop={W}:{H}:(iw-{W})*{fx}:(ih-{H})*{fy},{self.grade()}setsar=1,format=yuv420p,setparams=range=tv:color_primaries=bt709:color_trc=bt709:colorspace=bt709[v]")
        return [], v

    def audio_filter(self, s, has_audio):
        out = s["_out"]
        sp = s.get("speed", 1.0)
        if self.keep_audio and has_audio and sp == 1:
            g = s.get("gain_db", 0)
            return (f"[1:a]aresample=48000,aformat=channel_layouts=stereo,volume={g}dB,"
                    f"afade=t=in:d=0.015,afade=t=out:st={max(0, out - 0.025):.3f}:d=0.025,"
                    f"apad,atrim=0:{out:.3f}[a]")
        return f"[1:a]atrim=0:{out:.3f}[a]"

    # ---------------------------------------------------------- render
    def render_shot(self, i, s, W, H, path, fast):
        name = s["collage"][0]["clip"] if "collage" in s else s["clip"]
        ss = s["collage"][0].get("in", 0) if "collage" in s else s.get("in", 0)
        dur_in = s["dur"]
        has_audio = self.info(name)["has_audio"]
        extra, v = self.shot_filter(s, W, H)
        use_clip_sound = has_audio and self.keep_audio and s.get("speed", 1.0) == 1
        ain = (["-ss", str(ss), "-t", str(dur_in), "-i", self.src(name)] if use_clip_sound
               else ["-f", "lavfi", "-t", f"{s['_out']:.3f}", "-i", "anullsrc=r=48000:cl=stereo"])
        a = self.audio_filter(s, has_audio)
        enc = ["-preset", "ultrafast", "-crf", "28"] if fast else ["-preset", "veryfast", "-crf", "15"]
        run(["-ss", str(ss), "-t", str(dur_in), "-i", self.src(name), *ain, *extra,
             "-filter_complex", v + ";" + a, "-map", "[v]", "-map", "[a]", "-t", f"{s['_out']:.3f}",
             *reelkit.encoder_flags(), *enc, "-r", str(FPS), "-color_primaries", "bt709", "-color_trc", "bt709",
             "-colorspace", "bt709", "-c:a", "aac", "-b:a", "192k", "-ar", "48000", path])

    def layers(self):
        """Timed overlay layers: (start, end, image or None, animated object or None)."""
        out = []
        hook = self.p.get("hook", {"type": "title"})
        ttl = self.p.get("title", {})
        anim = None
        title_at = 0.0
        if hook.get("type") == "chat" and hook.get("messages"):
            anim = ov.Chat(hook["messages"], stamp=hook.get("stamp", "Today"))
            title_at = anim.end
        elif hook.get("type") == "pov" and hook.get("text"):
            anim = ov.Typed(hook["text"])
            title_at = anim.end
        if ttl.get("style", "serif") != "none" and ttl.get("line1"):
            img = ov.title_layer(ttl.get("style", "serif"), ttl["line1"], ttl.get("line2", ""),
                                 ttl.get("sub", ""), ttl.get("pos"))
            out.append((title_at, title_at + read_time(ttl["line1"], ttl.get("line2", ""), ttl.get("sub", "")), img))
        for s in self.shots:
            t0, t1 = s["_start"], s["_start"] + s["_out"]
            if s.get("place"):
                out.append((t0, t0 + max(s["_out"], read_time(s["place"], s.get("place_sub", ""))),
                            ov.place_line(s["place"], s.get("place_sub", ""), s.get("text_pos", "top"))))
            if s.get("caption"):
                out.append((t0, t0 + max(s["_out"], read_time(s["caption"], s.get("sub", ""))),
                            ov.caption(s["caption"], s.get("text_pos", "bottom"), s.get("sub", ""))))
        # Never stack two text layers: a later one waits until the earlier one is gone.
        out.sort(key=lambda x: x[0])
        fixed, prev_end = [], (anim.end if anim and out and out[0][0] >= anim.end - 0.01 else 0.0)
        self.text_warnings = []
        for t0, t1, img in out:
            if t0 < prev_end - 0.01:
                shift = prev_end - t0
                if t1 - prev_end < 1.5:
                    self.text_warnings.append(f"text at {t0:.1f}s was dropped: it would overlap the text before it")
                    continue
                self.text_warnings.append(f"text at {t0:.1f}s now starts at {prev_end:.1f}s to avoid overlapping text ({shift:.1f}s later)")
                t0 = prev_end
            fixed.append((t0, t1, img))
            prev_end = t1
        return fixed, anim

    def build(self, out_path, W, H, fast, until=None, max_mb=None):
        out_path = str(out_path)
        total = min(self.total, until) if until else self.total
        shots = [s for s in self.shots if s["_start"] < total]
        with tempfile.TemporaryDirectory() as td:
            parts = []
            for i, s in enumerate(shots):
                p = os.path.join(td, f"s{i:02d}.mp4")
                self.render_shot(i, s, W, H, p, fast)
                parts.append(p)
            lst = os.path.join(td, "list.txt")
            Path(lst).write_text("".join(f"file '{p}'\n" for p in parts))
            base = os.path.join(td, "base.mp4")
            run(["-f", "concat", "-safe", "0", "-i", lst, "-c", "copy", base])

            layers, anim = self.layers()
            inputs, chain, k = ["-i", base], [], 1
            last = "[0:v]"
            warn = []
            if anim and anim.end > 0:
                fdir = os.path.join(td, "anim")
                os.makedirs(fdir)
                nfr = int(math.ceil(min(anim.end, total) * FPS))
                for n in range(nfr):
                    anim.frame(n / FPS).save(os.path.join(fdir, f"a{n:04d}.png"))
                inputs += ["-framerate", str(FPS), "-i", os.path.join(fdir, "a%04d.png")]
                chain.append(f"[{k}:v]format=rgba,scale={W}:{H}[l{k}];{last}[l{k}]overlay=eof_action=pass[o{k}]")
                last = f"[o{k}]"
                k += 1
            for t0, t1, img in layers:
                if t0 >= total:
                    continue
                t1 = min(t1, total)
                png = os.path.join(td, f"ov{k}.png")
                img.save(png)
                from safe_area import check
                issues = check(png)
                if issues:
                    warn.append(f"text at {t0:.1f}s: " + "; ".join(issues))
                d = t1 - t0
                nfr = max(1, int(math.ceil(total * FPS)) + 1)
                inputs += ["-i", png]   # decoded once, then repeated in memory by the loop filter
                chain.append(f"[{k}:v]format=rgba,scale={W}:{H},loop=loop={nfr - 1}:size=1:start=0,"
                             f"setpts=N/{FPS}/TB,fade=t=in:st={t0:.3f}:d=0.2:alpha=1,"
                             f"fade=t=out:st={max(t0, t1 - 0.3):.3f}:d=0.3:alpha=1[l{k}];"
                             f"{last}[l{k}]overlay=enable='between(t,{t0:.3f},{t1:.3f})':eof_action=pass[o{k}]")
                last = f"[o{k}]"
                k += 1
            import doodles
            for si, s_ in enumerate(shots):
                items = s_.get("doodles")
                if not items:
                    continue
                t0 = s_["_start"]
                t1 = min(t0 + s_["_out"], total)
                for n, fr in enumerate(doodles.frames(items, si)):
                    fr.save(os.path.join(td, f"dd{si}_{n}.png"))
                from safe_area import check
                issues = check(os.path.join(td, f"dd{si}_0.png"))
                if issues:
                    warn.append(f"doodles on shot {si + 1}: " + "; ".join(issues))
                inputs += ["-stream_loop", "-1", "-framerate", "8", "-i", os.path.join(td, f"dd{si}_%d.png")]
                chain.append(f"[{k}:v]format=rgba,scale={W}:{H},fps={FPS},trim=duration={total:.3f},setpts=PTS-STARTPTS,"
                             f"fade=t=in:st={t0:.3f}:d=0.15:alpha=1,fade=t=out:st={max(t0, t1 - 0.2):.3f}:d=0.2:alpha=1[l{k}];"
                             f"{last}[l{k}]overlay=enable='between(t,{t0:.3f},{t1:.3f})':eof_action=pass[o{k}]")
                last = f"[o{k}]"
                k += 1
            # sound: clip audio (+ optional effects), evened out, same length as the video
            afil = "[0:a]"
            if self.p.get("sound_effects", True) and anim:
                wav = os.path.join(td, "sfx.wav")
                ov.write_sfx([e for e in anim.sounds() if e[0] < total], total, wav)
                inputs += ["-i", wav]
                chain.append(f"[0:a][{k}:a]amix=inputs=2:duration=first:normalize=0[am]")
                afil = "[am]"
                k += 1
            norm = "loudnorm=I=-16:TP=-1.5:LRA=11," if self.keep_audio else ""
            # Ending: "loop" (default) ends on the action with only a tiny sound fade, so the replay
            # feels seamless; "fade" fades picture and sound out over 0.6 s.
            fade_end = self.p.get("end", "loop") == "fade" and not until
            afd = 0.6 if fade_end else 0.08
            chain.append(f"{afil}{norm}afade=t=out:st={max(0, total - afd):.3f}:d={afd},apad,atrim=0:{total:.3f}[aout]")
            vend = (f"{last}fade=t=out:st={max(0, total - 0.6):.3f}:d=0.6,format=yuv420p[vout]" if fade_end
                    else f"{last}format=yuv420p[vout]")
            chain.append(vend)
            enc = ["-preset", "veryfast", "-crf", "27"] if fast else ["-preset", "medium", "-crf", "19"]
            if max_mb and not fast:
                # cap the bitrate so the file lands under the limit in one pass
                kbps = int(max_mb * 8000 * 0.93 / total - 192)
                enc += ["-maxrate", f"{max(1500, min(kbps, 8000))}k", "-bufsize", f"{max(3000, min(kbps, 8000) * 2)}k"]
            tmp_out = out_path if not max_mb else os.path.join(td, "full.mp4")
            run([*inputs, "-filter_complex", ";".join(chain), "-map", "[vout]", "-map", "[aout]",
                 "-t", f"{total:.3f}", *reelkit.encoder_flags(), *enc, "-r", str(FPS),
                 "-c:a", "aac", "-b:a", "128k" if fast else "192k", "-movflags", "+faststart", tmp_out])
            if max_mb and os.path.getsize(tmp_out) <= max_mb * 1e6:
                import shutil
                shutil.move(tmp_out, out_path)
            elif max_mb:
                r = subprocess.run([sys.executable, str(Path(__file__).parent / "fit_size.py"), tmp_out, out_path,
                                    "--max-mb", str(max_mb)], capture_output=True, text=True)
                print(r.stdout.strip())
        v, a = stream_lengths(out_path)
        mb = os.path.getsize(out_path) / 1e6
        print(f"{out_path}: {total:.1f}s, {W}x{H}, {mb:.1f} MB; video {v:.2f}s, sound {a:.2f}s"
              + ("" if abs(v - a) < 0.08 else "  <-- SOUND AND VIDEO LENGTHS DIFFER, fix before sending"))
        for w in warn:
            print("SAFE AREA:", w)
        for w in getattr(self, "text_warnings", []):
            print("TEXT:", w)

    # ---------------------------------------------------------- storyboard
    def storyboard(self, out_path, cols=4, tw=270):
        from PIL import Image, ImageDraw
        th = tw * 16 // 9
        layers, anim = self.layers()
        tiles = []
        with tempfile.TemporaryDirectory() as td:
            for i, s in enumerate(self.shots):
                name = s["collage"][0]["clip"] if "collage" in s else s["clip"]
                ss = (s["collage"][0].get("in", 0) if "collage" in s else s.get("in", 0)) + s["dur"] / 2
                extra, v = self.shot_filter({**s, "speed": 1.0, "dur": 0.2,
                                             "collage": [{**p, "in": p.get("in", 0) + s["dur"] / 2}
                                                         for p in s["collage"]]} if "collage" in s
                                            else {**s, "speed": 1.0}, 1080, 1920)
                png = os.path.join(td, f"f{i}.png")
                run(["-ss", f"{ss:.3f}", "-i", self.src(name), "-f", "lavfi", "-i", "anullsrc",
                     *extra, "-filter_complex", v, "-map", "[v]", "-frames:v", "1", png])
                im = Image.open(png).convert("RGBA")
                mid = s["_start"] + min(s["_out"] / 2, 1.0)
                if anim and mid < anim.end:
                    im.alpha_composite(anim.frame(min(mid + 1.0, anim.end - 0.4)))
                for t0, t1, img in layers:
                    if t0 <= mid < t1:
                        im.alpha_composite(img)
                if s.get("doodles"):
                    import doodles
                    im.alpha_composite(doodles.render(s["doodles"], i * 7))
                label = s.get("caption", "") or s.get("place", "")
                if not label and i == 0:
                    label = self.p.get("hook", {}).get("type", "title") + " opening"
                tiles.append((i + 1, s["_out"], label, im.convert("RGB").resize((tw, th))))
        rows = math.ceil(len(tiles) / cols)
        lab = 40
        sheet = Image.new("RGB", (cols * (tw + 10) + 10, rows * (th + lab + 10) + 10), (24, 24, 24))
        d = ImageDraw.Draw(sheet)
        f = reelkit.font("small", 18)
        for n, (num, dur, cap, im) in enumerate(tiles):
            x = 10 + (n % cols) * (tw + 10)
            y = 10 + (n // cols) * (th + lab + 10)
            sheet.paste(im, (x, y))
            d.text((x + 4, y + th + 6), f"{num}  {dur:.1f}s  {cap[:22]}", fill=(240, 240, 240), font=f)
        sheet.save(out_path, quality=85)
        print(f"{out_path}: {len(tiles)} shots, {self.total:.1f}s total")
        # Same text checks as a render, so problems show up before the storyboard goes out.
        from safe_area import check
        with tempfile.TemporaryDirectory() as td:
            for t0, t1, img in layers:
                png = os.path.join(td, "t.png")
                img.save(png)
                issues = check(png)
                if issues:
                    print(f"SAFE AREA: text at {t0:.1f}s: " + "; ".join(issues))
            for i, s in enumerate(self.shots):
                if s.get("doodles"):
                    import doodles
                    doodles.render(s["doodles"], 0).save(png)
                    issues = check(png)
                    if issues:
                        print(f"SAFE AREA: doodles on shot {i + 1}: " + "; ".join(issues))
                if s.get("frame") == "blur" and (s.get("caption") or s.get("place")) and s.get("text_pos", "bottom") != "top":
                    print(f"TEXT: shot {i + 1} is a blur frame; text at '{s.get('text_pos', 'bottom')}' may sit on the clip, use top")
        for w in getattr(self, "text_warnings", []):
            print("TEXT:", w)


def stream_lengths(path):
    exe = reelkit.ffmpeg_exe()

    def length(sel):
        r = subprocess.run([exe, "-hide_banner", "-i", path, "-map", sel, "-f", "null", "-"],
                           capture_output=True, text=True)
        t = re.findall(r"time=(\d+):(\d+):([\d.]+)", r.stderr)
        if not t:
            return 0.0
        h, m, s = t[-1]
        return int(h) * 3600 + int(m) * 60 + float(s)

    return length("0:v:0"), length("0:a:0")


def review_sheet(video, out, fps=2.0):
    sys.argv = ["inventory", "--every", str(1 / fps)]
    import inventory
    info = reelkit.probe(video)
    n = inventory.sheet(Path(video), info, Path(out), 1 / fps)
    o = Path(out)
    files = [o] if o.exists() else sorted(o.parent.glob(f"{o.stem}_*{o.suffix}"))
    print(f"{', '.join(str(f) for f in files)}: {n} frames at {fps}/s")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("plan")
    g = ap.add_mutually_exclusive_group(required=True)
    g.add_argument("--storyboard")
    g.add_argument("--hook")
    g.add_argument("--preview")
    g.add_argument("--final")
    g.add_argument("--sheet")
    ap.add_argument("--seconds", type=float, default=4.0, help="hook preview length")
    ap.add_argument("--max-mb", type=float, default=None)
    ap.add_argument("--fps", type=float, default=2.0)
    ap.add_argument("--out", help="output for --sheet")
    a = ap.parse_args()
    if not reelkit.ffmpeg_exe():
        sys.exit("FFmpeg missing: run preflight.py --fix first.")
    if a.sheet:
        review_sheet(a.sheet, a.out or str(Path(a.sheet).with_suffix(".jpg")), a.fps)
        return
    plan = Plan(a.plan)
    if a.storyboard:
        plan.storyboard(a.storyboard)
    elif a.hook:
        plan.build(a.hook, 540, 960, fast=True, until=a.seconds)
    elif a.preview:
        plan.build(a.preview, 540, 960, fast=True)
    else:
        plan.build(a.final, 1080, 1920, fast=False, max_mb=a.max_mb)


if __name__ == "__main__":
    main()
