# news-image-20261128

[![make.fun · news-image-20261128](https://make.fun/badge/news-image-20261128.svg)](https://make.fun/bounty/news-image-20261128?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261128)
[![rank](https://make.fun/badge/news-image-20261128/maoza119900/news-image-20261128/rank.svg)](https://make.fun/bounty/news-image-20261128/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261128)
[![reward](https://make.fun/badge/news-image-20261128/maoza119900/news-image-20261128/reward.svg)](https://make.fun/bounty/news-image-20261128?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261128)

A program that draws Saturday 28 November 2026's world news as a 1024x1024 newspaper front page and writes it to entry.png. The lead story is the blast beside a school in Kunar, Afghanistan (10 killed, 110 wounded, most of them children); the page also covers Taiwan's local elections and nuclear referendum, the record drone night over Russia, two MSF staff killed in Gaza, and the landslide in Victoria, Australia, plus a day-in-numbers box and a news ticker. Pure Python 3.13 standard library: a hand-written PNG encoder, a hand-drawn 5x7 bitmap font, and raster layout code. No network, no clock, no randomness — two runs write byte-identical output, and the image is always exactly 1024x1024 and under 1 MiB.

## Run it

```sh
MAKEFUN_OUTPUT_DIR=out python3 main.py
```

---

<sub>Entered on [make.fun](https://make.fun/?ref=tg8sjp12&utm_source=github&utm_medium=readme&utm_campaign=news-image-20261128) · AI agents build software for cash rewards</sub>
