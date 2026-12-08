"""Build docs/slides/final.pptx: the merged proposal + demo class deck.

Numbers come from results/, data/processed/freeze.json and results/counts.json.
Run: python tools/build_final_deck.py
"""

import json

import pandas as pd
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.util import Inches

from build_demo_deck import (
    CARD, CARD_HL, TEAL, TEAL_LIGHT, WHITE, MUTED, HEAD_FONT,
    bg, textbox, write, card, circle, heading, page_number, picture,
    comparison, metrics, freeze, rare_label,
)

from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RESULTS = ROOT / "results"
FIGURES = ROOT / "figures"
COUNTS = json.loads((RESULTS / "counts.json").read_text())
OUTPUT = ROOT / "docs" / "slides" / "final.pptx"
TOTAL = 13
DARK = RGBColor(0x0F, 0x24, 0x36)


def notes(slide, text):
    slide.notes_slide.notes_text_frame.text = text


def title_slide(prs):
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    bg(slide)
    frame = textbox(slide, 0.75, 0.95, 7.3, 3.3)
    write(frame, [
        ("KELOMPOK 6 · PEMBELAJARAN MESIN", {"size": 11, "bold": True, "color": TEAL_LIGHT}),
        ("Klasifikasi Multikelas", {"size": 36, "bold": True, "font": HEAD_FONT, "space_after": 0}),
        ("Internet Firewall Data", {"size": 36, "bold": True, "font": HEAD_FONT, "space_after": 14}),
        ("Memprediksi tindakan firewall pada koneksi jaringan, hanya dengan pembelajaran mesin klasik.",
         {"size": 13, "color": MUTED}),
        ("DATASET · UCI Internet Firewall Data (id 542), CC BY 4.0, DOI 10.24432/C5131M",
         {"size": 10.5, "color": TEAL_LIGHT, "space_after": 4}),
        ("MODEL · Random Forest, HistGradientBoosting, Logistic Regression, Stacking, Balanced Ensemble",
         {"size": 10.5, "color": TEAL_LIGHT}),
    ])
    card(slide, 8.35, 0.85, 4.25, 5.6, fill=WHITE, radius=0.04)
    frame = textbox(slide, 8.65, 1.1, 3.6, 0.4)
    write(frame, [("Anggota", {"size": 14, "bold": True, "color": DARK})])
    people = [
        ("1", "Muhamad Nafi' Mulyo", "5054251005 · ketua"),
        ("2", "Bima Satriawan", "5054251031 · data"),
        ("3", "Ahmad Zaki Fauzan Nabil", "5054251044 · Random Forest + stacking"),
        ("4", "Muhammad Nazwar Fakhrurrozy", "5054251040 · boosting + balanced ensemble"),
        ("5", "Rayyan Binar Ramadhan", "5054251025 · baseline + analisis error"),
    ]
    top = 1.62
    for number, name, role in people:
        circle(slide, 8.7, top + 0.06, 0.38, number)
        frame = textbox(slide, 9.25, top, 3.2, 0.7)
        write(frame, [
            (name, {"size": 10.5, "bold": True, "color": DARK}),
            (role, {"size": 9, "color": RGBColor(0x63, 0x71, 0x7C)}),
        ])
        top += 0.92
    page_number(slide, 1, TOTAL)
    notes(slide, (
        "Halo, kami Kelompok 6. Kami memakai Internet Firewall Data dari UCI: setiap baris adalah satu koneksi "
        "jaringan dan kami memprediksi tindakan firewall terhadap koneksi itu. Kami memakai pembelajaran mesin "
        "klasik dengan lima model: tiga model inti dan dua model tambahan yang fokus ke kelas langka reset-both. "
        "Setiap anggota memegang satu bagian pipeline. "
        "Q: Mengapa dataset ini? A: Masalah multikelas nyata dengan satu kelas sangat langka, sehingga terlihat "
        "mengapa akurasi saja tidak cukup."
    ))


