# Leakage audit

Owner: A (Bima Satriawan)

Audit scope: the frozen split, shared runner and comparison, model pipelines, and the five-model outputs required by PRD-A. A `FAIL` caused by missing evidence means the property could not be verified from tracked code; it is not, by itself, proof that test data was used.

| Check | Verdict | Evidence |
|---|---|---|
| 1. No test row is identical to a train row. | PASS | SHA-256 hashes of all rows: 45,736 train rows, 11,434 test rows, 0 shared hashes. |
| 2. Dedupe precedes the split. | PASS | `freeze.json`: `n_rows_after_dedupe=57,170`; train + test = 45,736 + 11,434 = 57,170. `src/data.py` documents and implements `drop_duplicates()` before `train_test_split()` (`src/data.py:170-195`). |
| 3. Runner fits/searches on train and predicts test once per model. | PASS | Search and refit receive only `X_train, y_train` (`src/runner.py:77-92`); the sole hard-label prediction is `model.predict(X_test)` (`src/runner.py:138`). `predict_proba(X_test)` is also called when writing the required probability columns in `preds.csv` (`src/runner.py:95-102`); neither test inference call selects parameters. |
| 4. Logistic-regression scaling is inside its pipeline; no KNN model is present. | PASS | `StandardScaler()` and `LogisticRegression` are pipeline steps (`src/models/logreg.py:24-33`). The five model modules are `rf`, `gb`, `logreg`, `stacking`, and `balanced_ensemble`; there is no `knn.py`. |
| 5. Comparison ranking uses CV, not test scores. | PASS | `build_comparison()` sorts on `cv_macro_f1_mean` descending and then assigns `rank_by_cv` (`src/compare.py:56-68`). |
| 6. Test data is not used to select hyperparameters, imbalance variants, or the best model. | FAIL - selection evidence missing | The runner searches on training data (`src/runner.py:77-80`) and comparison ranks on CV (`src/compare.py:65-68`). However, no tracked C3 code selects or evaluates the imbalance variants: the notebook only displays the saved CSV (`notebooks/final_project.ipynb:133`), and the tests check its schema (`tests/test_contracts.py:450-457`). The CSV includes test metrics, so the variant-selection procedure cannot be independently verified. This is an evidence gap, not proof of test leakage. |
| 7. `load_split()` rejects a changed test file. | PASS | Modified a temporary copy of `test.csv`; `load_split()` raised `RuntimeError: test.csv has changed since the freeze`. The check compares the stored and current hashes (`src/data.py:247-254`); the repository's frozen file was not modified. |
| 8. No feature column is derived from the label. | PASS | `LABEL` is `action`; `FEATURES` explicitly lists the 11 numeric inputs and excludes it (`src/data.py:24-39`). |
| 9. Stacking OOF predictions and balanced-ensemble weighting/resampling stay within training-fold fits. | PASS | `StackingClassifier` uses internal `cv=5` and is wrapped in a pipeline (`src/models/stacking.py:57-66`); outer CV fits each candidate on training folds (`src/runner.py:58-80`). The balanced ensemble's class weights and `BalancedRandomForestClassifier` are estimator steps inside its pipeline, which is fitted by the same outer CV (`src/models/balanced_ensemble.py:22-40`, `src/runner.py:58-80`). |

## Follow-up

Check 6 must be raised with the C3 owner and Nafi: provide the tracked variant-evaluation/selection logic or reproducible evidence that variant choice used train-fold CV only. Until then, the no-test-selection claim for the imbalance ablation remains unverified.
