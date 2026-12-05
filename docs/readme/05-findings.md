## Findings: Baseline and Where Models Fail

Sources: `results/logreg/metrics.json`, `results/comparison.csv`, `results/per_class_recall.csv`, `results/{rf,gb,logreg,stacking,balanced_ensemble}/metrics.json`, `results/feature_importance.csv`, `reports/error_analysis.md`

### Logistic Regression Baseline

The scaled Logistic Regression baseline is a simple linear reference. Its CV macro-F1 mean is `0.7380`; test weighted-F1 is `0.9900`. That weighted score looks strong, but its `reset-both` recall is `0.0000` on a test support of only 11, so it misses every `reset-both` example. The exact test metrics are in `results/logreg/metrics.json`.

### Where the Models Fail

The table follows the CV ranking in `results/comparison.csv`; test results are reported, not used to choose the model. The false-negative and false-positive counts come from each model's confusion matrix.

| Model (CV rank) | CV macro-F1 | Macro recall | `reset-both` recall | `reset-both` to `deny` FN / support | `deny` to `reset-both` FP | Weighted-F1 |
|---|---:|---:|---:|---:|---:|---:|
| `rf` (1) | 0.8655 | 0.8398 | 0.3636 | 7 / 11 | 0 | 0.9985 |
| `balanced_ensemble` (2) | 0.8583 | 0.8842 | 0.5455 | 5 / 11 | 6 | 0.9984 |
| `gb` (3) | 0.8465 | 0.7942 | 0.1818 | 9 / 11 | 0 | 0.9982 |
| `stacking` (4) | 0.7887 | 0.9226 | 0.7273 | 3 / 11 | 51 | 0.9961 |
| `logreg` (5) | 0.7380 | 0.7363 | 0.0000 | 9 / 11 | 0 | 0.9900 |

The standard models often confuse `reset-both` with `deny`. Stacking and the balanced ensemble reduce those misses, but the gain is not free: stacking's higher rare-class recall comes with more `deny` false positives and lower weighted-F1 than `rf`. The balanced ensemble makes a smaller recall gain while keeping weighted-F1 close to `rf`. `allow` precision stays high; the main visible cost is the increase in `deny` rows assigned to `reset-both`.

Feature comparisons for the CV-best model show overlap between missed `reset-both` rows and correctly classified `deny` rows, especially in elapsed-time and packet-count behavior. Byte-related features provide some separation but not a reliable boundary. This is consistent with the ranking in `results/feature_importance.csv`; it does not establish a causal explanation.

### Limitations

Only 11 `reset-both` rows are in the test set, so its recall is sensitive to a small number of cases. The figures in `reports/error_analysis.md` show row-normalized confusion rates together with raw counts. More representative `reset-both` examples would make evaluation more informative. Keep model selection on CV; do not use these test results to tune thresholds or choose a model.
