# 2. Feyenoord Underperformance Research

Feyenoord took 2.56 points per match from their first 9 Eredivisie matches of 2026-2027 and 0.50 from the next 6. This research asks four questions about that turn:

1. Are Feyenoord underperforming, or is this their baseline?
2. Has the opposition become stronger?
3. Have Feyenoord become too reliant on a select few?
4. Have Feyenoord become predictable?

The short answers: they are underperforming (a 2% chance of 3 points or fewer from the chances they created), the opposition barely got stronger once you adjust for how those teams play against everyone else, the reliance on Nacho Ferri grew mainly because of what disappeared around him, and their route variety fell from the highest in the league to tenth.

Built by Marc Lamberts / Waltzing Analytics on IMPECT event data: Eredivisie 2026-2027, 134 matches up to 6 December 2026, around 390,000 on-ball actions and 3,804 shots. Expected goals, expected points and xDanger come from the xDanger 3.1 model.

The full write-up is in [Feyenoord underperformance research.md](Feyenoord%20underperformance%20research.md).

## What's in this folder

| Folder | What it holds |
|---|---|
| `Feyenoord underperformance research.md` | The article, with every chart in place |
| `visuals/` | All 65 charts, numbered in the order they appear in the article |
| `code/` | The scripts that build the tables and every chart |
| `code/explore/` | A small exploration script used along the way |

No IMPECT data is included, raw or aggregated. You need your own IMPECT event feed (match JSON) to rerun the pipeline.

## The split

Everything compares the **first 9 matches** (to 17 October) with the **last 6** (25 October to 5 December), per match, so blocks of different length can be compared. Opponent adjustments use each opponent's matches against everyone except Feyenoord. The samples are small: 9 and 6 matches.

## How the code fits together

The scripts need the `xdanger` package (xDanger 3.1), which is not public. It scores shots (xG, post-shot xG), possessions (xDanger, xDanger added), win/draw/loss probabilities and expected points, and provides the Waltzing Analytics "fog" chart style (`xdanger.reports.style`). Without it the scoring step and the chart styling will not run, but the scripts still show every definition and calculation.

Paths are relative to `code/`:

- `data/impect/` your IMPECT match JSONs, as `data/impect/Eredivisie 2026-2027/*.json`
- `lake/` the scored tables written by `xdanger` (shots, actions, ratings)
- `out/` intermediate tables
- `build/` chart output before numbering

Run order:

```bash
cd code
python score.py            # score the season with xDanger 3.1 into lake/
python analysis.py         # results, team-match table, league table, xPts
python attack_metrics.py   # passes, carries, entries, crosses, shot assists, aerials, zones
python prep.py             # possession, field tilt, pressure, recovery height per team-match
python fey2.py             # game states (leads won and dropped)
python profile.py          # Feyenoord attacking profile against league averages
python charts.py           # league and results charts
python charts2.py          # pitch charts: entries, crosses, box entries, set pieces
python charts3.py          # timelines, match cards, definitions
python q1.py               # question 1: results against chances
python q2.py               # question 2: opposition strength and how opponents played
python q3.py               # question 3: players, shares, absences, profiles
python q4.py               # question 4: routes, lanes, route variety, chance creation
```

`code/order.txt` maps each chart's build name to its final numbered name in `visuals/`. `wa.py` holds shared helpers (match order, the first 9 / last 6 split, pitch drawing) and `delta.py` the scorecard strip at the top of the charts.

Each `q*.py` and `charts*.py` script also takes function names as arguments, so you can rebuild one chart, for example `python q2.py q2_opp_strength`.

## Key definitions

- **xG**: shot expected goals from xDanger 3.1. **PSxG**: post-shot xG, for goalkeeping.
- **xPts**: expected points from each match's win, draw and loss probabilities. The points distribution is the exact convolution of those probabilities over the matches.
- **xDanger added**: the change in possession danger caused by a pass or carry.
- **Lanes**: the pitch width split into five lanes: centre (|y| up to 9.16 m), two half spaces (9.16 to 20.16 m) and two wide lanes (beyond 20.16 m).
- **Route variety**: Shannon entropy of final-third entries over the five lanes, divided by log2(5). 1 means perfectly spread.
- **Effective contributors**: 1 / sum of squared shares of xG plus xA.
- **Opponent norm**: what an opponent concedes or creates per match in its matches not against Feyenoord.

The last chart in `visuals/` (65) has the full list of definitions.

## Licence

MIT, as the rest of this repository. The charts may be shared with credit to Waltzing Analytics.
