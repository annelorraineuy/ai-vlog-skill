# Getting clips in from a phone

Pick the first way that works where you're running. Tell the person only the steps for their phone.

## Limits to plan around (Claude chat)
- Each file in the code sandbox can be at most **30 MB**, and a chat takes up to 20 files at a time.
- Rough phone sizes: 1080p at 30 fps is about 60 to 130 MB a minute; 4K is 3 to 6 times that. So a 10 to 15 s clip in 1080p usually fits, a long 4K clip doesn't.
- Fixes, easiest first: (1) trim each clip to the good part on the phone before sending, (2) pick fewer, shorter clips (15 to 20 strong ones are plenty for a reel), (3) for future trips, record in 1080p.

## Android (Claude app)
1. Optional: in Google Photos, open a clip, tap **Edit**, drag the ends to trim to the good part, **Save copy**.
2. In the Claude chat, tap **+**, then **Photos** (or **Files** for Drive/Downloads), select up to 20 clips, send.
3. Future trips, smaller files: Camera app, **Settings**, video resolution **1080p** (FHD).

## iPhone or iPad (Claude app)
1. Optional: in Photos, open a clip, tap **Edit**, drag the yellow ends to trim, **Done**, **Save Video as New Clip**.
2. In the Claude chat, tap **+**, then **Photos** (or **Files**), select up to 20 clips, send.
3. If clips look washed out or won't open: Settings, **Camera**, **Formats**, **Most Compatible**; and Settings, Camera, **Record Video**, **1080p HD at 30 fps**. These only affect new videos.

## Computer
Drag the files into the chat. Same 30 MB limit per file.

## Shared album or folder link (only where the sandbox may download it)
Works only when the sandbox's network settings allow Google's file host (`*.googleusercontent.com`). Run `scripts/preflight.py --album` to find out. Standard Claude chat on personal plans allows package registries only, so this usually fails there; in Claude Code cloud environments the person (or an owner on Team/Enterprise plans) can add the domain.
- **Google Photos album:** open the album in a browser tool, step through the viewer item by item with the right arrow key (the grid often won't scroll), and download each item from its `lh3.googleusercontent.com` address: append `=dv` for a video, `=d` for a full-size photo. One request at a time; the site rate-limits.
- **Google Drive folder:** download each file directly.
- Never ask the person to make an album public just for this; the upload way is fine.

## Bigger projects
If they want to use a whole trip's worth of long clips, say plainly that Claude chat's 30 MB-per-file limit is the bottleneck, and offer: a reel per day or outing, or running the skill in Claude Code on a computer, where there is no upload cap.
