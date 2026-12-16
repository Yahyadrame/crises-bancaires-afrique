"""Construit le rapport et les diapositives en PDF à partir des sources Markdown.

Sources : rapport/rapport.md et slides/diapositives.md.
Sorties : livrables/sujet7_rapport.pdf, et livrables/sujet7_diapositives.pdf avec --diapositives
(version simple ; la version officielle est le PowerPoint de slides/construire_pptx.js).
Lancement depuis la racine du dépôt, après rapport/figures.py :
    python rapport/construire_pdf.py

Seul un sous-ensemble de Markdown est lu : titres, paragraphes, listes, tableaux,
images, gras, italique, code et liens. Dans les diapositives, « --- » sépare deux
diapositives et les lignes « > » sont des notes pour l'oral, non imprimées.

Le rapport suit la charte de l'UASZ (verts du logo). Les lignes « % clé: valeur » remplissent
la couverture ; ce qui précède le premier titre forme la page « L'essentiel », sous le sommaire.
Deux blocs lui sont propres : ```chiffres (une carte par ligne : valeur | nom | détail)
et ```encadre (un paragraphe mis en valeur).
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
from reportlab.lib.utils import simpleSplit
from reportlab.platypus import (BaseDocTemplate, Flowable, Frame, Image, KeepTogether, ListFlowable, ListItem,
                                NextPageTemplate, PageBreak, PageTemplate, Paragraph, Preformatted, Spacer,
                                Table, TableStyle)
from reportlab.platypus.tableofcontents import TableOfContents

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


def en_ligne(texte, lien="#2a6fdb"):
    """Markdown en ligne vers le balisage de reportlab."""
    texte = texte.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
    # typographie française : pas de retour à la ligne avant % : ; ? ! ni autour des guillemets
    texte = re.sub(r" ([%:;?!»])", "\u00a0\\1", texte).replace("« ", "«\u00a0")
    texte = re.sub(r"`([^`]+)`", lambda m: f'<font face="{CODE}">{m.group(1)}</font>', texte)
    texte = re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", texte)
    texte = re.sub(r"(?<![\w*])\*(?!\s)(.+?)(?<!\s)\*(?![\w*])", r"<i>\1</i>", texte)
    texte = re.sub(r"\[([^\]]+)\]\(([^)]+)\)", rf'<link href="\2" color="{lien}">\1</link>', texte)
    texte = re.sub(r"(?<![\"'>])(https?://[^\s<]+)", rf'<link href="\1" color="{lien}">\1</link>', texte)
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
            genre = ligne[3:].strip()  # « chiffres » et « encadre » ne servent qu'au rapport
            blocs.append((genre if genre in ("chiffres", "encadre") else "code", "\n".join(lignes[i + 1:fin])))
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


# ---------------------------------------------------------------------------
# Rapport, à la charte de l'UASZ : les verts du logo, une couverture dessinée,
# un sommaire cliquable, des titres numérotés en pastille, des tableaux zébrés.
# ---------------------------------------------------------------------------
FORET, VERT, JADE = colors.HexColor("#0f3d2e"), colors.HexColor("#1f6f4f"), colors.HexColor("#2e9e6e")
ANIS, MENTHE, BRUME = colors.HexColor("#8cc63f"), colors.HexColor("#e7f3ec"), colors.HexColor("#f4f9f6")
ARDOISE, SOURDINE, FILET = colors.HexColor("#1e2a26"), colors.HexColor("#66766f"), colors.HexColor("#d3e5da")
LOGO = RACINE / "rapport" / "images" / "logo_uasz.png"


def polices_rapport():
    """Georgia pour les titres, Calibri pour le texte ; sinon les polices déjà chargées."""
    titres = [("C:/Windows/Fonts/georgia.ttf", "C:/Windows/Fonts/georgiab.ttf"),
              ("/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf",
               "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"),
              ("/usr/share/fonts/truetype/liberation/LiberationSerif-Regular.ttf",
               "/usr/share/fonts/truetype/liberation/LiberationSerif-Bold.ttf")]
    for normal, gras in titres:
        if Path(normal).exists() and Path(gras).exists():
            pdfmetrics.registerFont(TTFont("Titre", normal))
            pdfmetrics.registerFont(TTFont("Titre-Gras", gras))
            break
    else:
        pdfmetrics.registerFont(TTFont("Titre", pdfmetrics.getFont("Texte").face.filename))
        pdfmetrics.registerFont(TTFont("Titre-Gras", pdfmetrics.getFont("Texte-Gras").face.filename))
    calibri = [f"C:/Windows/Fonts/{n}.ttf" for n in ("calibri", "calibrib", "calibrii", "calibriz")]
    fichiers = calibri if all(Path(f).exists() for f in calibri) else [
        pdfmetrics.getFont(n).face.filename for n in ("Texte", "Texte-Gras", "Texte-Ital", "Texte-GrasItal")]
    for nom, f in zip(("Corps", "Corps-Gras", "Corps-Ital", "Corps-GrasItal"), fichiers):
        pdfmetrics.registerFont(TTFont(nom, f))
    pdfmetrics.registerFontFamily("Corps", normal="Corps", bold="Corps-Gras", italic="Corps-Ital",
                                  boldItalic="Corps-GrasItal")


def styles_rapport():
    base = ParagraphStyle("texte", fontName="Corps", fontSize=10.2, leading=13.6, textColor=ARDOISE, spaceAfter=5)
    return {
        "texte": base,
        "h2": ParagraphStyle("h2", parent=base, fontName="Titre-Gras", fontSize=13, leading=17, textColor=FORET,
                             spaceBefore=9, spaceAfter=4),
        "h3": ParagraphStyle("h3", parent=base, fontName="Corps-Gras", fontSize=11, textColor=VERT, spaceBefore=6),
        "cellule": ParagraphStyle("cellule", parent=base, fontSize=8.8, leading=11, spaceAfter=0),
        "nombre": ParagraphStyle("nombre", parent=base, fontSize=8.8, leading=11, spaceAfter=0,
                                 alignment=TA_CENTER),
        "entete": ParagraphStyle("entete", parent=base, fontName="Corps-Gras", fontSize=8.8, leading=11,
                                 spaceAfter=0, textColor=colors.white),
        "groupe": ParagraphStyle("groupe", parent=base, fontName="Corps-Gras", fontSize=8.8, leading=11,
                                 spaceAfter=0, textColor=VERT),
        "legende": ParagraphStyle("legende", parent=base, fontName="Corps-Ital", fontSize=9, leading=12,
                                  textColor=SOURDINE, spaceAfter=0),
        "code": ParagraphStyle("code", parent=base, fontName=CODE, fontSize=8.5, leading=11, spaceAfter=0),
        "encadre": ParagraphStyle("encadre", parent=base, fontSize=10.5, leading=15, textColor=FORET,
                                  spaceAfter=0),
        "toc": ParagraphStyle("toc", parent=base, fontSize=11.5, leading=21, spaceAfter=0),
    }


def lien_rapport(texte):
    return en_ligne(texte, lien="#1f6f4f")


class TitreSection(Flowable):
    """Titre de section : numéro dans une pastille vert forêt, titre en Georgia, filet anis."""

    def __init__(self, texte, cle):
        super().__init__()
        m = re.match(r"(?:Annexe )?([0-9A-Z]+)\. (.*)", texte)
        self.repere, self.titre = m.group(1), m.group(2)
        self.annexe = texte.startswith("Annexe")
        self.court = (f"Annexe {self.repere} · " if self.annexe else "") + self.titre
        self.cle = cle
        self.keepWithNext = True

    def wrap(self, largeur, hauteur):
        self.largeur = largeur
        return largeur, 50

    def getSpaceBefore(self):
        return 12

    def getSpaceAfter(self):
        return 6

    def draw(self):
        c = self.canv
        repere = self.repere if self.annexe else f"{int(self.repere):02d}"
        c.setFillColor(FORET)
        c.roundRect(0, 10, 42, 42, 9, stroke=0, fill=1)
        c.setFillColor(ANIS)
        c.setFont("Titre-Gras", 19)
        c.drawCentredString(21, 24, repere)
        x = 56
        if self.annexe:
            c.setFont("Corps-Gras", 8)
            c.setFillColor(JADE)
            c.drawString(x, 42, "ANNEXE", charSpace=1.5)
        taille = 19
        while pdfmetrics.stringWidth(self.titre, "Titre-Gras", taille) > self.largeur - x and taille > 12:
            taille -= 0.5
        c.setFont("Titre-Gras", taille)
        c.setFillColor(FORET)
        c.drawString(x, 22, self.titre)
        c.setStrokeColor(ANIS)
        c.setLineWidth(2.2)
        c.line(x, 13, x + 48, 13)
        c.setStrokeColor(FILET)
        c.setLineWidth(0.6)
        c.line(x + 54, 13, self.largeur, 13)
        c.bookmarkPage(self.cle)
        c.addOutlineEntry(self.court, self.cle, level=0)


class Bandeau(Flowable):
    """Grand titre sans numéro, pour le sommaire et l'essentiel."""

    def __init__(self, titre, surtitre=""):
        super().__init__()
        self.titre, self.surtitre = titre, surtitre
        self.keepWithNext = True

    def wrap(self, largeur, hauteur):
        self.largeur = largeur
        return largeur, 44

    def getSpaceAfter(self):
        return 10

    def draw(self):
        c = self.canv
        if self.surtitre:
            c.setFont("Corps-Gras", 8)
            c.setFillColor(JADE)
            c.drawString(0, 34, self.surtitre.upper(), charSpace=1.5)
        c.setFont("Titre-Gras", 22)
        c.setFillColor(FORET)
        c.drawString(0, 12, self.titre)
        c.setStrokeColor(ANIS)
        c.setLineWidth(2.2)
        c.line(0, 4, 48, 4)
        c.setStrokeColor(FILET)
        c.setLineWidth(0.6)
        c.line(54, 4, self.largeur, 4)


