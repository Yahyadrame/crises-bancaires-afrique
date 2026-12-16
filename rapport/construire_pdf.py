"""Construit le rapport et les diapositives en PDF à partir des sources Markdown.

Sources : rapport/rapport.md et slides/diapositives.md.
Sorties : livrables/sujet7_rapport.pdf et livrables/sujet7_diapositives.pdf.
Lancement depuis la racine du dépôt, après rapport/figures.py :
    python rapport/construire_pdf.py

Seul un sous-ensemble de Markdown est lu : titres, paragraphes, listes, tableaux,
images, gras, italique, code et liens. Dans les diapositives, « --- » sépare deux
diapositives et les lignes « > » sont des notes pour l'oral, non imprimées.
"""
import re
import sys
from pathlib import Path

from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.units import cm
from reportlab.lib.utils import ImageReader
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import (Frame, Image, KeepTogether, ListFlowable, ListItem, PageBreak,
                                Paragraph, Preformatted, SimpleDocTemplate, Spacer, Table,
                                TableStyle)

RACINE = Path(__file__).resolve().parent.parent
ROUGE, GRIS, ENCRE = colors.HexColor("#b22222"), colors.HexColor("#f0f0f0"), colors.HexColor("#222222")


def polices():
    # Arial sous Windows, DejaVu ou Liberation sous Linux et Colab
    familles = [
        ("C:/Windows/Fonts/arial.ttf", "C:/Windows/Fonts/arialbd.ttf", "C:/Windows/Fonts/ariali.ttf",
         "C:/Windows/Fonts/arialbi.ttf"),
        ("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
         "/usr/share/fonts/truetype/dejavu/DejaVuSans-Oblique.ttf",
         "/usr/share/fonts/truetype/dejavu/DejaVuSans-BoldOblique.ttf"),
        ("/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf",
         "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf",
         "/usr/share/fonts/truetype/liberation/LiberationSans-Italic.ttf",
         "/usr/share/fonts/truetype/liberation/LiberationSans-BoldItalic.ttf"),
    ]
    for fichiers in familles:
        if all(Path(f).exists() for f in fichiers):
            for nom, f in zip(("Texte", "Texte-Gras", "Texte-Ital", "Texte-GrasItal"), fichiers):
                pdfmetrics.registerFont(TTFont(nom, f))
            pdfmetrics.registerFontFamily("Texte", normal="Texte", bold="Texte-Gras", italic="Texte-Ital",
                                          boldItalic="Texte-GrasItal")
            break
    else:
        sys.exit("aucune police avec les accents trouvée (Arial, DejaVu ou Liberation)")
    code = next((f for f in ("C:/Windows/Fonts/consola.ttf",
                             "/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf",
                             "/usr/share/fonts/truetype/liberation/LiberationMono-Regular.ttf")
                 if Path(f).exists()), None)
    pdfmetrics.registerFont(TTFont("Code", code)) if code else None
    return "Code" if code else "Courier"


CODE = polices()


def styles(taille):
    base = ParagraphStyle("texte", fontName="Texte", fontSize=taille, leading=taille * 1.35, textColor=ENCRE,
                          spaceAfter=taille * 0.55)
    return {
        "texte": base,
        "h1": ParagraphStyle("h1", parent=base, fontName="Texte-Gras", fontSize=taille * 1.6,
                             leading=taille * 2, spaceBefore=taille * 0.8, spaceAfter=taille * 0.5, textColor=ROUGE),
        "h2": ParagraphStyle("h2", parent=base, fontName="Texte-Gras", fontSize=taille * 1.2,
                             leading=taille * 1.5, spaceBefore=taille * 0.6, spaceAfter=taille * 0.3),
        "h3": ParagraphStyle("h3", parent=base, fontName="Texte-Gras", spaceBefore=taille * 0.4),
        "cellule": ParagraphStyle("cellule", parent=base, fontSize=taille * 0.82, leading=taille * 1.05,
                                  spaceAfter=0),
        "legende": ParagraphStyle("legende", parent=base, fontName="Texte-Ital", fontSize=taille * 0.85,
                                  alignment=TA_CENTER, textColor=colors.HexColor("#555555")),
        "code": ParagraphStyle("code", parent=base, fontName=CODE, fontSize=taille * 0.85, leading=taille * 1.1,
                               backColor=GRIS, borderPadding=4, spaceBefore=4),
    }


