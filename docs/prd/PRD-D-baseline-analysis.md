# PRD — D (metrics, baseline, error analysis)

## Your slice in one paragraph
You own how everything is scored (`evaluate()`), the simple baseline model, and the error analysis: the "where models fail" story that carries a big share of the analysis grade. Your modeling load is the lightest, so you carry the hardest thinking: why does a model get a class wrong, and what does the data say about it?

## Tasks

| ID | Task | Needs | Produces | Used by |
|---|---|---|---|---|
| D1 | Eval metrics + metrics slide card (Recall & Weighted-F1 focus) | decisions D1–D9 | `src/metrics.py`, `docs/slides/proposal/05-metrics.md` | N2, B2, B7, C2, C7, D2 and every result |
| D2 | LogReg baseline | A2, C1, D1, N2 | `src/models/logreg.py`, `results/logreg/*`, `docs/model-cards/logreg.md` | N3, D3 |
| D3 | Error analysis & Confusion Matrices (all 5 models) | B2, B7, C2, C7, D2, N3 | `results/per_class_recall.csv`, `results/misclassified_best.csv`, `figures/confusion_*.png`, `reports/error_analysis.md` | D4, D5, B5 |
| D4 | README section (`05-findings.md`) | D2, D3 | `docs/readme/05-findings.md` | N5 |
| D5 | Where-models-fail demo card (Confusion Matrix & Recall) | D3 | `docs/slides/demo/04-where-models-fail.md` | N6 |
| D6 | Lesson line | your experience | `docs/lessons/d.md` | N6 |

---

## D1 — Eval metrics (shared contract)

**Inputs:** locked decision D6 in `00`.

**Outputs**
- `src/metrics.py` exactly per `00` §4.2: `evaluate(y_true, y_pred, labels) -> dict` and `save_metrics(d, path)`.
- `docs/slides/proposal/05-metrics.md`: which metrics, why **Recall** (especially `recall_reset-both` & macro recall) is the most important evaluation metric for firewall risk, how **Weighted-F1** reflects real traffic proportions alongside Macro-F1, and why the **Confusion Matrix** is essential, in slide-card format.

**Guarantees**
- `evaluate()` returns exactly the `"test"` block of `metrics.json` (`00` §5.2): `accuracy, macro_f1, weighted_f1, balanced_accuracy, mcc, per_class{precision,recall,f1,support}, confusion_matrix`.
- Pure function: no file IO, no printing, no global state.
- `labels` fixes the order of `per_class` keys and the confusion-matrix rows and columns, even if a class never appears in `y_pred`. Missing predictions give `0` (not a crash, not NaN): use `zero_division=0`.
- The confusion matrix is a plain list of lists of ints (JSON-safe).

**Done when:** `pytest tests -k metrics` passes, including a case where one class is never predicted; the card explains accuracy versus macro-F1 in one example.

**This is a blocker task:** the runner and every model need it.

**Not your problem:** where predictions come from.

---

## D2 — LogReg baseline

**Inputs (rely on these only):** `load_split()` (A2), `get_cv()` (C1), your `evaluate()` (D1), `python -m src.runner <name>` (N2).

**Outputs**
- `src/models/logreg.py` per `00` §5.1: `NAME = "logreg"`, `PARAM_GRID`, `SEARCH`, `build_model(**overrides)`.
- `results/logreg/` from `python -m src.runner logreg`.
- `docs/model-cards/logreg.md`.

**Guarantees**
- `build_model()` returns an unfitted `Pipeline` whose steps are, in order: a scaler (`StandardScaler`), then `LogisticRegression(max_iter=2000, random_state=42)` named `clf`. Scaling is inside the pipeline, so it is fit on training folds only.
- Optionally add a `log1p` transform of the byte, packet and time columns **inside** the pipeline (they are heavily skewed) and say so in the model card. It is your modeling choice, allowed by the contract.
- Suggested space: `clf__C` [0.01, 0.1, 1, 10], `clf__class_weight` [None, "balanced"].
- Optional extra: a `knn` module with the same contract; it appears in the comparison automatically. Not required.

**Done when:** `python -m src.runner logreg` finishes; `pytest tests -k results` passes for `logreg`; the card states one honest limitation of a linear model on this data.

**Not your problem:** splitting, CV construction, the other models.

---

## D3 — Error analysis

**Inputs**
- `results/*/preds.csv` and `results/*/metrics.json` for every model.
- `results/comparison.csv` (N3), only to know which model ranks first.
- `load_split()` for the feature values of the misclassified rows.

**Outputs** (schemas in `00` §6.4)
- `results/per_class_recall.csv` (`model, label, precision, recall, f1, support`).
- `results/misclassified_best.csv` (`row_id, y_true, y_pred, <FEATURES...>`) for the CV-best model.
- `figures/confusion_<model>.png`, one per model across **all 5 models** (`rf`, `gb`, `logreg`, `stacking`, `balanced_ensemble`), row-normalised (plus raw counts annotated), with clean axis labels.
- `reports/error_analysis.md`.