class TableauSouple(Table):
    """Tableau qui se coupe entre deux pages, mais jamais en laissant moins de 4 lignes d'un côté."""

    def split(self, largeur, hauteur):
        morceaux = super().split(largeur, hauteur)
        if len(morceaux) == 2 and min(len(morceaux[0]._cellvalues) - 1, len(morceaux[1]._cellvalues) - 1) < 4:
            return []
        return morceaux


def tableau_rapport(lignes, st, largeur):
    longueurs = [max(len(re.sub(r"[`*]", "", ligne[j])) for ligne in lignes) for j in range(len(lignes[0]))]
    poids = [min(max(n, 6), 45) for n in longueurs]
    vides = [all(not ligne[j] for ligne in lignes[1:]) for j in range(len(poids))]
    # une colonne vide sous l'en-tête est à remplir à la main (part, signature) : on lui laisse de la place
    poids = [14 if vide else w for vide, w in zip(vides, poids)]
    nombre = re.compile(r"\**[\d\s,./%]+\**")
    donnees, style = [], [
        ("BACKGROUND", (0, 0), (-1, 0), FORET),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("TOPPADDING", (0, 0), (-1, -1), 4),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
        ("LEFTPADDING", (0, 0), (-1, -1), 6),
        ("RIGHTPADDING", (0, 0), (-1, -1), 6),
        ("LINEBELOW", (0, -1), (-1, -1), 1.2, FORET),
    ]
    zebre = 0
    for i, ligne in enumerate(lignes):
        if i == 0:
            donnees.append([Paragraph(lien_rapport(c), st["entete"]) for c in ligne])
            continue
        # ligne de groupe : seule la première case est remplie, dans un tableau sans colonne à la main
        if len(ligne) > 2 and ligne[0] and not any(ligne[1:]) and not any(vides):
            donnees.append([Paragraph(lien_rapport(ligne[0].strip("*")), st["groupe"])] + [""] * (len(ligne) - 1))
            style += [("SPAN", (0, i), (-1, i)), ("BACKGROUND", (0, i), (-1, i), MENTHE),
                      ("LINEABOVE", (0, i), (-1, i), 0.8, JADE)]
            zebre = 0
            continue
        donnees.append([Paragraph(lien_rapport(c), st["nombre"] if j and nombre.fullmatch(c) else st["cellule"])
                        for j, c in enumerate(ligne)])
        style.append(("LINEBELOW", (0, i), (-1, i), 0.4, FILET))
        if zebre % 2:
            style.append(("BACKGROUND", (0, i), (-1, i), BRUME))
        zebre += 1
    t = TableauSouple(donnees, colWidths=largeurs_colonnes(lignes, poids, largeur), repeatRows=1, hAlign="LEFT")
    t.setStyle(TableStyle(style))
    return t


