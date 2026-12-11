# Internet Firewall Data: Multiclass Classification

Group 6 project for Pembelajaran Mesin (Machine Learning).

## Problem

A firewall decides what to do with every network connection it sees. This project predicts that decision, the `action` column, from the other 11 columns of the connection record. It is a multiclass classification task, and it uses classical machine learning only (no deep learning).

Some classes are much rarer than others. Models are tuned and compared by **macro-F1** through cross-validation, which gives every class the same weight. For reporting, **recall** is the headline — `recall_macro` and `recall_reset-both` first — because a missed rare action is the expensive error in a firewall. The **confusion matrix** is reported next to it, plus accuracy, balanced accuracy, MCC, and per-class precision/recall/F1.

## Dataset

UCI Machine Learning Repository, *Internet Firewall Data* (id 542), DOI [10.24432/C5131M](https://doi.org/10.24432/C5131M), licensed under CC BY 4.0. We thank UCI and the dataset creators for making it available.

## Team

| Slice | Name | NRP | GitHub |
|---|---|---|---|
| Captain: repo, runner, integration, submission | Muhamad Nafi' Mulyo | 5054251005 | [nafi-mly](https://github.com/nafi-mly) |
| A: data, freeze, leakage audit | Bima Satriawan | 5054251031 | [Bima-031](https://github.com/Bima-031) |
| B: Random Forest, stacking ensemble, top features | Ahmad Zaki Fauzan Nabil | 5054251044 | [ahmadnabil000](https://github.com/ahmadnabil000) |
| C: CV protocol, Gradient Boosting, balanced ensemble, imbalance test | Muhammad Nazwar Fakhrurrozy | 5054251040 | [najwarjombi](https://github.com/najwarjombi) |
| D: metrics, Logistic Regression, error analysis | Rayyan Binar Ramadhan | 5054251025 | [rayyanbr](https://github.com/rayyanbr) |

## Data

Owner: A (Bima Satriawan)
Sources: `results/counts.json`, `data/processed/freeze.json`

### Dataset

UCI Machine Learning Repository — *Internet Firewall Data* (id 542), DOI [10.24432/C5131M](https://doi.org/10.24432/C5131M), CC BY 4.0. See the overview section for the full credit.

Each row is one network connection record captured by a firewall. The firewall inspects the connection and assigns one of four actions: **allow**, **deny**, **drop**, or **reset-both**. Our task is to predict that action from the 11 numeric columns that describe the connection.

### What is in the data

| Property | Value |
|---|---|
| Raw rows | 65,532 |
| Columns | 12 (11 features + 1 label) |
| Features | All integer: source/destination ports, NAT ports, byte counts, packet counts, elapsed time |
| Label column | `Action` (one of: allow, deny, drop, reset-both) |
| Missing cells | 0 |
| Exact duplicate rows | 8,362 (12.76 %) |

Class distribution in the raw file (from `results/counts.json`):

| Class | Count | Share |
|---|---|---|
| allow | 37,640 | 57.44 % |
| deny | 14,987 | 22.87 % |
| drop | 12,851 | 19.61 % |
| reset-both | 54 | 0.08 % |

`reset-both` is extremely rare. Per the shared contract, **CV macro-F1** is the primary tuning and model-selection metric because it weights every class equally. We also emphasize **`reset-both` recall** as the key class-specific diagnostic and the **confusion matrix** to show which classes receive missed predictions and what the false-positive cost is.

### Cleaning and split

Steps, in this exact order (from `data/processed/freeze.json`):

1. **Remove exact duplicates.** 8,362 rows with identical values in all 12 columns are removed before the split. Without this step, copies of test rows could appear in training, inflating the score.
2. **Stratified 80/20 split.** `random_state=42`. Stratification keeps each class's proportion the same in train and test. After dedupe: 57,170 rows → **45,736 train / 11,434 test**.
3. **Freeze.** The resulting `train.csv` and `test.csv` are written once and their SHA-256 checksums stored in `freeze.json`. `load_split()` verifies the checksums on every load and raises an error if either file has changed.

9 conflicting feature groups were found (same 11 features, different label). These are retained and reported; they represent a structural limit on achievable accuracy.

### Imbalance note

After dedupe, `reset-both` has 54 rows total (~43 train, ~11 test). The split is CV-feasible (43 ≥ 5 folds), but test-set estimates for this class have high variance. Per-class recall is reported for every model so this is always visible.

The rare class has sparse examples and overlapping feature ranges with `deny`, which makes its detection a particular challenge; the detailed data profile and reproducible calculations are in `reports/data_findings.md`. Model-specific confusion matrices are needed to determine which models actually confuse these classes.

## Method, Tree Ensembles, and Feature Analysis

Owner: B (Ahmad Zaki Fauzan Nabil)  
Sources: `results/rf/metrics.json`, `results/rf/best_params.json`, `results/stacking/metrics.json`, `results/stacking/best_params.json`, `results/feature_importance.csv`

### Pipeline and Shared Protocol

All five models (`rf`, `gb`, `logreg`, `stacking`, `balanced_ensemble`) follow the workflow in `figures/flowchart.png`:

1. **Deduplication and split:** Exact duplicates are removed before splitting (`65,532` → `57,170` rows), followed by a stratified 80/20 split (`45,736` train / `11,434` test, `random_state=42`).
2. **CV tuning and single test evaluation:** Hyperparameters are tuned strictly on the training split via 5-fold `StratifiedKFold(shuffle=True, random_state=42)` optimizing `f1_macro`. After selecting the best parameters by CV mean, each model is refit on all training rows and scored **once** on the frozen test set.

### Why Recall and Confusion Matrix Matter for Firewall Models

Accuracy alone is misleading on this dataset because `allow` accounts for 57.44 % of raw traffic while `reset-both` is 0.08 % (11 test rows). Reporting **Macro Recall** and per-class **Recall** (especially `recall_reset-both`) exposes whether rare security actions are actually detected, while the **confusion matrix** shows whether boosting rare-class sensitivity harms dominant `allow`, `deny`, and `drop` traffic through false positives.

### Random Forest Model (`rf`)

Random Forest builds an ensemble of decorrelated decision trees via bootstrap aggregation, capturing non-linear interactions across raw numeric port, byte, and duration features without requiring feature scaling.

Best parameters (`results/rf/best_params.json`, `RandomizedSearchCV`, `N_ITER = 20`):
- `clf__n_estimators`: `200`, `clf__max_depth`: `20`, `clf__min_samples_leaf`: `2`, `clf__max_features`: `0.5`, `clf__class_weight`: `"balanced_subsample"`

Test performance (`results/rf/metrics.json`):
- **CV Macro-F1 (mean ± std):** `0.8655 ± 0.0425`
- **Test Accuracy:** `0.9987` · **Macro-F1:** `0.8818` · **Balanced Accuracy (Macro Recall):** `0.8398` · **MCC:** `0.9974`
- **Per-class recall:** `allow` `0.9999`, `deny` `0.9956`, `drop` `1.0000`, `reset-both` `0.3636` (4/11 caught; 7/11 misclassified as `deny`).

### Stacking Ensemble Model (`stacking`)

To improve `reset-both` detection, `stacking` combines three class-weighted base learners—`RandomForestClassifier`, `HistGradientBoostingClassifier`, and a scaled `LogisticRegression` pipeline—under a `LogisticRegression(class_weight="balanced")` meta-learner trained strictly on 5-fold out-of-fold probabilities (`stack_method="predict_proba"`).

Best parameters (`results/stacking/best_params.json`, `RandomizedSearchCV`, `N_ITER = 4`):
- `clf__rf__n_estimators`: `100`, `clf__gb__learning_rate`: `0.05`, `clf__final_estimator__C`: `0.1`

Test performance (`results/stacking/metrics.json`):
- **CV Macro-F1 (mean ± std):** `0.7887 ± 0.0064`
- **Test Accuracy:** `0.9945` · **Macro-F1:** `0.8011` · **Balanced Accuracy (Macro Recall):** `0.9226` · **MCC:** `0.9892`
- **Per-class recall:** `allow` `0.9999`, `deny` `0.9633`, `drop` `1.0000`, **`reset-both` `0.7273`** (8/11 caught; 3/11 misclassified as `deny`).
- **Trade-off:** Stacking doubles `reset-both` recall relative to standalone `rf`, with the cost visible in the confusion matrix: 51 `deny` rows and 1 `allow` row flagged as `reset-both` (`reset-both` precision `0.1333`).

### Feature Importance (`rf`)

Evaluated on the test set (`results/feature_importance.csv`, `figures/feature_importance.png`) using Gini impurity importance (MDI) and permutation importance (`scoring="f1_macro"`, `n_repeats=10`, `random_state=42`):

| Rank | Feature | Permutation Importance Mean | Impurity Importance |
|:---:|---|:---:|:---:|
| 1 | `elapsed_time_sec` | 0.4094 | 0.1929 |
| 2 | `destination_port` | 0.3794 | 0.3668 |
| 3 | `bytes` | 0.0539 | 0.0859 |
| 4 | `bytes_sent` | 0.0539 | 0.0957 |
| 5 | `source_port` | 0.0475 | 0.1050 |

`elapsed_time_sec` and `destination_port` drive overall firewall classification because blocked connections (`deny`, `drop`, `reset-both`) typically terminate at `0` seconds while `allow` traffic stays open. However, because `deny` and `reset-both` share zero-second durations and high destination ports, models rely heavily on subtle `bytes` and `bytes_sent` differences—explaining why `reset-both` is most frequently confused with `deny`.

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

## Findings: Baseline and Where Models Fail

Sources: `results/logreg/metrics.json`, `results/comparison.csv`, `results/per_class_recall.csv`, `results/{rf,gb,logreg,stacking,balanced_ensemble}/metrics.json`, `results/feature_importance.csv`, `reports/error_analysis.md`

### Logistic Regression Baseline

The scaled Logistic Regression baseline is a simple linear reference. Its CV macro-F1 mean is `0.7380`, but its `reset-both` recall is `0.0000` on a test support of only 11, so it misses every `reset-both` example. The exact test metrics and confusion matrix are in `results/logreg/metrics.json`.

### Where the Models Fail

The table follows the CV ranking in `results/comparison.csv`; test results are reported, not used to choose the model. The false-negative and false-positive counts come from each model's confusion matrix.

| Model (CV rank) | CV macro-F1 | Macro recall | `reset-both` recall | `reset-both` to `deny` FN / support | `deny` to `reset-both` FP |
|---|---:|---:|---:|---:|---:|
| `rf` (1) | 0.8655 | 0.8398 | 0.3636 | 7 / 11 | 0 |
| `balanced_ensemble` (2) | 0.8583 | 0.8842 | 0.5455 | 5 / 11 | 6 |
| `gb` (3) | 0.8465 | 0.7942 | 0.1818 | 9 / 11 | 0 |
| `stacking` (4) | 0.7887 | 0.9226 | 0.7273 | 3 / 11 | 51 |
| `logreg` (5) | 0.7380 | 0.7363 | 0.0000 | 9 / 11 | 0 |

The standard models often confuse `reset-both` with `deny`. Stacking and the balanced ensemble reduce those misses, but the gain is not free: stacking's higher rare-class recall comes with more `deny` false positives than `rf`. The balanced ensemble makes a smaller recall gain with fewer `deny` false positives. `allow` precision stays high; the confusion matrix makes the cost visible as the increase in `deny` rows assigned to `reset-both`.

Feature comparisons for the CV-best model show overlap between missed `reset-both` rows and correctly classified `deny` rows, especially in elapsed-time and packet-count behavior. Byte-related features provide some separation but not a reliable boundary. This is consistent with the ranking in `results/feature_importance.csv`; it does not establish a causal explanation.

### Limitations

Only 11 `reset-both` rows are in the test set, so its recall is sensitive to a small number of cases. The figures in `reports/error_analysis.md` show row-normalized confusion rates together with raw counts. More representative `reset-both` examples would make evaluation more informative. Keep model selection on CV; do not use these test results to tune thresholds or choose a model.

## How to run

### On your machine

```bash
git clone https://github.com/ML-FP26/firewall-ml.git
cd firewall-ml
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
python -m src.data_fetch            # downloads data/raw/firewall.csv
python -m src.data               # cleans, deduplicates, and writes data/processed/
```

Verify the data contracts pass:

```bash
pytest tests -k "counts or data"    # counts.json + frozen split checks
```

Train and evaluate each model. Every run writes its files to `results/<model>/`.

```bash
python -m src.runner rf
python -m src.runner gb
python -m src.runner logreg
python -m src.runner stacking
python -m src.runner balanced_ensemble
```

Add `--use-saved-params` to skip the search and refit from the saved `best_params.json`. This is much faster.

Build the comparison table, ranked by cross-validated macro-F1:

```bash
python -m src.compare               # writes results/comparison.csv
```

The analysis files — `results/feature_importance.csv`, `results/imbalance_ablation.csv`, `results/per_class_recall.csv`, `results/misclassified_best.csv`, the confusion matrices — are committed under `results/` and `figures/`. The notebook reads them directly; `pytest tests -k analysis` checks their schemas.

### Check everything

```bash
pytest tests                        # all contract tests
pytest tests -k results             # one group: data, counts, protocol, metrics, results, comparison, analysis, slides
```

### Rebuild this README

```bash
python tools/merge_readme.py        # merges docs/readme/*.md into README.md
python tools/build_demo_deck.py     # rebuilds docs/slides/demo.pptx from results/
python tools/build_final_deck.py    # rebuilds the merged class deck, docs/slides/final.pptx
```

### On Google Colab

Open `notebooks/final_project.ipynb` and run all cells. The first cell clones this repository, installs `requirements.txt` and sets up the path, so no manual steps are needed. Set `RETRAIN_SEARCH = True` in the setup section only if you want the full search instead of the fast refit.

## Team and credits

### Who owned what

| Person | Slice | Main outputs |
|---|---|---|
| Muhamad Nafi' Mulyo | Captain | repo, `src/runner.py`, `src/compare.py`, tests, notebook, README, slide assembly |
| Bima Satriawan | A: data | `src/data.py`, data freeze, `results/counts.json`, leakage audit, data findings |
| Ahmad Zaki Fauzan Nabil | B: Random Forest and stacking | `src/models/rf.py`, `src/models/stacking.py`, feature importance, RF and stacking model cards, method slide |
| Muhammad Nazwar Fakhrurrozy | C: protocol, boosting and balanced ensemble | `src/protocol.py`, `src/models/gb.py`, `src/models/balanced_ensemble.py`, imbalance test, GB and balanced-ensemble model cards |
| Rayyan Binar Ramadhan | D: baseline and errors | `src/metrics.py`, `src/models/logreg.py`, error analysis, baseline model card |

Each person worked on their own branch and opened a pull request to `main`. The captain reviewed and merged. Work between people passes only through the files and functions defined in `docs/00-shared-contracts.md`.

### Lessons learned

- **Bima (A):** delete exact duplicates before splitting, and hash the frozen split so any later data change is detected instead of silently invalidating results.
- **Zaki (B):** Gini/impurity importance was visibly biased toward high-cardinality port numbers, so permutation importance on macro-F1 was needed to show that connection duration and destination port actually drive the decisions.
- **Nazwar (C):** class weighting makes the model recognise the rare class more often, but that does not automatically raise CV macro-F1 — imbalance handling has to be judged with CV score and per-class recall together.
- **Rayyan (D):** near-perfect accuracy can hide a model that misses the rare class almost every time; comparing macro-F1 against per-class recall made the baseline's limits obvious.
- **Nafi (captain):** a contract only exists if a test enforces it, and generated artifacts such as `results/comparison.csv` must be regenerated from `metrics.json` rather than hand-merged.

### How AI was used

Claude Code scaffolded the code and documents from the written specifications in `docs/prd/`. Each member reviewed, ran and can explain their own slice, and the tests in `tests/` check that every part meets its contract.

### References

- UCI Machine Learning Repository, *Internet Firewall Data* (id 542). DOI 10.24432/C5131M. CC BY 4.0.
- Pedregosa et al., *Scikit-learn: Machine Learning in Python*, Journal of Machine Learning Research 12, 2011.
