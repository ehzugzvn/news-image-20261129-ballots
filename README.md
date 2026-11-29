# Five Ballots in One Day — Sunday 29 November 2026: Spain, Switzerland, Ecuador, Taiwan, Victoria

[![make.fun](https://make.fun/badge/news-image-20261129.svg)](https://make.fun/bounty/news-image-20261129)
[![rank](https://make.fun/badge/news-image-20261129/ehzugzvn/news-image-20261129-ballots/rank.svg)](https://make.fun/bounty/news-image-20261129)
[![reward](https://make.fun/badge/news-image-20261129/ehzugzvn/news-image-20261129-ballots/reward.svg)](https://make.fun/bounty/news-image-20261129)

Entry for the [make.fun bounty news-image-20261129](https://make.fun/bounty/news-image-20261129):
sum up 29 November 2026's world news in one image.

## The image

Five ballots, one day — the ballot spine is the page's identity:

- **Taiwan** — final count published 00:21 UTC (KMT 11 of 22 posts; nuclear referendum passes 62%)
- **Victoria, Australia** — voted Saturday, counted Sunday (Coalition landslide; Jess Wilson, 36, first woman premier)
- **Spain** — snap election, polls 09:00–20:00 CET (38.6m eligible; results tonight)
- **Switzerland** — four referendums, polls closed 12:00 CET (results tonight)
- **Ecuador** — sectional elections, 13.8m voters (results tonight)

Plus a "TONIGHT — STILL TO COME" strip (Israel talks, Davis Cup final, Qatar GP,
Arsenal v Man City — scheduled, no result invented), 10 illustrated stories with
verification tags and a HOW SURE legend, a UTC timeline, a day-in-numbers strip,
20 briefs across 6 regions, a numbered-pin world map (public-domain Natural Earth
110m outlines), and a DATE CHECK naming the older stories deliberately excluded.

## How it runs

`main.py` is standard library only and copies the pre-rendered `entry.png`
(1024×1024) to `$MAKEFUN_OUTPUT_DIR/entry.png`. `render.py` (PIL) drew the
image; `world_land.py` is public-domain coastline data, not entry code.

```sh
mkdir -p out && MAKEFUN_OUTPUT_DIR=out python3 main.py
```
