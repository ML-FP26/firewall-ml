# PRD — C (CV protocol, Gradient Boosting)

## Your slice in one paragraph
You own three things: the evaluation protocol everyone shares (the CV object and scoring), the Gradient Boosting model with its imbalance test, and **Model Tambahan 2 (Balanced Ensemble focused on `reset-both`)**. The protocol is a **shared contract**: B, D and the runner all import it, so it has to be finished and exact before models run. After that, you analyse whether handling the imbalance actually helps `reset-both` recall without hurting the majority classes, and you write the "best model and why" slide emphasizing Recall and Confusion Matrix findings across all 5 models.

## Tasks

| ID | Task | Needs | Produces | Used by |
|---|---|---|---|---|
| C1 | Test setup: CV protocol + slide card (Recall & Confusion Matrix focus) | decisions D1–D9 | `src/protocol.py`, `docs/slides/proposal/04-test-scenario.md` | N2, B2, B7, C2, C7, D2 |
| C2 | Gradient Boosting model | A2, C1, D1, N2 | `src/models/gb.py`, `results/gb/*`, `docs/model-cards/gb.md` | N3, B-/D-analysis, C3 |
| C3 | Imbalance test | C2 | `results/imbalance_ablation.csv`, `figures/imbalance_ablation.png` | C4, C5 |
| C4 | README section (5 models, Recall & Confusion Matrix) | N3, C2, C3, C7 | `docs/readme/04-results.md` | N5 |
| C5 | Best-model demo card | N3, C3, C7 | `docs/slides/demo/02-best-model.md` | N6 |
| C6 | Lesson line | your experience | `docs/lessons/c.md` | N6 |
| C7 | Balanced ensemble model (fokus `reset-both`) | A2, C1, D1, N2 | `src/models/balanced_ensemble.py`, `results/balanced_ensemble/*`, `docs/model-cards/balanced_ensemble.md` | N3, D3, A3, C4, C5 |

---

## C1 — Test setup (shared contract)

**Inputs:** locked decisions D4 (split), D5 (CV), D8 (best-model rule) in `00`.

**Outputs**
- `src/protocol.py` exactly per `00` §4.1: `N_SPLITS = 5`, `SCORING = "f1_macro"`, `get_cv()`, `check_cv_feasible(y_train)`.
- `docs/slides/proposal/04-test-scenario.md`: the test scenario in slide-card format: dedupe, then stratified 80/20 split with a fixed seed, 5-fold stratified CV on train for tuning, the test set scored once, and how **Recall** (most important evaluation metric, especially `reset-both`), **Macro-F1**, and the **Confusion Matrix** are tracked without touching the test set for tuning.

**Guarantees**
- `get_cv()` returns `StratifiedKFold(n_splits=5, shuffle=True, random_state=42)`. A new object each call, identical behaviour every call.
- `check_cv_feasible()` raises `ValueError("class <X> has <k> < 5 train samples")` when any class has fewer than `N_SPLITS` training rows, and does nothing otherwise.
- The file imports nothing from other `src/` modules, so it can never create an import cycle.

**Done when:** `pytest tests -k protocol` passes; the slide card explains in plain words how the test set is protected from tuning.

**This is a blocker task:** B2, C2, D2 and the runner cannot run until it exists, so finish it before anything else of yours.

**Not your problem:** how the data was split (A2) or what is scored (D1).

---

## C2 — Gradient Boosting model

**Inputs (rely on these only):** `load_split()` (A2), `get_cv()` and `SCORING` (your own C1), `evaluate()` (D1), `python -m src.runner <name>` (N2).

**Outputs**
- `src/models/gb.py` per `00` §5.1: `NAME = "gb"`, `PARAM_GRID`, `SEARCH`, `N_ITER`, `build_model(**overrides)`.
- `results/gb/` from `python -m src.runner gb`.
- `docs/model-cards/gb.md` per `00` §6.5.

**Guarantees**
- `build_model(class_weight=None, **overrides)` returns an unfitted `Pipeline([("clf", HistGradientBoostingClassifier(random_state=42, class_weight=class_weight))])`. `HistGradientBoostingClassifier` is used because the classic `GradientBoostingClassifier` is far slower on tens of thousands of rows. Prefix in `PARAM_GRID`: `clf__`. `class_weight` support needs scikit-learn 1.2 or newer; `requirements.txt` pins `>=1.3`.
- Suggested starting space: `learning_rate` [0.03, 0.1, 0.2], `max_iter` [200, 400], `max_leaf_nodes` [15, 31, 63], `min_samples_leaf` [20, 50], `l2_regularization` [0, 1]. `SEARCH = "random"`, `N_ITER = 20`. Adjust with a written reason in the model card.
- Built-in early stopping, if enabled, uses a validation slice carved from the *training fold*; it never sees test data.