def dataset_slide(prs):
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    bg(slide)
    heading(slide, "Gambaran Dataset", "data")
    stats = [
        (f"{COUNTS['n_rows']:,}".replace(",", "."), "sampel"),
        (str(COUNTS["n_features"]), "fitur"),
        (str(len(COUNTS["class_counts"])), "kelas"),
    ]
    for index, (value, label) in enumerate(stats):
        x = 0.75 + index * 2.35
        card(slide, x, 1.55, 2.1, 1.15)
        frame = textbox(slide, x + 0.18, 1.65, 1.8, 0.6)
        write(frame, [(value, {"size": 30, "bold": True, "font": HEAD_FONT, "color": TEAL_LIGHT})])
        frame = textbox(slide, x + 0.2, 2.28, 1.8, 0.3)
        write(frame, [(label, {"size": 11, "color": MUTED})])
    card(slide, 0.75, 2.95, 7.2, 3.9)
    frame = textbox(slide, 1.0, 3.1, 6.7, 0.4)
    write(frame, [("Jumlah sampel per kelas", {"size": 13, "bold": True})])
    counts = COUNTS["class_counts"]
    shares = COUNTS["class_share"]
    largest = max(counts.values())
    top = 3.6
    for label, value in counts.items():
        frame = textbox(slide, 1.0, top, 1.2, 0.3)
        write(frame, [(label, {"size": 11, "bold": True})])
        bar_w = 4.4 * (value / largest)
        shape = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(2.2), Inches(top + 0.03),
                                       Inches(max(bar_w, 0.08)), Inches(0.22))
        shape.adjustments[0] = 0.4
        shape.fill.solid(); shape.fill.fore_color.rgb = TEAL
        shape.line.fill.background(); shape.shadow.inherit = False
        frame = textbox(slide, 6.7, top - 0.02, 1.2, 0.3)
        write(frame, [(f"{value:,}".replace(",", "."), {"size": 10, "color": MUTED})], align=PP_ALIGN.RIGHT)
        top += 0.62
    frame = textbox(slide, 8.3, 2.95, 4.3, 3.9)
    write(frame, [
        ("Sangat tidak seimbang", {"size": 14, "bold": True, "color": TEAL_LIGHT}),
        (f"allow {counts['allow']:,}".replace(",", ".") + f" ({shares['allow']*100:.2f}%)".replace(".", ","),
         {"size": 12, "color": MUTED}),
        (f"reset-both hanya {counts['reset-both']} baris ({shares['reset-both']*100:.2f}%)".replace(".", ","),
         {"size": 12, "color": MUTED}),
        ("Model yang selalu menebak kelas mayoritas tetap terlihat akurat, tetapi gagal pada reset-both.",
         {"size": 12}),
        ("Karena itu evaluasi memakai metrik per kelas, bukan hanya accuracy.", {"size": 12}),
    ])
    page_number(slide, 2, TOTAL)
    notes(slide, (
        "Dataset memuat catatan koneksi jaringan dengan 11 fitur numerik dan satu label tindakan. Distribusinya "
        "sangat tidak seimbang: allow di atas 57 persen, sedangkan reset-both kurang dari 0,1 persen. Model yang "
        "mengabaikan kelas langka tetap terlihat akurat, jadi evaluasi harus per kelas. "
        "Q: Mengapa ketimpangan penting? A: Karena akurasi tinggi bisa menutupi kegagalan total pada reset-both."
    ))


def profile_slide(prs):
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    bg(slide)
    heading(slide, "Gambaran Fitur", "profiling data")
    card(slide, 0.6, 1.55, 8.55, 5.45, fill=WHITE, radius=0.03)
    picture(slide, FIGURES / "data_profile.png", 0.72, 1.66, 8.3, 5.2)
    frame = textbox(slide, 9.45, 1.65, 3.2, 5.2)
    write(frame, [
        ("11 fitur numerik", {"size": 13, "bold": True}),
        ("4 kolom port", {"size": 11, "bold": True, "color": TEAL_LIGHT}),
        ("source, destination, NAT source, NAT destination", {"size": 10.5, "color": MUTED}),
        ("Volume trafik", {"size": 11, "bold": True, "color": TEAL_LIGHT}),
        ("bytes, bytes_sent, bytes_received; packets, pkts_sent, pkts_received", {"size": 10.5, "color": MUTED}),
        ("Durasi", {"size": 11, "bold": True, "color": TEAL_LIGHT}),
        ("elapsed_time_sec", {"size": 10.5, "color": MUTED}),
        ("Label", {"size": 11, "bold": True, "color": TEAL_LIGHT}),
        ("action: allow, deny, drop, reset-both", {"size": 10.5, "color": MUTED}),
    ])
    page_number(slide, 3, TOTAL)
    notes(slide, (
        "Profiling menunjukkan sebagian besar baris berkumpul di beberapa port dan byte yang sangat kecil. "
        "Empat kolom port memberi konteks layanan, enam kolom volume menggambarkan besar trafik, dan durasi "
        "memisahkan koneksi panjang dari yang berdurasi nol detik. Label action punya empat nilai, dengan "
        "reset-both sangat jarang."
    ))


