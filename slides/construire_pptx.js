// Diapositives PowerPoint animées, à la charte de l'UASZ (mêmes couleurs que le rapport).
//
// Le contenu reprend slides/diapositives.md ; les notes de l'orateur viennent des lignes « > ».
// Les graphiques sont natifs (modifiables dans PowerPoint) ; leurs données viennent de
// slides/donnees_diapos.json (python slides/donnees_diapos.py).
//
// Lancement depuis la racine du dépôt :
//   cd slides && npm install && cd .. && node slides/construire_pptx.js
// Sortie : livrables/sujet7_diapositives.pptx
//
// pptxgenjs n'écrit ni transitions ni animations : on les ajoute ensuite dans le XML.
// Tout objet nommé « aNN|effet » apparaît automatiquement, dans l'ordre NN, avec cet effet.

const fs = require("fs");
const path = require("path");
const pptxgen = require("pptxgenjs");
const JSZip = require(require.resolve("jszip", { paths: [require.resolve("pptxgenjs")] }));
const React = require("react");
const ReactDOMServer = require("react-dom/server");
const sharp = require("sharp");
const QRCode = require("qrcode");
const fa = require("react-icons/fa6");

const RACINE = path.resolve(__dirname, "..");
const SORTIE = path.join(RACINE, "livrables", "sujet7_diapositives.pptx");
const LOGO = path.join(RACINE, "rapport", "images", "logo_uasz.png");
const APP = "https://crises-bancaires-afrique.streamlit.app/";
const DEPOT = "https://github.com/Yahyadrame/crises-bancaires-afrique";
const D = JSON.parse(fs.readFileSync(path.join(__dirname, "donnees_diapos.json"), "utf8"));

// ---------------------------------------------------------------- charte
const HEX = {
  foret: "0F3D2E", vert: "1F6F4F", jade: "2E9E6E", anis: "8CC63F", menthe: "E7F3EC",
  brume: "F4F9F6", ardoise: "1E2A26", sourdine: "66766F", filet: "D3E5DA", crise: "C8553D",
  blanc: "FFFFFF",
};
const THEME = {
  name: "UASZ",
  headFontFace: "Georgia",
  bodyFontFace: "Calibri",
  colors: {
    dk1: HEX.ardoise, lt1: HEX.blanc, dk2: HEX.foret, lt2: HEX.brume,
    accent1: HEX.vert, accent2: HEX.anis, accent3: HEX.jade, accent4: HEX.crise,
    accent5: HEX.sourdine, accent6: HEX.menthe, hlink: HEX.jade, folHlink: HEX.vert,
  },
};

const pres = new pptxgen();
pres.layout = "LAYOUT_WIDE"; // 13,333 x 7,5 pouces
pres.title = "Anticiper les crises bancaires en Afrique";
pres.author = "Yaya Drame, Maniang Dieng, Awa Yombe Mané";
pres.company = "Université Assane Seck de Ziguinchor";
pres.theme = { headFontFace: THEME.headFontFace, bodyFontFace: THEME.bodyFontFace };
const C = pres.SchemeColor;
const COUL = {
  ardoise: C.text1, blanc: C.background1, foret: C.text2, brume: C.background2,
  vert: C.accent1, anis: C.accent2, jade: C.accent3, crise: C.accent4, sourdine: C.accent5, menthe: C.accent6,
};
const W = 13.333, MX = 0.6;

// ---------------------------------------------------------------- outils
async function icone(nom, couleur, taille = 256) {
  const svg = ReactDOMServer.renderToStaticMarkup(
    React.createElement(fa[nom], { color: "#" + couleur, size: String(taille) }));
  const png = await sharp(Buffer.from(svg)).png().toBuffer();
  return "image/png;base64," + png.toString("base64");
}

// compteur d'animations, remis à zéro à chaque diapositive
let rang = 0;
const A = (effet = "monte") => `a${String(++rang).padStart(2, "0")}|${effet}`;
function nouvelle(layout, section) {
  rang = 0;
  return pres.addSlide({ masterName: layout, sectionTitle: section });
}

const ombre = () => ({ type: "outer", color: "0F3D2E", blur: 8, offset: 2, angle: 90, opacity: 0.12 });

// pastille numérotée à gauche du titre : le motif du rapport
function pastille(s, numero) {
  s.addText(numero, {
    x: MX, y: 0.42, w: 0.78, h: 0.78, shape: pres.shapes.ROUNDED_RECTANGLE, rectRadius: 0.16,
    fill: { color: COUL.foret }, color: COUL.anis, fontFace: "Georgia", bold: true, fontSize: 24,
    align: "center", valign: "middle", margin: 0, isTextBox: true, objectName: "pastille",
  });
}

function entete(s, numero, titre) {
  pastille(s, numero);
  s.addText(titre, { placeholder: "titre" });
}

function carte(s, x, y, w, h, opts = {}) {
  s.addShape(pres.shapes.ROUNDED_RECTANGLE, {
    x, y, w, h, rectRadius: opts.rayon ?? 0.12, fill: { color: opts.fond ?? COUL.blanc },
    line: { color: opts.bord ?? HEX.filet, width: 0.75 }, shadow: opts.ombre === false ? undefined : ombre(),
    objectName: opts.nom ?? A(opts.effet ?? "monte"),
  });
}

// pastille ronde avec une icône
function rond(s, x, y, d, image, fond, nom) {
  s.addShape(pres.shapes.OVAL, { x, y, w: d, h: d, fill: { color: fond }, line: { color: fond }, objectName: nom ?? A("zoom") });
  const m = d * 0.26;
  s.addImage({ data: image, x: x + m, y: y + m, w: d - 2 * m, h: d - 2 * m, objectName: nom ? nom + "i" : A("zoom") });
}

// grand chiffre avec sa légende
function chiffre(s, x, y, w, grand, legende, opts = {}) {
  s.addText([
    { text: grand, options: { fontFace: "Georgia", bold: true, fontSize: opts.taille ?? 40, color: opts.couleur ?? COUL.foret, breakLine: true } },
    { text: legende, options: { fontSize: 14, color: COUL.ardoise } },
  ], { x, y, w, h: opts.h ?? 1.3, margin: 0, valign: "top", isTextBox: true, objectName: A(opts.effet ?? "zoom"), paraSpaceAfter: 2 });
}

function notes(s, texte) { s.addNotes(texte); }

const POLICE_GRAPHIQUE = { catAxisLabelFontFace: "+mn-lt", valAxisLabelFontFace: "+mn-lt", dataLabelFontFace: "+mn-lt", legendFontFace: "+mn-lt", titleFontFace: "+mn-lt" };

// ---------------------------------------------------------------- dispositions
pres.defineSlideMaster({
  title: "COUVERTURE",
  background: { color: COUL.foret },
  objects: [],
});

const pied = (sombre) => [
  { image: { path: LOGO, x: MX, y: 6.88, w: 0.42, h: 0.42 } },
  { text: { text: "Sujet 7 · Anticiper les crises bancaires en Afrique · UASZ", options: {
    x: MX + 0.55, y: 6.92, w: 7, h: 0.34, fontSize: 11, color: sombre ? HEX.filet : HEX.sourdine, margin: 0, valign: "middle" } } },
];

pres.defineSlideMaster({
  title: "CONTENU",
  background: { color: COUL.blanc },
  margin: [0.5, MX, 0.7, MX],
  objects: [
    ...pied(false),
    { text: { text: "", options: { x: W - MX - 0.8, y: 6.9, w: 0.8, h: 0.38, shape: pres.shapes.ROUNDED_RECTANGLE, rectRadius: 0.19, fill: { color: HEX.foret } } } },
    { placeholder: { options: { name: "titre", type: "title", x: MX + 0.98, y: 0.42, w: 11.1, h: 0.78, fontFace: "Georgia", bold: true, fontSize: 28, color: HEX.foret, align: "left", valign: "middle", margin: 0 }, text: "" } },
  ],
  slideNumber: { x: W - MX - 0.8, y: 6.9, w: 0.8, h: 0.38, color: HEX.blanc, fontSize: 12, bold: true, align: "center", valign: "middle" },
});