def largeurs_colonnes(lignes, poids, largeur):
    """Partage la largeur selon les poids, sans couper un mot : chaque colonne reçoit d'abord son plus long mot."""
    def mot_le_plus_long(j):
        mots = [m for ligne in lignes for m in re.sub(r"[`*]", "", ligne[j]).split()] or [""]
        return max(pdfmetrics.stringWidth(m, "Corps-Gras", 8.8) for m in mots) + 13
    minimums = [mot_le_plus_long(j) for j in range(len(poids))]
    largeurs = [largeur * p / sum(poids) for p in poids]
    for _ in range(len(poids)):
        manque = sum(m - w for m, w in zip(minimums, largeurs) if w < m)
        if manque <= 0:
            break
        libres = [j for j in range(len(poids)) if largeurs[j] > minimums[j]]
        surplus = sum(largeurs[j] - minimums[j] for j in libres)
        for j in range(len(poids)):
            if largeurs[j] < minimums[j]:
                largeurs[j] = minimums[j]
            elif j in libres:
                largeurs[j] -= manque * (largeurs[j] - minimums[j]) / surplus
    return largeurs


def carte(contenu, fond, largeur=None, filet_gauche=None, marge=10, hauteur=None):
    t = Table([[contenu]], colWidths=[largeur] if largeur else None, rowHeights=[hauteur] if hauteur else None)
    style = [("BACKGROUND", (0, 0), (-1, -1), fond), ("VALIGN", (0, 0), (-1, -1), "TOP"), ("LEFTPADDING", (0, 0), (-1, -1), marge + 2),
             ("RIGHTPADDING", (0, 0), (-1, -1), marge), ("TOPPADDING", (0, 0), (-1, -1), marge),
             ("BOTTOMPADDING", (0, 0), (-1, -1), marge)]
    if filet_gauche:
        style.append(("LINEBEFORE", (0, 0), (0, -1), 4, filet_gauche))
    else:
        style.append(("ROUNDEDCORNERS", [7, 7, 7, 7]))
    t.setStyle(TableStyle(style))
    return t


