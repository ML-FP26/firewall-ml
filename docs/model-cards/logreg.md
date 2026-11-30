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
| Test weighted-F1 | 0.990044 |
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

## Limitation

The linear baseline did not identify any `reset-both` test rows: its recall was 0.000000 on 11 rows. Its high overall accuracy therefore does not reflect its failure on this rare class.
