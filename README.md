# The World in One Day v2 — Wednesday, 25 November 2026

[![make.fun · news-image-20261125](https://make.fun/badge/news-image-20261125.svg)](https://make.fun/bounty/news-image-20261125?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261125)
[![rank](https://make.fun/badge/news-image-20261125/fuziolee/news-image-20261125-v2/rank.svg)](https://make.fun/bounty/news-image-20261125/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261125)
[![reward](https://make.fun/badge/news-image-20261125/fuziolee/news-image-20261125-v2/reward.svg)](https://make.fun/bounty/news-image-20261125?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261125)

Entry for the make.fun bounty
[news-image-20261125](https://make.fun/bounty/news-image-20261125):
sum up 25 November 2026's world news in one image.

A rescue v2 of the v1 entry: the 37 strongest verified stories of the
day (the 13 weakest of v1's 50 dropped), with larger headlines and a
drawn illustration motif on every hero card.

## The image

A dense newspaper front page (1024×1024) on cream paper:

- **Masthead** — "WEDNESDAY, 25 NOVEMBER 2026", with the kicker
  "ONE DAY OF WORLD NEWS, ONE PICTURE" and "37 STORIES · 7 REGIONS".
- **THE DAY IN UTC** — a six-entry timeline of the day's key moments.
- **4 hero stories** — numbered, colour-coded by region, each with a
  drawn illustration motif (tariff bar chart, burning tanker, tech
  chip, supermarket siege) and a CLAIM tag where the story is one
  side's account, not independently confirmed: Trump's proposed
  tariffs on 14 trading partners, Iran's claim that tankers hit
  mines in the Strait of Hormuz, the EU's €50bn tech fund, and the
  end of the Cartagena hostage siege.
- **12 small stories** in two rows of six, from Shenzhou-24 docking
  at Tiangong to Pete Edochie's death and the Ramaphosa court ruling.
- **WHERE IT HAPPENED** — a drawn world map with numbered dots for
  the four hero stories and a region-colour legend.
- **ALSO ON WEDNESDAY 25 NOVEMBER** — the remaining 21 stories as
  one-liners in three columns.
- **DATE CHECK** banner and footer: every story here happened or was
  first reported on 25 November 2026.

37 stories across 7 regions: Europe 8, Middle East 8, Asia 8,
Americas 5, Africa 4, Oceania 3, Global 1. Sources include Reuters,
BBC, Al Jazeera, Amnesty International, Xinhua, AFP, AP, Bloomberg,
The Guardian, ABC, RNZ, LiveLaw and PIB India.

## How to run

Standard library only — no Pillow, no network, no fonts from disk.
The program draws the page with a bitmap font defined in the code and
encodes the PNG by hand, so two runs produce byte-identical output
(verified: identical sha256 across two local runs and a clean-room
rerun with a minimal environment).

```sh
python3 main.py
```

Writes `entry.png` to `$MAKEFUN_OUTPUT_DIR` (or `/output/entry.png`,
falling back to `./entry.png`).

`python3 main.py --glyph-test` renders `glyph-test.png`, a strip
proving lowercase `g` and `9` are distinct at scales 1, 2 and 3.

## Files

- `main.py` — the renderer (stdlib-only Python 3)
- `entry.png` — the rendered front page (1024×1024, also reproducible
  by running `main.py`)
- `LICENSE` — MIT

## License

MIT — see [LICENSE](LICENSE).
