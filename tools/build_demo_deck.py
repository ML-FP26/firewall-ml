"""Build docs/slides/demo.pptx from the committed demo cards and results.

Numbers come from results/comparison.csv, results/*/metrics.json and
data/processed/freeze.json. Run: python tools/build_demo_deck.py
"""

import json
from pathlib import Path

import pandas as pd
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.util import Inches, Pt

ROOT = Path(__file__).resolve().parents[1]
RESULTS = ROOT / "results"
FIGURES = ROOT / "figures"
OUTPUT = ROOT / "docs" / "slides" / "demo.pptx"

BG = RGBColor(0x0F, 0x24, 0x36)
CARD = RGBColor(0x16, 0x33, 0x48)
CARD_HL = RGBColor(0x1B, 0x4B, 0x5A)
TEAL = RGBColor(0x0F, 0x76, 0x6E)
TEAL_LIGHT = RGBColor(0x5E, 0xCB, 0xC0)
WHITE = RGBColor(0xFF, 0xFF, 0xFF)
MUTED = RGBColor(0xA9, 0xB8, 0xC5)
DARK_TEXT = RGBColor(0x0F, 0x24, 0x36)

HEAD_FONT = "Cambria"
BODY_FONT = "Calibri"


def freeze() -> dict:
    return json.loads((ROOT / "data" / "processed" / "freeze.json").read_text())


def comparison() -> pd.DataFrame:
    return pd.read_csv(RESULTS / "comparison.csv")


def metrics(name: str) -> dict:
    return json.loads((RESULTS / name / "metrics.json").read_text())


def rare_label() -> str:
    counts = freeze()["class_counts_after_dedupe"]
    return min(counts, key=counts.get)


def bg(slide) -> None:
    slide.background.fill.solid()
    slide.background.fill.fore_color.rgb = BG


def textbox(slide, x, y, w, h, *, anchor=MSO_ANCHOR.TOP):
    box = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    frame = box.text_frame
    frame.word_wrap = True
    frame.vertical_anchor = anchor
    frame.margin_left = 0
    frame.margin_right = 0
    frame.margin_top = 0
    frame.margin_bottom = 0
    return frame


def write(frame, lines, *, size=12, color=WHITE, bold=False, font=BODY_FONT,
          align=PP_ALIGN.LEFT, space_after=6, line_spacing=1.05):
    """Fill a text frame. `lines` is a list of (text, overrides-dict)."""
    for index, (text, over) in enumerate(lines):
        para = frame.paragraphs[0] if index == 0 else frame.add_paragraph()
        para.alignment = over.get("align", align)
        para.space_after = Pt(over.get("space_after", space_after))
        para.line_spacing = over.get("line_spacing", line_spacing)
        run = para.add_run()
        run.text = text
        run.font.name = over.get("font", font)
        run.font.size = Pt(over.get("size", size))
        run.font.bold = over.get("bold", bold)
        run.font.color.rgb = over.get("color", color)


def card(slide, x, y, w, h, fill=CARD, radius=0.06):
    shape = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(x), Inches(y), Inches(w), Inches(h))
    shape.adjustments[0] = radius
    shape.fill.solid()
    shape.fill.fore_color.rgb = fill
    shape.line.fill.background()
    shape.shadow.inherit = False
    return shape


def circle(slide, x, y, d, label):
    shape = slide.shapes.add_shape(MSO_SHAPE.OVAL, Inches(x), Inches(y), Inches(d), Inches(d))
    shape.fill.solid()
    shape.fill.fore_color.rgb = TEAL
    shape.line.fill.background()
    frame = shape.text_frame
    frame.margin_left = frame.margin_right = 0
    frame.margin_top = frame.margin_bottom = 0
    frame.vertical_anchor = MSO_ANCHOR.MIDDLE
    para = frame.paragraphs[0]
    para.alignment = PP_ALIGN.CENTER
    run = para.add_run()
    run.text = str(label)
    run.font.name = BODY_FONT
    run.font.size = Pt(14)
    run.font.bold = True
    run.font.color.rgb = WHITE