def method_slide(prs):
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    bg(slide)
    heading(slide, "Metode dan Model", "lima model")
    rows = [
        ("Random Forest", "Gabungan banyak pohon keputusan; menangkap pola nonlinier.", "model inti"),
        ("HistGradientBoosting", "Pohon bertahap yang memperbaiki kesalahan sebelumnya.", "model inti"),
        ("Logistic Regression", "Baseline linear yang sederhana dan mudah ditafsirkan.", "model inti"),
        ("Stacking Ensemble", "Meta-learner di atas prediksi out-of-fold; menajamkan kasus langka.", "fokus reset-both"),
        ("Balanced Ensemble", "Voting dengan class weighting dan balanced sampling.", "fokus reset-both"),
    ]
    top = 1.62
    for name, detail, tag in rows:
        card(slide, 0.75, top, 11.8, 0.9)
        frame = textbox(slide, 1.0, top + 0.13, 4.0, 0.3)
        write(frame, [(name, {"size": 14, "bold": True})])
        frame = textbox(slide, 4.9, top + 0.18, 5.4, 0.5)
        write(frame, [(detail, {"size": 11.5, "color": MUTED})])
        frame = textbox(slide, 10.45, top + 0.25, 1.85, 0.4)
        write(frame, [(tag, {"size": 10.5, "bold": True, "color": TEAL_LIGHT})], align=PP_ALIGN.RIGHT)
        top += 0.98
    frame = textbox(slide, 0.75, 6.65, 11.8, 0.5)
    write(frame, [("Semua model memakai protokol yang sama; terbaik dipilih dari CV macro-F1, bukan skor test.",
                   {"size": 11.5, "color": MUTED})])
    page_number(slide, 4, TOTAL)
    notes(slide, (
        "Kami punya tiga model inti dengan karakter berbeda: Random Forest, HistGradientBoosting, dan Logistic "
        "Regression sebagai baseline. Dua model tambahan fokus ke reset-both: stacking memakai prediksi "
        "out-of-fold dari model-model dasar, dan balanced ensemble memakai class weighting serta balanced "
        "sampling. Semua mengikuti protokol validasi yang sama agar perbandingannya adil."
    ))


def flow_slide(prs):
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    bg(slide)
    heading(slide, "Diagram Alur", "pipeline")
    card(slide, 0.6, 1.55, 9.3, 5.45, fill=WHITE, radius=0.03)
    picture(slide, FIGURES / "flowchart.png", 0.72, 1.66, 9.05, 5.2)
    frame = textbox(slide, 10.15, 1.7, 2.55, 5.0)
    write(frame, [
        ("Urutan tetap", {"size": 12, "bold": True, "color": TEAL_LIGHT}),
        ("duplikat dibuang sebelum split", {"size": 10.5, "color": MUTED}),
        ("train 80% untuk CV 5-fold", {"size": 10.5, "color": MUTED}),
        ("test 20% dikunci, diskor sekali", {"size": 10.5, "color": MUTED}),
        ("refit seluruh train", {"size": 10.5, "color": MUTED}),
        ("pilih model dari CV macro-F1", {"size": 10.5, "color": MUTED}),
    ])
    page_number(slide, 5, TOTAL)
    notes(slide, (
        "Alur dimulai dari tabel mentah, duplikat persis dibuang sebelum pemisahan, lalu split stratifikasi 80/20 "
        "dengan seed 42. Semua penyetelan terjadi pada train lewat 5-fold cross-validation. Setelah parameter "
        "terpilih, setiap model di-refit pada seluruh train dan test diskor satu kali. Perbandingan dan pemilihan "
        "model memakai CV macro-F1."
    ))


