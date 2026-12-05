# 1. xClearance: expected clearances and box relief

xClearance is an open model for judging box clearances in football. It asks a simple question: when a defender clears a cross, does it buy the defence some time? I call that **relief**: ten seconds without a shot, a box entry, a corner or a set piece in our own third.

The trick is to forecast relief twice for every clearance: once before the ball is struck (the **situation**) and once after it lands (the **execution**). The difference between the two is the value the defender added by choosing where to send the ball.

Built by Marc Lamberts / Waltzing Analytics on Opta event data from four leagues (Eredivisie, Eerste Divisie, Belgian Pro League, Challenger Pro League), 2024/25 to 2026/27: 2,641 matches, 27,282 box clearances, 18,054 qualifying ones.

The full write-up is in [xClearance.md](xClearance.md).

![Five forecasts along the life of one clearance](visuals/article/01_model_timeline.png)

## What's in this folder

| Folder | What it holds |
| --- | --- |
| [`xClearance.md`](xClearance.md) | The article: framework, methods, results, discussion and limitations |
| [`code/`](code) | The full pipeline: data parsing, the five models, the Markov chain, ratings and every chart |
| [`models/`](models) | The five trained LightGBM models (text format) |
| [`examples/`](examples) | A runnable scoring example plus league-wide outputs (model scores, Markov matrix, feature importance) |
| [`visuals/`](visuals) | Every chart: the article figures, pitch maps and model diagnostics |

No raw Opta data is included. You need your own Opta event feed (F24/MA3-style match JSON) to rebuild the models. The trained models and the example run without it.

## Quick start: score a clearance

```bash
pip install -r requirements.txt
python examples/score_a_clearance.py
```

This takes a typical clearance from the central box zone and sends it to three landing spots:

```
Situation forecast (pre), same for every landing spot: 76.0%

Landing spot          length    post   execution
Short, central          15 m   58.7%     -17.3 pts
Long, half-space        32 m   91.2%     +15.3 pts
Long, wide              36 m   92.1%     +16.2 pts
```

Same situation, same defender, three choices. A short clearance into the middle costs 17 points of relief; a long one into the half-space or wide adds 15 to 16. League and season are model inputs, so every forecast is averaged over all four leagues.

## How to build it yourself

The pipeline runs in four steps. Every script lives in `code/` and writes to `code/out/opta/` and `code/visuals/`.

**1. Parse the events.** Point `OPTA_ROOT` at a folder of Opta match JSONs organised as `<competition>/<season>/*.json`.

```bash
export OPTA_ROOT=/path/to/opta
python code/opta_data.py            # default: 4 leagues, 2024/25 to 2026/27
python code/opta_data.py --all      # every competition and season under OPTA_ROOT
```

This finds every open-play delivery into the box, the first defending clearance within 8 seconds, and everything that happens in the 25 seconds after it. Coordinates are converted to a 105 x 68 m pitch in the defending team's frame (own goal at x = -52.5, +y = defending team's left).

**2. Train and score the models.**

```bash
python code/opta_model.py
```

This trains, in order:

1. **Delivery danger**: chance of a shot within 10 s of the cross.
2. **Situation (pre)**: chance of relief, knowing everything up to the strike but not where the ball went. It is distilled from the execution model's out-of-fold probabilities.
3. **Execution (post)**: chance of relief once the landing spot is known.
4. **Second ball**: chance the defending team wins the first controlled action within 12 s.
5. **Shot risk**: chance of an opponent shot within 25 s.

Then it builds the 12-state Markov chain (`B = (I - Q)^-1 A`), Glicko-2 ratings and the shrunk player metrics. The one rule that runs through all of it: no stored prediction for a clearance comes from a model that saw that match. Matches are split into five shared folds, early stopping uses an inner 15% hold-out, and team priors only use earlier matches.

**3. Make the charts.**

```bash
python code/opta_charts.py        # pitch maps and outcome charts
python code/opta_bin_map.py       # landing-bin value maps
python code/opta_perf_charts.py   # model diagnostics
python code/pitch_averages.py     # average clearance vectors
python code/article_figs.py       # article figures
python code/section4_figs.py      # methods figures
python code/article_pitch_figs.py # pitch maps used in the article
```

All charts use the Waltzing Analytics house style in `code/wa_style.py`.

**4. Read the outputs.** The key columns in `out/opta/scored.parquet` are `xRelief_pre`, `xRelief_post`, `execution` (post minus pre), `relief_oe` (outcome minus pre), `xPass_clear` (second ball) and `xShot_25s`.

## Key results

| Model | Predicts | AUC | Brier skill |
| --- | --- | --: | --: |
| Delivery danger | Shot within 10 s of a delivery | 0.701 | 7.9% |
| Situation (pre) | Relief within 10 s | 0.579 | 1.3% |
| Execution (post) | Relief within 10 s | 0.714 | 14.2% |
| Second ball | Defending team wins it | 0.685 | 10.6% |
| Shot risk | Opponent shot within 25 s | 0.681 | 5.6% |

- Where the ball lands explains about ten times as much of the outcome as the situation before it.
- Length is the clearest lever: relief rises from 66% under 15 m to 94% at 40 to 50 m, and the shot rate within 25 s falls from 26% to 6%.
- The half-spaces are the best target, sending the ball back the way it came beats switching, and kicking it out trades territory for safety.
- Player-level relief above expected barely repeats (split-half r = 0.07). The model describes what a good clearance is far better than it ranks who makes them.

## Visualisations

Every pitch map averages all four leagues together. No club or league is singled out.

| | |
| --- | --- |
| ![](visuals/pitch/04_pitch_average_vectors.png) | ![](visuals/pitch/24_pitch_bin_value_relief.png) |
| ![](visuals/pitch/01_pitch_zone_relief.png) | ![](visuals/pitch/25_pitch_bin_value_shot_risk.png) |
| ![](visuals/article/12_length_relief_shot.png) | ![](visuals/article/02_decomposition.png) |

- [`visuals/article/`](visuals/article): the figures, pitch maps and tables from the article, in reading order
- [`visuals/pitch/`](visuals/pitch): pitch maps (relief by zone, landing density, average vectors, landing-bin value and shot risk, second balls, delivery threat)
- [`visuals/model/`](visuals/model): calibration, ROC curves, Brier skill, feature importance, lanes, angles and the 10 s vs 25 s check

## Limitations

Event data sees the ball, not the players, so nobody's position at the landing spot is known. The 10, 12 and 25 second windows are choices. Only clearances that leave the danger area are judged. Player samples are small (median 29 qualifying clearances). And it covers open play only, in four leagues, from one provider's definition of a clearance.

## License

Code, trained models and visuals are released under the [MIT License](../LICENSE). The underlying event data belongs to Opta and is not included or covered by this license.

## Credits

Data: Opta. All modelled values (relief forecasts, execution value, second-ball and shot probabilities, Markov absorption, ratings and the composite score) are Waltzing Analytics computations.

Marc Lamberts, Waltzing Analytics
