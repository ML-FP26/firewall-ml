# Analisis Fokus Evaluasi: Recall `reset-both`, Macro-F1, dan Weighted-F1

Status: **draft diskusi — bukan kontrak, bukan hasil resmi `results/`**
Tanggal: 2026-12-10
Konteks: PRD C (protokol, GB, balanced ensemble) dan rencana mengubah penekanan evaluasi.

---

## 1. Pertanyaan yang dibahas

1. Apakah pembobotan kelas pada RF dan LogReg juga menaikkan recall `reset-both` di test?
2. Apakah kita perlu mengukur varian itu di test?
3. Apakah weighted-F1 sebaiknya dihapus dari evaluasi, dengan fokus Recall `reset-both` tanpa menjatuhkan Macro-F1?

---

## 2. Batasan dan etika

- Angka pada §5–§7 adalah **diagnostik sekali jalan**. Test sudah pernah dinilai untuk model final; varian di bawah ini **tidak** disimpan ke `results/`, **tidak** di-commit, dan **tidak** dipakai untuk memilih model.
- Sesuai kontrak, pemilihan model tetap memakai **CV macro-F1 di train**. Test hanya untuk pelaporan.
- Support `reset-both` di test hanya **11 baris**; satu baris = 0,0909 recall. Semua angka recall di bawah harus dibaca dengan caveat ini.
- RF milik B, LogReg milik D. Jika varian ini ingin dijadikan artefak resmi, harus dibuat sebagai ablasi yang dideklarasikan lebih dulu (seperti C3), dengan persetujuan owner dan Nafi.

---

## 3. Data yang dipakai

- Split beku: `data/processed/train.csv` (45.736) dan `test.csv` (11.434).
- `load_split()` memverifikasi hash terhadap `freeze.json`.
- Evaluasi memakai `src/metrics.py::evaluate()`.
- Konfigurasi RF dan LogReg diambil dari baris terbaik per `class_weight` di `results/<model>/cv_results.csv`.

---

## 4. Hasil resmi 5 model (dari `results/comparison.csv`)

| Model | CV macro-F1 | Test macro-F1 | Test weighted-F1 | Recall `reset-both` |
|---|---:|---:|---:|---:|
| `rf` (`balanced_subsample`) | **0.8655 ± 0.0425** | **0.8818** | **0.9985** | 0.3636 (4/11) |
| `balanced_ensemble` | 0.8583 ± 0.0302 | 0.8786 | 0.9984 | **0.5455 (6/11)** |
| `gb` (plain) | 0.8465 ± 0.0325 | 0.8252 | 0.9982 | 0.1818 (2/11) |
| `stacking` | 0.7887 ± 0.0064 | 0.8011 | 0.9961 | **0.7273 (8/11)** |
| `logreg` (plain) | 0.7380 ± 0.0005 | 0.7371 | 0.9900 | 0.0000 (0/11) |

Catatan: `rf` final sudah memakai `class_weight="balanced_subsample"`; `logreg` final memakai `class_weight=None`.

---

## 5. Ablasi GB (C3) — satu-satunya pasangan resmi CV + test

| Varian GB | CV macro-F1 | Test macro-F1 | Recall `reset-both` | Recall `deny` |
|---|---:|---:|---:|---:|
| `none` | **0.8465 ± 0.0325** | **0.8252** | 0.1818 | **0.9950** |
| `class_weight_balanced` | 0.8090 ± 0.0115 | 0.8183 | **0.4545** | 0.9826 |

Kesimpulan C3: pembobotan menaikkan recall `reset-both` **+0,2727**, tetapi menurunkan **CV macro-F1 −0,0376**. Ini trade-off nyata, bukan free win.

---

## 6. Diagnostik RF: plain vs balanced

Dua jenis perbandingan:
- **best per setting**: parameter lain ikut berbeda karena masing-masing adalah kandidat terbaik di grid;
- **controlled**: parameter final RF dikunci, hanya `class_weight` diubah.

