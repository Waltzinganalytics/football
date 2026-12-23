# 5. Expected Shot Prevention

How many shots does a goalkeeper prevent with everything except saves and passing? Expected Shot Prevention (xPrevention 1.2) puts a number on claims, punches, sweeps, smothers, pick-ups and clearances.

    shots prevented   = chance of a shot within 10 seconds if the keeper leaves the ball
                        minus the chance of a shot after what the keeper did
    above expected    = shots prevented minus what an average keeper prevents on the same balls

![One cross, two decisions](visuals/Fog/29_stay_or_come_fog.png)

There is no xG in the target, the score or the inputs: a shot that never happened never had a quality.

Built by Marc Lamberts / Waltzing Analytics on two data providers:

| | Opta | IMPECT |
|---|---|---|
| Eredivisie seasons | 2016/17 to 2026/27 (to 13 December 2026) | 2024/25 and 2025/26 |
| Matches | 3,170 | 612 |
| Opponent balls | 1.26 million | 309,943 |
| Taken by the keeper | 39,257 | 7,318 |

![Opta and IMPECT compared](visuals/Fog/24_opta_vs_impect_fog.png)

## Results

- Keepers prevent about 12 shots per 100 balls taken, in both datasets.
- Per 100 crosses taken: 15 in Opta, 14 in IMPECT.
- A claim prevents 22 shots per 100, a smother 13, a pick-up 13, a punch 11 (Opta). Sweeps and clearances are worth about 1. Sweeps are undersold: event data does not show that an attacker was through on goal.
- The same 42 keeper-seasons in both datasets correlate at 0.87 (95% interval 0.77 to 0.92).
- Year to year (Opta, 99 pairs) the total repeats at 0.50, crosses at 0.50 and set pieces at 0.41. Deep forward balls (0.10) and other balls (0.05) describe a season, they do not rate a keeper.

![Shots prevented by type of ball](visuals/Fog/02_xshots_by_ball_fog.png)

![Shots per 100 balls, second by second](visuals/Fog/32_ten_seconds_fog.png)

### Where and when

- An average keeper takes 8% of the balls played from right in front of goal, and 1% to 2% of the balls played from around 30 metres out.
- Left alone, a ball from the centre of the box is followed by a shot about one time in three.
- In 2025/26 the middle distance to goal of a ball taken was 10.5 metres. Per keeper with 900+ minutes it ran from 7.6 to 15.0 metres.

![When does a keeper come?](visuals/Fog/30_when_keepers_come_fog.png)

![How far do they come?](visuals/Fog/49_how_far_they_come_fog.png)

## Why there is no through-ball category

The first version used Opta's through-ball tag as an input. That tag appears to be given partly because of what happened next: 74% of completed tagged balls are followed by a shot. The model treated it as known beforehand and overvalued those balls.

| Shots prevented per 100 through balls taken | |
|---|---|
| First version, with the tag | 51 |
| IMPECT, on the same balls | 16 |
| This version, without the tag | 15 |

![The through-ball trap](visuals/Fog/37_through_ball_trap_fog.png)

The tag was removed on 22 December 2026 and everything was refitted. Keeper scores barely moved (0.96 correlation), agreement with IMPECT went from 0.84 to 0.87, and the score now repeats better. Results downloaded before that date are out of date.

## What's in this folder

| Path | What it holds |
|---|---|
| `code/` | The full Opta pipeline, the finished model (`xprevention.py`), charts, tests and `docs/decisions.md` |
| `code/IMPECT/` | The same model on IMPECT events, and the comparison between the two |
| `models/` | The four trained LightGBM models (Opta) and their calibration |
| `results/opta/`, `results/impect/` | Keeper scores per season and overall, effects per action and ball type, model tests |
| `visuals/` | 40 charts in seven colour themes |

The charts by number: `01` to `17` results, `19` to `22` and `29` to `36` how the model works, `24` and `43` Opta against IMPECT, `25` to `28` tables, `37` to `41`, `44` and `49` extra charts on the method, the results and the limits.

No raw Opta or IMPECT data is included, and no event or match level tables. You need your own feeds to rerun the pipeline.

## How it works

Four models, one row per opponent ball the keeper could have gone for:

| Model | Question | Test AUC, Opta | Test AUC, IMPECT |
|---|---|---|---|
| `e` | Does the keeper take the ball? | 0.91 | 0.94 |
| `mu0` | Is there a shot if the keeper leaves it? | 0.77 | 0.77 |
| `mu1` | Is there a shot after the action, action known? | 0.93 | 0.95 |
| `mb1` | Is there a shot after the action, action unknown? | 0.79 | 0.85 |

    prevented      = mu0 - mu1, for balls the keeper took
    expected       = e x (mu0 - mb1), for every ball
    above expected = prevented - expected

- Balls are chosen before looking at what the keeper did: any ball from the final third, or a deeper forward ball aimed near the goal.
- Where the ball ended is never an input. For a ball the keeper takes, that is where it was taken.
- Matches are split, not rows. 20% of matches are held out for testing.
- Only balls with a 1% to 99% chance of being taken are scored.

![The matches the model never saw](visuals/Fog/34_hidden_matches_fog.png)

## Run it

```bash
cd code
pip install -r requirements.txt
export OPTA_ROOT=/path/to/opta        # <season>/Eredivisie/*.json
python 01_parse_opta.py
python 02_opportunities.py
python 03_models.py e && python 03_models.py mu0 && python 03_models.py mu1 && python 03_models.py mb1
python 03_models.py combine
python 04_effects.py
python 05_keepers.py
python xprevention.py history
python -m pytest
```

For IMPECT, set `IMPECT_ROOT` (`Eredivisie 2024-2025/*.json`, `Eredivisie 2025-2026/*.json`) and run `IMPECT/01` to `05`, with the same four `02_models.py` steps and `combine`. Step 05 needs the Opta results.

The chart scripts (`06` to `13`, `IMPECT/06_chart.py`) use the Waltzing Analytics chart style, which is not included. Run `10_method_visuals.py --prepare` once before the other charts in that script. Charts of a single match or of named keepers on a pitch are in the code, but their images are not in this folder.

## Results columns

In `results/opta/xprevention_season.csv` and `xprevention_career.csv`: `above` is shots prevented above an average keeper, `above_p90` per 90 with a 95% interval (`lo`, `hi`), `adjusted` is pulled towards average by how noisy the score is, `repl` compares with a replacement keeper, and `use` says whether a category can rate a keeper or only describe a season. In the IMPECT files the same score is called `pae`.

## Limitations

- Event data has no positions for all players. A ball that was taken may have been easier than one that looks the same and was left, so shots prevented is an estimate, not proof.

![What the model cannot see](visuals/Fog/44_what_is_not_seen_fog.png)

- Every shot counts the same, so a prevented tap-in is worth as much as a prevented long shot.
- One league. IMPECT covers only two seasons.
- Keepers under 900 minutes are mostly noise.

## License

The code is MIT licensed (see the repository root). Opta and IMPECT data are not covered by this license.

Marc Lamberts, Waltzing Analytics