pres.defineSlideMaster({
  title: "SOMBRE",
  background: { color: COUL.foret },
  objects: [
    ...pied(true),
    { text: { text: "", options: { x: W - MX - 0.8, y: 6.9, w: 0.8, h: 0.38, shape: pres.shapes.ROUNDED_RECTANGLE, rectRadius: 0.19, fill: { color: HEX.anis } } } },
    { placeholder: { options: { name: "titre", type: "title", x: MX + 0.98, y: 0.42, w: 11.1, h: 0.78, fontFace: "Georgia", bold: true, fontSize: 28, color: HEX.blanc, align: "left", valign: "middle", margin: 0 }, text: "" } },
  ],
  slideNumber: { x: W - MX - 0.8, y: 6.9, w: 0.8, h: 0.38, color: HEX.foret, fontSize: 12, bold: true, align: "center", valign: "middle" },
});

// la diapositive de secours n'a pas de numéro : elle ne compte pas dans les 12
pres.defineSlideMaster({
  title: "SECOURS",
  background: { color: COUL.brume },
  objects: [
    ...pied(false),
    { placeholder: { options: { name: "titre", type: "title", x: MX + 0.98, y: 0.42, w: 9.5, h: 0.78, fontFace: "Georgia", bold: true, fontSize: 30, color: HEX.foret, align: "left", valign: "middle", margin: 0 }, text: "" } },
  ],
});

