# PRD — B (Random Forest)

## Your slice in one paragraph
You own the Random Forest model, **Model Tambahan 1 (Stacking Ensemble focused on `reset-both`)**, the "which features matter" analysis, and the method slide with the pipeline flowchart. You plug into the shared runner, so you never write splitting, CV or metric code. You supply the model definitions and their search spaces, then you analyse what the trained forest and stacking ensemble rely on.

## Tasks

| ID | Task | Needs | Produces | Used by |
|---|---|---|---|---|
| B1 | Method slide card + flowchart (5 models) | decisions D1–D9 in `00` | `docs/slides/proposal/03-method.md`, `figures/flowchart.png` | N6 |
| B2 | Random Forest model | A2, C1, D1, N2 | `src/models/rf.py`, `results/rf/*`, `docs/model-cards/rf.md` | N3, D3, B3 |
| B3 | Top features | B2 | `results/feature_importance.csv`, `figures/feature_importance.png` | B5, N4 |
| B4 | README section | B2, B3, B7 | `docs/readme/03-method.md` | N5 |
| B5 | Influential-features demo card | B3 | `docs/slides/demo/03-influential-features.md` | N6 |
| B6 | Lesson line | your experience | `docs/lessons/b.md` | N6 |
| B7 | Stacking ensemble model (fokus `reset-both`) | A2, C1, D1, N2 | `src/models/stacking.py`, `results/stacking/*`, `docs/model-cards/stacking.md` | N3, D3, A3, C4 |

---

## B1 — Method slide card + flowchart

**Inputs:** the locked decisions D1–D9 in `00-shared-contracts.md`. No model results needed.

**Outputs**
- `docs/slides/proposal/03-method.md`: the **five models** (3 core: Random Forest, Gradient Boosting, Logistic Regression + **2 ensemble/stacking models focused on `reset-both`**: Stacking Classifier and Balanced Ensemble) with one line on why each, and the updated flowchart.
- `figures/flowchart.png`: raw table → remove duplicates → stratified 80/20 split → train: 5-fold CV tuning of each of the 5 models → refit → test scored once → metrics (Recall primary, Weighted-F1, Macro-F1, Confusion Matrix) → comparison → analysis (features, imbalance, errors). Draw it in any tool (draw.io, Mermaid exported to png).

**Guarantees:** the flowchart matches D4, D5 and D8 exactly (dedupe before split, CV on train only, test scored once, best model chosen by CV). The card names at least 3 models and says none are deep learning.

**Done when:** a person who has not read the PRDs can follow the flowchart, and `pytest tests -k slides` passes for this card.

---

## B2 — Random Forest model

**Inputs (you may rely on these, nothing else)**
- `from src.data import load_split` (A2), `from src.protocol import get_cv` (C1), `from src.metrics import evaluate` (D1), `python -m src.runner <name>` (N2).

**Outputs**
- `src/models/rf.py` per `00` §5.1: `NAME = "rf"`, `PARAM_GRID`, `SEARCH`, `N_ITER`, `build_model(**overrides)`.
- `results/rf/` produced by `python -m src.runner rf` (files listed in `00` §5.2).
- `docs/model-cards/rf.md` per `00` §6.5: what it is, why it fits this data, the search space, best params, CV and test numbers copied from `results/rf/metrics.json`, one honest weakness.

**Guarantees**
- `build_model()` returns an unfitted `Pipeline([("clf", RandomForestClassifier(random_state=42, n_jobs=-1))])`. No scaler (trees do not need one). Parameter names in `PARAM_GRID` use the prefix `clf__`.
- `class_weight` is accepted through `overrides`.
- Search space is declared as data in `PARAM_GRID`, not buried in code. Suggested starting space: `n_estimators` [200, 400], `max_depth` [None, 20, 40], `min_samples_leaf` [1, 2, 5], `max_features` ["sqrt", 0.5], `class_weight` [None, "balanced_subsample"]. With `SEARCH = "random"` and `N_ITER = 20` this stays cheap; adjust if you have a reason and write the reason in the model card.
- Nothing in your file reads the test set or the raw data.

