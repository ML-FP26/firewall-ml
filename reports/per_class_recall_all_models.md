# Recall per Kelas untuk Semua Model

Status: ringkasan dari artefak resmi `results/`
Tanggal: 2026-12-10
Sumber angka:
- `results/per_class_recall.csv` (producer D3)
- `results/comparison.csv` (producer N3)
- `results/<model>/metrics.json` (producer N2)

Tidak ada angka yang diketik dari ingatan; semua disalin dari file di atas.

---

## 1. Matriks recall (test set)

Baris diurutkan berdasarkan CV macro-F1 (`rank_by_cv`). Support test: `allow` 7.488, `deny` 1.608, `drop` 2.327, **`reset-both` 11**.

| Model (CV rank) | `allow` | `deny` | `drop` | **`reset-both`** | Macro recall |
|---|---:|---:|---:|---:|---:|
| `rf` (1) | 0.9999 | 0.9956 | 1.0000 | 0.3636 (4/11) | 0.8398 |
| `balanced_ensemble` (2) | 1.0000 | 0.9913 | 1.0000 | **0.5455 (6/11)** | 0.8842 |
| `gb` (3) | 1.0000 | 0.9950 | 1.0000 | 0.1818 (2/11) | 0.7942 |
| `stacking` (4) | 0.9999 | 0.9633 | 1.0000 | **0.7273 (8/11)** | **0.9226** |
| `logreg` (5) | 0.9985 | 0.9465 | 1.0000 | 0.0000 (0/11) | 0.7363 |

---

## 2. Detail per model: precision, recall, F1, support

### `rf` — CV rank 1

| Kelas | Precision | Recall | F1 | Support |
|---|---:|---:|---:|---:|
| `allow` | 0.9999 | 0.9999 | 0.9999 | 7.488 |
| `deny` | 0.9950 | 0.9956 | 0.9953 | 1.608 |
| `drop` | 0.9974 | 1.0000 | 0.9987 | 2.327 |
| `reset-both` | **1.0000** | **0.3636** | 0.5333 | **11** |

### `balanced_ensemble` — CV rank 2

| Kelas | Precision | Recall | F1 | Support |
|---|---:|---:|---:|---:|
| `allow` | 0.9997 | 1.0000 | 0.9999 | 7.488 |
| `deny` | 0.9969 | 0.9913 | 0.9941 | 1.608 |
| `drop` | 0.9974 | 1.0000 | 0.9987 | 2.327 |
| `reset-both` | **0.5000** | **0.5455** | 0.5217 | **11** |

### `gb` — CV rank 3

| Kelas | Precision | Recall | F1 | Support |
|---|---:|---:|---:|---:|
| `allow` | 0.9997 | 1.0000 | 0.9999 | 7.488 |
| `deny` | 0.9944 | 0.9950 | 0.9947 | 1.608 |
| `drop` | 0.9974 | 1.0000 | 0.9987 | 2.327 |
| `reset-both` | **1.0000** | **0.1818** | 0.3077 | **11** |

### `stacking` — CV rank 4

| Kelas | Precision | Recall | F1 | Support |
|---|---:|---:|---:|---:|
| `allow` | 0.9997 | 0.9999 | 0.9998 | 7.488 |
| `deny` | 0.9981 | 0.9633 | 0.9804 | 1.608 |
| `drop` | 0.9974 | 1.0000 | 0.9987 | 2.327 |
| `reset-both` | **0.1333** | **0.7273** | 0.2254 | **11** |

### `logreg` — CV rank 5

| Kelas | Precision | Recall | F1 | Support |
|---|---:|---:|---:|---:|
| `allow` | 0.9992 | 0.9985 | 0.9989 | 7.488 |
| `deny` | 0.9909 | 0.9465 | 0.9682 | 1.608 |
| `drop` | 0.9636 | 1.0000 | 0.9814 | 2.327 |
| `reset-both` | **0.0000** | **0.0000** | 0.0000 | **11** |

---

## 3. Temuan

1. **Kelas mayoritas hampir sempurna di semua model.** `allow` dan `drop` ≥ 0,9985 recall; `deny` berkisar 0,9465–0,9956.
2. **`reset-both` adalah satu-satunya kelas yang benar-benar membedakan model:** dari **0,0000** (`logreg`) sampai **0,7273** (`stacking`).
3. **Precision `reset-both` tidak mengikuti recall.**
   - `rf` dan `gb` precision 1,0000 karena hampir tidak pernah menebak kelas itu (recall 0,36 dan 0,18).
   - `stacking` recall 0,7273 tetapi precision 0,1333 → banyak false positive.
   - `balanced_ensemble` berada di tengah: precision 0,5000, recall 0,5455.
4. **`balanced_ensemble` memberi trade-off paling seimbang:** recall `reset-both` 0,5455 (6/11) dengan macro recall 0,8842, sementara `deny` masih 0,9913.
5. **`logreg` tidak mendeteksi `reset-both` sama sekali** (0/11), walau macro recall-nya 0,7363 karena tiga kelas lain tinggi.

---

## 4. Catatan metodologis

- Semua angka adalah **test set**, dinilai **sekali per model** setelah refit pada seluruh train; bukan hasil tuning.
- Pemilihan model tetap memakai **CV macro-F1**, bukan recall test.
- Support `reset-both` hanya **11 baris**; satu baris = 0,0909 recall. Selisih 1–2 baris tidak stabil secara statistik.
- Untuk analisis trade-off recall vs macro-F1/weighted-F1, lihat `reports/recall_focus_analysis.md`.
- Untuk penjelasan error dan confusion matrix, lihat `reports/error_analysis.md`.

---

## 5. Cara memeriksa ulang

```bash
python -m src.error_analysis
pytest tests -k analysis
cat results/per_class_recall.csv
```

`src/error_analysis.py` membangun ulang `results/per_class_recall.csv`, `results/misclassified_best.csv`, `figures/confusion_*.png`, dan `reports/error_analysis.md` dari `results/*/metrics.json`.
