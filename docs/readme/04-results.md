## Results

### Comparison Table

Source: `results/comparison.csv`

| Rank (by CV) | Model | CV macro-F1 (mean ± std) | Test Accuracy | Test macro-F1 | Fit Time (s) | recall\_allow | recall\_deny | recall\_drop | recall\_reset-both |
|:---:|---|---:|---:|---:|---:|---:|---:|---:|---:|
| 1 | **rf** | 0.8655 ± 0.0425 | 0.9987 | 0.8818 | 1.35 | 0.9999 | 0.9956 | 1.0000 | 0.3636 |
| 2 | **gb** | 0.8465 ± 0.0325 | 0.9985 | 0.8252 | 3.77 | 1.0000 | 0.9950 | 1.0000 | 0.1818 |

> Note: `logreg` results will be added once training is complete.

---

### Best Model and Why

The best model is chosen by **CV macro-F1 mean** (Decision D8), never by test score.

RF ranks 1st with CV macro-F1 = **0.8655 ± 0.0425**, versus GB at **0.8465 ± 0.0325**. The gap between them is **0.019**, which is smaller than RF's own CV standard deviation (0.0425). This means the two models are **statistically tied** — the difference is within normal fold-to-fold variation and cannot be called a real win.

The tie-break favours **RF** because:
- RF is simpler (bagging, no sequential dependency) and less sensitive to hyperparameters
- RF trains faster (1.35 s vs 3.77 s)
- RF has better recall on the rare `reset-both` class (0.36 vs 0.18)

---

### Gradient Boosting Model Card

Model: `HistGradientBoostingClassifier` — builds decision trees sequentially, each correcting errors of the previous ones. Chosen over classic `GradientBoostingClassifier` for speed on tens of thousands of rows.

**Best parameters** (from `results/gb/best_params.json`):

| Parameter | Value |
|---|---:|
| `clf__learning_rate` | 0.03 |
| `clf__max_iter` | 400 |
| `clf__max_leaf_nodes` | 31 |
| `clf__min_samples_leaf` | 50 |
| `clf__l2_regularization` | 0 |

**Test-set performance** (from `results/gb/metrics.json`):

| Metric | Value |
|---|---:|
| Train rows / Test rows | 45,736 / 11,434 |
| CV macro-F1 (mean ± std) | 0.8465 ± 0.0325 |
| Test accuracy | 0.9985 |
| Test macro-F1 | 0.8252 |
| Test weighted-F1 | 0.9982 |
| Balanced accuracy | 0.7942 |
| MCC | 0.9971 |

**Per-class recall on test set:**

| Class | Recall | Support |
|---|---:|---:|
| allow | 1.0000 | 7,488 |
| deny | 0.9950 | 1,608 |
| drop | 1.0000 | 2,327 |
| **reset-both** | **0.1818** | **11** |

The model excels on the three dominant classes but struggles with `reset-both` (only 11 test samples). High accuracy is misleading here — macro-F1 and per-class recall tell the honest story.

---

### Imbalance Test Result

Source: `results/imbalance_ablation.csv`

| Variant | CV macro-F1 (mean ± std) | Test macro-F1 | recall\_allow | recall\_deny | recall\_drop | recall\_reset-both |
|---|---:|---:|---:|---:|---:|---:|
| `none` | 0.8465 ± 0.0325 | 0.8252 | 1.0000 | 0.9950 | 1.0000 | 0.1818 |
| `class_weight_balanced` | 0.8090 ± 0.0115 | 0.8183 | 0.9999 | 0.9826 | 1.0000 | 0.4545 |

**Conclusion:** Class weighting (`balanced`) roughly doubled recall on the rare `reset-both` class (0.18 → 0.45), but at the cost of a lower CV macro-F1 (0.8465 → 0.8090) and slightly reduced `deny` recall (0.9950 → 0.9826). Whether this trade-off is worthwhile depends on the deployment context — a firewall operator prioritising detection of rare resets would prefer `balanced`; one optimising overall macro-F1 would prefer `none`. The best model is chosen by CV score (Decision D8), so `none` wins by that criterion.

The imbalance ablation figure is at `figures/imbalance_ablation.png`.
