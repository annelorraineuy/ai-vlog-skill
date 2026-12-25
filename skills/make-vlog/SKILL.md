---
name: make-vlog
description: Turn someone's phone videos (a trip, a day out, everyday or family moments) into a warm vlog-style 9:16 reel for Instagram Reels, TikTok or YouTube Shorts. Use when someone types /make-vlog or asks for a vlog, reel, recap or highlight video from their clips. Asks a few friendly questions first, sets up its own tools, shows a storyboard and a 4-second preview, then makes the full-quality video for them to post. Built for beginners on a phone.
compatibility: Needs Claude's code execution with network access to package managers (installs FFmpeg from PyPI if missing). Works in Claude on web, desktop, iOS and Android, and in Claude Code. Nothing is installed on the person's device.
metadata:
  version: "4.0"
---

# Make a vlog

Make a reel the person will want to look back on: real moments, warm and fun, nothing made up. They may not be technical and may be on a phone. They should never see a command, a file path or an error; you put everything in plain words.

## Ground rules
- Never post anything. They upload the video and add any song in the app.
- Never use AI background fill or generated footage.
- Ask before sharing or uploading anything outside the chat or their own folders.
- Keep kids' full names, schools, home address and other identifying details off screen.
- Leave out anyone they ask to leave out.

## 1. Setup check, quietly, first
Run `python3 <skill>/scripts/preflight.py --fix` (add `--album` if they chose a shared link). It installs FFmpeg and Pillow if missing and tests a real render. If READY, say nothing about it. If not, give one plain fix at a time from `references/setup-help.md`. Note the `workspace` paths and `output_limit_mb` from its JSON line.

## 2. Round 1 questions, then the clips
Send round 1 from `references/questions.md` word for word: where the videos are, what kind of video, who will see it (faces fine or hidden), length, clip sound, anything to know, and the four-step "how it works". Reuse answers from memory or the chat and say so. Then get the clips: uploads by default (`references/getting-clips-in.md` for their phone, 30 MB and 20-file limits), album links only if preflight `--album` passed.

## 3. Watch every clip once
`python3 <skill>/scripts/inventory.py <uploads> <work>` writes `inventory.md` and contact sheets (1 frame a second; `--every 2` for long clips). Look at every sheet once and write the usable moments (seconds, angle, who, why) into `inventory.md`. From then on work from those notes.
- Look for reactions, kids' faces (or, if hidden, backs of heads, hands, feet, scenery), first tries, animals, naps, big views. Two or three angles per big moment.
- Reject shots where someone is cut off, an expression is unkind, or the color is badly off.
- **Faces hidden:** a face can flash by in a quarter second. Before choosing a moment, check its range with `--every 0.25` on that clip, and pick in/out points that stay clear.

## 4. Round 2 questions, with pictures from their own clip
Run `scripts/style_samples.py` on their best clip and send round 2 from `references/questions.md` (color, opening, title words, extras) with `looks.jpg` and `openers.jpg`.

## 5. Plan, storyboard and 4-second preview
Read `references/style.md`. Write `plan.json` (format at the top of `scripts/build_reel.py`): look, audio, hook, title and the shot list. Then:
- `build_reel.py plan.json --storyboard <work>/storyboard.jpg`
- `build_reel.py plan.json --hook <work>/hook.mp4` (first 4 s, 540x960)
Look at both yourself first (hook, faces, text over the subject, readable timing), fix, then send them with the "after the storyboard" message. Changes are edits to `plan.json` and a re-run. The builder prints TEXT and SAFE AREA warnings; fix them before sending.

## 6. Full video
On their OK: `build_reel.py plan.json --final <outputs>/<name>.mp4` plus `--max-mb 28` when `output_limit_mb` is set (Claude chat: 30 MB per file). It converts phone HDR to normal color, evens out the sound and checks that sound and video are the same length; if it flags a mismatch, fix it before sending. Make a review sheet (`--sheet <final> --fps 2`, or `--fps 4` when faces are hidden) and look over the whole video once against the hook, pacing, faces and text rules. Then send the "after the final" message and offer two captions. Save their picks to memory so the next vlog needs fewer questions.

## Working lean
- Images cost the most: look at each sheet once, write notes, reopen only for a decision.
- Scripts print one or two lines; never print whole files or long logs.
- All changes go through `plan.json`; never write a second build script.
- One message per round of questions; storyboard and hook go together.