def en_ligne(texte):
    """Markdown en ligne vers le balisage de reportlab."""
    texte = texte.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
    # typographie française : pas de retour à la ligne avant % : ; ? ! ni autour des guillemets
    texte = re.sub(r" ([%:;?!»])", "\u00a0\\1", texte).replace("« ", "«\u00a0")
    texte = re.sub(r"`([^`]+)`", lambda m: f'<font face="{CODE}">{m.group(1)}</font>', texte)
    texte = re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", texte)
    texte = re.sub(r"(?<![\w*])\*(?!\s)(.+?)(?<!\s)\*(?![\w*])", r"<i>\1</i>", texte)
    texte = re.sub(r"\[([^\]]+)\]\(([^)]+)\)", r'<link href="\2" color="#2a6fdb">\1</link>', texte)
    texte = re.sub(r"(?<![\"'>])(https?://[^\s<]+)", r'<link href="\1" color="#2a6fdb">\1</link>', texte)
    return texte


def lire_blocs(lignes):
    """Découpe le Markdown en blocs : (genre, contenu)."""
    blocs, i = [], 0
    while i < len(lignes):
        ligne = lignes[i].rstrip()
        if not ligne.strip():
            i += 1
        elif ligne.startswith("```"):
            fin = next(j for j in range(i + 1, len(lignes)) if lignes[j].startswith("```"))
            blocs.append(("code", "\n".join(lignes[i + 1:fin])))
            i = fin + 1
        elif ligne.strip() == r"\newpage":
            blocs.append(("saut", None))
            i += 1
        elif m := re.match(r"(#{1,3}) (.*)", ligne):
            blocs.append((f"h{len(m.group(1))}", m.group(2)))
            i += 1
        elif m := re.match(r'!\[([^\]]*)\]\(([^\s)]+)(?: "([\d.]+)")?\)', ligne):
            blocs.append(("image", (m.group(1), m.group(2), float(m.group(3) or 1))))
            i += 1
        elif ligne.startswith("|"):
            table = []
            while i < len(lignes) and lignes[i].startswith("|"):
                cellules = [c.strip() for c in lignes[i].strip().strip("|").split("|")]
                if not all(re.fullmatch(r":?-+:?", c) for c in cellules):
                    table.append(cellules)
                i += 1
            blocs.append(("table", table))
        elif re.match(r"(- |\d+\. )", ligne):
            numerote = bool(re.match(r"\d+\. ", ligne))
            items = []
            while i < len(lignes) and re.match(r"(- |\d+\. )", lignes[i]):
                items.append(re.sub(r"^(- |\d+\. )", "", lignes[i].rstrip()))
                i += 1
            blocs.append(("liste", (numerote, items)))
        elif ligne.startswith(">"):
            i += 1  # note pour l'oral, non imprimée
        else:
            paragraphe = []
            while i < len(lignes) and lignes[i].strip() and not re.match(r"(#|!\[|\||- |\d+\. |>|```)", lignes[i]):
                paragraphe.append(lignes[i].strip())
                i += 1
            blocs.append(("texte", " ".join(paragraphe)))
    return blocs