// ---------------------------------------------------------------- diapositives
async function construire() {
  const I = {};
  for (const [nom, couleur] of [
    ["FaLandmark", HEX.blanc], ["FaBell", HEX.blanc], ["FaBullseye", HEX.blanc], ["FaFaucetDrip", HEX.blanc],
    ["FaRepeat", HEX.blanc], ["FaMagnifyingGlass", HEX.blanc], ["FaDatabase", HEX.blanc],
    ["FaClockRotateLeft", HEX.blanc], ["FaChartLine", HEX.blanc], ["FaGears", HEX.blanc], ["FaBrain", HEX.blanc],
    ["FaHouseCrack", HEX.blanc], ["FaBullhorn", HEX.blanc], ["FaScaleBalanced", HEX.blanc],
    ["FaTriangleExclamation", HEX.blanc], ["FaEarthAfrica", HEX.anis], ["FaMobileScreen", HEX.foret],
    ["FaArrowRight", HEX.jade], ["FaSliders", HEX.blanc], ["FaCompass", HEX.blanc],
  ]) I[nom] = await icone(nom, couleur);
  const qr = "image/png;base64," + (await QRCode.toBuffer(APP, {
    margin: 1, width: 512, color: { dark: "#" + HEX.foret, light: "#FFFFFF" } })).toString("base64");

  // ------------------------------------------------ 1. couverture
  pres.addSection({ title: "Introduction" });
  let s = nouvelle("COUVERTURE", "Introduction");
  // grands cercles décoratifs, en haut à droite
  s.addShape(pres.shapes.OVAL, { x: 8.6, y: -2.6, w: 6.6, h: 6.6, fill: { color: COUL.vert, transparency: 45 }, line: { color: COUL.vert, transparency: 100 }, objectName: A("zoom") });
  s.addShape(pres.shapes.OVAL, { x: 10.4, y: -1.2, w: 4.2, h: 4.2, fill: { color: COUL.jade, transparency: 55 }, line: { color: COUL.jade, transparency: 100 }, objectName: A("zoom") });
  s.addShape(pres.shapes.OVAL, { x: 11.9, y: 2.3, w: 1.1, h: 1.1, fill: { color: COUL.anis }, line: { color: COUL.anis }, objectName: A("zoom") });
  // logo et université
  s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x: MX, y: 0.4, w: 1.6, h: 1.6, rectRadius: 0.2, fill: { color: COUL.blanc }, line: { color: COUL.blanc }, shadow: ombre(), objectName: A("zoom") });
  s.addImage({ path: LOGO, x: MX + 0.1, y: 0.5, w: 1.4, h: 1.4, objectName: A("zoom") });
  s.addText([
    { text: "UNIVERSITÉ ASSANE SECK DE ZIGUINCHOR", options: { bold: true, fontSize: 14, color: COUL.blanc, charSpacing: 2, breakLine: true } },
    { text: "UFR Sciences et Technologies · Département Informatique · Master 2", options: { fontSize: 12, color: HEX.filet } },
  ], { x: MX + 1.9, y: 0.75, w: 7.2, h: 0.9, margin: 0, valign: "middle", isTextBox: true, objectName: A("fondu") });
  // projet et titre
  s.addText("PROJET D'APPRENTISSAGE AUTOMATIQUE · SUJET 7", {
    x: MX, y: 2.15, w: 8, h: 0.4, fontSize: 14, bold: true, color: COUL.anis, charSpacing: 3, margin: 0, isTextBox: true, objectName: A("monte") });
  s.addText("Anticiper les crises bancaires en Afrique", {
    x: MX, y: 2.55, w: 9.2, h: 1.9, fontFace: "Georgia", bold: true, fontSize: 50, color: COUL.blanc, margin: 0, valign: "top", isTextBox: true, objectName: A("monte") });
  s.addText("Un signal d'alerte précoce sur 13 pays africains, de 1860 à 2014", {
    x: MX, y: 4.25, w: 9, h: 0.45, fontSize: 18, italic: true, color: HEX.filet, margin: 0, isTextBox: true, objectName: A("monte") });
  // message principal, aussi sur la dernière diapositive
  s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x: MX, y: 4.8, w: 8.1, h: 0.86, rectRadius: 0.12, fill: { color: COUL.vert }, line: { color: COUL.vert }, objectName: A("monte") });
  s.addText([
    { text: "Le modèle détecte ", options: {} },
    { text: "9 crises sur 10", options: { bold: true, color: COUL.anis } },
    { text: ", mais ne fait pas mieux que la règle « comme l'an dernier ».", options: {} },
  ], { x: MX + 0.22, y: 4.8, w: 7.7, h: 0.86, fontSize: 16, color: COUL.blanc, valign: "middle", margin: 0, isTextBox: true, objectName: A("monte") });
  // équipe
  const equipe = [["Yaya Drame", "Modélisation"], ["Maniang Dieng", "Données, rapport, diapositives"], ["Awa Yombe Mané", "Évaluation"]];
  equipe.forEach(([nom, role], i) => {
    s.addText([
      { text: nom, options: { bold: true, fontSize: 16, color: COUL.blanc, breakLine: true } },
      { text: role, options: { fontSize: 12, color: COUL.anis } },
    ], { x: MX + i * 2.95, y: 5.85, w: 2.8, h: 0.62, margin: 0, valign: "top", isTextBox: true, objectName: A("monte") });
  });
  s.addText([
    { text: "Voir l'application en ligne", options: { bold: true, hyperlink: { url: APP, tooltip: APP } } },
  ], { x: MX, y: 6.6, w: 3.4, h: 0.44, shape: pres.shapes.ROUNDED_RECTANGLE, rectRadius: 0.24, fill: { color: COUL.anis },
       color: COUL.foret, fontSize: 15, align: "center", valign: "middle", margin: 0, isTextBox: true, objectName: A("zoom") });
  s.addText("Année universitaire 2025-2026", {
    x: MX + 3.7, y: 6.6, w: 3.5, h: 0.44, fontSize: 13, color: HEX.filet, valign: "middle", margin: 0, isTextBox: true, objectName: A("fondu") });
  // silhouette des données : pays en crise chaque année
  s.addChart(pres.charts.BAR, [{ name: "pays en crise", labels: D.annees.map(String), values: D.pays_en_crise }], {
    x: 8.9, y: 4.3, w: 4.1, h: 2.1, barDir: "col", barGapWidthPct: 30, chartColors: [HEX.anis],
    catAxisHidden: true, valAxisHidden: true, valGridLine: { style: "none" }, catGridLine: { style: "none" },
    showLegend: false, showValue: false, objectName: A("balaie"), ...POLICE_GRAPHIQUE,
  });
  s.addText("Pays en crise bancaire chaque année, 1860-2014", {
    x: 8.9, y: 6.4, w: 4.1, h: 0.35, fontSize: 11, italic: true, color: HEX.filet, align: "right", margin: 0, isTextBox: true, objectName: A("fondu") });
  notes(s, "Maniang, 0:30. Annoncer le message tout de suite : notre modèle détecte 9 crises sur 10, mais ne fait pas mieux que la règle « comme l'an dernier » ; il ne voit pas venir les débuts de crise. Puis le plan : données, modèles, résultats.");

  // ------------------------------------------------ 2. question et enjeu
  s = nouvelle("CONTENU", "Introduction");
  entete(s, "01", "Une crise manquée coûte plus qu'une fausse alerte");
  carte(s, MX, 1.6, 6.3, 2.35, { fond: COUL.foret, bord: HEX.foret });
  s.addText([
    { text: "LA QUESTION", options: { bold: true, fontSize: 13, color: COUL.anis, charSpacing: 2, breakLine: true } },
    { text: "Un pays sera-t-il en crise bancaire cette année, puis l'année suivante ?", options: { fontFace: "Georgia", fontSize: 24, color: COUL.blanc } },
  ], { x: MX + 0.35, y: 1.75, w: 5.6, h: 2.05, margin: 0, valign: "middle", isTextBox: true, objectName: A("monte") });
  const enjeux = [
    ["FaLandmark", "Une crise coûte cher", "Dépôts perdus, crédit coupé, État qui renfloue les banques."],
    ["FaBell", "Une alerte précoce", "Une banque centrale comme la BCEAO veut être prévenue à temps."],
    ["FaBullseye", "Le rappel d'abord", "Une crise manquée coûte plus qu'une fausse alerte. Puis F1 et AUC."],
  ];
  enjeux.forEach(([ic, titre, texte], i) => {
    const y = 4.25 + i * 0.85;
    rond(s, MX, y, 0.62, I[ic], i === 2 ? COUL.crise : COUL.jade);
    s.addText([
      { text: titre, options: { bold: true, fontSize: 16, color: COUL.foret, breakLine: true } },
      { text: texte, options: { fontSize: 14, color: COUL.ardoise } },
    ], { x: MX + 0.85, y: y - 0.05, w: 5.5, h: 0.75, margin: 0, valign: "middle", isTextBox: true, objectName: A("monte") });
  });
  // le piège de l'exactitude
  carte(s, 7.35, 1.6, 5.4, 4.9, { fond: COUL.brume });
  s.addText("LE PIÈGE DE L'EXACTITUDE", { x: 7.7, y: 1.85, w: 4.8, h: 0.4, fontSize: 13, bold: true, color: COUL.vert, charSpacing: 2, margin: 0, isTextBox: true, objectName: A("fondu") });
  s.addText("Répondre toujours « pas de crise » donne", { x: 7.7, y: 2.3, w: 4.8, h: 0.4, fontSize: 15, color: COUL.ardoise, margin: 0, isTextBox: true, objectName: A("fondu") });
  chiffre(s, 7.7, 2.8, 4.8, "91 %", "d'exactitude…", { taille: 60, couleur: COUL.foret, h: 1.35 });
  chiffre(s, 7.7, 4.2, 4.8, "0 crise", "détectée : un rappel nul.", { taille: 60, couleur: COUL.crise, h: 1.35 });
  s.addText("Classification binaire déséquilibrée, sur un panel pays × années.", { x: 7.7, y: 5.6, w: 4.8, h: 0.7, fontSize: 13, italic: true, color: COUL.sourdine, margin: 0, isTextBox: true, objectName: A("fondu") });
  notes(s, "Maniang, 0:45. La cible est banking_crisis, l'année même puis l'année suivante. Toujours « pas de crise » donne 91 % d'exactitude et un rappel nul : c'est pour ça que la métrique principale est le rappel, jamais l'exactitude.");

  // ------------------------------------------------ 3. les données
  pres.addSection({ title: "Données" });
  s = nouvelle("CONTENU", "Données");
  entete(s, "02", "94 crises en 155 ans, surtout autour de 1990");
  carte(s, MX, 1.6, 8.3, 4.95, { effet: "fondu" });
  s.addChart(pres.charts.BAR, [{ name: "pays en crise bancaire", labels: D.annees.map(String), values: D.pays_en_crise }], {
    x: MX + 0.2, y: 1.7, w: 7.9, h: 4.75, barDir: "col", barGapWidthPct: 25, chartColors: [HEX.crise],
    showTitle: true, title: "Nombre de pays en crise bancaire, chaque année", titleFontSize: 15, titleColor: HEX.foret,
    catAxisLabelFrequency: 20, catAxisLabelColor: HEX.sourdine, catAxisLabelFontSize: 12, catAxisLineShow: true, catAxisLineColor: HEX.filet,
    valAxisLabelColor: HEX.sourdine, valAxisLabelFontSize: 12, valAxisMaxVal: 8, valAxisMajorUnit: 2, valAxisLineShow: false,
    valGridLine: { color: HEX.filet, size: 0.5 }, catGridLine: { style: "none" }, showLegend: false,
    objectName: A("balaie"), ...POLICE_GRAPHIQUE,
  });
  const stats = [["13", "pays africains"], ["1860-2014", "155 ans, 1 059 lignes"], ["94", "crises bancaires (8,9 %)"]];
  stats.forEach(([g, l], i) => {
    carte(s, 9.2, 1.6 + i * 1.33, 3.55, 1.18, { fond: COUL.menthe, bord: HEX.menthe, effet: "zoom" });
    s.addText([
      { text: g, options: { fontFace: "Georgia", bold: true, fontSize: 30, color: i === 2 ? COUL.crise : COUL.foret, breakLine: true } },
      { text: l, options: { fontSize: 14, color: COUL.ardoise } },
    ], { x: 9.45, y: 1.66 + i * 1.33, w: 3.1, h: 1.06, margin: 0, valign: "middle", isTextBox: true, objectName: A("zoom") });
  });
  s.addText([
    { text: "Kaggle, d'après Reinhart et Rogoff. ", options: { bold: true } },
    { text: "Une seule économie de l'UEMOA : la Côte d'Ivoire. Séries de longueurs différentes, avec des trous." },
  ], { x: 9.2, y: 5.6, w: 3.55, h: 0.95, fontSize: 12, color: COUL.sourdine, margin: 0, valign: "top", isTextBox: true, objectName: A("fondu") });
  notes(s, "Maniang, 1:00. Montrer que les crises durent plusieurs années et se groupent dans les années 1980-1990. 94 crises seulement, soit 8,9 % des lignes.");

  // ------------------------------------------------ 4. trois pièges
  s = nouvelle("CONTENU", "Données");
  entete(s, "03", "Trois pièges à éviter avant de modéliser");
  const pieges = [
    ["FaFaucetDrip", COUL.crise, "Fuite", "96 %", "des crises systémiques sont bancaires (corrélation 0,86).",
      "systemic_crisis est mesurée pendant la crise : variable exclue."],
    ["FaRepeat", COUL.jade, "Persistance", "77 % / 2 %", "de crise l'année suivante, après une crise / après une année calme.",
      "La règle « comme l'an dernier » sera dure à battre."],
    ["FaMagnifyingGlass", COUL.vert, "Défauts cachés", "53", "taux de change nuls (Côte d'Ivoire, Nigeria), traités comme manquants.",
      "4 valeurs 2 dans une variable binaire ramenées à 1 ; hyperinflations gardées."],
  ];
  pieges.forEach(([ic, couleur, titre, grand, texte, suite], i) => {
    const x = MX + i * 4.12, w = 3.85;
    carte(s, x, 1.6, w, 4.95);
    rond(s, x + 0.35, 1.9, 0.85, I[ic], couleur);
    s.addText(titre, { x: x + 1.35, y: 1.9, w: w - 1.5, h: 0.85, fontFace: "Georgia", bold: true, fontSize: 20, color: COUL.foret, valign: "middle", margin: 0, isTextBox: true, objectName: A("monte") });
    s.addText(grand, { x: x + 0.35, y: 3.0, w: w - 0.7, h: 0.9, fontFace: "Georgia", bold: true, fontSize: 40, color: couleur, margin: 0, valign: "middle", isTextBox: true, objectName: A("zoom") });
    s.addText(texte, { x: x + 0.35, y: 3.95, w: w - 0.7, h: 1.0, fontSize: 15, color: COUL.ardoise, margin: 0, valign: "top", isTextBox: true, objectName: A("monte") });
    s.addText(suite, { x: x + 0.35, y: 5.15, w: w - 0.7, h: 1.2, fontSize: 14, italic: true, color: COUL.sourdine, margin: 0, valign: "top", isTextBox: true, objectName: A("fondu") });
  });
  notes(s, "Maniang, 1:00. Avant 1995, 96 % des crises systémiques sont bancaires : garder systemic_crisis serait une fuite. La persistance annonce le résultat final.");

  // ------------------------------------------------ 5. préparation sans fuite
  s = nouvelle("CONTENU", "Données");
  entete(s, "04", "Une préparation sans fuite, dans un Pipeline");
  const etapes = [
    ["FaDatabase", "Données nettoyées", "zéros → manquants, valeurs 2 → 1"],
    ["FaClockRotateLeft", "Variables décalées", "1 et 2 ans, variations, crises des 3 dernières années"],
    ["FaChartLine", "Log signé", "inflation et change, très asymétriques"],
    ["FaGears", "Pipeline", "imputation, standardisation, indicatrices pays"],
    ["FaBrain", "Modèle", "ajusté sur chaque pli, jamais sur le test"],
  ];
  const lw = 2.2, gap = 0.28;
  etapes.forEach(([ic, titre, texte], i) => {
    const x = MX + i * (lw + gap);
    carte(s, x, 1.6, lw, 2.95, { fond: i === 3 ? COUL.foret : COUL.blanc, bord: i === 3 ? HEX.foret : HEX.filet });
    rond(s, x + (lw - 0.8) / 2, 1.85, 0.8, I[ic], i === 3 ? COUL.anis : COUL.jade);
    s.addText([
      { text: titre, options: { bold: true, fontSize: 16, color: i === 3 ? COUL.blanc : COUL.foret, breakLine: true } },
      { text: texte, options: { fontSize: 13, color: i === 3 ? COUL.menthe : COUL.ardoise } },
    ], { x: x + 0.12, y: 2.8, w: lw - 0.24, h: 1.6, align: "center", valign: "top", margin: 0, isTextBox: true, objectName: A("monte") });
    if (i < etapes.length - 1) s.addImage({ data: I.FaArrowRight, x: x + lw + 0.04, y: 2.98, w: 0.2, h: 0.2, objectName: A("fondu") });
  });
  carte(s, MX, 4.95, 6.0, 1.6, { fond: COUL.menthe, bord: HEX.menthe });
  s.addText([
    { text: "Décalage par jointure sur l'année ", options: { bold: true, color: COUL.foret } },
    { text: "year − k : une année absente (Nigeria 1991) reste absente, au lieu de prendre la valeur d'une autre année.", options: { color: COUL.ardoise } },
  ], { x: MX + 0.3, y: 5.05, w: 5.4, h: 1.4, fontSize: 15, margin: 0, valign: "middle", isTextBox: true, objectName: A("monte") });
  carte(s, 6.95, 4.95, 5.8, 1.6, { fond: COUL.brume });
  s.addText([
    { text: "Toute la période gardée", options: { bold: true, fontSize: 16, color: COUL.foret, breakLine: true } },
    { text: "AUC 0,83 contre 0,73 en partant de 1960.", options: { fontSize: 15, color: COUL.ardoise } },
  ], { x: 7.25, y: 5.05, w: 5.2, h: 1.4, margin: 0, valign: "middle", isTextBox: true, objectName: A("monte") });
  notes(s, "Maniang, 1:00. Tout ce qui apprend des données est dans le Pipeline, ajusté sur chaque pli : pas de fuite du test vers l'apprentissage.");

  // ------------------------------------------------ 6. protocole
  pres.addSection({ title: "Modèles" });
  s = nouvelle("CONTENU", "Modèles");
  entete(s, "05", "On découpe dans le temps, jamais au hasard");
  // échelle : 1860-1975 compressé à gauche, 1975-2015 détaillé
  const x0 = 2.75, xa = 5.0, xb = 12.6;
  const X = (an) => an <= 1975 ? x0 + (an - 1860) / 115 * (xa - x0) : xa + (an - 1975) / 40 * (xb - xa);
  const lignes = [
    ["Pli 1", 1980, 1985, "8 crises (les deux horizons)", COUL.jade],
    ["Pli 2", 1985, 1990, "9 crises (les deux horizons)", COUL.jade],
    ["Pli 3", 1990, 1995, "28 crises (27 pour l'année suivante)", COUL.jade],
    ["Test", 1995, 2015, "40 crises · utilisé une seule fois", COUL.crise],
  ];
  lignes.forEach(([nom, debut, fin, texte, couleur], i) => {
    const y = 1.75 + i * 0.82;
    s.addText(nom, { x: MX, y, w: 1.9, h: 0.55, fontSize: 16, bold: true, color: i === 3 ? COUL.crise : COUL.foret, valign: "middle", margin: 0, isTextBox: true, objectName: A("fondu") });
    s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x: x0, y, w: X(debut) - x0 - 0.04, h: 0.55, rectRadius: 0.08, fill: { color: COUL.menthe }, line: { color: HEX.filet, width: 0.75 }, objectName: A("balaie") });
    s.addText(`apprentissage : 1860-${debut - 1}`, { x: x0 + 0.15, y, w: X(debut) - x0 - 0.3, h: 0.55, fontSize: 13, color: COUL.vert, valign: "middle", margin: 0, isTextBox: true, objectName: A("fondu") });
    s.addText(i === 3 ? texte : `${debut}-${String(fin - 1).slice(2)}`, {
      x: X(debut), y, w: X(fin) - X(debut), h: 0.55, shape: pres.shapes.ROUNDED_RECTANGLE, rectRadius: 0.08,
      fill: { color: couleur }, color: COUL.blanc, bold: true, fontSize: 13, align: "center", valign: "middle", margin: 0, isTextBox: true, objectName: A("balaie") });
    if (i < 3) s.addText(texte, { x: X(fin) + 0.12, y, w: 3.6, h: 0.55, fontSize: 13, color: COUL.ardoise, valign: "middle", margin: 0, isTextBox: true, objectName: A("fondu") });
  });
  // axe
  s.addShape(pres.shapes.LINE, { x: x0, y: 5.12, w: xb - x0, h: 0, line: { color: HEX.sourdine, width: 1 }, objectName: A("balaie") });
  for (const an of [1860, 1980, 1985, 1990, 1995, 2014]) {
    s.addText(String(an), { x: X(an === 2014 ? 2015 : an) - 0.4, y: 5.17, w: 0.8, h: 0.3, fontSize: 12, color: COUL.sourdine, align: "center", margin: 0, isTextBox: true, objectName: A("fondu") });
  }
  s.addText("·  ·  ·", { x: (x0 + xa) / 2 - 0.4, y: 5.17, w: 0.8, h: 0.3, fontSize: 12, color: COUL.sourdine, align: "center", margin: 0, isTextBox: true, objectName: A("fondu") });
  const regles = [
    ["Découpage selon l'année prédite.", "Jamais de KFold aléatoire. Graine 42."],
    ["Modèle, hyperparamètres et seuil", "figés avant le test."],
  ];
  regles.forEach(([a, b], i) => {
    carte(s, MX + i * 6.15, 5.65, 5.95, 0.95, { fond: COUL.brume, effet: "monte" });
    s.addText([{ text: a + " ", options: { bold: true, color: COUL.foret } }, { text: b, options: { color: COUL.ardoise } }],
      { x: MX + 0.3 + i * 6.15, y: 5.65, w: 5.4, h: 0.95, fontSize: 15, valign: "middle", margin: 0, isTextBox: true, objectName: A("monte") });
  });
  notes(s, "Yaya, 1:00. On apprend sur tout ce qui précède 1980, 1985 ou 1990 et on valide sur les cinq années suivantes. Les plis ont 8, 9 et 28 crises pour l'année même, 8, 9 et 27 pour l'année suivante. Le test 1995-2014 n'est utilisé qu'une fois. Un KFold aléatoire ferait prédire 1985 avec des données de 1990.");

  // ------------------------------------------------ 7. références et cinq modèles
  s = nouvelle("CONTENU", "Modèles");
  entete(s, "06", "La logistique a la meilleure AUC en validation");
  const modeles = ["Dummy", "Règle « comme l'an dernier »", "Régression logistique", "SVM à noyau RBF", "Arbre de profondeur 3", "Forêt aléatoire", "Boosting"];
  carte(s, MX, 1.6, 8.1, 4.95, { effet: "fondu" });
  s.addChart(pres.charts.BAR, [
    { name: "Année même", labels: modeles, values: [0.50, 0.82, 0.83, 0.71, 0.62, 0.81, 0.73] },
    { name: "Année suivante", labels: modeles, values: [0.50, 0.83, 0.81, 0.62, 0.60, 0.77, 0.72] },
  ], {
    x: MX + 0.15, y: 1.7, w: 7.8, h: 4.75, barDir: "bar", barGapWidthPct: 45, chartColors: [HEX.vert, HEX.anis],
    showTitle: true, title: "AUC en validation (moyenne des trois plis)", titleFontSize: 15, titleColor: HEX.foret,
    catAxisOrientation: "maxMin", catAxisLabelColor: HEX.ardoise, catAxisLabelFontSize: 13, catAxisLineShow: false,
    valAxisMinVal: 0.4, valAxisMaxVal: 0.9, valAxisMajorUnit: 0.1, valAxisLabelFormatCode: "0.0", valAxisLabelColor: HEX.sourdine, valAxisLabelFontSize: 12,
    valAxisLineShow: false, valGridLine: { color: HEX.filet, size: 0.5 }, catGridLine: { style: "none" },
    showValue: true, dataLabelPosition: "outEnd", dataLabelFormatCode: "0.00", dataLabelColor: HEX.ardoise, dataLabelFontSize: 11,
    showLegend: true, legendPos: "b", legendFontSize: 13, legendColor: HEX.ardoise,
    objectName: A("balaie"), ...POLICE_GRAPHIQUE,
  });
  carte(s, 9.0, 1.6, 3.75, 1.85, { fond: COUL.foret, bord: HEX.foret, effet: "zoom" });
  s.addText([
    { text: "0,83", options: { fontFace: "Georgia", bold: true, fontSize: 40, color: COUL.anis, breakLine: true } },
    { text: "la meilleure AUC, devant la forêt et le boosting.", options: { fontSize: 14, color: COUL.blanc } },
  ], { x: 9.3, y: 1.65, w: 3.2, h: 1.75, margin: 0, valign: "middle", isTextBox: true, objectName: A("zoom") });
  carte(s, 9.0, 3.6, 3.75, 1.4, { fond: COUL.brume, effet: "monte" });
  s.addText([
    { text: "Mais la règle tient", options: { bold: true, fontSize: 15, color: COUL.crise, breakLine: true } },
    { text: "Au seuil de 0,5, aucun modèle n'atteint son F1 de 0,74.", options: { fontSize: 14, color: COUL.ardoise } },
  ], { x: 9.3, y: 3.65, w: 3.2, h: 1.3, margin: 0, valign: "middle", isTextBox: true, objectName: A("monte") });
  carte(s, 9.0, 5.15, 3.75, 1.4, { fond: COUL.brume, effet: "monte" });
  s.addText([
    { text: "Un pays jamais vu", options: { bold: true, fontSize: 15, color: COUL.foret, breakLine: true } },
    { text: "AUC 0,90 puis 0,93 sur les dix pays avec crises, mais F1 sous la règle.", options: { fontSize: 14, color: COUL.ardoise } },
  ], { x: 9.3, y: 5.2, w: 3.2, h: 1.3, margin: 0, valign: "middle", isTextBox: true, objectName: A("monte") });
  notes(s, "Yaya, 1:30. Trois familles : linéaire, SVM, arbres et ensembles, comparées aux Dummy et à la règle. Les Dummy ne détectent rien. La logistique a la meilleure AUC, mais au seuil de 0,5 aucun modèle n'atteint le F1 de la règle (0,74). Sur un pays jamais vu, l'AUC reste haute (0,90 puis 0,93 sur les dix pays avec crises), mais le F1 reste sous celui de la règle.");

  // ------------------------------------------------ 8. réglage et seuil
  s = nouvelle("CONTENU", "Modèles");
  entete(s, "07", "Un seuil bas pour détecter 4 crises sur 5");
  s.addText("AUC APRÈS RÉGLAGE · MOYENNE ± ÉCART-TYPE · ANNÉE MÊME, PUIS SUIVANTE", { x: MX, y: 1.6, w: 6.6, h: 0.4, fontSize: 12, bold: true, color: COUL.vert, charSpacing: 1, margin: 0, isTextBox: true, objectName: A("fondu") });
  const regl = [["Logistique", "0,83 ± 0,06   0,81 ± 0,09", true], ["Forêt aléatoire", "0,82 ± 0,06   0,81 ± 0,05", false], ["Boosting", "0,81 ± 0,05   0,78 ± 0,08", false]];
  regl.forEach(([nom, v, retenu], i) => {
    const y = 2.1 + i * 1.05;
    carte(s, MX, y, 6.4, 0.88, { fond: retenu ? COUL.menthe : COUL.blanc, bord: retenu ? HEX.jade : HEX.filet });
    s.addText(nom, { x: MX + 0.3, y, w: 2.0, h: 0.88, fontSize: 16, bold: true, color: COUL.foret, valign: "middle", margin: 0, isTextBox: true, objectName: A("monte") });
    s.addText(v, { x: MX + 2.25, y, w: 2.95, h: 0.88, fontFace: "Georgia", fontSize: 16, bold: true, color: COUL.ardoise, valign: "middle", margin: 0, isTextBox: true, objectName: A("monte") });
    if (retenu) s.addText("retenue", { x: MX + 5.25, y: y + 0.22, w: 1.0, h: 0.44, shape: pres.shapes.ROUNDED_RECTANGLE, rectRadius: 0.22, fill: { color: COUL.jade }, color: COUL.blanc, bold: true, fontSize: 12, align: "center", valign: "middle", margin: 0, isTextBox: true, objectName: A("zoom") });
  });
  s.addText("Les écarts sont plus petits que l'écart-type entre plis. On garde la logistique, parce que ses poids se lisent.", {
    x: MX, y: 5.3, w: 6.4, h: 1.0, fontSize: 15, italic: true, color: COUL.sourdine, margin: 0, valign: "top", isTextBox: true, objectName: A("fondu") });
  carte(s, 7.35, 1.6, 5.4, 4.95, { fond: COUL.foret, bord: HEX.foret, effet: "fondu" });
  s.addText("LE SEUIL D'ALERTE", { x: 7.7, y: 1.85, w: 4.8, h: 0.4, fontSize: 13, bold: true, color: COUL.anis, charSpacing: 2, margin: 0, isTextBox: true, objectName: A("fondu") });
  s.addText("Meilleur F1 parmi les seuils qui donnent un rappel d'au moins 0,80, choisi sur la validation.", { x: 7.7, y: 2.3, w: 4.8, h: 1.0, fontSize: 16, color: COUL.blanc, margin: 0, valign: "top", isTextBox: true, objectName: A("monte") });
  [["0,25", "année même"], ["0,23", "année suivante"]].forEach(([v, l], i) => {
    s.addText([
      { text: v, options: { fontFace: "Georgia", bold: true, fontSize: 54, color: COUL.anis, breakLine: true } },
      { text: l, options: { fontSize: 15, color: COUL.menthe } },
    ], { x: 7.7 + i * 2.45, y: 3.45, w: 2.3, h: 1.6, margin: 0, valign: "top", isTextBox: true, objectName: A("zoom") });
  });
  s.addText("Jamais choisi sur le test.", { x: 7.7, y: 5.55, w: 4.8, h: 0.5, fontSize: 16, bold: true, color: COUL.blanc, margin: 0, isTextBox: true, objectName: A("monte") });
  notes(s, "Yaya, 1:15. Après réglage : logistique 0,83 ± 0,06 et 0,81 ± 0,09, forêt 0,82 ± 0,06 et 0,81 ± 0,05, boosting 0,81 ± 0,05 et 0,78 ± 0,08. Les écarts sont plus petits que l'écart-type : on garde la logistique, lisible. Le seuil est choisi sur les prédictions des trois plis de validation réunis, jamais sur le test. Sur ces mêmes prédictions, la règle a un F1 de 0,78 puis 0,79.");

  // ------------------------------------------------ 9. résultats sur le test
  pres.addSection({ title: "Résultats" });
  s = nouvelle("CONTENU", "Résultats");
  entete(s, "08", "Test 1995-2014 : 9 crises sur 10, trop d'alertes");
  const cat = ["Logistique", "Règle", "Isolation Forest"];
  [["Crise l'année même", [35, 35, 26], [110, 10, 42]], ["Crise l'année suivante", [36, 35, 33], [136, 10, 91]]].forEach(([titre, det, fa_], i) => {
    const x = MX + i * 3.95;
    carte(s, x, 1.6, 3.75, 4.4, { effet: "fondu" });
    s.addChart(pres.charts.BAR, [
      { name: "crises détectées (sur 40)", labels: cat, values: det },
      { name: "fausses alertes (sur 218)", labels: cat, values: fa_ },
    ], {
      x: x + 0.1, y: 1.7, w: 3.55, h: 4.2, barDir: "col", barGapWidthPct: 40, chartColors: [HEX.jade, HEX.crise],
      showTitle: true, title: titre, titleFontSize: 14, titleColor: HEX.foret,
      catAxisLabelColor: HEX.ardoise, catAxisLabelFontSize: 11, valAxisHidden: true, valAxisMaxVal: 150,
      valGridLine: { style: "none" }, catGridLine: { style: "none" },
      showValue: true, dataLabelPosition: "outEnd", dataLabelColor: HEX.ardoise, dataLabelFontSize: 11,
      showLegend: true, legendPos: "b", legendFontSize: 11, legendColor: HEX.ardoise,
      objectName: A("balaie"), ...POLICE_GRAPHIQUE,
    });
  });
  s.addText([
    { text: "Isolation Forest : ", options: { bold: true, color: COUL.foret } },
    { text: "repère les années inhabituelles à partir de neuf indicateurs, sans utiliser la cible.", options: { color: COUL.ardoise } },
  ], { x: MX, y: 6.1, w: 7.7, h: 0.45, fontSize: 13, margin: 0, valign: "middle", isTextBox: true, objectName: A("fondu") });
  const res = [
    ["0,875 et 0,90", "de rappel, année même et année suivante : objectif tenu", COUL.jade],
    ["110 et 136", "fausses alertes sur 218 années calmes, année même et suivante", COUL.crise],
    ["10", "fausses alertes seulement pour la règle, qui détecte autant de crises (F1 0,82)", COUL.foret],
    ["0 et 1 sur 5", "débuts de crise détectés, année même et année suivante", COUL.crise],
  ];
  res.forEach(([g, l, couleur], i) => {
    const y = 1.6 + i * 1.26;
    carte(s, 8.55, y, 4.2, 1.12, { fond: COUL.brume, effet: "monte" });
    s.addText([
      { text: g, options: { fontFace: "Georgia", bold: true, fontSize: 24, color: couleur, breakLine: true } },
      { text: l, options: { fontSize: 13, color: COUL.ardoise } },
    ], { x: 8.8, y: y + 0.04, w: 3.8, h: 1.04, margin: 0, valign: "middle", isTextBox: true, objectName: A("monte") });
  });
  notes(s, "Awa, 1:15. Rappel de 0,875 l'année même et 0,90 l'année suivante : l'objectif est tenu. Mais le modèle déclenche 110 et 136 fausses alertes. Il ne voit aucun début de crise l'année même, un sur cinq l'année suivante. L'Isolation Forest repère les années inhabituelles à partir de neuf indicateurs, sans utiliser la cible. 35 des 40 crises continuent une crise en cours : la règle les voit aussi. Sur le test, notre modèle ne fait pas mieux que la règle simple.");

  // ------------------------------------------------ 10. ce que le modèle a appris
  s = nouvelle("CONTENU", "Résultats");
  entete(s, "09", "Le modèle a surtout appris que les crises durent");
  const FR = { Zambia: "Zambie", Egypt: "Égypte", Mauritius: "Maurice", Nigeria: "Nigeria", Zimbabwe: "Zimbabwe", Kenya: "Kenya" };
  const P = D.poids_annee_meme.map((p) => ({ ...p, nom: p.nom.replace(/^pays : (.+)$/, (_, n) => "pays : " + (FR[n] ?? n)) }));
  carte(s, MX, 1.6, 7.6, 4.95, { effet: "fondu" });
  s.addChart(pres.charts.BAR, [
    { name: "vers la crise", labels: P.map((p) => p.nom), values: P.map((p) => Math.max(p.poids, 0)) },
    { name: "vers le calme", labels: P.map((p) => p.nom), values: P.map((p) => Math.min(p.poids, 0)) },
  ], {
    x: MX + 0.15, y: 1.7, w: 7.3, h: 4.75, barDir: "bar", barGrouping: "stacked", barGapWidthPct: 35,
    chartColors: [HEX.crise, HEX.jade], showTitle: true, title: "Les 8 plus gros poids (crise l'année même)", titleFontSize: 15, titleColor: HEX.foret,
    catAxisOrientation: "maxMin", catAxisLabelColor: HEX.ardoise, catAxisLabelFontSize: 12, catAxisLabelPos: "low", catAxisLineShow: false,
    valAxisMinVal: -2, valAxisMaxVal: 4, valAxisMajorUnit: 1, valAxisLabelColor: HEX.sourdine, valAxisLabelFontSize: 11, valAxisLineShow: false,
    valGridLine: { color: HEX.filet, size: 0.5 }, catGridLine: { style: "none" },
    showValue: true, dataLabelPosition: "inEnd", dataLabelFormatCode: "0.0;-0.0;", dataLabelColor: HEX.blanc, dataLabelFontSize: 11,
    showLegend: true, legendPos: "b", legendFontSize: 12, legendColor: HEX.ardoise,
    objectName: A("balaie"), ...POLICE_GRAPHIQUE,
  });
  const appris = [
    ["FaRepeat", COUL.crise, "La crise en cours", "Le plus gros poids : le modèle a appris la persistance."],
    ["FaTriangleExclamation", COUL.jade, "Les signes de stress", "Défaut extérieur, variation du change, crises passées poussent vers la crise."],
    ["FaCompass", COUL.vert, "Côte d'Ivoire", "5 fausses alertes autour de la dévaluation du franc CFA de 1994."],
  ];
  appris.forEach(([ic, couleur, titre, texte], i) => {
    const y = 1.75 + i * 1.6;
    rond(s, 8.55, y, 0.7, I[ic], couleur);
    s.addText([
      { text: titre, options: { bold: true, fontSize: 17, color: COUL.foret, breakLine: true } },
      { text: texte, options: { fontSize: 14, color: COUL.ardoise } },
    ], { x: 9.45, y: y - 0.1, w: 3.3, h: 1.4, margin: 0, valign: "top", isTextBox: true, objectName: A("monte") });
  });
  notes(s, "Awa, 1:15. Le plus gros poids est la crise en cours. Les niveaux par pays (Égypte, Kenya) expliquent une partie des fausses alertes. La Côte d'Ivoire est alertée pendant et après la dévaluation de 1994.");

  // ------------------------------------------------ 11. limites et éthique
  s = nouvelle("CONTENU", "Résultats");
  entete(s, "10", "Peu de débuts de crise, des erreurs qui coûtent");
  carte(s, MX, 1.6, 5.9, 4.95, { fond: COUL.brume });
  s.addText("LIMITES", { x: MX + 0.35, y: 1.85, w: 5, h: 0.4, fontSize: 13, bold: true, color: COUL.vert, charSpacing: 2, margin: 0, isTextBox: true, objectName: A("fondu") });
  const limites = [
    ["5", "débuts de crise seulement dans le test, sur 94 crises en tout."],
    ["1", "seul pays de l'UEMOA, et un change imputé en Côte d'Ivoire après 1999."],
    ["0,50", "d'AUC pour l'Isolation Forest en validation : une crise n'est pas une année atypique."],
  ];
  limites.forEach(([g, t], i) => {
    const y = 2.4 + i * 1.33;
    s.addText(g, { x: MX + 0.35, y, w: 1.45, h: 1.1, fontFace: "Georgia", bold: true, fontSize: 36, color: COUL.foret, valign: "middle", margin: 0, isTextBox: true, objectName: A("zoom") });
    s.addText(t, { x: MX + 1.85, y, w: 3.8, h: 1.1, fontSize: 15, color: COUL.ardoise, valign: "middle", margin: 0, isTextBox: true, objectName: A("monte") });
  });
  const ethique = [
    ["FaHouseCrack", COUL.crise, "Crise manquée", "Épargnants et économie lésés, faute d'avoir agi à temps."],
    ["FaBullhorn", COUL.vert, "Fausse alerte", "Panique possible ; pays jugés fragiles à tort (Kenya, Égypte, Algérie)."],
    ["FaScaleBalanced", COUL.foret, "Corrélation, pas causalité", "Le modèle signale, il n'explique pas. Il ne doit pas décider seul."],
  ];
  ethique.forEach(([ic, couleur, titre, texte], i) => {
    const y = 1.6 + i * 1.72;
    carte(s, 6.85, y, 5.9, 1.51);
    rond(s, 7.1, y + 0.36, 0.78, I[ic], couleur);
    s.addText([
      { text: titre, options: { bold: true, fontSize: 17, color: COUL.foret, breakLine: true } },
      { text: texte, options: { fontSize: 14, color: COUL.ardoise } },
    ], { x: 8.1, y: y + 0.08, w: 4.45, h: 1.35, margin: 0, valign: "middle", isTextBox: true, objectName: A("monte") });
  });
  notes(s, "Awa, 1:00. Corrélation, pas causalité. Une crise manquée lèse les épargnants ; une fausse alerte peut créer la panique qu'elle annonce.");

  // ------------------------------------------------ 12. conclusion
  pres.addSection({ title: "Conclusion" });
  s = nouvelle("SOMBRE", "Conclusion");
  s.addText("11", { x: MX, y: 0.42, w: 0.78, h: 0.78, shape: pres.shapes.ROUNDED_RECTANGLE, rectRadius: 0.16, fill: { color: COUL.anis }, color: COUL.foret, fontFace: "Georgia", bold: true, fontSize: 24, align: "center", valign: "middle", margin: 0, isTextBox: true, objectName: "pastille" });
  s.addText("Un signal parmi d'autres, pas un décideur", { placeholder: "titre" });
  s.addShape(pres.shapes.OVAL, { x: 10.2, y: 4.3, w: 5.5, h: 5.5, fill: { color: COUL.vert, transparency: 50 }, line: { color: COUL.vert, transparency: 100 }, objectName: A("zoom") });
  s.addText([
    { text: "Notre modèle détecte ", options: {} },
    { text: "9 crises sur 10", options: { color: COUL.anis, bold: true } },
    { text: ", mais ne fait pas mieux que la règle « comme l'an dernier » : il ne voit pas venir les débuts de crise.", options: {} },
  ], { x: MX, y: 1.6, w: 8.6, h: 1.9, fontFace: "Georgia", fontSize: 26, color: COUL.blanc, margin: 0, valign: "top", isTextBox: true, objectName: A("monte") });
  const recos = [
    "Ne pas l'utiliser seul : un signal parmi d'autres, avec un jugement humain.",
    "Toujours le comparer à la règle simple.",
    "Collecter des données plus fréquentes et bancaires, sur plus de pays de l'UEMOA.",
  ];
  recos.forEach((t, i) => {
    const y = 3.75 + i * 0.95;
    s.addText(String(i + 1), { x: MX, y, w: 0.6, h: 0.6, shape: pres.shapes.OVAL, fill: { color: COUL.anis }, color: COUL.foret, bold: true, fontSize: 18, align: "center", valign: "middle", margin: 0, isTextBox: true, objectName: A("zoom") });
    s.addText(t, { x: MX + 0.85, y: y - 0.1, w: 7.6, h: 0.8, fontSize: 17, color: COUL.blanc, valign: "middle", margin: 0, isTextBox: true, objectName: A("monte") });
  });
  // l'application : QR code et lien
  s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x: 9.65, y: 1.6, w: 3.1, h: 4.0, rectRadius: 0.15, fill: { color: COUL.blanc }, line: { color: COUL.blanc }, shadow: ombre(), objectName: A("zoom") });
  s.addImage({ data: I.FaMobileScreen, x: 9.95, y: 1.85, w: 0.32, h: 0.32, objectName: A("fondu") });
  s.addText("Essayez l'application", { x: 10.35, y: 1.8, w: 2.3, h: 0.42, fontSize: 15, bold: true, color: COUL.foret, valign: "middle", margin: 0, isTextBox: true, objectName: A("fondu") });
  s.addImage({ data: qr, x: 9.95, y: 2.35, w: 2.5, h: 2.5, objectName: A("zoom") });
  s.addText([{ text: "crises-bancaires-afrique.streamlit.app", options: { hyperlink: { url: APP, tooltip: APP } } }], {
    x: 9.8, y: 4.95, w: 2.8, h: 0.4, fontSize: 11, color: COUL.vert, align: "center", margin: 0, isTextBox: true, objectName: A("fondu") });
  notes(s, "Awa, 0:30. Rappeler le message, puis les trois recommandations. Puis démonstration de l'application par Yaya (2 minutes, bonus).");

  // ------------------------------------------------ 13. secours
  pres.addSection({ title: "Secours" });
  s = nouvelle("SECOURS", "Secours");
  s.addText("+", { x: MX, y: 0.42, w: 0.78, h: 0.78, shape: pres.shapes.ROUNDED_RECTANGLE, rectRadius: 0.16, fill: { color: COUL.sourdine }, color: COUL.blanc, fontFace: "Georgia", bold: true, fontSize: 26, align: "center", valign: "middle", margin: 0, isTextBox: true, objectName: "pastille" });
  s.addText("Secours : chiffres du test (1995-2014)", { placeholder: "titre" });
  const tete = (t) => ({ text: t, options: { bold: true, color: HEX.blanc, fill: { color: HEX.foret }, align: t === "Test, 40 crises" ? "left" : "center" } });
  const groupe = (t) => [{ text: t, options: { bold: true, color: HEX.foret, fill: { color: HEX.menthe }, colspan: 7 } }];
  const ligne = (vals) => vals.map((v, j) => ({ text: v, options: { align: j === 0 ? "left" : "center", color: HEX.ardoise, fill: { color: HEX.blanc } } }));
  const lignesT = [
    ["Test, 40 crises", "Détectées", "Fausses alertes", "Rappel", "Précision", "F1", "AUC"].map(tete),
    groupe("Année même"),
    ligne(["Logistique (seuil 0,25)", "35", "110", "0,875", "0,24", "0,38", "0,85"]),
    ligne(["Règle « comme l'an dernier »", "35", "10", "0,875", "0,78", "0,82", "0,92"]),
    ligne(["Isolation Forest", "26", "42", "0,65", "0,38", "0,48", "0,79"]),
    groupe("Année suivante"),
    ligne(["Logistique (seuil 0,23)", "36", "136", "0,90", "0,21", "0,34", "0,84"]),
    ligne(["Règle « comme l'an dernier »", "35", "10", "0,875", "0,78", "0,82", "0,92"]),
    ligne(["Isolation Forest", "33", "91", "0,825", "0,27", "0,40", "0,78"]),
  ];
  s.addTable(lignesT, {
    x: MX, y: 1.6, w: W - 2 * MX, colW: [4.4, 1.3, 1.73, 1.2, 1.3, 1.0, 1.2], rowH: 0.5,
    fontSize: 15, fontFace: "Calibri", valign: "middle", border: { type: "solid", color: HEX.filet, pt: 0.75 }, margin: [0.04, 0.12, 0.04, 0.12],
    objectName: A("fondu"),
  });
  s.addText("À montrer seulement si le jury demande les chiffres exacts.", { x: MX, y: 6.25, w: 9, h: 0.4, fontSize: 13, italic: true, color: COUL.sourdine, margin: 0, isTextBox: true, objectName: A("fondu") });
  notes(s, "Secours. À montrer seulement si le jury demande les chiffres exacts.");

  await pres.writeFile({ fileName: SORTIE });
  await finir(SORTIE);
  console.log("écrit : " + path.relative(RACINE, SORTIE));
}

