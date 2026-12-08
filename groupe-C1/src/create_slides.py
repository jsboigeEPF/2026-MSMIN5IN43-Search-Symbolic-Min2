"""Build the C1 presentation from the committed experiment artifacts."""
from pathlib import Path
import csv
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.util import Inches, Pt

ROOT = Path(__file__).resolve().parents[1]
RESULTS = ROOT / "results"
OUT = ROOT / "slides.pptx"
NAVY = RGBColor(23, 43, 77)
TEAL = RGBColor(0, 130, 140)
INK = RGBColor(38, 48, 62)
PALE = RGBColor(239, 244, 248)
WHITE = RGBColor(255, 255, 255)
MUTED = RGBColor(95, 108, 124)

prs = Presentation()
prs.slide_width = Inches(13.333)
prs.slide_height = Inches(7.5)
blank = prs.slide_layouts[6]


def textbox(slide, x, y, w, h, text, size=20, color=INK, bold=False, align=None):
    box = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = box.text_frame
    tf.clear()
    tf.word_wrap = True
    p = tf.paragraphs[0]
    if align is not None:
        p.alignment = align
    run = p.add_run()
    run.text = text
    run.font.name = "Aptos"
    run.font.size = Pt(size)
    run.font.bold = bold
    run.font.color.rgb = color
    return box


def add_base(title, kicker="C1 · Paysages d'optimisation"):
    slide = prs.slides.add_slide(blank)
    slide.background.fill.solid()
    slide.background.fill.fore_color.rgb = WHITE
    band = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, 0, 0, prs.slide_width, Inches(0.16))
    band.fill.solid()
    band.fill.fore_color.rgb = TEAL
    band.line.fill.background()
    textbox(slide, 0.65, 0.32, 12, 0.28, kicker.upper(), 10, TEAL, True)
    textbox(slide, 0.65, 0.68, 12, 0.62, title, 28, NAVY, True)
    textbox(slide, 0.65, 7.12, 11.8, 0.2, "Groupe C1 · expériences reproductibles · résultats exploratoires", 9, MUTED)
    textbox(slide, 12.35, 7.08, 0.45, 0.25, str(len(prs.slides)), 10, MUTED, align=PP_ALIGN.RIGHT)
    return slide


def card(slide, x, y, w, h, title, body, accent=TEAL):
    shape = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(x), Inches(y), Inches(w), Inches(h))
    shape.fill.solid()
    shape.fill.fore_color.rgb = PALE
    shape.line.color.rgb = PALE
    textbox(slide, x + 0.2, y + 0.16, w - 0.4, 0.35, title, 16, accent, True)
    textbox(slide, x + 0.2, y + 0.58, w - 0.4, h - 0.7, body, 13, INK)


def add_image(slide, filename, x, y, w, h):
    path = RESULTS / filename
    if path.exists():
        slide.shapes.add_picture(str(path), Inches(x), Inches(y), width=Inches(w), height=Inches(h))


# 1. Title
slide = prs.slides.add_slide(blank)
slide.background.fill.solid()
slide.background.fill.fore_color.rgb = NAVY
accent = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0.85), Inches(1.0), Inches(0.15), Inches(5.1))
accent.fill.solid(); accent.fill.fore_color.rgb = TEAL; accent.line.fill.background()
textbox(slide, 1.35, 1.35, 10.8, 0.5, "MÉTAHEURISTIQUES · C1", 14, RGBColor(111, 220, 216), True)
textbox(slide, 1.35, 2.0, 10.8, 1.45, "Paysages\nd'optimisation", 38, WHITE, True)
textbox(slide, 1.35, 4.0, 10.8, 0.85, "Caractériser, visualiser et étudier la performance relative", 22, WHITE)
textbox(slide, 1.35, 6.35, 10.8, 0.35, "Groupe C1 · IA II · 2026", 13, RGBColor(195, 207, 220))

# 2. Research question
slide = add_base("Pourquoi une méthode gagne ici et échoue ailleurs ?")
card(slide, 0.8, 1.7, 3.75, 2.15, "Question", "La structure du paysage aide-t-elle à anticiper le rang relatif des métaheuristiques ?")
card(slide, 4.8, 1.7, 3.75, 2.15, "Approche", "Mesurer plusieurs propriétés du paysage, puis comparer leurs valeurs aux rangs obtenus.")
card(slide, 8.8, 1.7, 3.75, 2.15, "Prudence", "Sept problèmes donnent une première observation, pas une règle générale de sélection.")
textbox(slide, 1.05, 4.55, 11.2, 1.0, "Hypothèse de travail : les caractéristiques locales du paysage peuvent favoriser des stratégies différentes.", 22, NAVY, True, PP_ALIGN.CENTER)

# 3. Test suite
slide = add_base("Un banc mixte, continu et combinatoire")
card(slide, 0.8, 1.65, 5.2, 3.1, "Fonctions continues · dimension 10", "Sphere\nRosenbrock\nRastrigin · Ackley · Schwefel")
card(slide, 6.45, 1.65, 5.95, 3.1, "Problèmes de permutation", "TSP-15 : tournée de villes synthétiques\nQAP-15 : affectations sur matrices synthétiques\n\nLes instances combinatoires sont générées avec une graine fixe.")
add_image(slide, "fig1_landscapes_3d.png", 3.65, 4.78, 6.0, 2.05)