def chiffres_cles(texte, largeur):
    lignes = [[x.strip() for x in l.split("|")] for l in texte.splitlines() if l.strip()]
    ecart = 8
    w = (largeur - ecart * (len(lignes) - 1)) / len(lignes)
    grand = ParagraphStyle("grand", fontName="Titre-Gras", fontSize=22, leading=26, textColor=FORET)
    nom = ParagraphStyle("nom", fontName="Corps-Gras", fontSize=8.5, leading=11, textColor=JADE, spaceBefore=3)
    detail = ParagraphStyle("detail", fontName="Corps", fontSize=8.5, leading=11, textColor=SOURDINE, spaceBefore=4)
    contenus = [[Paragraph(lien_rapport(v), grand), Paragraph(lien_rapport(n).upper(), nom),
                 Paragraph(lien_rapport(d), detail)] for v, n, d in lignes]
    hauteur = max(carte(k, MENTHE, w, marge=9).wrap(w, 1000)[1] for k in contenus)
    cartes = [carte(k, MENTHE, w, marge=9, hauteur=hauteur) for k in contenus]
    rangee = []
    for i, k in enumerate(cartes):
        rangee += [k, ""] if i < len(cartes) - 1 else [k]
    t = Table([rangee], colWidths=sum(([w, ecart] for _ in cartes), [])[:-1])
    t.setStyle(TableStyle([("VALIGN", (0, 0), (-1, -1), "TOP"), ("LEFTPADDING", (0, 0), (-1, -1), 0),
                           ("RIGHTPADDING", (0, 0), (-1, -1), 0), ("TOPPADDING", (0, 0), (-1, -1), 0),
                           ("BOTTOMPADDING", (0, 0), (-1, -1), 0)]))
    return t