**Done when:** `python -m src.runner gb` finishes; `pytest tests -k results` passes for `gb`; model card numbers equal `results/gb/metrics.json`; you can explain boosting versus bagging without notes.

**Not your problem:** splitting, metrics code, other models.

---

## C3 — Imbalance test

**Inputs:** `build_model` from `src/models/gb.py`, `load_split()`, `get_cv()`, `evaluate()`, and the best params in `results/gb/best_params.json`.

**Outputs:** `results/imbalance_ablation.csv` per `00` §6.3 and `figures/imbalance_ablation.png`.

**Guarantees**
- Variants: `none` and `class_weight_balanced` (required); `smote_in_cv` (optional). If you do SMOTE, it must be a step inside an `imblearn` Pipeline so it is fit on training folds only. Oversampling before CV is a leak and counts as a FAIL in A3's audit.
- Same `get_cv()`, same `evaluate()`, same best params for every variant. The *only* thing that changes is the imbalance handling.
- `recall_<label>` columns for every label, so the effect on the rare class is visible.
- The conclusion is drawn from `cv_macro_f1_mean` and per-class recall. Test numbers are shown but are not used to pick the winner.

**Done when:** `pytest tests -k analysis` passes; the figure shows per-class recall by variant; you can say whether weighting helped the rare class and what it cost the others.

---

## C4 — README section
`docs/readme/04-results.md`: the comparison table for all **5 models** (copy from `results/comparison.csv`), the best model and why (highlighting **Recall** and **Confusion Matrix** trade-offs), the GB card, the **Balanced Ensemble card (`C7`)** summary, and the imbalance result. Numbers from `results/` only.

## C5 — Best-model demo card

**Inputs:** `results/comparison.csv`, `results/imbalance_ablation.csv`, `results/balanced_ensemble/metrics.json`.
**Output:** `docs/slides/demo/02-best-model.md`.
**Guarantees**
- Compares all **5 models** (`rf`, `gb`, `logreg`, `stacking`, `balanced_ensemble`), anchored on CV score (never picking by test score).
- If the top two models differ by less than the CV standard deviation, the card says they are **statistically tied** and states the tie-break reason explicitly (prioritising **Recall on `reset-both`**, training speed, or simplicity). It does not pretend there is a clear winner.
- Explicitly covers **"Apa yang mau ditekankan?"**: why **Recall** (`recall_reset-both` & macro recall) is the most important metric for firewall security, how the **Confusion Matrix** shows `reset-both` → `deny` errors and the `deny` false-positive cost, and whether the 2 new ensemble/stacking models succeeded in lifting `reset-both` recall without collapsing majority-class performance.
**Done when:** every number on the card is in a CSV/JSON and the tie rule has been checked explicitly.

## C6 — Lesson line
`docs/lessons/c.md`: one honest lesson, 2–3 sentences.

---

## C7 — Balanced ensemble model (Model Tambahan 2 — fokus `reset-both`)

**Inputs (rely on these only):** `load_split()` (A2), `get_cv()` and `SCORING` (C1), `evaluate()` (D1), `python -m src.runner balanced_ensemble` (N2).

**Outputs**
- `src/models/balanced_ensemble.py` per `00` §5.1: `NAME = "balanced_ensemble"`, `PARAM_GRID`, `SEARCH`, `N_ITER`, `build_model(**overrides)`.
- `results/balanced_ensemble/` from `python -m src.runner balanced_ensemble`.
- `docs/model-cards/balanced_ensemble.md` per `00` §6.5, explicitly reporting **Recall** per class (especially `recall_reset-both`) and the **Confusion Matrix** (especially `reset-both` vs `deny` cells).

**Guarantees**
- `build_model(**overrides)` returns an unfitted `Pipeline` implementing an imbalance-focused ensemble designed to capture `reset-both` — for example a soft `VotingClassifier` combining class-weighted `HistGradientBoostingClassifier(class_weight="balanced")`, `BalancedRandomForestClassifier` / `BalancedBaggingClassifier` (from `imblearn.ensemble`), and/or `EasyEnsembleClassifier` / SMOTE-inside-pipeline base learner (`random_state=42` everywhere).
- All resampling / class weighting happens **strictly inside the Pipeline** (never before CV), so it passes A3's leakage audit.
- Evaluates the exact trade-off in the model card: how much `recall_reset-both` improves vs any cost to `deny` recall or false positives in the confusion matrix.