// ---------------------------------------------------------------- thème, transitions, animations
function effetXml(kind, spid, id, delai) {
  // id : premier identifiant libre ; renvoie [xml, nombre d'identifiants utilisés]
  const cible = `<p:tgtEl><p:spTgt spid="${spid}"/></p:tgtEl>`;
  const visible = (n) => `<p:set><p:cBhvr><p:cTn id="${n}" dur="1" fill="hold"><p:stCondLst><p:cond delay="0"/></p:stCondLst></p:cTn>${cible}<p:attrNameLst><p:attrName>style.visibility</p:attrName></p:attrNameLst></p:cBhvr><p:to><p:strVal val="visible"/></p:to></p:set>`;
  const anim = (n, attr, de, a, dur) => `<p:anim calcmode="lin" valueType="num"><p:cBhvr additive="base"><p:cTn id="${n}" dur="${dur}" fill="hold"/>${cible}<p:attrNameLst><p:attrName>${attr}</p:attrName></p:attrNameLst></p:cBhvr><p:tavLst><p:tav tm="0"><p:val><p:strVal val="${de}"/></p:val></p:tav><p:tav tm="100000"><p:val><p:strVal val="${a}"/></p:val></p:tav></p:tavLst></p:anim>`;
  const filtre = (n, f, dur) => `<p:animEffect transition="in" filter="${f}"><p:cBhvr><p:cTn id="${n}" dur="${dur}"/>${cible}</p:cBhvr></p:animEffect>`;
  let preset, enfants, n = id + 1;
  if (kind === "balaie") {
    preset = 'presetID="22" presetClass="entr" presetSubtype="8"';
    enfants = visible(n++) + filtre(n++, "wipe(left)", 700);
  } else if (kind === "zoom") {
    preset = 'presetID="53" presetClass="entr" presetSubtype="16"';
    enfants = visible(n++) + anim(n++, "ppt_w", "0", "#ppt_w", 450) + anim(n++, "ppt_h", "0", "#ppt_h", 450) + filtre(n++, "fade", 450);
  } else if (kind === "monte") {
    preset = 'presetID="42" presetClass="entr" presetSubtype="0"';
    enfants = visible(n++) + filtre(n++, "fade", 600) + anim(n++, "ppt_x", "#ppt_x", "#ppt_x", 600) + anim(n++, "ppt_y", "#ppt_y+.1", "#ppt_y", 600);
  } else {
    preset = 'presetID="10" presetClass="entr" presetSubtype="0"';
    enfants = visible(n++) + filtre(n++, "fade", 500);
  }
  const xml = `<p:par><p:cTn id="${id}" ${preset} fill="hold" nodeType="withEffect"><p:stCondLst><p:cond delay="${delai}"/></p:stCondLst><p:childTnLst>${enfants}</p:childTnLst></p:cTn></p:par>`;
  return [xml, n - id];
}

