# 6. Titz to NEC Nijmegen

**Imitatio, Aemulatio & Innovatio: From Schreuder to Titz for NEC**

Dick Schreuder leaves NEC and Christian Titz is his successor. This research compares four seasons of Titz in the 2. Bundesliga with Schreuder's NEC, and looks at three questions:

- **Imitatio:** what will he keep?
- **Aemulatio:** what will he improve?
- **Innovatio:** what will he add?

The full article is in [Imitatio, Aemulatio and Innovatio.md](Imitatio%2C%20Aemulatio%20and%20Innovatio.md), and on [Medium](https://marclamberts.medium.com/imitatio-aemulatio-innovatio-from-schreuder-to-titz-for-nec-dc601e9c50cb).

## The sample

| | Seasons | League matches |
| --- | --- | --- |
| Titz | Magdeburg 2022/23, 2023/24 and 2024/25, Hannover 96 2025/26 | 136 |
| Schreuder | NEC 2025/26 and the first half of 2026/27 | 51 |
| Comparison group | 2. Bundesliga 2021/22 to 2026/27, Eredivisie 2025/26 and 2026/27 | 2,131 |

The matches run up to 20 December 2026.

## A few results

- Titz's Hannover were 73.6% similar to Schreuder's NEC: 69% in possession and 86% out of possession. The average team scores 63%.
- Titz's teams went from 23% to 97% of the time in a back three or five over four seasons. NEC are at 99% this season.
- Shots allowed from transitions went down from 5.2 to 3.7 per match with Titz. NEC went up from 4.0 to 4.9.
- Titz's teams played 68% to 82% of their goal kicks short. NEC are at 47% this season.
- NEC took seven points from nine home matches and 16 points from eight away matches.

## What's in this folder

| Path | What it holds |
| --- | --- |
| `Imitatio, Aemulatio and Innovatio.md` | The article |
| `visuals/` | All 62 visuals, numbered in the order of the article |
| `results/style_team_season.csv` | The playing style metrics per team per season |
| `results/style_percentiles.csv` | The same metrics as percentiles within the league and season |
| `results/xg_team_season.csv` | xG created (`f`) and allowed (`a`) per match, total xG (`fs`), goals (`g`) and matches (`m`) |
| `code/` | The scripts that build the metrics and the visuals |

No raw IMPECT data is included, and no event, shot or match level tables. You need your own IMPECT feed to rerun it.

## Method

- **Style:** 25 metrics, 14 in possession, 7 out of possession and 4 others. The definitions are at the top of `code/Style Pizzas/style_build.py`.
- **Percentiles:** every team is ranked against the other teams in the same league and season.
- **Similarity:** 100% minus the average gap in percentile between two teams over all metrics.
- **xG:** my own model, xDanger 3.1. The model is not in this folder.

## Order of the scripts

| Step | Script | What it does |
| --- | --- | --- |
| 1 | `extract.py` | One row per team per match from the events |
| 2 | `Style Pizzas/run_build.py` | The style metrics for every team |
| 3 | `Article/perf.py` | Goals and shots per phase |
| 4 | `Long Read/legacy_data.py`, `extra_data.py`, `maps_data.py` | Zones, transitions, players and the data for the pitch maps |
| 5 | `Long Read/xd_xg.py`, `exp.py` | xG for every shot (needs xDanger) and the set pieces per team. The team totals are in `results/xg_team_season.csv`, which the visuals read as `Long Read/xd_team.csv` |
| 6 | `Style Pizzas/nec_visuals.py`, `article_visuals.py` | Similarity and the first visuals |
| 7 | `Long Read/legacy.py`, `titz.py`, `rest.py`, `results_grid.py`, `maps.py`, `maps2.py`, `maps3.py` | The visuals per section |

Set `IMPECT_ROOT` to your folder with events, `IMPECT_AGG` to the aggregated IMPECT files and `XDANGER_ROOT` to the xDanger project. The visuals use the Waltzing Analytics chart style, which is not included.

## Limitations

- NEC's 2026/27 season is only half a season, and some of the maps are based on 17 matches per team.
- Percentiles compare a team with its own league, so they don't say anything about the difference in level between the leagues.
- Titz's five matches with Hannover in 2026/27 are not in the comparison, as that's a very small sample.

## License

The code is MIT licensed (see the repository root). IMPECT data is not covered by this license.

Marc Lamberts, Waltzing Analytics