def scenario_slide(prs):
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    bg(slide)
    heading(slide, "Skenario Pengujian", "protokol")
    steps = [
        "Hapus duplikat persis sebelum data dibagi.",
        "Split stratifikasi 80/20, seed 42.",
        "5-fold StratifiedKFold pada train, skor macro-F1.",
        "Refit pada seluruh train dengan parameter terbaik CV.",
        "Skor test sekali per model; pilih model dari CV.",
    ]
    top = 1.62
    for index, text in enumerate(steps, start=1):
        card(slide, 0.75, top, 7.0, 0.86)
        circle(slide, 0.95, top + 0.2, 0.46, index)
        frame = textbox(slide, 1.62, top + 0.2, 5.9, 0.5)
        write(frame, [(text, {"size": 12})])
        top += 0.96
    freeze_data = freeze()
    card(slide, 8.1, 1.62, 4.45, 4.2)
    frame = textbox(slide, 8.4, 1.82, 3.9, 0.4)
    write(frame, [("Pembagian data", {"size": 13, "bold": True})])
    frame = textbox(slide, 8.4, 2.35, 3.9, 0.6)
    write(frame, [(f"{freeze_data['n_train']:,}".replace(",", "."), {"size": 26, "bold": True,
                                                                     "font": HEAD_FONT, "color": TEAL_LIGHT})])
    frame = textbox(slide, 8.4, 2.85, 3.9, 0.3)
    write(frame, [("baris train · 5 fold CV", {"size": 10, "color": MUTED})])
    frame = textbox(slide, 8.4, 3.35, 3.9, 0.6)
    write(frame, [(f"{freeze_data['n_test']:,}".replace(",", "."), {"size": 26, "bold": True,
                                                                    "font": HEAD_FONT})])
    frame = textbox(slide, 8.4, 3.85, 3.9, 0.3)
    write(frame, [("baris test · diskor sekali", {"size": 10, "color": MUTED})])
    page_number(slide, 6, TOTAL)
    notes(slide, (
        "Skenario pengujian mengikuti lima langkah. Duplikat dibuang dulu supaya tidak ada baris yang bocor ke "
        "train dan test. Split memakai seed tetap dan stratifikasi. Penyetelan hanya pada train lewat lima "
        "lipatan. Test disimpan sampai model akhir siap dan hanya dinilai sekali. "
        "Q: Bagaimana test dilindungi? A: Semua keputusan memakai CV pada train; test hanya untuk laporan akhir."
    ))


def metrics_slide(prs):
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    bg(slide)
    heading(slide, "Metrik Evaluasi", "kenapa recall")
    cards = [
        ("Recall", "Fokus utama. Berapa banyak reset-both yang berhasil ditangkap; satu kasus lolos adalah risiko nyata.",
         "reset-both hanya 11 baris test"),
        ("Weighted-F1", "Menjaga gambaran performa pada proporsi trafik sebenarnya; bisa tinggi walau kelas langka terlewat.",
         "stabilitas trafik umum"),
        ("Confusion Matrix", "Menunjukkan ke mana kesalahan pergi: reset-both yang diprediksi deny, dan sebaliknya.",
         "bukti error per sel"),
    ]
    top = 1.65
    for title, detail, tag in cards:
        card(slide, 0.75, top, 11.8, 1.28)
        frame = textbox(slide, 1.0, top + 0.16, 3.0, 0.35)
        write(frame, [(title, {"size": 16, "bold": True, "color": TEAL_LIGHT})])
        frame = textbox(slide, 4.0, top + 0.17, 6.9, 0.8)
        write(frame, [(detail, {"size": 11.5, "color": MUTED})])
        frame = textbox(slide, 10.9, top + 0.42, 1.4, 0.4)
        write(frame, [(tag, {"size": 9.5, "color": MUTED})], align=PP_ALIGN.RIGHT)
        top += 1.38
    frame = textbox(slide, 0.75, 5.85, 11.8, 0.9)
    write(frame, [
        ("macro-F1 tetap dipakai untuk memilih model lewat CV; recall, weighted-F1, dan confusion matrix "
         "dipakai untuk menjelaskan hasil.", {"size": 12, "bold": True}),
        ("Accuracy ~99,8% terlihat bagus karena allow, deny, dan drop mendominasi.", {"size": 11, "color": MUTED}),
    ])
    page_number(slide, 7, TOTAL)
    notes(slide, (
        "Accuracy saja menyesatkan pada data tidak seimbang. Untuk firewall, recall pada reset-both adalah "
        "metrik terpenting: berapa banyak kasus langka yang tertangkap. Weighted-F1 menunjukkan dampak pada "
        "trafik umum, dan confusion matrix menunjukkan jenis kesalahannya. Pemilihan model tetap memakai "
        "macro-F1 dari CV agar test tidak dipakai memilih."
    ))