**Guarantees**
- The report answers three questions, each with evidence from a file in `results/`:
  1. **Which class do the models get wrong, and how badly?** (per-class **Recall** and **Confusion Matrix** across all 5 models — explicitly comparing whether `stacking` and `balanced_ensemble` reduce `reset-both` → `deny` false negatives compared to `rf`, `gb`, `logreg`)
  2. **Why?** Compare feature distributions of the misclassified rows with correctly classified rows of the true class and of the predicted class. Say what looks different (or that nothing does, which is a finding too).
  3. **What is the metric trade-off and what would help?** Contrast **Recall** improvements on `reset-both` against **Weighted-F1** and majority-class precision, plus one or two concrete suggestions.
- Includes how many test rows each class has, so nobody over-reads a rate based on a handful of rows.
- No number is typed by hand; every figure comes from the files above.
- Nothing here feeds back into model selection.

**Done when:** `pytest tests -k analysis` passes; B and C can read the report and agree with it (B's feature story must not contradict yours); you can explain every confusion-matrix cell you show.

---

## D4 — README section
`docs/readme/05-findings.md`: the baseline card, where the models fail (all 5 models), **Confusion Matrix** & **Recall** before/after the 2 new ensemble/stacking models, **Weighted-F1** stability vs rare-class recall, and honest limitations. Numbers from `results/`.

## D5 — Where-models-fail demo card
**Input:** `reports/error_analysis.md` and the confusion figures for all 5 models.
**Output:** `docs/slides/demo/04-where-models-fail.md` in slide-card format: side-by-side **Confusion Matrix** insight (standard models vs `stacking`/`balanced_ensemble` on `reset-both`), the failing class with its test support, why **Recall** is the key metric here, impact on **Weighted-F1**, and **"Apa yang mau ditekankan"** in the final presentation.

## D6 — Lesson line
`docs/lessons/d.md`: one honest lesson, 2–3 sentences.

---

## Know this first

### Concepts
- **Accuracy:** share of predictions that are right. Misleading when one class dominates: a model that always says the most common class scores high and is useless for the rare class.
- **Precision (for a class):** of the rows the model *called* that class, how many really were. High precision means few false alarms.
- **Recall (for a class):** of the rows that *truly are* that class, how many the model found. High recall means few misses.
- **F1:** the harmonic mean of precision and recall, so it is only high when both are.
- **Macro-F1:** the average of the per-class F1 scores, each class counted equally. This is our primary metric because it punishes ignoring the rare class.
- **Weighted-F1:** like macro, but weighted by class size, so large classes dominate.
- **Balanced accuracy:** the average of per-class recall.
- **MCC (Matthews correlation coefficient):** a single number from the whole confusion matrix that stays honest under imbalance; 1 is perfect, 0 is no better than chance.
- **Confusion matrix:** rows are the true class, columns the predicted class; the diagonal is correct, everything else is a specific kind of mistake.
- **Logistic regression:** a linear model that turns a weighted sum of the features into class probabilities. Fast and easy to interpret, but it can only draw straight boundaries, and it needs scaled inputs.
- **Why scaling matters for it:** features on huge scales (bytes) would dominate features on small scales (ports) in the weighted sum.
- **Why a baseline:** it sets a floor. If the fancy models barely beat it, the extra complexity is not earning its keep.

### Likely questions
- **Q: Why not just report accuracy?** A: Because one class is far rarer than the others; a model can score high accuracy while never predicting it. Macro-F1 and per-class recall expose that.
- **Q: What is macro-F1?** A: The average of the F1 for each class with every class counted equally, so the rare class matters as much as the common one.
- **Q: Which class do the models fail on and why?** A: Read it from `reports/error_analysis.md`; give the class, its test support, and the evidence you found.
- **Q: What does the confusion matrix show?** A: Walk through one row: what the true class was and where the model put those rows.
- **Q: Why is logistic regression the baseline?** A: It is simple, fast and linear, so it tells us how much the non-linear models actually add.

### Explain it without notes
1. Give an example where accuracy is high but the model is bad, using our data.
2. Read one row of the confusion matrix out loud.
3. What are precision and recall, and when would you prefer one over the other for a firewall?
4. Why is **Recall** the most important metric for `reset-both`, and how do **Weighted-F1** and **Confusion Matrix** complement it?

---

## PRD Changelog (Dokumentasi Perubahan)

| Tanggal | Bagian yang Berubah | Detail Perubahan | Alasan |
|---|---|---|---|
| 2026-12-05 | `Tasks`, `D1`, `D3`, `D4`, `D5`, `Explain it without notes` | 1. **D1 (`05-metrics.md`):** Menetapkan **Recall** sebagai fokus evaluasi paling penting (risiko missed detection `reset-both`), mendampingi **Weighted-F1** (kinerja sesuai proporsi traffic) & **Confusion Matrix**.<br>2. **D3 (`error_analysis.md` & `confusion_*.png`):** Diperluas ke **5 model** (`rf`, `gb`, `logreg`, `stacking`, `balanced_ensemble`), membandingkan Confusion Matrix sebelum & sesudah 2 model baru fokus `reset-both`.<br>3. **D4 & D5:** Menambahkan hasil trade-off Recall vs Weighted-F1, bukti Confusion Matrix, dan poin penekanan ("Apa yang mau ditekankan"). | Pembagian adil 5 keputusan baru ML (evaluasi Recall terpenting, Weighted-F1, Confusion Matrix untuk 5 model, dan narasi temuan error). |
