# Analisis Fokus Evaluasi: Recall `reset-both` dan Confusion Matrix

Status: **keputusan pelaporan (draft) — schema/kode belum diubah**
Tanggal: 2026-12-11
Konteks: PRD C dan keputusan tim untuk menghapus weighted-F1 dari pelaporan.

---

## 1. Keputusan

**Weighted-F1 dihapus dari pelaporan dan narasi.** Sebagai gantinya:

1. **Recall per kelas** — terutama `recall_reset-both` — menjadi metrik utama.
2. **Confusion matrix** — wajib ditampilkan di setiap model card, README, dan slide.
3. **Macro-F1** — tetap dilaporkan sebagai guardrail keseimbangan antar kelas.
4. Pemilihan model tetap memakai **CV macro-F1** (D8), bukan test.

Catatan penting: keputusan ini berlaku untuk **cara melaporkan**. `results/*/metrics.json` dan `results/comparison.csv` masih memuat `weighted_f1` sampai kontrak diubah (lihat §9). Angka lama tidak dihapus, hanya tidak lagi dijadikan headline.

---

## 2. Alasan

1. **Weighted-F1 dapat dihitung ulang dari confusion matrix.** Informasinya tidak hilang; ia hanya ringkasan lossy.
2. **Confusion matrix lebih kaya.** Ia menunjukkan ke mana error pergi (`reset-both` → `deny`, `deny` → `reset-both`), bukan hanya satu angka agregat.
3. **Recall per kelas langsung menjawab pertanyaan keamanan:** berapa intervensi `reset-both` yang tertangkap?
4. **Weighted-F1 didominasi kelas mayoritas.** Pada data ini, satu angka weighted-F1 bisa terlihat tinggi meski `reset-both` buruk.
5. **Menghindari ringkasan yang menyesatkan.** Dengan CM + recall, pembaca bisa menilai sendiri biaya false positive dan false negative.

---

## 3. Batasan dan etika

- Angka diagnostik RF/LogReg di §6–§7 dijalankan sekali jalan; **tidak** disimpan ke `results/`, **tidak** di-commit, dan **tidak** dipakai untuk memilih model.
- Test dinilai sekali per model final. Varian tambahan di bawah ini hanya eksplorasi.
- Support `reset-both` di test hanya **11 baris**; satu baris = 0,0909 recall.
- Pemilihan model tetap CV macro-F1.

---

## 4. Hasil resmi 5 model (tanpa weighted-F1)

| Model | CV macro-F1 | Test macro-F1 | Recall macro | Recall `reset-both` | Precision `reset-both` | Recall `deny` |
|---|---:|---:|---:|---:|---:|---:|
| `rf` | **0.8655 ± 0.0425** | **0.8818** | 0.8398 | 0.3636 (4/11) | 1.0000 | 0.9956 |
| `balanced_ensemble` | 0.8583 ± 0.0302 | 0.8786 | 0.8842 | **0.5455 (6/11)** | 0.5000 | 0.9913 |
| `gb` | 0.8465 ± 0.0325 | 0.8252 | 0.7942 | 0.1818 (2/11) | 1.0000 | 0.9950 |
| `stacking` | 0.7887 ± 0.0064 | 0.8011 | **0.9226** | **0.7273 (8/11)** | 0.1333 | 0.9633 |
| `logreg` | 0.7380 ± 0.0005 | 0.7371 | 0.7363 | 0.0000 (0/11) | 0.0000 | 0.9465 |

---

## 5. Ablasi GB (C3)

| Varian GB | CV macro-F1 | Test macro-F1 | Recall `reset-both` | Precision `reset-both` | Recall `deny` |
|---|---:|---:|---:|---:|---:|
| `none` | **0.8465 ± 0.0325** | **0.8252** | 0.1818 | 1.0000 | **0.9950** |
| `class_weight_balanced` | 0.8090 ± 0.0115 | 0.8183 | **0.4545** | 1.0000 | 0.9826 |