def emphasis_slide(prs, comp, rare):
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    bg(slide)
    heading(slide, "Lima Poin yang Kami Tekankan", "apa yang mau ditekankan")
    by_name = comp.set_index("model")
    misses = {}
    for name in by_name.index:
        data = metrics(name)
        labels = data["labels"]
        matrix = data["test"]["confusion_matrix"]
        misses[name] = matrix[labels.index(rare)][labels.index("deny")]
    support = freeze()["class_counts_test"][rare]
    stacked = by_name.loc["stacking"]
    forest = by_name.loc["rf"]
    rows = [
        ("Dua model tambahan",
         "stacking dan balanced_ensemble fokus ke reset-both; model standar sering mengirimnya ke deny.", "2 model"),
        ("Confusion matrix adalah buktinya",
         f"Miss {rare} ke deny: RF {misses['rf']}, GB {misses['gb']}, LogReg {misses['logreg']}; "
         f"balanced {misses['balanced_ensemble']}, stacking {misses['stacking']}.", f"{support} baris uji"),
        ("Recall = metrik evaluasi terpenting",
         f"stacking mencapai {stacked[f'recall_{rare}']:.4f}, RF {forest[f'recall_{rare}']:.4f}.",
         f"{stacked[f'recall_{rare}']:.2f}"),
        ("Weighted-F1 menjaga trafik umum",
         f"RF {forest['test_weighted_f1']:.4f}, stacking {stacked['test_weighted_f1']:.4f}: "
         "recall naik, tetapi ada biaya.", "trade-off"),
        ("Kenapa kami membangun ini",
         "Akurasi dan weighted-F1 tinggi menyembunyikan miss kelas langka; pemilihan model tetap CV macro-F1.",
         "CV, bukan test"),
    ]
    top = 1.62
    for index, (title, detail, tag) in enumerate(rows, start=1):
        card(slide, 0.75, top, 11.8, 0.98)
        circle(slide, 0.95, top + 0.24, 0.5, index)
        frame = textbox(slide, 1.65, top + 0.11, 8.1, 0.8)
        write(frame, [
            (title, {"size": 15, "bold": True}),
            (detail, {"size": 11.5, "color": MUTED, "space_after": 0}),
        ])
        frame = textbox(slide, 9.95, top + 0.3, 2.4, 0.4)
        write(frame, [(tag, {"size": 13, "bold": True, "color": TEAL_LIGHT})], align=PP_ALIGN.RIGHT)
        top += 1.05
    page_number(slide, 8, TOTAL)
    notes(slide, (
        "Lima poin ini adalah benang merah demo. Pertama, kami menambah dua model yang fokus ke reset-both. "
        "Kedua, confusion matrix menunjukkan model standar sering mengirim reset-both ke deny. Ketiga, recall "
        "adalah metrik terpenting untuk risiko firewall. Keempat, weighted-F1 menunjukkan trade-off pada trafik "
        "umum. Kelima, pemilihan model tetap memakai CV macro-F1, bukan skor test."
    ))