def figure_rapport(legende, chemin, largeur, part, st):
    w, h = ImageReader(str(chemin)).getSize()
    interieur = largeur - 20
    echelle = min(interieur * part / w, 7.9 * cm / h)
    dessin = Image(str(chemin), width=w * echelle, height=h * echelle)
    if m := re.match(r"(Figure \d+) : (.*)", legende):
        legende = f'<font name="Corps-Gras" color="#0f3d2e">{m.group(1)}</font>   {lien_rapport(m.group(2))}'
    t = Table([[dessin], [Paragraph(legende, st["legende"])]], colWidths=[largeur])
    t.setStyle(TableStyle([("BOX", (0, 0), (-1, -1), 0.6, FILET), ("BACKGROUND", (0, 0), (-1, -1), colors.white),
                           ("ALIGN", (0, 0), (0, 0), "CENTER"), ("LINEABOVE", (0, 1), (-1, 1), 0.4, FILET),
                           ("BACKGROUND", (0, 1), (-1, 1), BRUME), ("TOPPADDING", (0, 0), (-1, -1), 8),
                           ("BOTTOMPADDING", (0, 0), (-1, -1), 7), ("LEFTPADDING", (0, 0), (-1, -1), 10),
                           ("RIGHTPADDING", (0, 0), (-1, -1), 10)]))
    return KeepTogether([Spacer(1, 4), t, Spacer(1, 10)])


def flux_rapport(blocs, st, largeur):
    elements, n = [], 0
    for genre, contenu in blocs:
        if genre == "h1":
            n += 1
            elements.append(TitreSection(contenu, f"s{n}"))
        elif genre == "h2":
            if m := re.match(r"(\d+\.\d+) (.*)", contenu):
                contenu = f'<font color="#2e9e6e">{m.group(1)}</font>   {lien_rapport(m.group(2))}'
            else:
                contenu = lien_rapport(contenu)
            elements.append(Paragraph(contenu, st["h2"]))
        elif genre == "h3":
            elements.append(Paragraph(lien_rapport(contenu), st["h3"]))
        elif genre == "texte":
            elements.append(Paragraph(lien_rapport(contenu), st["texte"]))
        elif genre == "code":
            elements += [carte(Preformatted(contenu, st["code"]), BRUME, largeur, filet_gauche=JADE, marge=7),
                         Spacer(1, 8)]
        elif genre == "encadre":
            elements += [carte(Paragraph(lien_rapport(contenu), st["encadre"]), MENTHE, largeur,
                               filet_gauche=ANIS), Spacer(1, 10)]
        elif genre == "chiffres":
            elements += [chiffres_cles(contenu, largeur), Spacer(1, 14)]
        elif genre == "saut":
            elements.append(PageBreak())
        elif genre == "liste":
            numerote, items = contenu
            elements.append(ListFlowable(
                [ListItem(Paragraph(lien_rapport(x), st["texte"]), leftIndent=16) for x in items],
                bulletType="1" if numerote else "bullet", start="1" if numerote else "\u25aa",
                bulletFormat="%s." if numerote else None, bulletColor=JADE,
                bulletFontName="Corps-Gras", bulletFontSize=10.2 if numerote else 11, leftIndent=16))
        elif genre == "table":
            elements += [tableau_rapport(contenu, st, largeur), Spacer(1, 10)]
        elif genre == "image":
            legende, chemin, part = contenu
            elements.append(figure_rapport(legende, RACINE / "rapport" / chemin, largeur, part, st))
    for e in elements:
        if isinstance(e, Paragraph) and e.style.name in ("h2", "h3"):
            e.keepWithNext = True
    # keepWithNext ne suffit pas devant une figure ou une liste : on groupe les titres avec elles
    groupes, titres = [], []
    for e in elements:
        if isinstance(e, TitreSection) or (isinstance(e, Paragraph) and e.style.name in ("h2", "h3")):
            titres.append(e)
        elif titres and isinstance(e, (KeepTogether, ListFlowable)):
            groupes.append(KeepTogether(titres + [e]))
            titres = []
        else:
            groupes += titres + [e]
            titres = []
    return groupes + titres


