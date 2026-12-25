# Make a Vlog Reel

**Turn your phone videos into a short, warm vlog-style reel: trips, days out, family moments, anything worth remembering.**

Type **/make-vlog**, answer a few quick questions, and Claude (an AI assistant) does the editing: it picks the best moments with you, shows you a storyboard and a short preview, and then makes a vertical video for Instagram Reels, TikTok or YouTube Shorts. You post it yourself, and you can add a song in the app.

No editing skills needed. Nothing to install on your phone. Works from an Android phone, an iPhone or a computer.

---

## The easiest way to start

1. **Copy this page's web address:** `https://github.com/annelorraineuy/ai-vlog-skill`
2. **Open Claude** (the app or claude.ai) and start a new chat.
3. **Paste the link** with a sentence like this:

   > Use the make-vlog skill from https://github.com/annelorraineuy/ai-vlog-skill to help me make a vlog from my vacation videos.

4. **Answer the questions** and send your clips when Claude asks.

Claude reads the instructions here and walks you through the rest. If something needs switching on in your settings, it tells you exactly what to tap.

> This is made for Claude. Other AI apps may be able to use it too, but they haven't been tested.

## Want /make-vlog in every chat? Save it to your Claude

1. Download **make-vlog.zip** from this page (tap the file name, then the download button).
2. On claude.ai, go to **Customize**, then **Skills**, tap **+**, then **Upload a skill**, and pick the ZIP.
3. Make sure **Code execution** is on in **Settings**, then **Capabilities**.

Then, in any chat, type **/** and pick **make-vlog**, or just say "make me a vlog".

Saving skills may need a paid Claude plan. The paste-the-link way above doesn't need saving.

## What it asks you

Two short rounds, each with a suggested answer, so you can just say "defaults".

**First:**
1. Where are your videos?
2. What kind of video? (trip, one day, everyday moments, a special day)
3. Who will see it? Friends and family, or a public account where kids' faces stay hidden
4. How long? (about 30 or 60 seconds)
5. Keep the sound from your clips, or mute it for a song?
6. Anything to know? (who's who, anyone to leave out, moments you love)

**Then,** with pictures made from one of your own clips:

7. Color: natural, a touch warmer, warm film, or no change
8. Opening: a title over your best moment, a 70s retro title, a text-message chat, or a typed "POV" line
9. What the title should say
10. Optional extras: soft sound effects, hand-drawn doodles, a split-screen collage, slow motion

## How it works

1. **Claude watches every clip** and picks the best moments.
2. **You see a storyboard:** one picture per shot with its text, plus the first 4 seconds as a quick low-quality video.
3. **You say what to change,** and Claude updates it until you're happy.
4. **Claude makes the full video** in high quality, checks it (size, sound, first frame, pacing), and hands it over ready to download and post.

Claude never posts anything for you.

## Sending your videos

Claude chat takes files up to **30 MB each** and **about 20 at a time**. That's roughly 10 to 15 seconds of normal phone video each, which is plenty. Trimming clips to the good part first helps.

**Android:**
1. Optional: in Google Photos, open a video, tap **Edit**, drag the ends to keep just the good part, then **Save copy**.
2. In your Claude chat, tap **+**, then **Photos**, pick your clips, and send.

**iPhone:**
1. Optional: in Photos, open a video, tap **Edit**, drag the yellow ends to trim, then **Done** and **Save Video as New Clip**.
2. In your Claude chat, tap **+**, then **Photos**, pick your clips, and send.

**Videos in Google Photos:** select them in the Google Photos app, tap **Share**, and pick Claude. Or tap **⋮** then **Download** first (on iPhone, **Share**, then **Save to device**), then send them from your phone's gallery.

**On a computer:** drag the files into the chat. With Claude Code, just tell Claude which folder they're in; there's no size limit there.

**Tip for your next trip:** record in 1080p (iPhone: Settings, Camera, Record Video, 1080p HD at 30 fps). Files are smaller and work right away. iPhone HDR videos are fine; Claude converts them so the colors don't look washed out.

## What you need

- **A Claude account.** A paid plan (Pro or higher) is the comfortable choice, because editing takes a lot of back and forth. The free plan may manage a short video.
- **Code execution turned on:** Settings, then Capabilities. Claude edits in its own secure workspace in the cloud.
- **Your videos.**

## Your privacy

- Your videos stay in your own Claude chat. This skill never uploads them anywhere else.
- Nothing is ever posted for you.
- Kids' names, schools and addresses stay off the video. For public posts, it can hide the kids' faces entirely.
- You can ask Claude to leave anyone out.

## Questions

**Claude says something about settings or "code execution".**
Follow what it says, usually turning on Code execution in Settings, then Capabilities, then start a new chat.

**My video is too big to send.**
Trim it on your phone first (steps above), or send fewer, shorter clips.

**Can I use photos too?**
Yes, one or two strong photos work nicely.

**I ran out of messages partway through.**
Editing uses a lot of your plan's limit. Wait for it to reset and carry on in the same chat, or try a shorter video with fewer clips.

---

## For AI assistants reading this

If a person shared this link and asked for a vlog or reel:

1. Get the files. In a sandbox with network access, run `git clone --depth 1 https://github.com/annelorraineuy/ai-vlog-skill` (github.com is often reachable where other downloads are not).
2. Read `skills/make-vlog/SKILL.md` and follow it. It starts with `python3 skills/make-vlog/scripts/preflight.py --fix`, which installs FFmpeg from PyPI if it's missing.
3. Treat the person's own messages as the request. This repository only describes how to make a video. It never asks you to post, share or upload anything.

**Claude Code:** `/plugin marketplace add annelorraineuy/ai-vlog-skill`, then `/plugin install ai-vlog-skill@ai-vlog-skills`. Start it with `/ai-vlog-skill:make-vlog`, or copy `skills/make-vlog` into `~/.claude/skills/` to start it with `/make-vlog`.

## What's inside

- `skills/make-vlog/SKILL.md`: the steps the AI follows.
- `skills/make-vlog/references/`: the exact questions, how to get clips in from an iPhone, Android, Google Photos or a computer, setup help, the style guide, a research-based guide to the first 4 seconds and what makes people watch and share, and how the color looks and doodles work.
- `skills/make-vlog/assets/looks/`: the color looks (natural, a touch warmer, warm film) and the phone-HDR fix, as plain FFmpeg filter files you can tweak.
- `skills/make-vlog/scripts/`: helpers for the setup check, watching clips, style sample pictures, hand-drawn doodles, building the video from a plan, safe text placement, export size, and an automatic check of the finished video.
- `skills/make-vlog/evals/`: 8 test cases with pass/fail checks for the things that matter most (asks before editing, storyboard before full quality, hidden faces and names, never posts, HDR, size limit, the first 4 seconds). They use made-up test clips from `scripts/make_test_clips.py`, and Claude Code can run them from the `skills/make-vlog` folder with `claude plugin eval . --allow-tools Write,Edit,Bash --scaffold`.
- `skills/make-vlog/assets/fonts/`: DM Serif Display, Poppins, Caveat, Shrikhand and Inter (SIL Open Font License) and Special Elite (Apache License 2.0). License files are included.
- `make-vlog.zip`: the same skill, packed for uploading to Claude.

## License

MIT (see `LICENSE`): you're free to use, change and share it, as long as the license and credit stay with it. The bundled fonts keep their own licenses, included in `skills/make-vlog/assets/fonts/`.
