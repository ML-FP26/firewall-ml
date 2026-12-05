# Fitur Paling Berpengaruh
Owner: b
Source files: results/feature_importance.csv,figures/feature_importance.png

## On the slide (max 5 bullets)
- Tiga fitur paling penting: `elapsed_time_sec` (0.4094), `destination_port` (0.3794), dan `bytes` (0.0539).
- `elapsed_time_sec` memisahkan koneksi `allow` dari trafik yang diblokir (`deny`, `drop`, `reset-both`) yang mayoritas berdurasi 0 detik.
- `deny` dan `reset-both` sama-sama berdurasi 0 detik pada `destination_port` tinggi, sehingga memicu kebingungan antar-keduanya.
- `bytes` dan `bytes_sent` membantu membedakan sebagian `reset-both` (median 145 byte) dari `deny` (median 66 byte), walau rentangnya tetap tumpang tindih.
- Permutation importance lebih andal daripada MDI yang bias ke port dengan ribuan nilai unik.

## Figure
figures/feature_importance.png

## Say out loud (3-5 sentences)
Analisis permutation importance menunjukkan bahwa durasi koneksi dan port tujuan paling menentukan keputusan model, terutama untuk memisahkan lalu lintas `allow` dari trafik yang diblokir. Namun untuk kasus langka `reset-both` dan `deny`, keduanya sama-sama memiliki durasi nol detik dan memakai port tujuan bernomor tinggi sehingga mudah tertukar. Di sini fitur `bytes` dan `bytes_sent` memberi sinyal pembeda karena `reset-both` rata-rata membawa byte sedikit lebih besar daripada `deny`, meskipun rentangnya masih tumpang tindih. Pengukuran berbasis permutasi ini lebih dapat dipercaya daripada impurity importance bawaan pohon yang bias terhadap port dengan banyak nilai unik.

## If the lecturer asks
Q: Mengapa permutation importance lebih dipilih daripada MDI bawaan Random Forest, dan fitur apa yang membuat `reset-both` sering tertukar dengan `deny`?
A: MDI cenderung bias pada fitur ber-kardinalitas tinggi seperti nomor port, sedangkan permutation importance mengukur langsung dampak pengacakan fitur terhadap macro-F1 data uji. Dari data latih terlihat `reset-both` dan `deny` sama-sama berdurasi `elapsed_time_sec = 0` dan port tujuan tinggi, sementara pembeda utamanya hanya pergeseran kecil di `bytes` (median 145 vs 66) yang masih saling tumpang tindih.