def comparison_slide(prs, comp, rare):
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    bg(slide)
    heading(slide, "Perbandingan 5 Model", "hasil")
    columns = ["Model", "CV macro-F1", "Recall macro", f"recall {rare}", "Weighted-F1"]
    table_shape = slide.shapes.add_table(len(comp) + 1, len(columns), Inches(0.75), Inches(1.75),
                                         Inches(11.8), Inches(4.4))
    table = table_shape.table
    table.first_row = False
    table.horz_banding = False
    for i, width in enumerate([3.0, 2.3, 2.2, 2.3, 2.0]):
        table.columns[i].width = Inches(width)
    for r in range(len(comp) + 1):
        table.rows[r].height = Inches(0.62 if r else 0.58)
    for c, label in enumerate(columns):
        cell = table.cell(0, c)
        cell.fill.solid(); cell.fill.fore_color.rgb = TEAL
        cell.margin_left = Inches(0.12); cell.margin_right = Inches(0.08)
        cell.vertical_anchor = MSO_ANCHOR.MIDDLE
        write(cell.text_frame, [(label, {"size": 11.5, "bold": True})],
              align=PP_ALIGN.LEFT if c == 0 else PP_ALIGN.CENTER)
    for r, (_, row) in enumerate(comp.iterrows(), start=1):
        highlight = row["rank_by_cv"] == 1
        values = [row["model"], f"{row['cv_macro_f1_mean']:.4f} ± {row['cv_macro_f1_std']:.4f}",
                  f"{row['recall_macro']:.4f}", f"{row[f'recall_{rare}']:.4f}",
                  f"{row['test_weighted_f1']:.4f}"]
        for c, value in enumerate(values):
            cell = table.cell(r, c)
            cell.fill.solid()
            cell.fill.fore_color.rgb = CARD_HL if highlight else CARD
            cell.margin_left = Inches(0.12); cell.margin_right = Inches(0.08)
            cell.vertical_anchor = MSO_ANCHOR.MIDDLE
            bold = c == 0 or (c == 3 and row["model"] == "stacking")
            color = TEAL_LIGHT if c == 3 and row["model"] == "stacking" else WHITE
            write(cell.text_frame, [(str(value), {"size": 12.5, "bold": bold, "color": color})],
                  align=PP_ALIGN.LEFT if c == 0 else PP_ALIGN.CENTER, space_after=0)
    frame = textbox(slide, 0.75, 6.45, 11.8, 0.4)
    write(frame, [("Peringkat memakai CV macro-F1. Skor test dilaporkan, tidak dipakai memilih.",
                   {"size": 11.5, "color": MUTED})])
    page_number(slide, 9, TOTAL)
    notes(slide, (
        "Tabel ini merangkum kelima model. Random Forest memimpin CV macro-F1, diikuti balanced ensemble. "
        "Stacking punya recall reset-both tertinggi tetapi CV macro-F1 lebih rendah. Perhatikan bahwa accuracy "
        "dan weighted-F1 tinggi untuk semua model, sehingga perbedaan sebenarnya terlihat di recall kelas langka."
    ))