# 4. Landscape measures
slide = add_base("Cinq indicateurs décrivent le paysage")
card(slide, 0.8, 1.55, 3.8, 1.75, "Autocorrélation r₁", "Corrélation des fitness successives d'une marche aléatoire.")
card(slide, 4.78, 1.55, 3.8, 1.75, "Dispersion DM", "Distance moyenne des meilleurs échantillons, normalisée par l'ensemble.")
card(slide, 8.76, 1.55, 3.8, 1.75, "Contenu informationnel", "Transitions de hausse, baisse et neutralité le long de la marche.")
card(slide, 2.75, 3.55, 3.8, 1.45, "Neutralité", "Part des pas sans variation notable de fitness.")
card(slide, 6.75, 3.55, 3.8, 1.45, "FDC", "Corrélation fitness-distance ; disponible ici sur les cinq fonctions continues.")
add_image(slide, "fig4_landscape_slices.png", 3.6, 5.05, 6.1, 1.75)

# 5. Algorithms and protocol
slide = add_base("Comparaison à budget égal")
card(slide, 0.85, 1.6, 5.55, 3.8, "Cinq entrées du banc", "Recherche aléatoire\nHill climbing\nRecuit simulé\nAlgorithme génétique\nDE sur les problèmes continus / Tabou sur les permutations")
card(slide, 6.75, 1.6, 5.55, 3.8, "Protocole", "10 répétitions par couple\n5 000 évaluations par exécution\nGraine enregistrée pour chaque run\n\nLes meilleures solutions sont vérifiées par un module indépendant avant sauvegarde.")

# 6. Ranking results
slide = add_base("Le meilleur rang dépend du problème")
rank_path = RESULTS / "results_ranks.csv"
if rank_path.exists():
    with rank_path.open(encoding="utf-8-sig", newline="") as handle:
        rows = list(csv.reader(handle))
    table = slide.shapes.add_table(len(rows), len(rows[0]), Inches(0.7), Inches(1.55), Inches(8.35), Inches(4.55)).table
    for i, row in enumerate(rows):
        for j, value in enumerate(row):
            cell = table.cell(i, j)
            cell.text = value
            cell.margin_left = Inches(0.04); cell.margin_right = Inches(0.04)
            cell.margin_top = Inches(0.02); cell.margin_bottom = Inches(0.02)
            cell.vertical_anchor = MSO_ANCHOR.MIDDLE
            cell.fill.solid(); cell.fill.fore_color.rgb = NAVY if i == 0 else (PALE if i % 2 else WHITE)
            for paragraph in cell.text_frame.paragraphs:
                paragraph.alignment = PP_ALIGN.CENTER
                for run in paragraph.runs:
                    run.font.name = "Aptos"
                    run.font.size = Pt(10 if i else 9)
                    run.font.bold = i == 0 or j == 0
                    run.font.color.rgb = WHITE if i == 0 else INK
card(slide, 9.35, 1.7, 3.25, 4.05, "Gagnants observés", "DE · Sphere\nGA · Rosenbrock, Ackley\nSA · Rastrigin, Schwefel\nHC · QAP\n\nSur TSP, quatre méthodes ont des médianes quasi identiques (rang moyen 2,5).")

# 7. Landscape vs rank
slide = add_base("Les corrélations suggèrent, elles ne prouvent pas")
card(slide, 0.8, 1.55, 4.0, 3.0, "Associations FDC observées", "SA : ρ = 0,949 (p = 0,0138)\nDE / Tabou : ρ = −0,975 (p = 0,0048)\n\nCalculées sur cinq problèmes continus seulement.")
card(slide, 0.8, 4.8, 4.0, 1.45, "Limites", "Petit échantillon ; comparaisons multiples non corrigées.")
add_image(slide, "fig3_prediction_scatter.png", 5.0, 1.55, 7.4, 4.85)

# 8. Conclusion
slide = add_base("Conclusion : une sélection dépendante de l'instance")
card(slide, 0.9, 1.65, 5.3, 2.6, "Ce que montrent ces expériences", "Le classement change selon le problème.\nLes indicateurs décrivent des tendances, avec des exceptions visibles.\nLe TSP choisi distingue peu quatre méthodes au budget testé.")
card(slide, 6.95, 1.65, 5.3, 2.6, "Ce qu'elles ne permettent pas d'affirmer", "Pas de prédicteur général établi.\nFDC exige un optimum connu et manque pour TSP / QAP.\nDE et Tabou sont regroupés sous une seule entrée selon le domaine.")
textbox(slide, 1.25, 5.0, 10.8, 0.9, "Suite logique : davantage d'instances, plusieurs graines d'analyse du paysage et une validation hors échantillon.", 20, NAVY, True, PP_ALIGN.CENTER)

prs.save(OUT)
print(f"Presentation written to {OUT}")