def silhouette():
    """Nombre de pays en crise bancaire chaque année, d'après les données du projet."""
    import csv

    par_annee = {}
    with open(RACINE / "data" / "raw" / "african_crises.csv", encoding="utf-8") as f:
        for ligne in csv.DictReader(f):
            annee = int(ligne["year"])
            par_annee[annee] = par_annee.get(annee, 0) + (ligne["banking_crisis"] == "crisis")
    return [par_annee.get(a, 0) for a in range(min(par_annee), max(par_annee) + 1)], min(par_annee), max(par_annee)


def couverture(c, doc):
    m, (W, H) = doc.meta, A4
    c.saveState()
    # en-tête blanc : logo et établissement
    taille = 118
    c.drawImage(str(LOGO), (W - taille) / 2, H - 46 - taille, taille, taille, mask="auto",
                preserveAspectRatio=True)
    y = H - 46 - taille - 26
    c.setFillColor(FORET)
    c.setFont("Titre-Gras", 13.5)
    c.drawCentredString(W / 2, y, m["universite"].upper(), charSpace=1.2)
    c.setFillColor(SOURDINE)
    c.setFont("Corps", 10.5)
    c.drawCentredString(W / 2, y - 17, m["ufr"])
    c.drawCentredString(W / 2, y - 31, m["formation"])

    # grand panneau vert à bord ondulé, doublé d'une vague jade
    haut = 548
    for couleur, decal in ((ANIS, 16), (JADE, 8), (FORET, 0)):
        c.setFillColor(couleur)
        p = c.beginPath()
        p.moveTo(0, 0)
        p.lineTo(0, haut - 18 + decal)
        p.curveTo(W * 0.32, haut + 40 + decal, W * 0.62, haut - 52 + decal, W, haut + 4 + decal)
        p.lineTo(W, 0)
        p.close()
        c.drawPath(p, stroke=0, fill=1)

    # décor : les vraies crises du jeu de données, en barres fines au pied du panneau
    serie, debut, fin = silhouette()
    x0, x1, base, hmax = 56, W - 56, 66, 62
    pas = (x1 - x0) / len(serie)
    c.setFillColor(JADE)
    c.setFillAlpha(0.55)
    for i, v in enumerate(serie):
        if v:
            c.rect(x0 + i * pas, base, max(pas - 0.6, 0.6), hmax * v / max(serie), stroke=0, fill=1)
    c.setFillAlpha(1)
    c.setStrokeColor(JADE)
    c.setLineWidth(0.5)
    c.line(x0, base, x1, base)
    c.setFont("Corps", 7.5)
    c.setFillColor(colors.HexColor("#9fc9b2"))
    c.drawString(x0, base - 11, str(debut))
    c.drawRightString(x1, base - 11, str(fin))
    c.drawCentredString(W / 2, base - 11, "Pays en crise bancaire chaque année, d'après les données du projet")

    # textes du panneau
    x = 56
    c.setFillColor(ANIS)
    c.setFont("Corps-Gras", 8.5)
    c.drawString(x, 478, m["projet"].upper(), charSpace=1.4)
    c.setFillColor(colors.white)
    lignes = simpleSplit(m["titre"], "Titre-Gras", 36, W - 2 * x)
    y = 434
    c.setFont("Titre-Gras", 36)
    for ligne in lignes:
        c.drawString(x, y, ligne)
        y -= 42
    y += 42 - 22
    c.setStrokeColor(ANIS)
    c.setLineWidth(3)
    c.line(x, y, x + 64, y)
    c.setFillColor(colors.HexColor("#cfe6d8"))
    c.setFont("Corps", 13)
    y -= 24
    for ligne in simpleSplit(m["sous-titre"], "Corps", 13, W - 2 * x):
        c.drawString(x, y, ligne)
        y -= 17

    # équipe, en trois colonnes
    y -= 30
    c.setFillColor(ANIS)
    c.setFont("Corps-Gras", 8)
    c.drawString(x, y, "ÉQUIPE", charSpace=1.5)
    colonne = (W - 2 * x) / len(m["membre"])
    for i, membre in enumerate(m["membre"]):
        nom, role = [s.strip() for s in membre.split("|")]
        cx = x + i * colonne
        c.setStrokeColor(JADE)
        c.setLineWidth(1)
        c.line(cx, y - 8, cx + colonne - 16, y - 8)
        c.setFillColor(colors.white)
        c.setFont("Corps-Gras", 12.5)
        c.drawString(cx, y - 25, nom)
        c.setFillColor(colors.HexColor("#b5d6c3"))
        c.setFont("Corps", 9.5)
        for k, l in enumerate(simpleSplit(role[0].upper() + role[1:], "Corps", 9.5, colonne - 16)):
            c.drawString(cx, y - 39 - 12 * k, l)

    # application (exigée en première page pour le bonus) et dépôt
    y -= 92
    url = m["application"]
    texte = "Essayer l'application en ligne"
    adresse = url.replace("https://", "").rstrip("/")
    largeur = pdfmetrics.stringWidth(texte, "Corps-Gras", 11) + pdfmetrics.stringWidth(adresse, "Corps", 10) + 58
    c.setFillColor(ANIS)
    c.roundRect(x, y, largeur, 30, 15, stroke=0, fill=1)
    c.setFillColor(FORET)
    triangle = c.beginPath()
    triangle.moveTo(x + 15, y + 9.5)
    triangle.lineTo(x + 15, y + 20.5)
    triangle.lineTo(x + 24, y + 15)
    triangle.close()
    c.drawPath(triangle, stroke=0, fill=1)
    c.setFont("Corps-Gras", 11)
    c.drawString(x + 32, y + 11, texte)
    c.setFont("Corps", 10)
    c.drawString(x + 40 + pdfmetrics.stringWidth(texte, "Corps-Gras", 11), y + 11, adresse)
    c.linkURL(url, (x, y, x + largeur, y + 30), relative=0)
    c.setFillColor(colors.HexColor("#cfe6d8"))
    c.setFont("Corps", 9.5)
    depot = m["depot"].replace("https://", "")
    c.drawString(x, y - 20, f"Dépôt GitHub : {depot}")
    c.linkURL(m["depot"], (x, y - 24, x + 300, y - 10), relative=0)
    c.drawString(x, y - 34, f"Carnet : {m['carnet']}")
    c.restoreState()