function timingXml(cibles) {
  // tout démarre seul à l'ouverture de la diapositive, en cascade : pas de clic à prévoir pendant l'oral
  let id = 5, effets = "", delai = 0;
  for (const c of cibles) {
    const [xml, utilises] = effetXml(c.effet, c.spid, id, delai);
    effets += xml; id += utilises;
    delai += c.effet === "balaie" ? 220 : 120;
  }
  const bld = cibles.filter((c) => c.type === "sp").map((c) => `<p:bldP spid="${c.spid}" grpId="0" animBg="1"/>`).join("")
    + cibles.filter((c) => c.type === "graphicFrame").map((c) => `<p:bldGraphic spid="${c.spid}" grpId="0"><p:bldAsOne/></p:bldGraphic>`).join("");
  return `<p:timing><p:tnLst><p:par><p:cTn id="1" dur="indefinite" restart="never" nodeType="tmRoot"><p:childTnLst>`
    + `<p:seq concurrent="1" nextAc="seek"><p:cTn id="2" dur="indefinite" nodeType="mainSeq"><p:childTnLst>`
    + `<p:par><p:cTn id="3" fill="hold"><p:stCondLst><p:cond delay="indefinite"/><p:cond evt="onBegin" delay="0"><p:tn val="2"/></p:cond></p:stCondLst><p:childTnLst>`
    + `<p:par><p:cTn id="4" fill="hold"><p:stCondLst><p:cond delay="0"/></p:stCondLst><p:childTnLst>${effets}</p:childTnLst></p:cTn></p:par>`
    + `</p:childTnLst></p:cTn></p:par>`
    + `</p:childTnLst></p:cTn><p:prevCondLst><p:cond evt="onPrev" delay="0"><p:tgtEl><p:sldTgt/></p:tgtEl></p:cond></p:prevCondLst><p:nextCondLst><p:cond evt="onNext" delay="0"><p:tgtEl><p:sldTgt/></p:tgtEl></p:cond></p:nextCondLst></p:seq>`
    + `</p:childTnLst></p:cTn></p:par></p:tnLst>${bld ? `<p:bldLst>${bld}</p:bldLst>` : ""}</p:timing>`;
}

