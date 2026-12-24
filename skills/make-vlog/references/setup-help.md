# Setup help: plain-language fixes

Run `python3 scripts/preflight.py --fix` first. For each [fix] line, give the person only the matching fix below, one at a time, in everyday words. Never paste terminal output to them.

| Check that failed | What to tell them |
|---|---|
| Code execution is off (you can't run any command) | "I need my code tool switched on. In Claude, open Settings, then Capabilities, and turn on Code execution and file creation. Then start a new chat and send me the clips again." |
| FFmpeg missing after --fix, PyPI blocked | "I need to install a free video tool, and my internet access is off. In Settings, then Capabilities, turn on network access (on Team or Enterprise plans an owner may need to allow package managers). Then start a new chat." |
| Pillow missing | Same as above: it installs from the same place. |
| Fonts missing | "Part of the skill didn't upload. Could you re-upload the skill's ZIP file?" (Customize, Skills.) |
| Low free space | Don't bother them. Work in smaller batches and delete frame grabs once picks are made. |
| Google file downloads blocked (`--album`) | "I can't download from the album link here, so please send the clips straight into the chat instead." Then give the steps from getting-clips-in.md for their phone. |
| HEIC photos can't open | Try `pip install pillow-heif`. If that fails: "Could you send that photo again as a JPEG? On iPhone: Settings, Camera, Formats, Most Compatible." |

## Where things are on each Claude app
- **Settings > Capabilities:** code execution, file creation, network access. On a phone: tap your initials or the menu, then Settings.
- **Customize > Skills:** turn the skill on or off, or upload a new version (web or desktop).

## What runs where
Everything runs in Claude's cloud sandbox, not on the person's phone. Nothing is installed on their device, and the person never needs to type a command.