def tableau(lignes, st, largeur):
    donnees = [[Paragraph(en_ligne(c), st["cellule"]) for c in ligne] for ligne in lignes]
    # largeur de chaque colonne selon son texte le plus long, bornée pour rester lisible
    longueurs = [max(len(re.sub(r"[`*]", "", ligne[j])) for ligne in lignes) for j in range(len(lignes[0]))]
    poids = [min(max(n, 6), 45) for n in longueurs]
    # une colonne vide sous l'en-tête est à remplir à la main (part, signature) : on lui laisse de la place
    poids = [14 if all(not ligne[j] for ligne in lignes[1:]) else w for j, w in enumerate(poids)]
    t = Table(donnees, colWidths=[largeur * p / sum(poids) for p in poids], repeatRows=1)
    t.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), GRIS),
        ("LINEBELOW", (0, 0), (-1, 0), 0.8, ENCRE),
        ("LINEBELOW", (0, -1), (-1, -1), 0.5, colors.HexColor("#999999")),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("TOPPADDING", (0, 0), (-1, -1), 2.5),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 2.5),
    ]))
    return t


def image(chemin, largeur, hauteur_max):
    w, h = ImageReader(str(chemin)).getSize()
    echelle = min(largeur / w, hauteur_max / h)
    return Image(str(chemin), width=w * echelle, height=h * echelle)


def flux(blocs, st, dossier, largeur, hauteur_image):
    elements = []
    for genre, contenu in blocs:
        if genre in ("h1", "h2", "h3"):
            elements.append(Paragraph(en_ligne(contenu), st[genre]))
        elif genre == "texte":
            elements.append(Paragraph(en_ligne(contenu), st["texte"]))
        elif genre == "code":
            elements.append(Preformatted(contenu, st["code"]))
        elif genre == "saut":
            elements.append(PageBreak())
        elif genre == "liste":
            numerote, items = contenu
            elements.append(ListFlowable(
                [ListItem(Paragraph(en_ligne(x), st["texte"]), leftIndent=14) for x in items],
                bulletType="1" if numerote else "bullet", start="1" if numerote else "•",
                bulletFormat="%s." if numerote else None,
                bulletFontName="Texte", bulletFontSize=st["texte"].fontSize, leftIndent=14))
        elif genre == "table":
            elements += [tableau(contenu, st, largeur), Spacer(1, st["texte"].fontSize * 0.8)]
        elif genre == "image":
            legende, chemin, part = contenu
            figure = image(dossier / chemin, largeur * part, hauteur_image)
            # KeepTogether ne marche que dans un document, pas dans un cadre de diapositive
            elements.append(KeepTogether([figure, Paragraph(en_ligne(legende), st["legende"])])
                            if legende else figure)
    # un titre ne reste jamais seul en bas de page
    for i, e in enumerate(elements[:-1]):
        if isinstance(e, Paragraph) and e.style.name in ("h1", "h2", "h3"):
            e.keepWithNext = True
    return elements


def rapport():
    source = (RACINE / "rapport" / "rapport.md").read_text(encoding="utf-8").splitlines()
    titre = [l[2:] if l.startswith("% ") else "" for l in source if l.startswith("%")]
    corps = [l for l in source if not l.startswith("%")]
    st = styles(10)
    marge = 2 * cm
    largeur = A4[0] - 2 * marge

    page_titre = [Spacer(1, 6 * cm), Paragraph(en_ligne(titre[0]), ParagraphStyle(
        "titre", parent=st["h1"], fontSize=26, leading=32, alignment=TA_CENTER))]
    centre = ParagraphStyle("centre", parent=st["texte"], alignment=TA_CENTER, fontSize=11, leading=16)
    page_titre += [Spacer(1, 0.3 * cm)] + [Paragraph(en_ligne(l), centre) if l else Spacer(1, 0.4 * cm)
                                           for l in titre[1:]] + [PageBreak()]

    def pied(c, doc):
        if doc.page > 1:
            c.setFont("Texte", 8)
            c.setFillColor(colors.HexColor("#777777"))
            c.drawString(marge, 1.2 * cm, "Sujet 7 · Anticiper les crises bancaires en Afrique")
            c.drawRightString(A4[0] - marge, 1.2 * cm, str(doc.page))

    sortie = RACINE / "livrables" / "sujet7_rapport.pdf"
    doc = SimpleDocTemplate(str(sortie), pagesize=A4, leftMargin=marge, rightMargin=marge, topMargin=marge,
                            bottomMargin=marge, title=titre[0], author="Yaya Drame, Maniang, Awa Yombe Mané")
    doc.build(page_titre + flux(lire_blocs(corps), st, RACINE / "rapport", largeur, 9 * cm),
              onFirstPage=pied, onLaterPages=pied)
    return sortie


