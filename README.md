# tennis-match-prediction

Predicts ATP singles match winners from pre-match information only. On 2022 to 2024 matches held out by date, a gradient-boosted model reaches 0.773 ROC-AUC and 69.8% accuracy. Ranking and Elo together get almost all of that: a two-feature logistic regression scores 0.770.

| Model (validation: later 30% of 2015-2024 matches) | ROC-AUC | Accuracy |
|---|---|---|
| Higher ranking wins | 0.693 | 63.7% |
| Higher Elo wins | 0.703 | 63.8% |
| Logistic regression, rank + Elo | 0.770 | 69.5% |
| Logistic regression, all 9 features | 0.773 | 70.1% |
| Gradient boosting, all 9 features | 0.773 | 69.8% |

The first three rows come from `baselines.py`, the last two from `outputs/leak_free_results.json`. The seven features beyond rank and Elo add 0.003 AUC, so most of the model's value is in combining two signals that each miss something: ranking reflects 52 weeks of points, Elo reacts to every result.

## Features

All nine are known before the match starts.

| Feature | Definition |
|---|---|
| `elo_diff` | Overall Elo difference, from ratings updated match by match in date order (K = 32) |
| `surface_elo_diff` | Elo difference on the match's surface |
| `rank_diff` | Difference in log ATP ranking |
| `age_diff`, `height_diff` | Player differences |
| `is_clay`, `is_grass`, `is_grand_slam` | Surface and event indicators |
| `is_lefty_vs_righty` | Left-hander against a right-hander |

Each match appears twice, once from each player's side with the differences negated, so the label is balanced and the model can't learn that "player 1" is the winner.

## Leakage checks

An earlier version used ace and double-fault rates computed from match statistics that aren't known until the match is over. It scored 0.816 AUC; removing them, along with some collinear indicators, brought it to 0.773. This version computes Elo strictly from earlier matches and validates on later dates only: a 70/30 split in time, plus five-fold time-series cross-validation with a 1,000-row gap between train and test. The gap between cross-validation AUC (0.782) and validation AUC (0.773) is under 0.01.

## Run it

```
pip install -r requirements.txt
scripts/download_data.sh 2015 2024     # Jeff Sackmann's ATP match files into tennis_atp/data/raw/
python train_leak_free_model.py        # writes models/leak_free_model.pkl and outputs/leak_free_*.json
python baselines.py
python predict_validated.py            # interactive: two players, surface, level
python predict_tournament.py           # interactive: fetches a draw and predicts it round by round
```

## Limitations

`is_lefty_vs_righty` is set to the same value on both rows of a match, so as built it carries no signal; its near-zero importance reflects that. The model has never been compared with betting odds, which are the real benchmark for match prediction. Validation covers 2022 to 2024 only, and there's no calibration check yet.

## Data

Match data comes from Jeff Sackmann's [tennis_atp](https://github.com/JeffSackmann/tennis_atp) repository, licensed CC BY-NC-SA 4.0. It is downloaded by `scripts/download_data.sh` and not redistributed here.

## How this was built

Parts of this code were written with AI coding assistants and reviewed by me.
