## Method, Tree Ensembles, and Feature Analysis

Owner: B (Ahmad Zaki Fauzan Nabil)  
Sources: `results/rf/metrics.json`, `results/rf/best_params.json`, `results/stacking/metrics.json`, `results/stacking/best_params.json`, `results/feature_importance.csv`

### Pipeline and Shared Protocol

All five models (`rf`, `gb`, `logreg`, `stacking`, `balanced_ensemble`) follow the workflow in `figures/flowchart.png`:

1. **Deduplication and split:** Exact duplicates are removed before splitting (`65,532` → `57,170` rows), followed by a stratified 80/20 split (`45,736` train / `11,434` test, `random_state=42`).
2. **CV tuning and single test evaluation:** Hyperparameters are tuned strictly on the training split via 5-fold `StratifiedKFold(shuffle=True, random_state=42)` optimizing `f1_macro`. After selecting the best parameters by CV mean, each model is refit on all training rows and scored **once** on the frozen test set.

### Why Recall and Weighted-F1 Matter for Firewall Models

Accuracy alone is misleading on this dataset because `allow` accounts for 57.44 % of raw traffic while `reset-both` is 0.08 % (11 test rows). Reporting **Macro Recall** and per-class **Recall** (especially `recall_reset-both`) exposes whether rare security actions are actually detected, while **Weighted-F1** ensures that boosting rare-class sensitivity does not collapse precision or recall on dominant `allow`, `deny`, and `drop` traffic.

### Random Forest Model (`rf`)

Random Forest builds an ensemble of decorrelated decision trees via bootstrap aggregation, capturing non-linear interactions across raw numeric port, byte, and duration features without requiring feature scaling.

Best parameters (`results/rf/best_params.json`, `RandomizedSearchCV`, `N_ITER = 20`):
- `clf__n_estimators`: `200`, `clf__max_depth`: `20`, `clf__min_samples_leaf`: `2`, `clf__max_features`: `0.5`, `clf__class_weight`: `"balanced_subsample"`

Test performance (`results/rf/metrics.json`):
- **CV Macro-F1 (mean ± std):** `0.8655 ± 0.0425`
- **Test Accuracy:** `0.9987` · **Weighted-F1:** `0.9985` · **Macro-F1:** `0.8818` · **Balanced Accuracy (Macro Recall):** `0.8398` · **MCC:** `0.9974`
- **Per-class recall:** `allow` `0.9999`, `deny` `0.9956`, `drop` `1.0000`, `reset-both` `0.3636` (4/11 caught; 7/11 misclassified as `deny`).

### Stacking Ensemble Model (`stacking`)

To improve `reset-both` detection, `stacking` combines three class-weighted base learners—`RandomForestClassifier`, `HistGradientBoostingClassifier`, and a scaled `LogisticRegression` pipeline—under a `LogisticRegression(class_weight="balanced")` meta-learner trained strictly on 5-fold out-of-fold probabilities (`stack_method="predict_proba"`).

Best parameters (`results/stacking/best_params.json`, `RandomizedSearchCV`, `N_ITER = 4`):
- `clf__rf__n_estimators`: `100`, `clf__gb__learning_rate`: `0.05`, `clf__final_estimator__C`: `0.1`

Test performance (`results/stacking/metrics.json`):
- **CV Macro-F1 (mean ± std):** `0.7887 ± 0.0064`
- **Test Accuracy:** `0.9945` · **Weighted-F1:** `0.9961` · **Macro-F1:** `0.8011` · **Balanced Accuracy (Macro Recall):** `0.9226` · **MCC:** `0.9892`
- **Per-class recall:** `allow` `0.9999`, `deny` `0.9633`, `drop` `1.0000`, **`reset-both` `0.7273`** (8/11 caught; 3/11 misclassified as `deny`).
- **Trade-off:** Stacking doubles `reset-both` recall relative to standalone `rf` while keeping Weighted-F1 at `0.9961`, at the cost of 51 `deny` rows and 1 `allow` row flagged as `reset-both` (`reset-both` precision `0.1333`).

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