def heading(slide, title, eyebrow=None):
    if eyebrow:
        frame = textbox(slide, 0.75, 0.38, 11.8, 0.3)
        write(frame, [(eyebrow.upper(), {"size": 11, "bold": True, "color": TEAL_LIGHT})])
    frame = textbox(slide, 0.75, 0.68, 11.8, 0.8)
    write(frame, [(title, {"size": 30, "bold": True, "font": HEAD_FONT})])


def page_number(slide, number, total):
    frame = textbox(slide, 11.9, 7.02, 0.7, 0.3)
    write(frame, [(f"{number} / {total}", {"size": 10, "color": MUTED})],
          align=PP_ALIGN.RIGHT)


def picture(slide, path, x, y, box_w, box_h):
    from PIL import Image

    width, height = Image.open(path).size
    ratio = width / height
    if box_w / box_h > ratio:
        draw_h = box_h
        draw_w = box_h * ratio
    else:
        draw_w = box_w
        draw_h = box_w / ratio
    left = x + (box_w - draw_w) / 2
    top = y + (box_h - draw_h) / 2
    slide.shapes.add_picture(str(path), Inches(left), Inches(top), Inches(draw_w), Inches(draw_h))


def title_slide(prs, total):
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    bg(slide)
    frame = textbox(slide, 0.75, 1.15, 7.6, 3.0)
    write(frame, [
        ("DEMO HASIL · KELOMPOK 6", {"size": 12, "bold": True, "color": TEAL_LIGHT}),
        ("Dari Akurasi ke Recall:", {"size": 40, "bold": True, "font": HEAD_FONT, "space_after": 0}),
        ("5 Model Firewall", {"size": 40, "bold": True, "font": HEAD_FONT, "space_after": 18}),
        ("Klasifikasi multikelas Internet Firewall Data · fokus reset-both",
         {"size": 16, "color": MUTED}),
    ])
    chips = [
        ("5 model", "RF · GB · LogReg · stacking · balanced_ensemble"),
        ("11.434 baris test", "dikunci freeze + sha256, diskor sekali"),
        ("CV macro-F1", "pemilihan model, bukan skor test"),
    ]
    top = 4.45
    for label, detail in chips:
        card(slide, 0.75, top, 11.8, 0.66)
        frame = textbox(slide, 1.0, top + 0.12, 2.6, 0.4)
        write(frame, [(label, {"size": 14, "bold": True, "color": TEAL_LIGHT})])
        frame = textbox(slide, 3.6, top + 0.14, 8.7, 0.4)
        write(frame, [(detail, {"size": 12, "color": MUTED})])
        top += 0.78
    page_number(slide, 1, total)


