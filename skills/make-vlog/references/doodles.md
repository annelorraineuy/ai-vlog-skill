# Doodles

Hand-drawn stars, sparkles, hearts, arrows, a sun, a paper plane, sound waves, dashed lines and handwritten words, drawn with a slightly shaky hand. Three versions of each drawing cycle eight times a second, so they gently wiggle like a cartoon. Code: `scripts/doodles.py`. Only use doodles if the person said yes to extras, or asked for them.

## When doodles help, and when they hurt
- **Good:** to point at something small the viewer might miss (an arrow to a turtle), to add a reaction to a big moment ("whoa!" with two sparkles), or to give the ending a warm touch (a small heart).
- **Bad:** on every shot, on a busy frame, over a face or the subject, or during the title. Doodles are seasoning: one to three shots per reel, two or three marks per shot. Fun extras must never feel jarring or overwhelming.
- Match the handwritten words to the doodle style: short, lowercase, in the voice of the person ("hello mr. turtle", "yum", "best day"). One to three words.

## In the plan
Add `"doodles"` to a shot. Positions are on the 1080x1920 frame and must stay inside the safe area (below y 220, above y 1440, and left of x 930 between y 800 and 1500). The builder checks this and warns.

```json
{"clip": "IMG_2210.mov", "in": 3.0, "dur": 3.0, "caption": "so many fish!", "text_pos": "bottom",
 "doodles": [
   {"kind": "word", "text": "whoa!", "x": 540, "y": 420, "size": 120, "color": "yellow"},
   {"kind": "star", "x": 850, "y": 560, "size": 46},
   {"kind": "sparkle", "x": 240, "y": 600, "size": 32}
 ]}
```

| kind | fields (besides x, y) | default color |
|---|---|---|
| `star` | `size`, `rotate` | yellow |
| `sparkle` | `size` | white |
| `heart` | `size` | pink |
| `arrow` | `to_x`, `to_y`, `bend` (curve, default 60; negative bends the other way) | white |
| `sun` | `size` | yellow |
| `plane` | `size` | white |
| `waves` | `side` (`left` or `right`) | aqua |
| `dash` | `points`: a list of [x, y] pairs, drawn as dashes | white |
| `word` | `text`, `size` (about 90 to 130), `angle` (default -6) | yellow |

Colors: yellow, pink, white, coral, aqua, green. Every mark gets a dark brown outline and a soft shadow so it reads on bright and dark footage alike.

## Placing them
1. Look at the shot's frame in the storyboard and find empty space: sky, water, a wall, the floor.
2. Put the word near the action but not on it, and sparkles or stars beside the word.
3. An arrow starts in empty space and ends just short of the thing it points at.
4. Check the storyboard: the doodles are drawn on it. Fix any that cover a face, the subject or the text.

The doodles fade in over 0.15 s when the shot starts and fade out at its end.
