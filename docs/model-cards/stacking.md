# Model Card: Stacking Ensemble (`stacking`)

Owner: B (Ahmad Zaki Fauzan Nabil)  
Source: `results/stacking/metrics.json`, `results/stacking/best_params.json`

## 1. Model Description
`stacking` uses a two-level `StackingClassifier` inside a scikit-learn `Pipeline`:
- **Base estimators (Level-0):**
  1. `rf`: `RandomForestClassifier(max_depth=20, min_samples_leaf=2, max_features=0.5, class_weight="balanced_subsample", random_state=42)`
  2. `gb`: `HistGradientBoostingClassifier(max_iter=200, class_weight="balanced", random_state=42)`
  3. `logreg`: `Pipeline([("scaler", StandardScaler()), ("clf", LogisticRegression(class_weight="balanced", max_iter=2000, random_state=42))])`
- **Meta-learner (Level-1):** `LogisticRegression(class_weight="balanced", max_iter=2000, random_state=42)` trained on out-of-fold class probability predictions (`cv=5`, `stack_method="predict_proba"`).

## 2. Why It Fits This Data (Focus on `reset-both`)
Single models face a trade-off on the rare `reset-both` class (only 43 training rows, 11 test rows): `rf` achieves high precision (1.0000) but misses 7 of 11 test samples (`recall_reset-both = 0.3636`), while `gb` captures only 2 of 11 (`0.1818`). Stacking combines non-linear tree probability surfaces (`rf`, `gb`) with a scaled linear probability model (`logreg`), then lets a class-weighted logistic meta-learner re-calibrate those out-of-fold probabilities. Because internal `cv=5` generates out-of-fold meta-features strictly inside each training fold, there is zero test-set leakage.

## 3. Search Space
Tuned via `RandomizedSearchCV` (`N_ITER = 4`, 5-fold Stratified CV on train only, `scoring="f1_macro"`, `random_state=42`). The search grid was kept compact to avoid nested parallel memory oversubscription:

| Parameter | Values Explored |
|---|---|
| `clf__final_estimator__C` | `[0.1, 1.0, 10.0]` |
| `clf__rf__n_estimators` | `[100, 150]` |
| `clf__gb__learning_rate` | `[0.05, 0.1]` |

## 4. Best Hyperparameters
From `results/stacking/best_params.json`:
- `clf__rf__n_estimators`: `100`
- `clf__gb__learning_rate`: `0.05`
- `clf__final_estimator__C`: `0.1`

## 5. Performance Metrics
Copied directly from `results/stacking/metrics.json`:

### Cross-Validation (5-Fold Stratified on Train Set)
- Metric: `f1_macro`
- Mean: `0.788704`
- Standard Deviation: `0.006446`

### Test Set Performance (Evaluated Once on 11,434 Unseen Rows)
- **Accuracy:** `0.994490` (99.45%)
- **Macro-F1:** `0.801061`
- **Balanced Accuracy (Macro Recall):** `0.922612`
- **MCC:** `0.989247`
- **Fit Time:** `45.92` seconds

### Per-Class Recall and Metrics (Test Set)

| Class | Precision | Recall | F1-Score | Support |
|---|---|---|---|---|
| `allow` | 0.999733 | 0.999866 | 0.999800 | 7,488 |
| `deny` | 0.998067 | 0.963308 | 0.980380 | 1,608 |
| `drop` | 0.997428 | 1.000000 | 0.998712 | 2,327 |
| **`reset-both`** | **0.133333** | **0.727273** | **0.225352** | **11** |

### Confusion Matrix (`labels = ["allow", "deny", "drop", "reset-both"]`)
Rows = true class, columns = predicted class:

| True \ Pred | allow | deny | drop | reset-both |
|---|---:|---:|---:|---:|
| **allow** | 7,487 | 0 | 0 | 1 |
| **deny** | 2 | 1,549 | 6 | 51 |
| **drop** | 0 | 0 | 2,327 | 0 |
| **reset-both** | 0 | 3 | 0 | **8** |

## 6. Comparison vs Single Models & Honest Weakness
- **Rare-class Recall Gain:** `stacking` doubles `recall_reset-both` compared to standalone `rf` (`0.7273` vs `0.3636`, catching 8/11 instead of 4/11) and reaches the highest macro recall (`0.9226`) across all models; its cost is visible in the confusion matrix as 51 `deny` and 1 `allow` false positives.
- **Precision Trade-off (Honest Weakness):** Double class-weighting (across both base models and the logistic `final_estimator`) pushes the decision boundary aggressively toward `reset-both`. As shown in the confusion matrix, 51 `deny` rows and 1 `allow` row are misclassified as `reset-both`, reducing `reset-both` precision to `0.1333` and lowering CV macro-F1 (`0.7887`) relative to `rf` (`0.8655`). In deployment, this model suits high-sensitivity alerting where missing a `reset-both` event is costlier than reviewing ~52 false alarms out of 11,434 connections.
