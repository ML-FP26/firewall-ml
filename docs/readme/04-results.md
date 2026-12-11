## Results

### Comparison Table (5 Models)

Source: `results/comparison.csv`

| Rank (by CV) | Model | CV macro-F1 (mean ± std) | Test Accuracy | Test macro-F1 | Recall Macro | Fit Time (s) | recall\_allow | recall\_deny | recall\_drop | recall\_reset-both |
|:---:|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 1 | **rf** | 0.8655 ± 0.0425 | 0.9987 | 0.8818 | 0.8398 | 1.35 | 0.9999 | 0.9956 | 1.0000 | 0.3636 |
| 2 | **balanced\_ensemble** | 0.8583 ± 0.0302 | 0.9983 | 0.8786 | 0.8842 | 4.88 | 1.0000 | 0.9913 | 1.0000 | 0.5455 |
| 3 | **gb** | 0.8465 ± 0.0325 | 0.9985 | 0.8252 | 0.7942 | 2.74 | 1.0000 | 0.9950 | 1.0000 | 0.1818 |
| 4 | **stacking** | 0.7887 ± 0.0064 | 0.9945 | 0.8011 | 0.9226 | 45.92 | 0.9999 | 0.9633 | 1.0000 | **0.7273** |
| 5 | **logreg** | 0.7380 ± 0.0005 | 0.9906 | 0.7371 | 0.7363 | 0.52 | 0.9985 | 0.9465 | 1.0000 | 0.0000 |

### Confusion Matrix — `reset-both` Row (Test)

Baris ini menunjukkan ke mana 11 baris `reset-both` pergi.

| Model | → `allow` | → `deny` | → `drop` | → `reset-both` (TP) | Recall |
|---|---:|---:|---:|---:|---:|
| `rf` | 0 | 7 | 0 | 4 | 0.3636 |
| `balanced_ensemble` | 0 | 5 | 0 | 6 | 0.5455 |
| `gb` | 0 | 9 | 0 | 2 | 0.1818 |
| `stacking` | 0 | 3 | 0 | 8 | 0.7273 |
| `logreg` | 2 | 9 | 0 | 0 | 0.0000 |

Bacaan: error `reset-both` hampir selalu masuk ke `deny`; `logreg` juga mengirim 2 ke `allow`. Untuk biaya false positive (`deny`→`reset-both`), lihat tabel di `docs/readme/05-findings.md` dan confusion matrix tiap model card.

---

### Best Model and Why (Statistical Tie & Recall / Confusion Matrix Emphasis)

Model selection is anchored strictly on **CV macro-F1 mean** (Decision D8), never on test score:

- **Rank 1 (`rf`):** CV macro-F1 = **0.8655 ± 0.0425**
- **Rank 2 (`balanced_ensemble`):** CV macro-F1 = **0.8583 ± 0.0302**
- **Rank 3 (`gb`):** CV macro-F1 = **0.8465 ± 0.0325**

The CV gap between Rank 1 (`rf`) and Rank 2 (`balanced_ensemble`) is only **0.0072**, which is far smaller than both models' CV standard deviations (`0.0425` and `0.0302`). Therefore, **`rf` and `balanced_ensemble` are statistically tied** — the difference falls well within fold-to-fold variance.

**Tie-break and what to emphasize:**
- **If prioritising Recall on critical rare traffic (`reset-both`)** — our primary security evaluation focus — **`balanced_ensemble` wins the tie-break**: it raises `recall_reset-both` to **0.5455** (6/11 test rows) vs `rf`'s **0.3636** (4/11) and lifts `recall_macro` to **0.8842** vs **0.8398**, while keeping `recall_deny` at **0.9913** (6 `deny` false positives in the confusion matrix) and fast training (**4.88 s**).
- **If prioritising simplicity and speed:** **`rf`** trains faster (**1.35 s** vs **4.88 s**) with a single bagging estimator.
- **Role of `stacking`:** achieves the highest `recall_reset-both` (**0.7273**, 8/11) and highest `recall_macro` (**0.9226**), proving the 2 new ensemble/stacking models capture `reset-both` far better than single models (`gb` = 0.1818, `logreg` = 0.0000). However, its CV macro-F1 drops to **0.7887** because Confusion Matrix inspection shows `51` `deny` rows and `1` `allow` row predicted as `reset-both` (precision `0.1333`, fit time `45.92 s`).

