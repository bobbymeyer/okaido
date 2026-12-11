# Quota check (O2b)

Tables: `data/town-quotas.csv` (one row per station, 23 rows, each with a source) and `data/town-tiers.csv` (ranges derived by `okaido/quotas.py`).

## Method

- Sources: the per-station pages on Japanese Wikipedia, which quote the 1843 Tenpō survey (東海道宿村大概帳) for most stations, plus the Futagawa and Ōiso figures already in [[Infinite Tokaido]]. The Taigaichō itself is not digitized (an open gap in the note), so every figure here is second-hand.
- Tiers by house count: small under 400, medium 400 to 999, large 1,000 and over.
- Ranges use only Tōkaidō rows with a 1841 to 1843 survey year and a house count: 10 towns. Fujikawa and Yokkaichi have house counts but their pages give no survey year, so they stay out. Futagawa, Ōiso, Tsumago and Maisaka are held out, so the checks below are not circular.
- Kuwana (late-Edo, no year) and Yoshida (1802, houses approximate) have rows but stay out of the ranges.

## Ranges

| Tier | Towns | Population | Honjin | Waki-honjin | Hatago |
| --- | --- | --- | --- | --- | --- |
| Small | Hara, Mariko, Nissaka, Tsuchiyama (not all have every figure) | 750 to 1,777 | 1 to 2 | none dated | 24 to 44 |
| Medium | Hodogaya, Minakuchi, Ishibe, Kusatsu | 2,351 to 2,928 | 1 to 2 | 1 to 3 | 32 to 72 |
| Large | Kanagawa, Numazu, Miya | 5,793 to 10,342 | 2 to 3 | 1 | 55 to 248 |

The `n` column in `town-tiers.csv` gives how many towns back each range. Small tier has no dated waki-honjin figure, and its hatago range rests on two towns (Mariko 24, Tsuchiyama 44); Futagawa's 1 waki-honjin and Fujikawa's 36 hatago both agree but are not counted. Treat the small tier as thin.

## The four comparisons

| Station | Checked against | Result |
| --- | --- | --- |
| Futagawa (328 houses, small) | Small tier | Inside on every figure that has a range. Honjin 1 (1 to 2), waki-honjin 1 (no dated small range; Fujikawa also has 1), population 1,468 (750 to 1,777), hatago 38 in 1820 (24 to 44; Wikipedia JA says about 30). |
| Ōiso | No house count, so tiered by hatago | Honjin 3 sits only in the large tier (2 to 3), at its top. Hatago 66 to 85 sits inside large (55 to 248) and overlaps medium (32 to 72). So Ōiso is a large town that fits on counts at the top of the honjin range, not an outlier; the outlier is its 27 chō spacing. Toiyaba 2 has no tier range yet. Gap: no house or population figure for Ōiso. |
| Tsumago (Nakasendō) | Small tier | Honjin 1 and hatago 31 are inside; waki-honjin 1 has no small range to compare. Population 418 is below the small minimum of 750, so the small tier misses mountain stations. Sakashita (about 500 people, mid-Edo) points the same way. A mountain small tier needs a lower bound near 400. The page's house count (31) looks like a slip and is left blank. |
| Maisaka | Nothing to compare | The table has no Maisaka row: its Wikipedia JA page has no survey counts, and the note gives only the waki-honjin area (75 tsubo), which belongs to the building layer, not to quotas. Not checked. Needs a Maisaka figure from the Taigaichō or the Hamamatsu city page. |

## What this means for O3b

- Facility counts can be drawn by tier from the ranges above. Waki-honjin counts need more dated towns in the small and large tiers before the generator trusts them.
- Mountain stretches need a lower population floor than the Tōkaidō survey rows give.
- Hamamatsu (6 honjin, 94 hatago, no house count) and Kuwana (4 waki-honjin) are the top-end cases; a generator that stays inside the table never makes them.
- Spacing is still missing for every station but Ōiso. O3a needs the 里程 lead in progress.txt.
