# Examples

| File | What it is |
| --- | --- |
| `score_a_clearance.py` | Scores one typical clearance sent to three landing spots, using the trained models in `../models/` |
| `score_a_clearance_output.txt` | The output of that script |
| `typical_clearance.json` | Median feature values for a qualifying clearance from the central box zone, all leagues pooled |
| `model_eval.csv` | Out-of-fold AUC, Brier score, log loss and calibration error for the five models |
| `importance_*.csv` | Split-gain feature importance per model |
| `markov_matrix.csv` | Transition probabilities between the 12 states after a clearance (row = from, column = to) |
| `markov_absorption.csv` | Chance that play ends in an opponent shot within 25 s, by state |
| `bin_lookup.csv` | Execution value, relief rate and 25 s shot rate per landing bin |

Every file here is a league-wide aggregate over all four competitions. No raw Opta events are included.