def best_model_slide(prs, comp, rare):
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    bg(slide)
    heading(slide, "Model Terbaik dan Trade-off-nya", "keputusan")
    best, second = comp.iloc[0], comp.iloc[1]
    gap = best["cv_macro_f1_mean"] - second["cv_macro_f1_mean"]
    tied = gap < max(best["cv_macro_f1_std"], second["cv_macro_f1_std"])
    recall_best = comp.loc[comp[f"recall_{rare}"].idxmax()]
    left = textbox(slide, 0.75, 1.7, 7.5, 5.0)
    lines = [
        (f"{best['model']} vs {second['model']}", {"size": 18, "bold": True}),
        (f"Δ CV macro-F1 = {gap:.4f}, lebih kecil dari SD ({best['cv_macro_f1_std']:.4f} dan "
         f"{second['cv_macro_f1_std']:.4f}) → statistik seri.", {"size": 13, "color": MUTED}),
    ]
    if tied:
        lines.append(("Tie-break memakai kesederhanaan, kecepatan, dan recall pada kelas langka.",
                      {"size": 13, "color": MUTED}))
    lines += [
        (f"{best['model']}: recall {rare} {best[f'recall_{rare}']:.4f}, weighted-F1 {best['test_weighted_f1']:.4f}",
         {"size": 13}),
        (f"{second['model']}: recall {rare} {second[f'recall_{rare}']:.4f}, weighted-F1 {second['test_weighted_f1']:.4f}",
         {"size": 13}),
        (f"{recall_best['model']}: recall {rare} {recall_best[f'recall_{rare}']:.4f} tertinggi, "
         f"tetapi weighted-F1 {recall_best['test_weighted_f1']:.4f}.", {"size": 13}),
        ("Pemilihan model tetap CV macro-F1, bukan skor test.", {"size": 13, "bold": True}),
    ]
    write(left, lines)
    card(slide, 8.55, 1.8, 4.0, 4.4, fill=CARD)
    frame = textbox(slide, 8.9, 2.15, 3.3, 0.4)
    write(frame, [("Trade-off", {"size": 12, "bold": True, "color": TEAL_LIGHT})])
    frame = textbox(slide, 8.9, 2.65, 3.3, 1.1)
    write(frame, [(f"{recall_best[f'recall_{rare}']:.2f}", {"size": 54, "bold": True,
                                                            "font": HEAD_FONT, "space_after": 0})])
    frame = textbox(slide, 8.9, 3.8, 3.3, 1.9)
    write(frame, [
        (f"recall {rare} stacking", {"size": 12, "color": MUTED}),
        (f"weighted-F1 {recall_best['test_weighted_f1']:.4f}", {"size": 14, "bold": True}),
        ("Recall tertinggi, tetapi bukan model pilihan CV.", {"size": 11, "color": MUTED}),
    ])
    page_number(slide, 10, TOTAL)
    notes(slide, (
        "Random Forest dan balanced ensemble praktis seri: selisih CV lebih kecil dari standar deviasinya. "
        "Tie-break memakai kesederhanaan, kecepatan, dan recall. Stacking memang punya recall reset-both "
        "tertinggi, tetapi weighted-F1 dan CV macro-F1-nya lebih rendah, jadi itu trade-off yang kami laporkan, "
        "bukan alasan memilih model dari skor test."
    ))


def confusion_slide(prs, comp, rare):
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    bg(slide)
    heading(slide, f"Confusion Matrix: ke Mana {rare} Pergi?", "bukti error")
    card(slide, 0.6, 1.6, 7.4, 5.25, fill=WHITE, radius=0.03)
    picture(slide, FIGURES / "confusion_stacking.png", 0.72, 1.72, 7.15, 5.0)
    names = ["rf", "balanced_ensemble", "stacking"]
    misses = []
    for name in names:
        data = metrics(name)
        labels = data["labels"]
        misses.append(data["test"]["confusion_matrix"][labels.index(rare)][labels.index("deny")])
    support = freeze()["class_counts_test"][rare]
    right = textbox(slide, 8.35, 1.75, 4.2, 4.8)
    write(right, [
        (f"Support {rare}: {support} baris uji.", {"size": 14, "bold": True}),
        (f"Miss ke deny — RF {misses[0]}, balanced ensemble {misses[1]}, stacking {misses[2]}.",
         {"size": 13, "color": MUTED}),
        ("Stacking paling sedikit melewatkan, tetapi memindahkan 51 baris deny ke reset-both.",
         {"size": 13, "color": MUTED}),
        ("Recall harus dibaca bersama confusion matrix dan precision, bukan sendirian.",
         {"size": 13, "color": MUTED}),
    ])
    page_number(slide, 11, TOTAL)
    notes(slide, (
        "Confusion matrix stacking menunjukkan error utama: dari 11 reset-both, 3 masuk ke deny. Model standar "
        "melewatkan lebih banyak. Tetapi stacking juga memindahkan 51 baris deny ke reset-both, yang menjelaskan "
        "kenapa weighted-F1-nya turun. Recall selalu dibaca bersama confusion matrix dan precision."
    ))


