# Decisions in 1.2

| Question | Choice | Why |
|---|---|---|
| xG | removed everywhere | a prevented shot never had a quality; xG adds noise from a few big chances |
| Initiated shots | dropped | about zero at 20 s, r = 0.18 and 0.22 in 1.1 |
| Team form | non-penalty shot difference, last 34 matches before kick-off | keeps xG out of the inputs |
| Window | 10 s; 5 and 15 s in `sensitivity_horizon_overlap.csv` | same as 1.0 and 1.1 |
| Ball families | crosses + cutbacks, set pieces + throw-ins, through balls, deep forward balls, the rest | through balls were split from deep forward balls after the first results; the total score is unaffected |
| Split | same as 1.1 | comparable |
| End point of the ball, rebounds, penalties, fouls | as in 1.1 | the end point is never an input: for a ball the keeper takes, it is where it was taken; the others are left out |
| One model or one per category | one shared model | lower error in 18 of 20 comparisons on development folds; well calibrated inside each category |

## Open: Opta's through-ball tag (found with the IMPECT version)

Qualifier 4 is a model input through `origin`. It appears to be given with knowledge of what followed, so it inflates the shot
chance of a tagged ball that is left alone. Evidence: 0.51 (tag), 0.15 (refit without the tag) and 0.16 (IMPECT) on through balls.
Not changed in 1.2 yet. Proposed: drop it as a model input and class those balls by where they were played from.