def diapositives():
    from reportlab.pdfgen.canvas import Canvas

    texte = (RACINE / "slides" / "diapositives.md").read_text(encoding="utf-8")
    diapos = [d.strip().splitlines() for d in re.split(r"^---$", texte, flags=re.M)]
    L, H = 960, 540
    marge = 40
    sortie = RACINE / "livrables" / "sujet7_diapositives.pdf"
    c = Canvas(str(sortie), pagesize=(L, H))
    c.setTitle("Anticiper les crises bancaires en Afrique")
    c.setAuthor("Yaya Drame, Maniang, Awa Yombe Mané")
    st = styles(20)
    trop_long = []

    for n, lignes in enumerate(diapos, 1):
        blocs = lire_blocs(lignes)
        titre = blocs.pop(0)[1]
        c.setFillColor(ROUGE)
        c.rect(0, H - 8, L, 8, stroke=0, fill=1)
        if n == 1:
            haut = H - 150
            c.setFont("Texte-Gras", 34)
            c.setFillColor(ENCRE)
            c.drawCentredString(L / 2, haut, titre)
            zone = Frame(marge * 2, 60, L - 4 * marge, haut - 90, showBoundary=0)
            st1 = dict(st, texte=ParagraphStyle("t1", parent=st["texte"], alignment=TA_CENTER, fontSize=18,
                                                leading=26, spaceAfter=24))
            reste = flux(blocs, st1, RACINE / "slides", zone._width, 300)
            zone.addFromList(reste, c)
        else:
            c.setFont("Texte-Gras", 26)
            c.setFillColor(ENCRE)
            c.drawString(marge, H - 62, titre)
            c.setStrokeColor(colors.HexColor("#dddddd"))
            c.line(marge, H - 76, L - marge, H - 76)
            haut, bas = H - 90, 45
            images = [b for b in blocs if b[0] == "image"]
            autres = [b for b in blocs if b[0] != "image"]
            if images and autres:
                # figures larges : la figure en haut sur toute la largeur, le texte dessous
                h_image = 250
                dessus = Frame(marge, haut - h_image, L - 2 * marge, h_image, showBoundary=0,
                               topPadding=0, bottomPadding=0)
                dessous = Frame(marge, bas, L - 2 * marge, haut - h_image - bas - 6, showBoundary=0)
                reste = flux(images, st, RACINE / "slides", dessus._width - 14, h_image - 4)
                dessus.addFromList(reste, c)
                st_b = styles(16)
                st_b["texte"].spaceAfter = 2
                reste_b = flux(autres, st_b, RACINE / "slides", dessous._width - 12, 200)
                dessous.addFromList(reste_b, c)
                reste += reste_b  # addFromList retire ce qui a tenu : il ne reste que le texte coupé
            else:
                zone = Frame(marge, bas, L - 2 * marge, haut - bas, showBoundary=0)
                reste = flux(blocs, st, RACINE / "slides", zone._width - 12, haut - bas - 12)
                zone.addFromList(reste, c)
        c.setFont("Texte", 10)
        c.setFillColor(colors.HexColor("#777777"))
        c.drawString(marge, 18, "Sujet 7 · Anticiper les crises bancaires en Afrique")
        c.drawRightString(L - marge, 18, f"{n} / {len(diapos)}")
        if reste:
            trop_long.append(n)
        c.showPage()
    c.save()
    if trop_long:
        sys.exit(f"texte coupé sur les diapositives {trop_long} : raccourcir")
    return sortie


if __name__ == "__main__":
    for chemin in (rapport(), diapositives()):
        print("écrit :", chemin.relative_to(RACINE))