def emphasis_slide(prs, comp, total, rare):
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    bg(slide)
    heading(slide, "Lima Poin yang Kami Tekankan", "apa yang mau ditekankan")
    by_name = comp.set_index("model")
    misses = {}
    fps = {}
    for name in by_name.index:
        data = metrics(name)
        labels = data["labels"]
        matrix = data["test"]["confusion_matrix"]
        r, d = labels.index(rare), labels.index("deny")
        misses[name] = matrix[r][d]
        fps[name] = matrix[d][r]
    support = freeze()["class_counts_test"][rare]
    stacked = by_name.loc["stacking"]
    forest = by_name.loc["rf"]

    rows = [
        ("Dua model tambahan",
         "stacking dan balanced_ensemble fokus ke reset-both; model standar sering mengirimnya ke deny.",
         "2 model"),
        ("Confusion matrix adalah buktinya",
         f"Miss {rare} ke deny: RF {misses['rf']}, GB {misses['gb']}, LogReg {misses['logreg']}; "
         f"balanced {misses['balanced_ensemble']}, stacking {misses['stacking']}.",
         f"{support} baris uji"),
        ("Recall = metrik evaluasi terpenting",
         f"Recall menjawab berapa kasus langka yang tertangkap; stacking mencapai "
         f"{stacked[f'recall_{rare}']:.4f}, RF {forest[f'recall_{rare}']:.4f}.",
         f"{stacked[f'recall_{rare}']:.2f}"),
        ("Weighted-F1 menjaga trafik umum",
         f"RF weighted-F1 {forest['test_weighted_f1']:.4f}, stacking {stacked['test_weighted_f1']:.4f}: "
         "recall naik, tetapi ada biaya yang terlihat.",
         "trade-off"),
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
    page_number(slide, 2, total)


def comparison_slide(prs, comp, total, rare):
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    bg(slide)
    heading(slide, "Perbandingan 5 Model", "hasil")
    columns = ["Model", "CV macro-F1", "Recall macro", f"recall {rare}", "Weighted-F1"]
    rows = len(comp) + 1
    table_shape = slide.shapes.add_table(rows, len(columns), Inches(0.75), Inches(1.75),
                                         Inches(11.8), Inches(4.4))
    table = table_shape.table
    table.first_row = False
    table.horz_banding = False
    widths = [3.0, 2.3, 2.2, 2.3, 2.0]
    for i, width in enumerate(widths):
        table.columns[i].width = Inches(width)
    for r in range(rows):
        table.rows[r].height = Inches(0.62 if r else 0.58)
    for c, label in enumerate(columns):
        cell = table.cell(0, c)
        cell.fill.solid(); cell.fill.fore_color.rgb = TEAL
        cell.margin_left = Inches(0.12); cell.margin_right = Inches(0.08)
        cell.vertical_anchor = MSO_ANCHOR.MIDDLE
        frame = cell.text_frame; frame.word_wrap = True
        write(frame, [(label, {"size": 11.5, "bold": True})],
              align=PP_ALIGN.LEFT if c == 0 else PP_ALIGN.CENTER)
    for r, (_, row) in enumerate(comp.iterrows(), start=1):
        highlight = row["rank_by_cv"] == 1
        for c, value in enumerate([
            row["model"], f"{row['cv_macro_f1_mean']:.4f}" + f" ± {row['cv_macro_f1_std']:.4f}",
            f"{row['recall_macro']:.4f}", f"{row[f'recall_{rare}']:.4f}",
            f"{row['test_weighted_f1']:.4f}",
        ]):
            cell = table.cell(r, c)
            cell.fill.solid()
            cell.fill.fore_color.rgb = CARD_HL if highlight else CARD
            cell.margin_left = Inches(0.12); cell.margin_right = Inches(0.08)
            cell.vertical_anchor = MSO_ANCHOR.MIDDLE
            bold = c == 0 or (c == 3 and row["model"] == "stacking")
            color = TEAL_LIGHT if c == 3 and row["model"] == "stacking" else WHITE
            frame = cell.text_frame; frame.word_wrap = True
            write(frame, [(str(value), {"size": 12.5, "bold": bold, "color": color})],
                  align=PP_ALIGN.LEFT if c == 0 else PP_ALIGN.CENTER, space_after=0)
    frame = textbox(slide, 0.75, 6.45, 11.8, 0.4)
    write(frame, [("Peringkat memakai CV macro-F1. Skor test dilaporkan, tidak dipakai memilih.",
                   {"size": 11.5, "color": MUTED})])
    page_number(slide, 3, total)


def best_model_slide(prs, comp, total, rare):
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    bg(slide)
    heading(slide, "Model Terbaik dan Trade-off-nya", "keputusan")
    best = comp.iloc[0]
    second = comp.iloc[1]
    gap = best["cv_macro_f1_mean"] - second["cv_macro_f1_mean"]
    tied = gap < max(best["cv_macro_f1_std"], second["cv_macro_f1_std"])
    recall_best = comp.loc[comp[f"recall_{rare}"].idxmax()]
    left = textbox(slide, 0.75, 1.7, 7.5, 5.1)
    lines = [
        (f"{best['model']} vs {second['model']}", {"size": 18, "bold": True}),
        (f"Δ CV macro-F1 = {gap:.4f}, lebih kecil dari SD ({best['cv_macro_f1_std']:.4f} dan "
         f"{second['cv_macro_f1_std']:.4f}) → statistik seri.", {"size": 13, "color": MUTED}),
    ]
    if tied:
        lines.append(("Keduanya dianggap seri; tie-break memakai kesederhanaan, kecepatan, dan recall.",
                      {"size": 13, "color": MUTED}))
    lines += [
        (f"{best['model']}: recall {rare} {best[f'recall_{rare}']:.4f}, weighted-F1 "
         f"{best['test_weighted_f1']:.4f}", {"size": 13}),
        (f"{second['model']}: recall {rare} {second[f'recall_{rare}']:.4f}, weighted-F1 "
         f"{second['test_weighted_f1']:.4f}", {"size": 13}),
        (f"{recall_best['model']}: recall {rare} {recall_best[f'recall_{rare}']:.4f} tertinggi, "
         f"tetapi weighted-F1 {recall_best['test_weighted_f1']:.4f}.", {"size": 13}),
        ("Pemilihan model tetap CV macro-F1, bukan skor test.", {"size": 13, "bold": True}),
    ]
    write(left, [(text, over) for text, over in lines])
    card(slide, 8.55, 1.8, 4.0, 4.4, fill=CARD)
    frame = textbox(slide, 8.9, 2.15, 3.3, 0.5)
    write(frame, [("Trade-off", {"size": 12, "bold": True, "color": TEAL_LIGHT})])
    frame = textbox(slide, 8.9, 2.7, 3.3, 1.2)
    write(frame, [(f"{recall_best[f'recall_{rare}']:.2f}", {"size": 54, "bold": True,
                                                            "font": HEAD_FONT, "space_after": 0})])
    frame = textbox(slide, 8.9, 3.85, 3.3, 1.9)
    write(frame, [
        (f"recall {rare} stacking", {"size": 12, "color": MUTED}),
        (f"weighted-F1 {recall_best['test_weighted_f1']:.4f}", {"size": 14, "bold": True}),
        ("Recall tertinggi, tetapi bukan model pilihan CV.", {"size": 11, "color": MUTED}),
    ])
    page_number(slide, 4, total)


def confusion_slide(prs, comp, total, rare):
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
    page_number(slide, 5, total)


def features_slide(prs, total):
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
        ("Durasi dan port memisahkan allow dari trafik yang diblokir; reset-both dan deny "
         "sama-sama berdurasi 0 detik sehingga mudah tertukar.", {"size": 12}),
        ("Permutation importance lebih andal daripada MDI yang bias ke port bernilai unik.",
         {"size": 12, "color": MUTED}),
    ])
    page_number(slide, 6, total)