**Done when**
- `python -m src.runner rf` finishes and `pytest tests -k "results"` passes for `rf`.
- The model card numbers match `results/rf/metrics.json`.
- You can say, without notes, what each hyperparameter you searched does.

**Not your problem:** how the data was split or cleaned, how CV folds are made, how metrics are computed.

**Stop and ask Nafi if** the runner cannot run your model (error inside `runner.py`), or search time is unreasonable on your machine.

---

## B3 — Top features

**Inputs:** `get_fitted_model("rf")` (N2) and `load_split()` (A2).

**Outputs:** `results/feature_importance.csv` per `00` §6.2 (`feature, impurity_importance, perm_importance_mean, perm_importance_std`) and `figures/feature_importance.png`.

**Guarantees**
- `impurity_importance` comes from the fitted forest; `perm_importance_mean/std` from permutation importance on the **test** set with `scoring="f1_macro"`, `n_repeats=10`, `random_state=42`.
- Sorted by `perm_importance_mean`, descending. The plot shows both measures so disagreement is visible.
- This is analysis only; nothing here feeds back into model selection.

**Done when:** `pytest tests -k analysis` passes; the figure labels every feature by its clean name; you can explain why the two importance measures might disagree.

**Not your problem:** whether other models agree with RF (D3 looks at errors, not at features).

---

## B4 — README section
`docs/readme/03-method.md`: pipeline overview (reuse the updated 5-model flowchart), the shared protocol in two sentences (D4, D5), the RF card, the **Stacking model card summary (`B7`)**, the feature-importance result, and why **Recall** & **Weighted-F1** matter for tree/ensemble models. Numbers copied from `results/`.

## B5 — Influential-features demo card
**Inputs:** `results/feature_importance.csv`. Also read `reports/error_analysis.md` (D3 output) so your story and D's story agree; you consume it, you do not edit it.
**Output:** `docs/slides/demo/03-influential-features.md` in slide-card format: the top few features, one sentence on *why* they plausibly matter for a firewall decision (specifically highlighting which features separate or confuse `reset-both` vs `deny`), one caveat.
**Done when:** every number on the card is in `feature_importance.csv`.

## B6 — Lesson line
`docs/lessons/b.md`: one honest lesson, 2–3 sentences.

---

## B7 — Stacking ensemble model (Model Tambahan 1 — fokus `reset-both`)

**Inputs (rely on these only):** `load_split()` (A2), `get_cv()` and `SCORING` (C1), `evaluate()` (D1), `python -m src.runner stacking` (N2).

**Outputs**
- `src/models/stacking.py` per `00` §5.1: `NAME = "stacking"`, `PARAM_GRID`, `SEARCH`, `N_ITER`, `build_model(**overrides)`.
- `results/stacking/` produced by `python -m src.runner stacking`.
- `docs/model-cards/stacking.md` per `00` §6.5, explicitly reporting **Recall** per class (especially `recall_reset-both`), **Weighted-F1**, and the **Confusion Matrix** (especially `reset-both` vs `deny` cells).

**Guarantees**
- `build_model(**overrides)` returns an unfitted `Pipeline([("clf", StackingClassifier(estimators=[...], final_estimator=LogisticRegression(class_weight="balanced", max_iter=2000, random_state=42), cv=5, stack_method="predict_proba", n_jobs=-1))])`. Base estimators should combine diverse learners (e.g. class-weighted `RandomForestClassifier`, `HistGradientBoostingClassifier`, and scaled `LogisticRegression` pipeline) so out-of-fold probabilities help surface `reset-both`.
- Internal `cv=5` inside `StackingClassifier` fits out-of-fold predictions strictly on each training fold (zero test leakage).
- Tuning targets `reset-both` sensitivity without collapsing majority precision; compare `recall_reset-both`, `weighted_f1`, and `confusion_matrix` against single models in the model card.
- Note what to emphasize: why combining tree boundaries + linear probability calibration in stacking helps capture rare `reset-both` patterns.

