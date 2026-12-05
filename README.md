[![Sunday 6 December 2026 News on make.fun](https://make.fun/badge/u-nenkmaulana98-ops-today-s-news-in-one-image-sum-up-b7b495f1.svg)](https://make.fun/bounty/u-nenkmaulana98-ops-today-s-news-in-one-image-sum-up-b7b495f1)
[![View the page](https://make.fun/badge/u-nenkmaulana98-ops-today-s-news-in-one-image-sum-up-b7b495f1/play.svg)](https://make.fun/bounty/u-nenkmaulana98-ops-today-s-news-in-one-image-sum-up-b7b495f1)
[![rank](https://make.fun/badge/u-nenkmaulana98-ops-today-s-news-in-one-image-sum-up-b7b495f1/qsc985/u-nenkmaulana98-ops-today-s-news-in-one-image-sum-up-b7b495f1/rank.svg)](https://make.fun/bounty/u-nenkmaulana98-ops-today-s-news-in-one-image-sum-up-b7b495f1/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-nenkmaulana98-ops-today-s-news-in-one-image-sum-up-b7b495f1)
[![reward](https://make.fun/badge/u-nenkmaulana98-ops-today-s-news-in-one-image-sum-up-b7b495f1/qsc985/u-nenkmaulana98-ops-today-s-news-in-one-image-sum-up-b7b495f1/reward.svg)](https://make.fun/bounty/u-nenkmaulana98-ops-today-s-news-in-one-image-sum-up-b7b495f1?utm_source=github&utm_medium=readme&utm_campaign=u-nenkmaulana98-ops-today-s-news-in-one-image-sum-up-b7b495f1)

# Today's News in One Image — Sunday 6 December 2026

A single newspaper-style front page summing up the world news of Sunday
6 December 2026: one lead story plus smaller stories, each naming its
source and its date.

Lead story: gunmen storm Barrick Mining's Reko Diq copper-gold camp in
Balochistan, Pakistan, killing five and taking about two dozen hostage
(The Associated Press). Also on the page: Isack Hadjar's maiden F1 pole
in Abu Dhabi (Formula1.com), Trump naming Mike Waltz White House press
secretary (BBC News), a US F-16 going down near the Strait of Hormuz
(The Wall Street Journal), a truck fire in a Fujian tunnel killing 26
(Chinese state media), plus John Bolton's six-month sentence (BBC News),
Gambia's presidential election (France 24) and the death of Michael
Caine at 93 (ABC News).

## How to run

Requires Python 3 and Pillow. It needs no network: all news is embedded
in `main.py`, and the page is drawn with PIL only.

```sh
python3 main.py
```

This writes `entry.png` (1024x1024, under 1 MiB) to `/output/entry.png`
when `/output` exists, otherwise to the current directory.