async function finir(fichier) {
  const zip = await JSZip.loadAsync(fs.readFileSync(fichier));
  // couleurs du thème
  const nomTheme = Object.keys(zip.files).find((f) => /^ppt\/theme\/theme\d+\.xml$/.test(f));
  let theme = await zip.file(nomTheme).async("string");
  const slot = (k) => `<a:${k}><a:srgbClr val="${THEME.colors[k]}"/></a:${k}>`;
  theme = theme.replace(/<a:clrScheme [^>]*>[\s\S]*?<\/a:clrScheme>/,
    `<a:clrScheme name="${THEME.name}">${["dk1", "lt1", "dk2", "lt2", "accent1", "accent2", "accent3", "accent4", "accent5", "accent6", "hlink", "folHlink"].map(slot).join("")}</a:clrScheme>`);
  zip.file(nomTheme, theme);
  // graphiques : pptxgenjs écrit un crossesAt que PowerPoint fait réparer
  for (const f of Object.keys(zip.files).filter((f) => /^ppt\/charts\/chart\d+\.xml$/.test(f))) {
    const xml = await zip.file(f).async("string");
    zip.file(f, xml.replace(/<c:crossesAt val="autoZero"\/>/g, '<c:crosses val="autoZero"/>'));
  }
  // transitions et animations
  const diapos = Object.keys(zip.files).filter((f) => /^ppt\/slides\/slide\d+\.xml$/.test(f));
  for (const f of diapos) {
    let xml = await zip.file(f).async("string");
    const cibles = [];
    const re = /<p:(sp|pic|graphicFrame)>\s*<p:nv\w+Pr>\s*<p:cNvPr id="(\d+)" name="(a(\d+)\|(\w+))"/g;
    let m;
    while ((m = re.exec(xml))) cibles.push({ type: m[1], spid: m[2], ordre: +m[4], effet: m[5] });
    cibles.sort((a, b) => a.ordre - b.ordre);
    const num = +f.match(/slide(\d+)\.xml/)[1];
    const transition = num === 1 ? "" : `<p:transition spd="med"><p:fade/></p:transition>`;
    xml = xml.replace("</p:sld>", transition + (cibles.length ? timingXml(cibles) : "") + "</p:sld>");
    zip.file(f, xml);
  }
  // pas d'entrées de dossier dans l'archive : certains services cloud refusent alors d'ouvrir le fichier
  for (const nom of Object.keys(zip.files)) if (zip.files[nom]?.dir) delete zip.files[nom];
  fs.writeFileSync(fichier, await zip.generateAsync({ type: "nodebuffer", compression: "DEFLATE" }));
}

construire().catch((e) => { console.error(e); process.exit(1); });
