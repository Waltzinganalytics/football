# Decisions in 1.2

| Question | Choice | Why |
|---|---|---|
| xG | removed everywhere | a prevented shot never had a quality; xG adds noise from a few big chances |
| Initiated shots | dropped | about zero at 20 s, r = 0.18 and 0.22 in 1.1 |
| Team form | non-penalty shot difference, last 34 matches before kick-off | keeps xG out of the inputs |
| Window | 10 s; 5 and 15 s in `sensitivity_horizon_overlap.csv` | same as 1.0 and 1.1 |
| Ball families | crosses + cutbacks, set pieces + throw-ins, deep forward balls, the rest | groups by type of delivery and place, no through-ball tag (see below) |
| Split | same as 1.1 | comparable |
| End point of the ball, rebounds, penalties, fouls | as in 1.1 | the end point is never an input: for a ball the keeper takes, it is where it was taken; the others are left out |
| One model or one per category | one shared model | lower error in all 16 comparisons on development folds; well calibrated inside each category |

## Opta's through-ball tag: removed on 22 December 2026

Qualifier 4 was a model input through `origin`, a reason for a ball to count, and its own category. It appears to be given with
knowledge of what followed, so it inflated the shot chance of a tagged ball that is left alone. Evidence on through balls: 0.51 (tag), 0.15
(without the tag) and 0.16 (IMPECT, same balls). Removed from all three places; the balls are classed by where they were played from.
Effect: smothers 20 to 13 and sweeps 8 to 1 per 100, repeatability 0.49 to 0.56 within a season and 0.46 to 0.50 year to year.
