# Getting clips in

Pick the first way that works where you're running, and tell the person only the steps for their phone or computer. Ask "Android or iPhone?" only if you can't tell. Menu names change a little between app versions; if a step doesn't match what they see, describe what to look for ("the share button, a box with an arrow").

## Limits to plan around (Claude chat)
- Each file can be at most **30 MB**, and a chat takes up to about 20 files at a time.
- Rough phone sizes: 1080p at 30 fps is about 60 to 130 MB a minute; 4K is 3 to 6 times that. A 10 to 15 s clip in 1080p usually fits; a long 4K clip doesn't.
- Fixes, easiest first: (1) trim each clip to the good part on the phone before sending, (2) pick fewer, shorter clips (15 to 20 strong ones are plenty), (3) for future trips, record in 1080p.

## iPhone or iPad: the Photos library
1. Optional, to fit the 30 MB limit: open a clip in **Photos**, tap **Edit**, drag the yellow ends to the good part, tap **Done**, then **Save Video as New Clip**.
2. In the Claude chat, tap **+**, then **Photos** (photo library). Select up to 20 clips and send. If "Optimize iPhone Storage" is on, the phone downloads full-quality copies from iCloud first; give it a moment on Wi-Fi.
3. **Clips in an iCloud Shared Album** (someone else's videos): open the album in Photos, open a video, tap the share button, then **Save Video**. It lands in the library; then do step 2.
4. If clips look washed out or won't open: Settings, **Camera**, **Formats**, **Most Compatible**; and **Record Video**, **1080p HD at 30 fps**. These only affect new videos. (The skill converts HDR either way.)

## Android: the phone's gallery
1. Optional trim: open the clip in **Google Photos** (or the phone's Gallery app), tap **Edit**, drag the ends, **Save copy**.
2. In the Claude chat, tap **+**, then **Photos** (or **Files**). Select up to 20 clips and send.
3. Future trips, smaller files: Camera app, **Settings**, video resolution **1080p** (FHD).

## Google Photos (Android or iPhone)
Clips that are only in Google Photos' cloud may not show up in the chat's picker. Two ways:
- **Share straight to Claude:** in the Google Photos app, long-press to select the clips, tap **Share**, and pick **Claude** from the list of apps. (If Claude isn't listed, use the next way.)
- **Download to the phone first:** select the clips, tap **⋮** (More), then **Download** (on iPhone, **Share**, then **Save to device**). Then send them from the phone's gallery or Photos library as above.
- **A shared album from someone else:** open the album, select the videos, and **Download** or **Save to device** the same way. Saving copies keeps the album private; never ask anyone to make an album public for this.

## Google Drive or Dropbox
In the Claude chat, tap **+**, then **Files**, and browse to the Drive or Dropbox folder (the Drive and Dropbox apps show up there once installed). Same 30 MB limit.

## A computer
- **Claude on the web or desktop app:** drag the files into the chat. Same 30 MB limit.
- **Claude Code:** no upload limit. Ask for the folder ("Where are the videos? You can drag the folder into this window to paste its path"), then run `inventory.py` on that folder directly. Don't copy or move their originals; write everything to a work folder next to them or in the project folder, and say where the final went.
- **A whole Google Photos album on a computer:** open the album at photos.google.com, then **⋮**, **Download all**. It downloads one ZIP file; unzip it and use that folder (Claude Code) or pick the best clips to drag in (Claude chat). For everything at once, Google Takeout exports a whole library, but it's slow and huge; only suggest it if they ask.

## Shared album or folder link (only where the sandbox can download it)
Works only when the sandbox's network settings allow Google's file host (`*.googleusercontent.com`). Run `scripts/preflight.py --album` to find out. Standard Claude chat on personal plans allows package registries only, so this usually fails there; in Claude Code cloud environments the person (or an owner on Team or Enterprise plans) can add the domain.
- **Google Photos album:** open the album in a browser tool, step through the viewer item by item with the right arrow key (the grid often won't scroll), and download each item from its `lh3.googleusercontent.com` address: append `=dv` for a video, `=d` for a full-size photo. One request at a time; the site rate-limits.
- **Google Drive folder:** download each file directly.

## Bigger projects
If they want a whole trip's worth of long clips, say plainly that Claude chat's 30 MB-per-file limit is the bottleneck, and offer: a reel per day or outing, or running the skill in Claude Code on a computer, where there is no upload cap.