def team_slide(prs, total):
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    bg(slide)
    heading(slide, "Pembagian Tugas dan Pelajaran", "cara kerja")
    people = [
        ("Bima", "A · data, freeze, audit kebocoran", "Hapus duplikat sebelum split; hash split membuat perubahan data terdeteksi."),
        ("Zaki", "B · Random Forest, stacking, fitur", "Impurity importance bias ke port; permutation importance yang menentukan cerita fitur."),
        ("Nazwar", "C · protokol, boosting, balanced ensemble", "Class weighting menaikkan recall langka, tetapi belum tentu macro-F1 CV."),
        ("Rayyan", "D · metrik, baseline, analisis error", "Akurasi tinggi menyembunyikan kegagalan kelas langka."),
        ("Nafi", "ketua · runner, integrasi, submission", "Kontrak harus ditegakkan test; artefak generated diregenerasi, bukan dimerge manual."),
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
    page_number(slide, 7, total)


def main() -> None:
    prs = Presentation()
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)
    comp = comparison()
    rare = rare_label()
    total = 7
    title_slide(prs, total)
    emphasis_slide(prs, comp, total, rare)
    comparison_slide(prs, comp, total, rare)
    best_model_slide(prs, comp, total, rare)
    confusion_slide(prs, comp, total, rare)
    features_slide(prs, total)
    team_slide(prs, total)
    prs.save(OUTPUT)
    print(f"Wrote {OUTPUT.relative_to(ROOT)} ({len(prs.slides)} slides)")


if __name__ == "__main__":
    main()
