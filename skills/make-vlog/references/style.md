# Style guide

Read once when you write the plan. Positions refer to a 1080x1920 frame. For why these rules work and the full first-4-seconds checklist, see `hooks-and-engagement.md`.

## Structure (hook first)
1. **Opening, 0 to 3 s:** something happens on the very first frame. No black screen, no static title card.
   - *Title over a moment:* the two strongest clips, about 1.5 s each, under the title.
   - *Text-message chat:* two short bubbles pop in over a strong clip (one from "them", one from "me"), then the title. Keep each message under 6 words, warm and a little curious ("where are you guys??" / "you won't believe this"). Draft them yourself and show them in the storyboard.
   - *Typed POV line:* one line typed letter by letter ("POV: the kids found the pool"), under 7 words.
2. **Title:** short, the trip or the day; optional small subtitle (place or month). The builder keeps it up long enough to read.
3. **Story:** in order, a new angle every 2 to 4 s. Place lines where useful ("Old Town" / "Lisbon"). Get a person (or, with faces hidden, a hand, a back, a kid's feet) back on screen within a few seconds of the opening.
4. **Peak about two-thirds in:** the best sequence.
5. **Ending:** a warm moment that loops back to the start. A clip they love goes early, not buried at the end.

Length: about 30 s for a day, 60 s for a trip, unless they said otherwise. If the good footage runs shorter than that, make a shorter reel rather than stretching shots or repeating them, and say so in one line with what would make it longer (more clips, or a photo).

Ending: the builder ends on the action by default, with no fade to black, so the replay loops (`"end": "fade"` only if they want a soft close). End on a shot that matches the first.

## Text
- The builder enforces reading time (1.5 s + 0.3 s per word, at least 2.5 s) and never stacks two texts; it moves or drops the later one and says so. Don't put a caption in the first shots while the title is up.
- Text only on the title, section starts and key moments. Plain, warm words in their voice ("lots of dessert", "so many turtles!"). Spell places the way the place does.
- On `blur` frames the clip sits in the middle band, so put text at `top`.
- With the chat opener, it's fine to cut to the next shot once the last bubble is in (about 2 s); the bubbles stay up across the cut.
- **Never cover the subject**, animals included. For each shot set `text_pos` to `top`, `middle` or `bottom`, whichever is empty in that shot, and check it on the storyboard.
- Everything stays inside the safe area (below y 220, above y 1440, clear of the right-hand buttons); the builder checks every text layer.

## Hiding kids' faces (public posts)
- Use backs of heads, hands, feet, silhouettes, wide shots where people are small, and scenery. No blur boxes or stickers.
- Crop or pan away from faces with `x`, `y` and `zoom` on a `fill` shot.
- Check every chosen range at 4 frames a second before and after building.
- No kids' names anywhere: text, captions, or spoken in the kept clip sound. If a clip's sound has a name in it, mute that shot (`gain_db: -60`) or pick another.

## Landscape clips in a vertical reel
`fill` crops to the people (set `x`), `blur` sits the clip over a soft blurred copy of itself, `collage` stacks 2 or 3 clips. Never AI background fill.

## Extras (only if they asked)
- **Slow motion:** `speed: 0.5` on one lovely moment; its sound is muted.
- **Collage:** for nice wide clips; no more than one or two per reel.
- **Sound effects:** soft clicks and chimes under the chat or typed opening (`sound_effects: true`).
- **Doodles:** hand-drawn stars, hearts, arrows and handwritten words on one to three shots. See `doodles.md`.
- **Gentle push-in:** `"push": 0.08` to `0.15` on a fill shot slowly zooms in over its first 0.6 s. Good for a calm opening shot or a big view; use on a few shots at most.
- **Photos:** at most one or two strong stills. Turn a photo into a short clip first: `ffmpeg -loop 1 -i photo.jpg -t 2 -vf "scale=1188:2112,zoompan=z='1+0.0015*on':d=60:s=1080x1920" photo.mp4`.

## Color
Looks: `natural` (light), `warmer` (a touch warmer, the default), `film` (warm film with grain and a soft vignette), `none`. Each is a filter file in `assets/looks/`; `looks.md` explains every setting and how to make a new look. Phone HDR clips are converted to normal color automatically; if a clip still looks grey or blown out, say so and offer another clip.

## Sound
- Kept clip sound is evened out across the reel, with tiny fades at each cut so there are no gaps.
- Never cut someone mid-sentence: check each in and out point against the clip's loudness, and move the cut to a pause.
- If they'll add a song in the app, offer to mute the clips, and time cuts to the beat if they share the song.
- The builder checks that sound and video end together.

## Review drafts and the final
- Storyboard and the 4-second preview are low cost; make them freely.
- The final is 1080x1920. In Claude chat it is squeezed under 28 MB so it downloads; social apps re-compress anyway.