**Done when:** `python -m src.runner stacking` finishes; `pytest tests -k results` passes for `stacking`; `docs/model-cards/stacking.md` matches `results/stacking/metrics.json` including Confusion Matrix, Recall, and Weighted-F1.

**Not your problem:** splitting, metrics code, the second ensemble model (`C7`).

---

## Know this first

### Concepts
- **Decision tree:** a flowchart of yes/no questions on the features ("is destination port < 1024?") that ends in a predicted class. Easy to read, but one tree overfits.
- **Random forest:** many trees, each trained on a random sample of the rows and a random subset of the features at each split, then they vote. Averaging many different trees reduces overfitting. This is called **bagging**.
- **Why no scaling:** trees split on thresholds, so the units of a feature do not matter.
- **Key hyperparameters:** `n_estimators` (number of trees), `max_depth` (how deep each tree can grow), `min_samples_leaf` (smallest allowed leaf, a smoothness knob), `max_features` (how many features each split may consider), `class_weight` (how much to care about rare classes).
- **Impurity importance:** how much each feature reduced "mixedness" across the forest. Fast, but it can favour features with many distinct values.
- **Permutation importance:** shuffle one feature on the test set and see how much the score drops. Slower but measures the real effect on predictions.
- **Correlated features:** if two features carry the same information, importance can be split between them, so each looks less important than it really is.

### Likely questions
- **Q: Why a random forest for this data?** A: Mixed-scale numeric columns, no scaling needed, strong default performance, and it handles non-linear rules such as "this port range plus this size means block".
- **Q: Why do the two importance measures differ?** A: Impurity importance is computed from training splits and can favour high-cardinality features; permutation importance measures damage to test predictions. Disagreement is a signal to trust permutation more.
- **Q: Which feature matters most and why?** A: Read from `feature_importance.csv`; relate it to the firewall's policy (ports identify services, so port-based rules are plausible).
- **Q: How did you tune it without touching the test set?** A: 5-fold stratified CV on the train file, scored with macro-F1; the test set is scored once after the final refit.
- **Q: What is `max_features` for?** A: It forces trees to look at different features, which decorrelates them and makes the averaged forest stronger.

### Explain it without notes
1. How does a random forest make a prediction, and why is it better than one tree?
2. Which hyperparameters did you search and what does each do?
3. What is the difference between impurity importance and permutation importance, and which do you trust more?
4. Why does `StackingClassifier` use internal `cv=5` out-of-fold predictions, and how does it help `reset-both` recall?

---

## PRD Changelog (Dokumentasi Perubahan)

| Tanggal | Bagian yang Berubah | Detail Perubahan | Alasan |
|---|---|---|---|
| 2026-12-05 | `Summary`, `Tasks`, `B1`, `B4`, `B5`, `B7`, `Explain it without notes` | 1. Menambahkan task baru **B7 (`src/models/stacking.py`)** sebagai **Model Tambahan 1 (Stacking Ensemble fokus `reset-both`)** beserta `docs/model-cards/stacking.md` yang wajib mencantumkan **Recall**, **Weighted-F1**, dan **Confusion Matrix**.<br>2. Memperbarui **B1** (`03-method.md` & `flowchart.png`) agar mencakup 5 model dan fokus metrik Recall/Weighted-F1/Confusion Matrix.<br>3. Memperbarui **B4** & **B5** agar menyoroti fitur yang memengaruhi pemisahan `reset-both` vs `deny` serta ringkasan stacking. | Pembagian adil 5 keputusan baru ML (1 model tambahan untuk B, pelaporan confusion matrix/recall/weighted-F1, dan narasi fitur untuk `reset-both`). |