**Done when:** `python -m src.runner balanced_ensemble` finishes; `pytest tests -k results` passes for `balanced_ensemble`; model card numbers match `results/balanced_ensemble/metrics.json` including Confusion Matrix and Recall.

**Not your problem:** splitting, metrics code, the stacking model (`B7`).

---

## Know this first

### Concepts
- **Train, validation, test:** train fits the model; validation (here, the CV folds inside train) chooses settings; test is touched once at the end to report an honest score.
- **Cross-validation:** split train into 5 parts; train on 4, score on the 1 left out; rotate so every part is scored once; average. It gives a stable estimate without spending the test set.
- **Stratified:** every fold keeps the class proportions, so the rare class appears in every fold.
- **Why shuffle with a fixed seed:** shuffling removes ordering effects; the fixed seed makes it repeatable.
- **Why macro-F1 for tuning:** it weights every class equally, so a model that ignores the rare class cannot win.
- **Boosting vs bagging:** bagging (random forest) trains many trees independently and averages; boosting trains trees one after another, each correcting the errors of the ones before. Boosting can reach higher accuracy but is easier to overfit and has more knobs.
- **Key boosting knobs:** `learning_rate` (step size), `max_iter` (number of trees, trade off against the learning rate), `max_leaf_nodes` and `min_samples_leaf` (tree complexity), `l2_regularization` (penalises extreme leaf values).
- **Class weights:** tell the model that mistakes on the rare class cost more. It usually raises rare-class recall and can lower precision.
- **Oversampling (SMOTE):** invent extra rare-class rows. It must happen inside each training fold; doing it before CV puts near-copies of test rows in training.

### Likely questions
- **Q: How did you stop yourself from tuning on the test set?** A: All tuning uses 5-fold stratified CV on the train file; the test file is scored once per model after the final refit, and the best model is picked by CV score.
- **Q: Why 5 folds?** A: A common balance between a reliable estimate and compute cost; with a rare class, more folds than the class count would be impossible, which `check_cv_feasible()` guards against.
- **Q: Random forest versus gradient boosting?** A: Forest averages independent trees to cut variance; boosting builds trees sequentially to cut bias. Which one wins here is an empirical question answered by CV.
- **Q: Did class weighting help?** A: Read it from `imbalance_ablation.csv`: compare rare-class recall and macro-F1 across variants, and mention any cost to other classes.
- **Q: Why is the best model not just the one with the highest test score?** A: Choosing by test score uses the test set to make a decision, so it stops being an honest estimate.

### Explain it without notes
1. What does `get_cv()` return and why does every model use the same one?
2. How does gradient boosting differ from a random forest?
3. What would go wrong if SMOTE were applied before cross-validation?
4. How does `balanced_ensemble` trade off `recall_reset-both` against `deny` recall and false positives in the confusion matrix?

---

## PRD Changelog (Dokumentasi Perubahan)

| Tanggal | Bagian yang Berubah | Detail Perubahan | Alasan |
|---|---|---|---|
| 2026-12-05 | `Summary`, `Tasks`, `C1`, `C4`, `C5`, `C7`, `Explain it without notes` | 1. Menambahkan task baru **C7 (`src/models/balanced_ensemble.py`)** sebagai **Model Tambahan 2 (Balanced/Cost-Sensitive Ensemble fokus `reset-both`)** beserta `docs/model-cards/balanced_ensemble.md` yang mencantumkan **Recall**, **Weighted-F1**, dan **Confusion Matrix**.<br>2. Memperbarui **C1** (`04-test-scenario.md`) untuk menegaskan tracking **Recall** & **Weighted-F1**.<br>3. Memperbarui **C4** (`04-results.md`) & **C5** (`02-best-model.md`) untuk membandingkan **5 model**, menonjolkan **Recall** sebagai fokus evaluasi utama, **Weighted-F1**, **Confusion Matrix**, dan poin penekanan ("Apa yang mau ditekankan"). | Pembagian adil 5 keputusan baru ML (1 model tambahan untuk C, fokus evaluasi Recall + Weighted-F1 + Confusion Matrix, dan narasi kesimpulan/penekanan di demo & README). |
