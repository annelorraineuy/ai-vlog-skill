# Color looks

Each look is one plain FFmpeg filter chain in `assets/looks/<name>.txt`. `build_reel.py` reads them by name (`"look": "warmer"` in the plan). To make a new look, copy a file, change it, and set `"look"` to the new file's name; no code changes needed. Leave the file empty for no grading.

The aim is always **natural warmth**: the reel should look like a nice day, not like a filter. If skin looks orange, the sky looks green or whites look yellow, the look is too strong.

## The looks

| Name | What it does | When to pick it |
|---|---|---|
| `natural` | A hair more contrast and color, gently lifted blacks and softened whites. | Clips that already look good; indoor light that's already warm. |
| `warmer` *(default)* | White balance nudged warm (about 5200 K at 60% mix), blues slightly calmer so the sky doesn't go teal, a touch of contrast. | Most phone footage: phones lean cool and crisp. |
| `film` | Faded blacks, warm shadows and mids, slightly cooled highlights, a soft vignette and fine moving grain. | A nostalgic, "old home video" feel. Strongest look; check skin tones. |
| `none` | Nothing. | They asked for no change, or clips from different phones already match. |

## What each filter does (for tweaking)
- `colortemperature=temperature=5200:mix=0.6`: warmer white balance. Lower temperature = warmer; lower `mix` = gentler.
- `huesaturation=colors=b+c:saturation=-0.28`: tames blues and cyans so skies and pools stay natural under the warm shift.
- `eq=contrast=1.04:saturation=1.02`: small contrast and color lift. Keep both under 1.10.
- `curves=all='0/0.015 0.5/0.515 1/0.975'`: lifts pure black a little and rolls off pure white, which reads as softer and less "phone".
- `colorbalance=rs=…:bs=…` (film): pushes red into the shadows and mids and takes blue out, for the warm film tint.
- `vignette=PI/7`: darker corners. Larger angle = stronger. Stay at PI/6 or below.
- `noise=alls=5:allf=t`: fine grain that changes each frame. Above 8 it looks like a bad copy, and it also makes files bigger.

## Phone HDR (do not skip)
iPhones record HDR (HLG, or Dolby Vision with an HLG base) by default, and some Android phones record HDR10 (PQ). Shown as normal video, HDR looks grey, flat or blown out, and a reel mixing HDR and normal clips looks patchy. `inventory.py` and `build_reel.py` read each clip's color transfer and convert HDR to normal video first, with `assets/looks/hdr-hlg-to-sdr.txt` or `hdr-pq-to-sdr.txt`, before the look is applied. If one clip still looks off next to the others after conversion, say so plainly and offer another clip rather than over-correcting it.

## Matching clips from different phones
If one person's phone runs cooler than another's, prefer the same look for the whole reel and pick shots so the change happens at a scene change, where the eye forgives it. Per-shot grading is not supported on purpose: it is slow to get right and easy to overdo.