def entete_pied(c, doc):
    W, H = A4
    g, d = doc.leftMargin, W - doc.rightMargin
    c.saveState()
    c.setFont("Corps", 8)
    c.setFillColor(SOURDINE)
    c.drawString(g, H - 1.3 * cm, doc.meta["titre"])
    if doc.en_tete:
        c.setFont("Corps-Gras", 8)
        c.setFillColor(JADE)
        c.drawRightString(d, H - 1.3 * cm, doc.en_tete)
    c.setStrokeColor(FILET)
    c.setLineWidth(0.5)
    c.line(g, H - 1.5 * cm, d, H - 1.5 * cm)
    c.setStrokeColor(ANIS)
    c.setLineWidth(2)
    c.line(g, H - 1.5 * cm, g + 30, H - 1.5 * cm)
    c.drawImage(str(LOGO), g, 0.95 * cm, 22, 22, mask="auto", preserveAspectRatio=True)
    c.setFont("Corps", 7.5)
    c.setFillColor(SOURDINE)
    c.drawString(g + 28, 1.3 * cm, f"{doc.meta['universite']} · {doc.meta['formation']}")
    numero = str(doc.page)
    w = max(24, pdfmetrics.stringWidth(numero, "Corps-Gras", 9) + 14)
    c.setFillColor(FORET)
    c.roundRect(d - w, 1.1 * cm, w, 15, 7.5, stroke=0, fill=1)
    c.setFillColor(colors.white)
    c.setFont("Corps-Gras", 9)
    c.drawCentredString(d - w / 2, 1.1 * cm + 4.3, numero)
    c.restoreState()