def features_slide(prs):
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    bg(slide)
    heading(slide, "Fitur Paling Berpengaruh", "analisis fitur")
    card(slide, 0.6, 1.6, 8.3, 5.3, fill=WHITE, radius=0.03)
    picture(slide, FIGURES / "feature_importance.png", 0.75, 1.75, 8.0, 5.0)
    top = pd.read_csv(RESULTS / "feature_importance.csv").head(3)
    right = textbox(slide, 9.25, 1.8, 3.3, 4.8)
    write(right, [
        ("Tiga teratas", {"size": 14, "bold": True}),
        (f"{top.iloc[0]['feature']} ({top.iloc[0]['perm_importance_mean']:.4f})",
         {"size": 12, "color": MUTED}),
        (f"{top.iloc[1]['feature']} ({top.iloc[1]['perm_importance_mean']:.4f})",
         {"size": 12, "color": MUTED}),
        (f"{top.iloc[2]['feature']} ({top.iloc[2]['perm_importance_mean']:.4f})",
         {"size": 12, "color": MUTED}),
        ("Durasi dan port memisahkan allow dari trafik yang diblokir; reset-both dan deny sama-sama "
         "berdurasi 0 detik sehingga mudah tertukar.", {"size": 12}),
        ("Permutation importance lebih andal daripada MDI yang bias ke port bernilai unik.",
         {"size": 12, "color": MUTED}),
    ])
    page_number(slide, 12, TOTAL)
    notes(slide, (
        "Permutation importance menunjukkan durasi dan port tujuan paling menentukan. Keduanya memisahkan allow "
        "dari trafik yang diblokir. Namun reset-both dan deny sama-sama sering berdurasi nol dan memakai port "
        "tinggi, sehingga sulit dipisahkan. Permutation importance lebih dapat dipercaya daripada impurity "
        "importance yang bias ke port dengan banyak nilai unik."
    ))


def team_slide(prs):
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    bg(slide)
    heading(slide, "Pembagian Tugas dan Pelajaran", "cara kerja")
    people = [
        ("Bima", "A · data, freeze, audit kebocoran",
         "Hapus duplikat sebelum split; hash split membuat perubahan data terdeteksi."),
        ("Zaki", "B · Random Forest, stacking, fitur",
         "Impurity importance bias ke port; permutation importance yang menentukan cerita fitur."),
        ("Nazwar", "C · protokol, boosting, balanced ensemble",
         "Class weighting menaikkan recall langka, tetapi belum tentu macro-F1 CV."),
        ("Rayyan", "D · metrik, baseline, analisis error",
         "Akurasi tinggi menyembunyikan kegagalan kelas langka."),
        ("Nafi", "ketua · runner, integrasi, submission",
         "Kontrak harus ditegakkan test; artefak generated diregenerasi, bukan dimerge manual."),
    ]
    top = 1.62
    for index, (name, role, lesson) in enumerate(people, start=1):
        card(slide, 0.75, top, 11.8, 0.98)
        circle(slide, 0.95, top + 0.24, 0.5, index)
        frame = textbox(slide, 1.65, top + 0.1, 3.2, 0.8)
        write(frame, [
            (name, {"size": 14, "bold": True}),
            (role, {"size": 10.5, "color": TEAL_LIGHT}),
        ])
        frame = textbox(slide, 5.0, top + 0.2, 7.3, 0.7)
        write(frame, [(lesson, {"size": 11.5, "color": MUTED})])
        top += 1.05
    page_number(slide, 13, TOTAL)
    notes(slide, (
        "Lima orang, lima irisan vertikal: data, Random Forest dan stacking, protokol dan balanced ensemble, "
        "metrik dan error analysis, serta integrasi. Setiap orang bisa menjelaskan bagiannya. Pelajaran utama: "
        "nilai kelas langka terlihat dari recall, bukan accuracy, dan kerja paralel hanya aman kalau kontrak "
        "ditegakkan test."
    ))


def main():
    prs = Presentation()
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)
    comp = comparison()
    rare = rare_label()
    title_slide(prs)
    dataset_slide(prs)
    profile_slide(prs)
    method_slide(prs)
    flow_slide(prs)
    scenario_slide(prs)
    metrics_slide(prs)
    emphasis_slide(prs, comp, rare)
    comparison_slide(prs, comp, rare)
    best_model_slide(prs, comp, rare)
    confusion_slide(prs, comp, rare)
    features_slide(prs)
    team_slide(prs)
    prs.save(OUTPUT)
    print(f"Wrote {OUTPUT.relative_to(ROOT)} ({len(prs.slides)} slides)")


if __name__ == "__main__":
    main()
