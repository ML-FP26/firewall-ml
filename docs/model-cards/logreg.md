# Model Card: Logistic Regression (`logreg`)

Owner: D  
Source files: `src/models/logreg.py`, `results/logreg/best_params.json`, `results/logreg/metrics.json`

## Model

The baseline is a `LogisticRegression` classifier in a pipeline with `StandardScaler`. Scaling is fitted inside each training fold, preventing information from validation folds from leaking into preprocessing. The classifier uses `max_iter=2000` and `random_state=42`.

## Search space

Grid search used 5-fold stratified cross-validation on the training data with macro-F1 as the selection metric.

| Parameter | Values explored |
|---|---|
| `clf__C` | `[0.01, 0.1, 1, 10]` |
| `clf__class_weight` | `[None, "balanced"]` |

## Best parameters

Copied from `results/logreg/best_params.json`:

| Parameter | Value |
|---|---:|
| `clf__C` | 10 |
| `clf__class_weight` | `null` (`None`) |

## Performance

Copied from `results/logreg/metrics.json`.

| Measure | Value |
|---|---:|
| Train / test rows | 45,736 / 11,434 |
| CV macro-F1 mean ± standard deviation | 0.737989 ± 0.000470 |
| Test accuracy | 0.990554 |
| Test macro-F1 | 0.737125 |
| Test balanced accuracy | 0.736262 |
| Test MCC | 0.981559 |
| Fit time (seconds) | 0.517485 |

Test-set recall:

| Class | Recall | Support |
|---|---:|---:|
| `allow` | 0.998531 | 7,488 |
| `deny` | 0.946517 | 1,608 |
| `drop` | 1.000000 | 2,327 |
| `reset-both` | 0.000000 | 11 |

### Confusion Matrix (`labels = ["allow", "deny", "drop", "reset-both"]`)

Rows = true class, columns = predicted class.

| True \ Pred | allow | deny | drop | reset-both |
|---|---:|---:|---:|---:|
| **allow** | 7.477 | 5 | 6 | 0 |
| **deny** | 4 | 1.522 | 82 | 0 |
| **drop** | 0 | 0 | 2.327 | 0 |
| **reset-both** | **2** | **9** | 0 | **0** |

Reading: **0 of 11** `reset-both` rows are caught; 9 are predicted `deny` and 2 `allow`. The baseline also sends 82 `deny` rows to `drop`, which explains its lower `deny` recall.

## Limitation

The linear baseline did not identify any `reset-both` test rows: its recall was 0.000000 on 11 rows. Its high overall accuracy therefore does not reflect its failure on this rare class.
