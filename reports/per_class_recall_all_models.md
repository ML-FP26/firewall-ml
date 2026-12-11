# Recall per Kelas dan Confusion Matrix untuk Semua Model

Status: ringkasan dari artefak resmi `results/`
Tanggal: 2026-12-11
Sumber angka:
- `results/per_class_recall.csv` (producer D3)
- `results/comparison.csv` (producer N3)
- `results/<model>/metrics.json` (producer N2)

Tidak ada angka yang diketik dari ingatan; semua disalin dari file di atas. Weighted-F1 tidak lagi dijadikan metrik pelaporan; fokus pada recall per kelas dan confusion matrix.

---

## 1. Matriks recall (test set)

Baris diurutkan berdasarkan CV macro-F1 (`rank_by_cv`). Support test: `allow` 7.488, `deny` 1.608, `drop` 2.327, **`reset-both` 11**.

| Model (CV rank) | `allow` | `deny` | `drop` | **`reset-both`** | Recall macro |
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

## 3. Confusion matrix per model

Baris = label sebenarnya, kolom = prediksi. Urutan kolom: `allow`, `deny`, `drop`, `reset-both`.

### `rf`

```
allow        [7487,    1,    0, 0]
deny         [   1, 1601,    6, 0]
drop         [   0,    0, 2327, 0]
reset-both   [   0,    7,    0, 4]
```

- `reset-both`: 4 benar, 7 jatuh ke `deny`.
- Tidak ada baris lain yang diprediksi `reset-both` → precision 1,0.

### `balanced_ensemble`

```
allow        [7488,    0,    0, 0]
deny         [   2, 1594,    6, 6]
drop         [   0,    0, 2327, 0]
reset-both   [   0,    5,    0, 6]
```

- `reset-both`: 6 benar, 5 jatuh ke `deny`.
- 6 baris `deny` salah diprediksi `reset-both` → precision 0,5.
- `deny` recall 1594/1608 = 0,9913.

### `gb`

```
allow        [7488,    0,    0, 0]
deny         [   2, 1600,    6, 0]
drop         [   0,    0, 2327, 0]
reset-both   [   0,    9,    0, 2]
```

- `reset-both`: 2 benar, 9 jatuh ke `deny`.
- Tidak ada false positive `reset-both` → precision 1,0.

### `stacking`

```
allow        [7487,    0,    0, 1]
deny         [   2, 1549,    6, 51]
drop         [   0,    0, 2327, 0]
reset-both   [   0,    3,    0, 8]
```

- `reset-both`: 8 benar, 3 jatuh ke `deny`.
- **51 baris `deny` + 1 `allow`** diprediksi `reset-both` → precision 8/60 = 0,1333.
- `deny` recall 1549/1608 = 0,9633.

### `logreg`

```
allow        [7477,    5,    6, 0]
deny         [   4, 1522,   82, 0]
drop         [   0,    0, 2327, 0]
reset-both   [   2,    9,    0, 0]
```

- `reset-both`: **0 benar**; 9 jatuh ke `deny`, 2 ke `allow`.
- Tidak ada false positive `reset-both`.
- `deny` recall 1522/1608 = 0,9465; 82 `deny` jatuh ke `drop`.

---

## 4. Cara membaca confusion matrix (5 langkah)

1. **Baris = aktual, kolom = prediksi.**
2. Untuk kelas yang disorot (`reset-both`), lihat **barisnya**: diagonal = benar; sel lain = lolos ke kelas lain.
3. Untuk biaya false positive, lihat **kolomnya**: siapa saja yang salah diprediksi sebagai kelas itu.
4. Recall = diagonal baris / total baris.
5. Precision = diagonal kolom / total kolom.

Contoh `balanced_ensemble`:
- baris `reset-both` → 6 benar + 5 ke `deny` = 11 → recall 0,5455;
- kolom `reset-both` → 6 benar + 6 dari `deny` = 12 → precision 0,5000.

Dari CM ini, metrik turunan (precision, recall, F1, bahkan weighted-F1) bisa dihitung ulang; tidak ada informasi yang hilang meski weighted-F1 tidak dijadikan headline.

---

## 5. Temuan

1. **Kelas mayoritas hampir sempurna:** `allow`/`drop` ≥ 0,9985 recall; `deny` 0,9465–0,9956.
2. **`reset-both` adalah satu-satunya kelas yang membedakan model:** dari **0,0000** (`logreg`) sampai **0,7273** (`stacking`).
3. **Recall tinggi belum tentu berguna.** `stacking` menangkap 8/11, tetapi 51 `deny` ikut menjadi `reset-both`; precision 0,1333.
4. **`rf` dan `gb` precision 1,0 karena hampir tidak pernah menebak `reset-both`** (recall 0,36 dan 0,18). Precision tinggi di sini bukan prestasi.
5. **`balanced_ensemble` paling seimbang:** recall 0,5455, precision 0,5000, `deny` recall 0,9913.
6. **`logreg` buta `reset-both`** (0/11), walau tiga kelas lain tinggi.
7. **Error `reset-both` hampir selalu ke `deny`** pada semua model, kecuali `logreg` yang juga mengirim 2 ke `allow`.

---

## 6. Catatan metodologis

- Semua angka adalah **test set**, dinilai **sekali per model** setelah refit pada seluruh train.
- Pemilihan model tetap memakai **CV macro-F1**, bukan recall test.
- Support `reset-both` hanya **11 baris**; satu baris = 0,0909 recall. Selisih 1–2 baris tidak stabil.
- Weighted-F1 tidak lagi dijadikan metrik pelaporan; ia dapat diturunkan dari confusion matrix bila benar-benar diperlukan.
- Untuk analisis trade-off dan diagnostik RF/LogReg, lihat `reports/recall_focus_analysis.md`.
- Untuk narasi error lengkap, lihat `reports/error_analysis.md`.

---

## 7. Cara memeriksa ulang

```bash
python -m src.error_analysis
pytest tests -k analysis
cat results/per_class_recall.csv
```

`src/error_analysis.py` membangun ulang `results/per_class_recall.csv`, `results/misclassified_best.csv`, `figures/confusion_*.png`, dan `reports/error_analysis.md` dari `results/*/metrics.json`.