| Konfigurasi | Test macro-F1 | Weighted-F1 | Recall `reset-both` | Precision `reset-both` | Recall `deny` | Baris CM `reset-both` |
|---|---:|---:|---:|---:|---:|---|
| RF best `None` | 0.8244 | 0.9977 | 0.1818 (2/11) | 1.0000 | 0.9956 | `[0, 9, 0, 2]` |
| **RF best `balanced_subsample`** | **0.8818** | **0.9985** | **0.3636 (4/11)** | 1.0000 | 0.9956 | `[0, 7, 0, 4]` |
| RF params final, `cw=None` (kontrol) | 0.8253 | 0.9983 | 0.1818 (2/11) | 1.0000 | 0.9956 | `[0, 9, 0, 2]` |

Interpretasi:
- Pada split test ini, pembobotan RF menaikkan recall `reset-both` **2/11 → 4/11**.
- Macro-F1 test justru **naik** (+0,057 pada best-per-setting; +0,056 pada controlled), weighted-F1 naik tipis, recall `deny` **tidak berubah**.
- **Tidak ada trade-off yang terlihat di test** untuk RF.
- Namun selisih CV hanya **+0,0138**, lebih kecil dari std (0,042–0,061). Jadi klaim “RF balanced lebih baik” harus hati-hati; bukti kuatnya hanya bahwa varian balanced menang CV dan menjadi model final.

---

## 7. Diagnostik LogReg: plain vs balanced

| Konfigurasi | Test macro-F1 | Weighted-F1 | Recall `reset-both` | Precision `reset-both` | Recall `deny` | Baris CM `reset-both` |
|---|---:|---:|---:|---:|---:|---|
| **LogReg `None` (final)** | **0.7371** | **0.9900** | 0.0000 (0/11) | 0.0000 | **0.9465** | `[2, 9, 0, 0]` |
| LogReg `balanced` | 0.7014 | 0.9614 | **0.8182 (9/11)** | **0.0155** | 0.6741 | `[0, 2, 0, 9]` |

Interpretasi:
- Recall `reset-both` melonjak **0 → 0,8182**, tetapi precision hanya **0,0155**.
- Dengan precision 0,0155 dan 9 true positive, ada sekitar **570 baris non-`reset-both`** yang ikut diprediksi `reset-both`.
- Recall `deny` jatuh **0,9465 → 0,6741**; weighted-F1 jatuh **0,9900 → 0,9614**; macro-F1 jatuh **0,7371 → 0,7014**.
- Ini contoh paling jelas dari “recall naik, Macro-F1/Weighted-F1 jeblok”. Varian ini **tidak layak** menjadi model final.

---

## 8. Analisis: apakah weighted-F1 boleh dihapus?

### 8.1 Apa yang diukur masing-masing

| Metrik | Pertanyaan | Bobot |
|---|---|---|
| Recall `reset-both` | berapa banyak intervensi aktif yang tertangkap? | hanya kelas langka |
| Macro-F1 | seimbang antar kelas? | setiap kelas sama |
| Weighted-F1 | bagaimana performa pada proporsi traffic nyata? | sesuai frekuensi kelas |
| Confusion matrix | error-nya ke mana? | per sel |

Weighted-F1 **bukan duplikat** Macro-F1. Ia menjawab pertanyaan operasional: “apakah trafik mayoritas masih aman?” Jika dihapus, kerusakan pada `allow`/`deny`/`drop` bisa tidak terlihat dalam ringkasan.

### 8.2 Bukti bahwa menghapus weighted-F1 berbahaya

LogReg `balanced`:
- Recall `reset-both` terlihat hebat: **0,8182**.
- Tanpa weighted-F1, kita mungkin melewatkan bahwa **recall `deny` jatuh 27 poin** dan ada **±570 false positive**.
- Weighted-F1 **0,9614** adalah sinyal paling cepat bahwa model merusak trafik normal.

RF `balanced`:
- Recall naik dan weighted-F1 juga naik tipis — contoh kasus di mana pembobotan tidak merusak mayoritas.
- Tanpa weighted-F1, kita tetap bisa melihat `deny` recall, tetapi tidak melihat dampak proporsional secara ringkas.

### 8.3 Risiko menghapus metrik setelah melihat hasil

- Terlihat seperti **memindahkan gawang** setelah mengetahui hasil.
- Menghilangkan satu-satunya ringkasan dampak ke trafik nyata dapat dianggap menyembunyikan biaya.
- Perubahan D6/§5.2 memerlukan `CONTRACT_CHANGES.md`, update tests, `compare.py`, model cards, README, dan slide — bukan sekadar menghapus kolom.

