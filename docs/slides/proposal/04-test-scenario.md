# Skenario Pengujian
Owner: c
Source files: docs/00-shared-contracts.md,docs/prd/PRD-C-boosting.md

## On the slide (max 5 bullets)
- Hapus duplikat persis sebelum split, lalu bagi stratifikasi 80% train / 20% test (seed 42).
- Penyetelan model memakai 5-fold StratifiedKFold pada train saja (tuning macro-F1).
- Evaluasi paling penting adalah **Recall** (terutama kelas langka `reset-both`) agar ancaman tidak lolos.
- **Weighted-F1** dan **Macro-F1** dipantau bersama **Confusion Matrix** tanpa menyentuh test set saat tuning.
- Test set dinilai tepat satu kali per model setelah refit akhir pada seluruh data train.

## Figure
none

## Say out loud (3-5 sentences)
Duplikat persis dihapus sebelum pemisahan agar baris yang sama tidak bocor ke data train dan test. Data lalu dibagi stratifikasi 80/20 dengan seed tetap, dan seluruh penyetelan memakai 5-fold cross-validation pada data train saja. Karena kesalahan melewatkan kelas kritis seperti `reset-both` berisiko tinggi, **Recall** menjadi fokus evaluasi utama bersama **Weighted-F1** untuk mencerminkan proporsi traffic nyata dan **Macro-F1** untuk keseimbangan antar kelas. Data test hanya dinilai satu kali di akhir per model sehingga tetap jujur dan bebas kebocoran.

## If the lecturer asks
Q: Bagaimana test set dilindungi dari proses tuning, dan bagaimana Recall serta Weighted-F1 dipantau?
A: Seluruh penyetelan memakai 5-fold stratified CV pada data train saja tanpa melihat data test. Test set dinilai satu kali di akhir untuk melaporkan Recall per kelas (fokus `reset-both`), Weighted-F1, Macro-F1, dan Confusion Matrix.
