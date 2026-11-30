# Klasifikasi Multikelas Internet Firewall Data
Owner: nafi
Source files: docs/00-shared-contracts.md, docs/prd/PRD-nafi-captain.md

## On the slide (max 5 bullets)
- Kelompok 6 · Pembelajaran Mesin
- Tugas: memprediksi tindakan firewall pada koneksi jaringan, hanya dengan pembelajaran mesin klasik
- Dataset: UCI Internet Firewall Data (id 542), CC BY 4.0, DOI 10.24432/C5131M
- Model: Random Forest, Gradient Boosting, Logistic Regression
- Anggota:
  - Muhamad Nafi' Mulyo (5054251005), ketua
  - Bima Satriawan (5054251031), data
  - Ahmad Zaki Fauzan Nabil (5054251044), Random Forest
  - Muhammad Nazwar Fakhrurrozy (5054251040), Gradient Boosting dan protokol
  - Rayyan Binar Ramadhan (5054251025), baseline dan analisis kesalahan

## Figure
none

## Say out loud (3-5 sentences)
Halo, kami Kelompok 6, dan proyek kami memakai Internet Firewall Data dari repositori UCI. Setiap baris adalah satu koneksi jaringan, dan tujuan kami adalah memprediksi tindakan yang diambil firewall terhadap koneksi tersebut. Kami hanya memakai pembelajaran mesin klasik dengan tiga model: Random Forest, Gradient Boosting, dan Logistic Regression. Kami berlima masing-masing memegang satu bagian pipeline, sehingga setiap anggota bisa menjelaskan bagiannya sendiri.

## If the lecturer asks
Q: Mengapa memilih dataset ini?
A: Ini masalah multikelas nyata dengan satu kelas yang langka, sehingga terlihat mengapa akurasi saja tidak cukup dan mengapa kami melaporkan macro-F1.
