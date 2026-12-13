# Klasifikasi Multikelas Internet Firewall Data

Memprediksi tindakan firewall (`allow`, `deny`, `drop`, `reset-both`) dari 11 fitur trafik. Fokus proyek bukan akurasi, tetapi **recall pada `reset-both`**: kelas langka yang menandakan firewall aktif memutus koneksi.

```mermaid
flowchart LR
  A[Data mentah<br/>65.532 baris] --> B[Deduplikasi<br/>57.170 baris]
  B --> C[Split 80/20<br/>45.736 train / 11.434 test]
  C --> D[5-fold CV di train<br/>skor macro-F1]
  C --> E[Test dinilai sekali<br/>per varian]
  D --> F[5 eksperimen<br/>baseline, RF, GB, ensemble]
  E --> F
  F --> G[GB balanced<br/>11 fitur mentah]
  F -.-> H[S5: feature engineering<br/>ditolak]
```

## Hasil singkat

- Model final: **GB balanced**, memakai 11 fitur mentah
- Recall `reset-both`: **6/11** di test, **0.5111** di CV
- `allow → reset-both`: **0**
- Feature engineering: **ditolak**, tidak ada perbaikan yang berarti

## Yang diuji

Semua varian memakai fold, seed, dan protokol yang sama. Test dinilai sekali per varian dan tidak dipakai memilih.

| Model | Varian | CV macro-F1 | Recall langka (CV) | Test | Catatan |
|---|---|---:|---:|---:|---|
| Logistic Regression | vanilla | 0.7380 | 0.0000 | 0/11 | baseline linear |
| Random Forest | balanced | 0.8641 | 0.3694 | 5/11 | paling bersih, 2 false reset |
| Gradient Boosting | balanced | 0.8481 | **0.5111** | 6/11 | **final** |
| Balanced Ensemble | balanced | 0.8512 | 0.4417 | 6/11 | cadangan |
| Stacking | balanced | 0.8042 | 0.6556 | 8/11 | gugur: 1 `allow` bocor |

## Kenapa GB balanced

1. **Aman lebih dulu:** `allow → reset-both` harus nol. Stacking bocor 1 baris, Logistic Regression balanced bocor 131 baris, keduanya gugur.
2. **Recall tertinggi di antara model yang aman:** 0.5111 di CV, menangkap 6 dari 11 baris test.
3. **Sederhana:** satu model, bukan ensemble, mudah dilatih, diaudit, dan dijelaskan. False reset hanya jatuh pada `deny` yang memang sudah diblokir.

## Menjalankan

```bash
git clone https://github.com/ML-FP26/firewall-ml.git
cd firewall-ml
git checkout rebuild/clean      # lewati jika sudah di-merge ke main
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
jupyter notebook notebooks/final_project.ipynb
```

Jalankan semua sel. Notebook memuat EDA, protokol, baseline, S1-S4, confusion matrix, S5, dan keputusan akhir. Sekali jalan sekitar 12 menit.

## Catatan intuitif

Penjelasan tanpa kode untuk memahami domain, fitur, model, dan confusion matrix: [`notes/intuition.ipynb`](notes/intuition.ipynb).

## Batasan

- Hanya 43 baris `reset-both` di train dan 11 di test, jadi angka kelas langka berisik.
- Satu split 80/20 tetap, fitur berupa agregat trafik, dan model belum dipakai di produksi.

## Tim dan kredit

Muhamad Nafi' Mulyo, Bima Satriawan, Ahmad Zaki Fauzan Nabil, Muhammad Nazwar Fakhrurrozy, Rayyan Binar Ramadhan. Kelompok 6, Pembelajaran Mesin.

Dataset: UCI Machine Learning Repository, *Internet Firewall Data* (id 542), DOI [10.24432/C5131M](https://doi.org/10.24432/C5131M), CC BY 4.0.