---

### Gradient Boosting Model Card (`gb`)

Model: `HistGradientBoostingClassifier` — builds decision trees sequentially, each correcting errors of the previous ones. Chosen over classic `GradientBoostingClassifier` for speed on tens of thousands of rows.

**Best parameters** (`results/gb/best_params.json`):

| Parameter | Value |
|---|---:|
| `clf__learning_rate` | 0.03 |
| `clf__max_iter` | 400 |
| `clf__max_leaf_nodes` | 31 |
| `clf__min_samples_leaf` | 50 |
| `clf__l2_regularization` | 0 |

**Performance** (`results/gb/metrics.json`):

| Metric | Value |
|---|---:|
| Train rows / Test rows | 45,736 / 11,434 |
| CV macro-F1 (mean ± std) | 0.8465 ± 0.0325 |
| Test accuracy | 0.9985 |
| Test macro-F1 | 0.8252 |
| Balanced accuracy / Recall macro | 0.7942 |
| MCC | 0.9971 |
| Fit time (seconds) | 2.74 |

**Per-class recall & Confusion Matrix takeaway:** `allow` = `1.0000` (7,488), `deny` = `0.9950` (1,608), `drop` = `1.0000` (2,327), **`reset-both` = `0.1818` (2/11)**. The Confusion Matrix shows **9 of 11 `reset-both` rows are misclassified as `deny`**, which high accuracy (`0.9985`) completely hides.

---

### Balanced Ensemble Model Card Summary (`balanced_ensemble`, Task C7)

Model: Soft `VotingClassifier` combining `HistGradientBoostingClassifier(class_weight="balanced")`, `BalancedRandomForestClassifier`, and `ExtraTreesClassifier(class_weight="balanced_subsample")`, designed specifically to lift **`reset-both` Recall** inside the CV pipeline without sacrificing the majority classes (visible in the confusion matrix).

**Performance** (`results/balanced_ensemble/metrics.json`):

| Metric | Value |
|---|---:|
| CV macro-F1 (mean ± std) | 0.8583 ± 0.0302 |
| Test accuracy | 0.9983 |
| Test macro-F1 | 0.8786 |
| Balanced accuracy / Recall macro | 0.8842 |
| MCC | 0.9967 |
| Fit time (seconds) | 4.88 |

**Per-class recall & Confusion Matrix (`results/balanced_ensemble/metrics.json`):**

| True \ Pred | allow | deny | drop | reset-both | Recall |
|---|---:|---:|---:|---:|---:|
| **allow** (7,488) | 7,488 | 0 | 0 | 0 | **1.0000** |
| **deny** (1,608) | 2 | 1,594 | 6 | 6 | **0.9913** |
| **drop** (2,327) | 0 | 0 | 2,327 | 0 | **1.0000** |
| **reset-both** (11) | 0 | 5 | 0 | **6** | **0.5455** |

**Trade-off:** `balanced_ensemble` triples `reset-both` recall compared to standard `gb` (`0.1818` → `0.5455`) and outperforms `rf` (`0.3636`), while costing only `6` false positives from `deny` → `reset-both` (`recall_deny` `0.9950` → `0.9913`), with the 6 `deny` false positives visible in the confusion matrix.

---

### Imbalance Test Result (`gb` Ablation)

Source: `results/imbalance_ablation.csv`

| Variant | CV macro-F1 (mean ± std) | Test Accuracy | Test macro-F1 | recall\_allow | recall\_deny | recall\_drop | recall\_reset-both |
|---|---:|---:|---:|---:|---:|---:|---:|
| `none` | 0.8465 ± 0.0325 | 0.9985 | 0.8252 | 1.0000 | 0.9950 | 1.0000 | 0.1818 |
| `class_weight_balanced` | 0.8090 ± 0.0115 | 0.9969 | 0.8183 | 0.9999 | 0.9826 | 1.0000 | 0.4545 |

**Conclusion:** Simple class weighting on single `gb` increases `recall_reset-both` (`0.1818` → `0.4545`) at the cost of lower CV macro-F1 (`0.8465` → `0.8090`). Combining diverse balanced tree learners in `balanced_ensemble` resolves much of that trade-off: it achieves higher `recall_reset-both` (**0.5455**) *and* higher CV macro-F1 (**0.8583**) than weighted single `gb`. The imbalance ablation figure is at `figures/imbalance_ablation.png`.
