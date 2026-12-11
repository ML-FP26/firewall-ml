# Di Mana Model Gagal?
Owner: d
Source files: results/comparison.csv, results/per_class_recall.csv, results/rf/metrics.json, results/stacking/metrics.json, results/balanced_ensemble/metrics.json, results/feature_importance.csv

## On the slide (max 5 bullets)
- `reset-both` hanya punya 11 baris uji; model standar salah mengarahkannya ke `deny`: RF 7, GB 9, LogReg 9.
- Dibandingkan RF, balanced ensemble mengurangi miss menjadi 5 dan stacking menjadi 3; recall `reset-both` masing-masing 0.5455 dan 0.7273.
- Recall lebih tinggi punya biaya false positive: `deny`→`reset-both` sebanyak 6 pada balanced ensemble dan 51 pada stacking.
- Stacking juga memprediksi 51 baris `deny` sebagai `reset-both`; angka recall harus dibaca bersama confusion matrix dan precision.
- Contoh miss RF berbagi pola durasi pendek dan paket rendah dengan `deny`; fitur byte membantu sebagian, tetapi belum memisahkan kelas secara konsisten.

## Figure
figures/confusion_stacking.png

## Say out loud (3-5 sentences)
Pada data uji, `reset-both` hanya memiliki 11 baris, jadi recall-nya perlu dibaca dengan hati-hati. Confusion matrix menunjukkan model standar sering mengirim kasus yang terlewat ke `deny`, sementara stacking dan balanced ensemble menangkap lebih banyak kasus `reset-both`. Peningkatan recall stacking disertai lebih banyak baris `deny` yang salah ditandai sebagai `reset-both` (51 baris). Karena model dipilih berdasarkan CV macro-F1, hasil test ini menjelaskan trade-off dan bukan alasan untuk memilih model dari test.

## If the lecturer asks
Q: Apa yang mau ditekankan saat membandingkan confusion matrix?
A: Tunjukkan baris `reset-both` untuk melihat miss yang masuk ke `deny`, lalu bandingkan dengan kolom `reset-both` untuk melihat false positive. Recall menjawab berapa banyak kasus langka yang tertangkap, sedangkan confusion matrix dan precision menunjukkan dampaknya pada trafik yang lebih umum. Karena support test `reset-both` hanya 11, tekankan bahwa hasil ini memberi indikasi, bukan estimasi yang stabil.