Kesimpulan: pembobotan menaikkan recall `reset-both` **+0,2727**, tetapi menurunkan CV macro-F1 **−0,0376** dan recall `deny` **−0,0124**. Trade-off nyata.

---

## 6. Diagnostik RF: plain vs balanced

| Konfigurasi | Test macro-F1 | Recall `reset-both` | Precision `reset-both` | Recall `deny` | CM `reset-both` |
|---|---:|---:|---:|---:|---|
| RF best `None` | 0.8244 | 0.1818 (2/11) | 1.0000 | 0.9956 | `[0, 9, 0, 2]` |
| **RF best `balanced_subsample`** | **0.8818** | **0.3636 (4/11)** | 1.0000 | 0.9956 | `[0, 7, 0, 4]` |
| RF params final, `cw=None` (kontrol) | 0.8253 | 0.1818 (2/11) | 1.0000 | 0.9956 | `[0, 9, 0, 2]` |

Interpretasi:
- Recall `reset-both` naik **2/11 → 4/11**.
- Macro-F1 test naik (+0,057 best-per-setting; +0,056 controlled).
- Recall `deny` tidak berubah; precision `reset-both` tetap 1,0.
- Pada split ini, pembobotan RF **tidak** menunjukkan trade-off. Namun selisih CV hanya +0,0138 (< std), jadi klaim harus hati-hati.

---

## 7. Diagnostik LogReg: plain vs balanced

| Konfigurasi | Test macro-F1 | Recall `reset-both` | Precision `reset-both` | Recall `deny` | CM `reset-both` |
|---|---:|---:|---:|---:|---|
| **LogReg `None` (final)** | **0.7371** | 0.0000 (0/11) | 0.0000 | **0.9465** | `[2, 9, 0, 0]` |
| LogReg `balanced` | 0.7014 | **0.8182 (9/11)** | **0.0155** | 0.6741 | `[0, 2, 0, 9]` |

Interpretasi:
- Recall `reset-both` naik ke **9/11**, tetapi precision **0,0155** → sekitar **570 baris** non-`reset-both` ikut diprediksi `reset-both`.
- Recall `deny` jatuh **0,9465 → 0,6741**; macro-F1 jatuh **0,7371 → 0,7014**.
- Ini contoh “recall naik, mayoritas rusak”. Confusion matrix menunjukkan kerusakannya secara langsung; tidak perlu weighted-F1 untuk melihatnya.

---

## 8. Bagaimana confusion matrix menggantikan weighted-F1

Dari CM, untuk setiap kelas $c$:

- $TP_c = CM[c,c]$
- $FP_c = \sum_{r \neq c} CM[r,c]$
- $FN_c = \sum_{k \neq c} CM[c,k]$
- $P_c = TP_c/(TP_c+FP_c)$, $R_c = TP_c/(TP_c+FN_c)$
- $F1_c = 2P_cR_c/(P_c+R_c)$

Weighted-F1 (jika masih ingin dihitung) adalah $\sum_c (n_c/n) F1_c$. Jadi **tidak ada informasi yang hilang** saat weighted-F1 tidak dilaporkan, selama CM tersedia.

### Cara membaca CM (5 langkah)

1. **Baris = label sebenarnya**, kolom = prediksi.
2. Untuk `reset-both`, lihat **baris terakhir**: berapa yang benar (diagonal) dan berapa yang jatuh ke `deny`.
3. Untuk biaya false positive, lihat **kolom `reset-both`**: berapa baris `allow`/`deny`/`drop` yang ikut diprediksi `reset-both`.
4. Bandingkan diagonal dengan total baris → recall per kelas.
5. Bandingkan kolom dengan diagonal → precision per kelas.

Contoh `balanced_ensemble`:

```
allow        [7488,    0,    0, 0]
deny         [   2, 1594,    6, 6]
drop         [   0,    0, 2327, 0]
reset-both   [   0,    5,    0, 6]
```

