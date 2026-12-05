# Metode dan Model
Owner: b
Source files: docs/00-shared-contracts.md,docs/prd/PRD-B-forest.md

## On the slide (max 5 bullets)
- Tiga model inti: Random Forest, HistGradientBoosting, dan Logistic Regression (baseline).
- Dua ensemble fokus kelas langka `reset-both`: Stacking Classifier dan Balanced Ensemble.
- Seluruh 5 model murni pembelajaran mesin klasik; tanpa deep learning.
- Evaluasi menekankan Recall (terutama `reset-both`), Weighted-F1, Macro-F1, dan Confusion Matrix.
- Model terbaik dipilih dari rerata macro-F1 CV; skor test dihitung sekali per model setelah refit.

## Figure
figures/flowchart.png

## Say out loud (3-5 sentences)
Kami membandingkan lima model pembelajaran mesin klasik yang masing-masing punya peran jelas. Tiga model inti terdiri dari Logistic Regression sebagai baseline linear, Random Forest dengan bagging paralel, dan HistGradientBoosting dengan boosting bertahap. Untuk menangkap kelas langka `reset-both`, kami menambahkan Stacking Classifier dan Balanced Ensemble. Semua model mengikuti alur validasi yang sama dan dievaluasi dengan penekanan pada Recall, Weighted-F1, dan Confusion Matrix agar adil.

## If the lecturer asks
Q: Mengapa tidak menggunakan deep learning untuk data ini?
A: Dataset ini berupa data tabular dengan 11 fitur numerik di mana model ensemble berbasis pohon seperti Random Forest dan Gradient Boosting lebih unggul, efisien dilatih, serta mudah dianalisis tanpa kebutuhan komputasi besar.


