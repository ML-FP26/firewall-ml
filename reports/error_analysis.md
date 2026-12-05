# Error Analysis

Sources: `results/comparison.csv`, `results/per_class_recall.csv`, `results/{rf,gb,logreg,stacking,balanced_ensemble}/metrics.json`, `results/{rf,stacking,balanced_ensemble}/preds.csv`, `results/misclassified_best.csv`, `results/feature_importance.csv`

## Which class do the models get wrong?

The CV ranking selects `rf` as the best model; test scores were not used to select it. `reset-both` is the weakest class for the standard models, and its test support is only 11 rows. The table is ordered by CV rank. `reset-both` to `deny` counts are false negatives from each model's confusion matrix; `deny` to `reset-both` counts show the corresponding false-positive cost.

Test support is the same across models: `allow` 7,488, `deny` 1,608, `drop` 2,327, and `reset-both` 11, from the per-class entries in `results/*/metrics.json`.

| Model (CV rank) | CV macro-F1 | Macro recall | `reset-both` recall | `reset-both` to `deny` FN / support | `deny` to `reset-both` FP | `allow` precision | Weighted-F1 |
|---|---:|---:|---:|---:|---:|---:|---:|
| `rf` (1) | 0.8655 | 0.8398 | 0.3636 | 7 / 11 | 0 | 0.9999 | 0.9985 |
| `balanced_ensemble` (2) | 0.8583 | 0.8842 | 0.5455 | 5 / 11 | 6 | 0.9997 | 0.9984 |
| `gb` (3) | 0.8465 | 0.7942 | 0.1818 | 9 / 11 | 0 | 0.9997 | 0.9982 |
| `stacking` (4) | 0.7887 | 0.9226 | 0.7273 | 3 / 11 | 51 | 0.9997 | 0.9961 |
| `logreg` (5) | 0.7380 | 0.7363 | 0.0000 | 9 / 11 | 0 | 0.9992 | 0.9900 |

The standard models send most missed `reset-both` cases to `deny`: `rf` misses 7, while `gb` and `logreg` each miss 9. Both newer models reduce that confusion: `balanced_ensemble` misses 5 and `stacking` misses 3. The supporting per-class values are in `results/per_class_recall.csv`; each confusion figure shows row-normalized rates and raw cell counts.

## Why are `reset-both` rows confused with `deny`?

For the CV-best model, `results/misclassified_best.csv` contains the wrong test rows and their feature values. Comparing those rows with correctly classified true-class and predicted-class test rows via `load_split()` shows a qualitative overlap: missed `reset-both` rows share a short-duration, low-packet profile often classified as `deny`. Byte-related values sometimes distinguish them, but not consistently; destination port also does not give a clean boundary. This matches `results/feature_importance.csv`, where elapsed time and destination port are the strongest overall features, while byte features provide a weaker signal. These are associations in the held-out examples, not evidence of a causal rule.

## Recall versus weighted-F1, and what could help

`stacking` has the highest test macro recall and `reset-both` recall, but its weighted-F1 is lower than `rf`'s and it predicts `reset-both` for 51 true `deny` rows. `balanced_ensemble` makes a smaller recall gain over `rf`, with weighted-F1 close to `rf` and fewer `deny` rows mislabeled as `reset-both`. Majority-class (`allow`) precision remains high across the models, but the `reset-both` precision and the `deny` false positives show the operational cost of increasing rare-class recall.

Treat the `reset-both` rates cautiously: they are based on only 11 test rows. A useful next step is collecting more representative `reset-both` examples. Any threshold or cost adjustment should be evaluated with cross-validation on training data, not selected from these test results.

## Artifacts

- `results/per_class_recall.csv` contains every model's per-class metrics.
- `results/misclassified_best.csv` contains the CV-best model's misclassified test rows.
- `figures/confusion_rf.png`, `figures/confusion_gb.png`, `figures/confusion_logreg.png`, `figures/confusion_stacking.png`, and `figures/confusion_balanced_ensemble.png` show all five confusion matrices.