- `reset-both` benar **6**, jatuh ke `deny` **5** → recall 6/11 = 0,5455.
- Kolom `reset-both`: `deny` yang salah **6** → precision 6/(6+6) = 0,5000.
- `deny` benar **1594** dari 1608 → recall 0,9913.

---

## 9. Dampak kontrak dan kode

Saat ini weighted-F1 masih ada di:

| Lokasi | Isi |
|---|---|
| `docs/00-shared-contracts.md` §5.2 | `metrics.json` memuat `weighted_f1` |
| §6.1 | `comparison.csv` memuat `test_weighted_f1` |
| `src/metrics.py` | `evaluate()` menghitung `weighted_f1` |
| `src/compare.py` | menulis kolom `test_weighted_f1` |
| `tests/test_contracts.py` | assertions schema |
| model cards, README, slides | angka weighted-F1 |

Untuk menghapus sepenuhnya perlu:

1. Entri `docs/CONTRACT_CHANGES.md` (v1.5).
2. Update `00` D6/§5.2/§6.1.
3. Update `src/metrics.py`, `src/compare.py`, tests.
4. Update model cards, README sections, slide cards, deck builder.
5. Regenerate `metrics.json`/`comparison.csv`? Tidak wajib: kolom lama boleh diabaikan, tetapi schema baru harus konsisten.

**Tanpa langkah itu, menghapus dari kode akan membuat tests merah dan artefak tidak konsisten.** Karena itu laporan ini hanya mengubah cara pelaporan.

---

## 10. Rekomendasi model

| Kandidat | Recall `reset-both` | Test Macro-F1 | Catatan |
|---|---:|---:|---|
| `rf` | 0.3636 | 0.8818 | aman, recall moderat |
| `balanced_ensemble` | **0.5455** | 0.8786 | trade-off kecil, recall jauh lebih tinggi |
| `stacking` | 0.7273 | 0.8011 | recall tinggi, 51 false positive |
| LogReg balanced | 0.8182 | 0.7014 | tidak layak (precision 0,0155) |

**Pilihan seimbang: `balanced_ensemble`** — recall 0,5455 dengan macro-F1 0,8786, hanya ~0,003 di bawah `rf`, sementara recall `deny` tetap 0,9913.

---

## 11. Pertanyaan terbuka

1. Apakah weighted-F1 dihapus dari **schema** (C) atau hanya dari **pelaporan** (B)?
2. Siapa yang menyetujui perubahan D6/§5.2/§6.1 — Nafi dan owner D?
3. Apakah varian RF/LogReg perlu dijadikan ablasi resmi (skrip + test sekali per varian), atau cukup CV?
4. Apakah confusion matrix wajib di semua model card dan slide, atau hanya di laporan analisis?

---

## 12. Lampiran: reproduksi diagnostik

```python
from src.data import load_split, LABELS
from src.metrics import evaluate
from src.models.rf import build_model as rf_model
from src.models.logreg import build_model as lr_model

Xtr, Xte, ytr, yte = load_split()
labels = list(LABELS)

def run(tag, model):
    model.fit(Xtr, ytr)
    pred = model.predict(Xte)
    m = evaluate(yte, pred, labels)
    print(tag, m["macro_f1"],
          m["per_class"]["reset-both"],
          m["confusion_matrix"][3])

run("RF plain", rf_model().set_params(
    clf__n_estimators=200, clf__min_samples_leaf=1,
    clf__max_features="sqrt", clf__max_depth=None,
    clf__class_weight=None))
run("RF balanced", rf_model().set_params(
    clf__n_estimators=200, clf__min_samples_leaf=2,
    clf__max_features=0.5, clf__max_depth=20,
    clf__class_weight="balanced_subsample"))
run("LogReg plain", lr_model().set_params(clf__C=10, clf__class_weight=None))
run("LogReg balanced", lr_model().set_params(clf__C=10, clf__class_weight="balanced"))
```

Catatan: diagnostik ini tidak disimpan dan tidak boleh dipakai memilih model.