### 8.4 Rekomendasi

**Jangan hapus weighted-F1. Turunkan perannya menjadi guardrail/sekunder.**

- **Headline:** Recall `reset-both` + Macro-F1.
- **Guardrail operasional:** Weighted-F1 dan recall `deny`.
- **Diagnostik:** Confusion matrix.
- **Pemilihan model:** tetap CV macro-F1 (D8).

Dengan begitu, narasi tetap fokus ke recall tanpa kehilangan alat untuk mendeteksi kerusakan trafik mayoritas.

---

## 9. Analisis: “fokus Recall tanpa menjatuhkan Macro-F1”

Apakah mungkin? Ya, tetapi perlu definisi:

1. **Macro-F1 tidak boleh turun berarti** dibanding baseline yang relevan (`gb` 0,8252; `rf` 0,8818), bukan dibanding angka sempurna.
2. **Jangan memakai test untuk memilih**; gunakan CV macro-F1 sebagai aturan, dan test hanya untuk konfirmasi.
3. **Sertakan biaya per kelas.** Macro-F1 bisa tetap tinggi sementara precision `reset-both` rendah; karena itu confusion matrix wajib.

Kandidat yang paling memenuhi:

| Kandidat | Recall `reset-both` | Test Macro-F1 | Weighted-F1 | Catatan |
|---|---:|---:|---:|---|
| `rf` balanced | 0.3636 | 0.8818 | 0.9985 | aman, tapi recall moderat |
| `balanced_ensemble` | **0.5455** | 0.8786 | 0.9984 | trade-off kecil, recall jauh lebih tinggi |
| `stacking` | 0.7273 | 0.8011 | 0.9961 | recall tinggi, biaya besar |
| LogReg balanced | 0.8182 | 0.7014 | 0.9614 | tidak layak |

**Pilihan yang paling seimbang: `balanced_ensemble`.** Ia menukar ~0,003 macro-F1 dan ~0,0001 weighted-F1 dengan **+0,18 recall `reset-both`** dibanding RF.

---

## 10. Rekomendasi akhir

1. **Pertahankan weighted-F1** di `metrics.json` dan `comparison.csv`; jadikan sekunder, bukan headline.
2. **Headline presentasi:** Recall `reset-both`, disusul Macro-F1 dan confusion matrix.
3. **Jangan jadikan diagnostik RF/LogReg sebagai artefak resmi** kecuali dibuat ablasi resmi oleh owner masing-masing.
4. **Model final:** `balanced_ensemble` untuk fokus recall; `rf` untuk CV-best/kecepatan. Nyatakan sebagai seri statistik + tie-break.
5. **Jika tetap ingin menghapus weighted-F1**, lakukan lewat kontrak:
   - entri `CONTRACT_CHANGES.md`;
   - update `docs/00-shared-contracts.md` D6/§5.2/§6.1;
   - update `src/compare.py`, tests, README, model cards, slide;
   - jelaskan alasannya secara eksplisit agar tidak terlihat cherry-picking.

---

## 11. Pertanyaan terbuka untuk tim

1. Apakah weighted-F1 dihapus total, atau hanya diturunkan dari headline?
2. Apakah “Macro-F1 tidak jeblok” diukur terhadap `gb`, `rf`, atau nilai tertentu?
3. Apakah varian RF/LogReg perlu dijadikan ablasi resmi (dengan skrip dan test sekali per varian), atau cukup CV?
4. Siapa yang menyetujui perubahan D6 — Nafi dan owner B/D?

---

## 12. Lampiran: cara reproduksi diagnostik

Diagnostik dijalankan sekali, tanpa menulis file:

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
    print(tag, m["macro_f1"], m["weighted_f1"],
          m["per_class"]["reset-both"]["recall"],
          m["per_class"]["reset-both"]["precision"])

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

Catatan: skrip ini **tidak disimpan** dan **tidak boleh** dipakai untuk memilih model. Jika ingin dijadikan bukti resmi, ubah menjadi ablasi C3-style dengan owner B/D.
