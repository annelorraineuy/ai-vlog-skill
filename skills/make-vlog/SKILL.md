---
name: make-vlog
description: Turn someone's phone videos (a trip, a day out, everyday or family moments) into a warm vlog-style 9:16 reel for Instagram Reels, TikTok or YouTube Shorts. Use when someone types /make-vlog or asks for a vlog, reel, recap or highlight video from their clips. Asks a few friendly questions first, sets up its own tools, shows a storyboard and a 4-second preview, then makes the full-quality video for them to post. Built for beginners on a phone.
compatibility: Needs Claude's code execution with network access to package managers (installs FFmpeg from PyPI if missing). Works in Claude on web, desktop, iOS and Android, and in Claude Code. Nothing is installed on the person's device.
metadata:
  version: "4.1"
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
Send round 1 from `references/questions.md` word for word: where the videos are, what kind of video, who will see it (faces fine or hidden), length, clip sound, anything to know, and the four-step "how it works". Reuse answers from memory or the chat and say so. If their message already answers every round-1 question, skip the round-1 message and say in one line what you took from it. Then get the clips: uploads by default (`references/getting-clips-in.md` for their phone, 30 MB and 20-file limits), album links only if preflight `--album` passed.

## 3. Watch every clip once
`python3 <skill>/scripts/inventory.py <uploads> <work>` writes `inventory.md` and contact sheets (1 frame a second; `--every 2` for long clips). Look at every sheet once and write the usable moments (seconds, angle, who, why) into `inventory.md`. From then on work from those notes.
- Look for reactions, kids' faces (or, if hidden, backs of heads, hands, feet, scenery), first tries, animals, naps, big views. Two or three angles per big moment.
- Reject shots where someone is cut off, an expression is unkind, or the color is badly off.
- **Faces hidden:** a face can flash by in a quarter second. Before choosing a moment, run `inventory.py <uploads> <work> --clip <name> --every 0.25` (writes a close-up sheet, leaves your notes alone) and pick in/out points that stay clear.
- Clips marked HDR are fixed automatically. Clips marked "barely moves" get at most 1.5 s, or a push-in. Look at photos too; use one or two only if they're strong.

## 4. Round 2 questions, with pictures from their own clip
Run `scripts/style_samples.py` on their best clip and send round 2 from `references/questions.md` (color, opening, title words, extras) with `looks.jpg` and `openers.jpg`. If they said "defaults" or asked to go straight to the storyboard, skip round 2: use its defaults (plain "warm" means *a touch warmer*), and name your picks in the storyboard message so they can change them.

## 5. Plan, storyboard and 4-second preview
Read `references/style.md` and `references/hooks-and-engagement.md` (the first 4 seconds decide whether anyone keeps watching). Open `references/looks.md` only to tweak a look and `references/doodles.md` only if they want doodles. Write `plan.json` (format at the top of `scripts/build_reel.py`): look, audio, hook, title and the shot list. Then:
- `build_reel.py plan.json --storyboard <work>/storyboard.jpg`
- `build_reel.py plan.json --hook <work>/hook.mp4` (first 4 s, 540x960)
The storyboard prints TEXT and SAFE AREA warnings for the whole reel. To see the hook's timing, make `build_reel.py plan.json --sheet <work>/hook.mp4 --fps 4 --out <work>/hook-sheet.jpg` and run `check_reel.py <work>/hook.mp4 --plan plan.json --hook`. Look at all of it yourself first against the checklist at the end of `hooks-and-engagement.md` (frame 1, best clips up front, works with sound off, faces, text over the subject), fix, then send them with the "after the storyboard" message. Changes are edits to `plan.json` and a re-run.

## 6. Full video
On their OK: `build_reel.py plan.json --final <outputs>/<name>.mp4` plus `--max-mb 28` when `output_limit_mb` is set or they'll download it from a Claude chat or phone app (30 MB per file). It converts phone HDR to normal color, evens out the sound and checks that sound and video are the same length; if it flags a mismatch, fix it before sending. Run `python3 <skill>/scripts/check_reel.py <final> --plan plan.json` (add `--max-mb 28` in Claude chat, `--faces-hidden` for public posts) and fix anything it marks FAIL. Make a review sheet (`build_reel.py plan.json --sheet <final> --fps 2 --out <work>/review.jpg`, or `--fps 4` when faces are hidden) and look over the whole video once against the hook, pacing, faces and text rules. Then send the "after the final" message with two caption ideas. Save their picks to memory so the next vlog needs fewer questions; if you can't save, list the picks in that message so they can reuse them.

## Working lean
- Images cost the most: look at each sheet once, write notes, reopen only for a decision.
- Scripts print one or two lines; never print whole files or long logs.
- All changes go through `plan.json`; never write a second build script.
- One message per round of questions; storyboard and hook go together.
