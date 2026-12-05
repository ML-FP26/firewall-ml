# Kartu Model: Balanced Ensemble (`balanced_ensemble`)

## Model

Model ini memakai soft `VotingClassifier` yang menggabungkan tiga model berbasis pohon yang menangani ketidakseimbangan kelas di dalam `Pipeline`:
1. `HistGradientBoostingClassifier(class_weight="balanced", random_state=42)`
2. `BalancedRandomForestClassifier(random_state=42, n_jobs=-1)` (dari `imblearn.ensemble`, melakukan undersampling seimbang di setiap bootstrap pohon saat `fit`)
3. `ExtraTreesClassifier(class_weight="balanced_subsample", random_state=42, n_jobs=-1)`

Model ini dirancang khusus untuk meningkatkan **Recall kelas langka `reset-both`** tanpa mengorbankan performa traffic utama (**Weighted-F1**). Seluruh resampling/pembobotan terjadi strictly di dalam training folds CV (nol kebocoran data test).

## Ruang pencarian

Pencarian acak (`SEARCH = "random"`, `N_ITER = 10`) dengan 5-fold stratified CV pada train memakai ruang berikut:

| Parameter | Nilai yang dicoba | Makna |
|---|---|---|
| `clf__hgb__learning_rate` | 0.05, 0.1 | Ukuran langkah boosting pada HGB seimbang. |
| `clf__hgb__max_iter` | 200, 300 | Jumlah tahap boosting HGB. |
| `clf__brf__n_estimators` | 100, 200 | Jumlah pohon pada Balanced Random Forest. |
| `clf__brf__max_depth` | None, 20 | Kedalaman maksimum pohon BRF. |
| `clf__et__n_estimators` | 100, 200 | Jumlah pohon pada ExtraTrees ber-bobot. |
| `clf__weights` | `[2,2,1]`, `[1,2,1]`, `[2,1,1]`, `[1,1,1]` | Bobot voting probabilitas tiap estimator. |

## Parameter terbaik

Nilai berikut disalin dari `results/balanced_ensemble/best_params.json`:

| Parameter | Nilai |
|---|---:|
| `clf__weights` | `[1, 1, 1]` |
| `clf__hgb__max_iter` | 300 |
| `clf__hgb__learning_rate` | 0.05 |
| `clf__et__n_estimators` | 200 |
| `clf__brf__n_estimators` | 200 |
| `clf__brf__max_depth` | `null` |

## Hasil

Angka berikut disalin langsung dari `results/balanced_ensemble/metrics.json`.

| Ukuran | Nilai |
|---|---:|
| Baris train / test | 45,736 / 11,434 |
| CV macro-F1 (mean ± std) | 0.8583251741806197 ± 0.03021909668947114 |
| Test accuracy | 0.9983382893125765 |
| Test macro-F1 | 0.8785983768854972 |
| **Test weighted-F1** | **0.9983572211119988** |
| Balanced accuracy | 0.8841870194482134 |
| MCC | 0.9967414809982922 |
| Fit time (seconds) | 4.8759520053863525 |

### Recall per kelas pada test (fokus utama evaluasi):

| Kelas | Precision | Recall | F1 | Support |
|---|---:|---:|---:|---:|
| allow | 0.9997329773030708 | 1.0 | 0.999866470823875 | 7,488 |
| deny | 0.9968730456535334 | 0.9912935323383084 | 0.9940754599314 | 1,608 |
| drop | 0.997428204029147 | 1.0 | 0.9987124463519313 | 2,327 |
| **reset-both** | **0.5** | **0.5454545454545454** | **0.5217391304347826** | **11** |

### Confusion Matrix (`labels = ["allow", "deny", "drop", "reset-both"]`)

Baris = kelas sebenarnya (*true*), Kolom = kelas prediksi (*predicted*):

| True \ Pred | allow | deny | drop | reset-both |
|---|---:|---:|---:|---:|
| **allow** | 7,488 | 0 | 0 | 0 |
| **deny** | 2 | 1,594 | 6 | 6 |
| **drop** | 0 | 0 | 2,327 | 0 |
| **reset-both** | 0 | 5 | 0 | **6** |

## Trade-off Recall vs Weighted-F1 & Keterbatasan

- **Peningkatan `recall_reset-both`:** dibanding Gradient Boosting standar (`recall_reset-both = 0.1818`, 2/11 benar), `balanced_ensemble` menggandakan tangkapan menjadi **0.5455 (6/11 benar)** dan menaikkan `balanced_accuracy` dari `0.7942` ke `0.8842`.
- **Stabilitas `Weighted-F1`:** `test_weighted_f1` tetap **0.9984** (hampir identik dengan `gb` = `0.9982` dan `rf` = `0.9985`), dengan biaya sangat kecil pada `recall_deny` (`0.9950` → `0.9913`, hanya 6 baris `deny` yang salah diprediksi sebagai `reset-both`).
- **Keterbatasan:** dari Confusion Matrix terlihat 5 dari 11 baris `reset-both` masih tertukar ke `deny` akibat overlap fitur jaringan di kedua kelas tersebut serta jumlah support test yang sangat kecil (11 baris).
