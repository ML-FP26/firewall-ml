# Ensemble Imbalance Handling — AI/Developer Handoff

Purpose: explain how the two ensemble models handle the rare `reset-both` class, so an AI agent or new contributor does not assume the mechanisms are identical.

Read this after:
1. `CLAUDE.md`
2. `docs/00-shared-contracts.md`
3. `docs/prd/PRD-B-forest.md` (B7 stacking) and `docs/prd/PRD-C-boosting.md` (C7 balanced ensemble)
4. This file

---

## 1. Short answer

They are **not the same**.

- `stacking` uses **class weighting** on all learners, with different weight variants.
- `balanced_ensemble` uses **two weighting variants plus data-level undersampling**, and it has **no Logistic Regression**.

---

## 2. `stacking` — `src/models/stacking.py`

| Component | Imbalance handling |
|---|---|
| Base `RandomForestClassifier` | `class_weight="balanced_subsample"` |
| Base `HistGradientBoostingClassifier` | `class_weight="balanced"` |
| Base `LogisticRegression` | `class_weight="balanced"` (inside a `StandardScaler` pipeline) |
| Meta-learner `LogisticRegression` | `class_weight="balanced"` |
| Meta-features | `StackingClassifier(cv=5, stack_method="predict_proba")` |

Key properties:
- All base learners and the meta-learner are **cost-sensitive**; no resampling.
- `cv=5` inside `StackingClassifier` produces out-of-fold meta-features **inside each outer training fold**; no test leakage.
- The outer runner still tunes with `get_cv()` on train and scores test once.

Weight semantics:
- `balanced`: weights are computed from class frequencies in the whole training fold.
- `balanced_subsample`: weights are recomputed on each bootstrap sample, so they vary per tree.

---

## 3. `balanced_ensemble` — `src/models/balanced_ensemble.py`

| Component | Imbalance handling |
|---|---|
| `HistGradientBoostingClassifier` | `class_weight="balanced"` |
| `BalancedRandomForestClassifier` (`imblearn`) | **Undersamples majority classes in each bootstrap tree**; `class_weight` is not used here |
| `ExtraTreesClassifier` | `class_weight="balanced_subsample"` |
| `VotingClassifier` | `voting="soft"`, `weights=[1, 1, 1]` |
| Logistic Regression | **Not part of this ensemble** |

Key properties:
- Three different mechanisms: loss weighting (HGB), data undersampling (BRF), per-tree sample weighting (ET).
- Soft voting averages predicted probabilities; it does not refit the members.
- All resampling and weighting happen inside the `Pipeline`, so each CV fold fits them on training data only.
- No component ablation exists: do not claim which member caused the gain.

---

## 4. Why the difference matters

- `RandomForestClassifier(class_weight="balanced_subsample")` in `stacking` is **not** the same as `BalancedRandomForestClassifier` in `balanced_ensemble`.
- `LogReg` is only in `stacking`; `ET` is only in `balanced_ensemble`.
- Only HGB uses exactly the same treatment in both models: `class_weight="balanced"`.
- Therefore the two ensembles are not a controlled A/B test of one balancing method. They are different model designs.

---

## 5. Evaluation context

- Model selection is **CV macro-F1 mean** on train, never test.
- Test is scored once per model.
- Reporting focus: **recall per class**, especially `recall_reset-both`, plus the **confusion matrix**.
- Weighted-F1 was removed in contract v1.5; do not reintroduce it as a reported metric.
- `reset-both` test support is only 11 rows; treat recall differences of 1–2 rows cautiously.

---

## 6. If you change these models

Rules:
1. Keep all balancing/resampling **inside the Pipeline** or estimator `fit`, never before CV.
2. Preserve `random_state=42` everywhere it is accepted.
3. Do not tune or choose based on test scores.
4. Keep search parameters reachable through the `clf__...` prefix in `PARAM_GRID`.
5. After a change, run:
   ```bash
   python -m src.runner stacking --use-saved-params
   python -m src.runner balanced_ensemble --use-saved-params
   python -m src.compare
   pytest tests -q
   ```
6. Update `docs/model-cards/stacking.md` / `docs/model-cards/balanced_ensemble.md` from `results/*/metrics.json`; do not retype numbers.

---

## 7. Where to verify

| Question | File |
|---|---|
| What does stacking instantiate? | `src/models/stacking.py` |
| What does balanced ensemble instantiate? | `src/models/balanced_ensemble.py` |
| What were the chosen parameters? | `results/stacking/best_params.json`, `results/balanced_ensemble/best_params.json` |
| What are the scores? | `results/stacking/metrics.json`, `results/balanced_ensemble/metrics.json` |
| What is the ranking? | `results/comparison.csv` |
| What is the narrative? | `docs/model-cards/stacking.md`, `docs/model-cards/balanced_ensemble.md` |
