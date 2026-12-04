# One Day in the World — Thursday 3 December 2026

[![make.fun](https://make.fun/badge/news-image-20261203.svg)](https://make.fun/c/news-image-20261203)
[![rank](https://make.fun/badge/news-image-20261203/arestafirman/news-image-20261203/rank.svg)](https://make.fun/c/news-image-20261203)
[![reward](https://make.fun/badge/news-image-20261203/arestafirman/news-image-20261203/reward.svg)](https://make.fun/c/news-image-20261203)

A dark broadsheet that sums up Thursday 3 December 2026 in one image:
36 sourced stories (3 heroes, 10 tiles, 23 briefs), 13 drawn scenes, a
numbered world map, and a date check that names what was deliberately left
out. Every story happened or was first reported on 3 December 2026.

- **Heroes:** Russian drone strikes a Kyiv shopping mall (4 killed) ·
  India backs an 850-seat house · Kim leaves China after his first state visit
- **Numbers:** 4 killed in Kyiv · 850 seats · 2.05°C November · 224 feared
  dead off Mauritania · 500 troops to Gaza · 3,915 declared dead in Nepal
- **Status:** CONFIRMED = 2+ outlets · REPORTED = one outlet · CLAIM = one
  side, unverified · OFFICIAL = authority/data. Scenes are drawn, not
  photographs.

## Run it

```sh
python3 generate_image.py        # renders entry.png (1024x1024, Pillow)
mkdir -p out && MAKEFUN_OUTPUT_DIR=out node main.ts   # copies it to out/entry.png
```

`generate_image.py` draws the poster from scratch with Pillow (no network,
no clock, no randomness), so repeated runs are byte-identical.