class DocumentRapport(BaseDocTemplate):
    def __init__(self, fichier, meta, **kw):
        super().__init__(fichier, **kw)
        self.meta, self.section = meta, ""
        corps = Frame(self.leftMargin, self.bottomMargin, self.width, self.height, id="corps")
        self.addPageTemplates([
            PageTemplate("couverture", [Frame(0, 0, *A4, id="vide")], onPage=couverture),
            PageTemplate("corps", [corps], onPageEnd=entete_pied),
        ])

    def handle_documentBegin(self):
        self.section = ""
        super().handle_documentBegin()

    def handle_pageBegin(self):
        # l'en-tête nomme la section en cours au début de la page, ou celle qui ouvre la page
        self.en_tete = self.section
        super().handle_pageBegin()

    def afterFlowable(self, f):
        if isinstance(f, TitreSection):
            self.section = f.court
            cadre = self.frame
            if cadre._y > cadre._y1 + cadre._height - 90 or not self.en_tete:
                self.en_tete = f.court
            repere = f"Annexe {f.repere}" if f.annexe else f"{int(f.repere):02d}"
            couleur = "#66766f" if f.annexe else "#2e9e6e"
            self.notify("TOCEntry", (0, f'<font name="Corps-Gras" color="{couleur}">{repere}</font>'
                                        f'&nbsp;&nbsp;&nbsp;{f.titre}', self.page, f.cle))


def rapport():
    polices_rapport()
    source = (RACINE / "rapport" / "rapport.md").read_text(encoding="utf-8").splitlines()
    meta = {"membre": []}
    for ligne in source:
        if m := re.match(r"% ([\w-]+): (.*)", ligne):
            if m.group(1) == "membre":
                meta["membre"].append(m.group(2))
            else:
                meta[m.group(1)] = m.group(2)
    corps = [l for l in source if not l.startswith("%")]
    debut = next(i for i, l in enumerate(corps) if l.startswith("# "))
    st = styles_rapport()

    sortie = RACINE / "livrables" / "sujet7_rapport.pdf"
    doc = DocumentRapport(str(sortie), meta, pagesize=A4, leftMargin=2.2 * cm, rightMargin=2.2 * cm,
                          topMargin=2.2 * cm, bottomMargin=2.1 * cm, title=meta["titre"],
                          author=", ".join(x.split("|")[0].strip() for x in meta["membre"]),
                          subject=meta["projet"], creator=meta["universite"])
    sommaire = TableOfContents(levelStyles=[st["toc"]], dotsMinLevel=0)
    histoire = [Spacer(1, 1), NextPageTemplate("corps"), PageBreak(),
                Bandeau("Sommaire"), sommaire, Spacer(1, 18),
                Bandeau("L'essentiel", "en une page")]
    histoire += flux_rapport(lire_blocs(corps[:debut]), st, doc.width)
    histoire += [PageBreak()] + flux_rapport(lire_blocs(corps[debut:]), st, doc.width)
    doc.multiBuild(histoire)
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
    # une diapositive « Secours » vient après la conclusion et ne compte pas dans les 12
    principales = sum(not d[0].startswith("# Secours") for d in diapos)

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
        c.drawRightString(L - marge, 18, "secours" if titre.startswith("Secours") else f"{n} / {principales}")
        if reste:
            trop_long.append(n)
        c.showPage()
    c.save()
    if trop_long:
        sys.exit(f"texte coupé sur les diapositives {trop_long} : raccourcir")
    return sortie


if __name__ == "__main__":
    # les diapositives sont maintenant un PowerPoint animé : node slides/construire_pptx.js
    # diapositives() reste disponible pour une version PDF simple, sans animation
    chemins = [rapport()] + ([diapositives()] if "--diapositives" in sys.argv else [])
    for chemin in chemins:
        print("écrit :", chemin.relative_to(RACINE))
