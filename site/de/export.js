// Exports « Rangliste » en allemand (Excel et CSV), fabriqués dans le navigateur à partir des données
// déjà chargées : mêmes colonnes et mêmes valeurs que classement.xlsx et classement.csv de la page
// française, sans dépendance ni fichier supplémentaire à produire chaque soir.
import { ACTION } from "./traductions.js";

const isNum = (v) => typeof v === "number" && Number.isFinite(v);
const RATIOS = new Set(["leverage"]), DECIMAUX = new Set(["sue"]);   // les autres mesures sont des pourcentages

// ---------------------------------------------------------------- contenu
// Colonne : [titre, format, largeur, valeur(ligne)]. Formats : voir STYLES.
function colonnesClassement({ meta }) {
  const modeles = Object.entries(meta.models);
  return [
    ["Ticker", "texte", 9, (r) => r.ticker],
    ["Unternehmen", "texte", 30, (r) => r.name],
    ["Sektor", "texte", 24, (r) => r.sector],
    ...modeles.flatMap(([m, { label }]) => [
      [`Rang ${label}`, "entier", 14, (r) => r.models[m].rank],
      [`Score ${label}`, "dec1", 14, (r) => r.models[m].score],
    ]),
    ...meta.factors.map((f) => [meta.factor_labels[f], "dec1", 14, (r) => r.factors[f]]),
    ...Object.keys(meta.metric_labels).map((k) => [
      meta.metric_labels[k], RATIOS.has(k) ? "dec1" : DECIMAUX.has(k) ? "dec2" : "pourcent", 20, (r) => r.metrics[k]]),
    ["Verfügbare Kennzahlen (%)", "entier", 14, (r) => r.confidence],
    ["Kurs ($)", "prix", 12, (r) => r.price],
    ["Marktkapitalisierung ($)", "milliers", 22, (r) => r.extra?.market_cap],
    ["Letzte SEC-Meldung", "date", 13, (r) => r.extra?.known_date],
    ["Nächste Ergebnisse (geschätzt)", "date", 14, (r) => r.next_earnings_est],
    ["Hinweise", "texte", 50, (r) => r.flags],
    ...modeles.map(([m, { label }]) => [`Ausschlussgründe ${label}`, "texte", 40, (r) => (r.models[m].reasons || []).join("; ")]),
  ];
}

const COLONNES_PORTEFEUILLE = [
  ["Ticker", "texte", 9, (h) => h.ticker],
  ["Unternehmen", "texte", 30, (h) => h.name],
  ["Sektor", "texte", 24, (h) => h.sector],
  ["Einstieg", "date", 12, (h) => h.entry_date],
  ["Rendite seit Einstieg", "pourcent", 14, (h) => h.return],
  ["Gewicht", "pourcent", 10, (h) => h.weight],
  ["Aktueller Rang", "entier", 10, (h) => h.rank],
  ["Score", "dec1", 10, (h) => h.score],
  ["Bei der nächsten Überprüfung", "texte", 18, (h) => ACTION[h.action] || h.action],
  ["Verkaufsgrund", "texte", 40, (h) => h.sell_reason],
];

const dateDe = (iso) => iso.slice(0, 10).split("-").reverse().join(".");

function lignesMethode({ meta }) {
  return [
    `Rangliste vom ${dateDe(meta.as_of)} – Entscheidungshilfe, keine Anlageberatung.`,
    "Score = gewichteter Durchschnitt der Faktoren (Ränge 0–100); Gewichtung nach Modell:",
    ...Object.values(meta.models).map((m) => `  ${m.label}: ` + meta.factors.filter((f) => m.weights[f] > 0)
      .map((f) => `${meta.factor_labels[f]} ${Math.round(m.weights[f] * 100)} %`).join(", ")),
    "Nettoverschuldung / EBITDA: Werte unter −9 bedeuten Nettoliquidität, der Wert 1000 ein negatives EBITDA.",
    "Fundamentaldaten: SEC EDGAR (XBRL), letzte zu jedem Stichtag bekannte Fassung.",
    "Kurse: Yahoo Finance über yfinance (inoffizielle Quelle).",
    "Banken, Versicherer und Immobilien ausgeschlossen.",
  ];
}

// ---------------------------------------------------------------- CSV (point-virgule et virgule décimale : s'ouvre tel quel dans Excel en allemand)
export function csv(data) {
  const cols = colonnesClassement(data);
  const champ = (v, format) => {
    if (v == null || v === "") return "";
    if (isNum(v)) return String(v).replace(".", ",");
    const t = format === "date" ? dateDe(v) : String(v);
    return /[";\n]/.test(t) ? `"${t.replaceAll('"', '""')}"` : t;
  };
  return "\ufeff" + [cols.map((c) => champ(c[0])), ...data.ranking.rows.map((r) => cols.map((c) => champ(c[3](r), c[1])))]
    .map((l) => l.join(";")).join("\r\n") + "\r\n";
}

// ---------------------------------------------------------------- classeur Excel (Office Open XML minimal)
const FORMATS = { entier: "0", dec1: "0.0", dec2: "0.00", pourcent: "0.0%", prix: "#,##0.00", milliers: "#,##0", date: "dd\\.mm\\.yyyy" };
const STYLES = ["texte", "titre", ...Object.keys(FORMATS)];
const xml = (s) => String(s).replace(/[\u0000-\u0008\u000b\u000c\u000e-\u001f]/g, "")
  .replace(/[&<>"]/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c]));
const ENTETE = '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>\n';
const NS = "http://schemas.openxmlformats.org/spreadsheetml/2006/main";
const NS_REL = "http://schemas.openxmlformats.org/officeDocument/2006/relationships";
const NS_PAQUET = "http://schemas.openxmlformats.org/package/2006";

const lettre = (i) => (i >= 26 ? lettre(Math.floor(i / 26) - 1) : "") + String.fromCharCode(65 + (i % 26));

function cellule(v, format, ref) {
  if (v == null || v === "") return "";
  const s = STYLES.indexOf(format);
  if (format === "date") return `<c r="${ref}" s="${s}"><v>${Date.parse(v.slice(0, 10) + "T00:00:00Z") / 864e5 + 25569}</v></c>`;
  if (isNum(v)) return `<c r="${ref}" s="${s}"><v>${v}</v></c>`;
  return `<c r="${ref}" s="${s}" t="inlineStr"><is><t xml:space="preserve">${xml(v)}</t></is></c>`;
}

function feuille(cols, lignes) {
  const titres = cols.map((c, i) => cellule(c[0], "titre", lettre(i) + 1)).join("");
  const corps = lignes.map((l, n) => `<row r="${n + 2}">${cols.map((c, i) => cellule(c[3](l), c[1], lettre(i) + (n + 2))).join("")}</row>`).join("");
  return `${ENTETE}<worksheet xmlns="${NS}"><sheetViews><sheetView workbookViewId="0"><pane xSplit="1" ySplit="1" topLeftCell="B2" activePane="bottomRight" state="frozen"/></sheetView></sheetViews>` +
    `<cols>${cols.map((c, i) => `<col min="${i + 1}" max="${i + 1}" width="${c[2]}" customWidth="1"/>`).join("")}</cols>` +
    `<sheetData><row r="1" ht="${cols.length > 12 ? 78 : 32}" customHeight="1">${titres}</row>${corps}</sheetData>` +
    `<autoFilter ref="A1:${lettre(cols.length - 1)}${lignes.length + 1}"/></worksheet>`;
}

function feuilleTexte(titre, lignes) {
  return `${ENTETE}<worksheet xmlns="${NS}"><cols><col min="1" max="1" width="120" customWidth="1"/></cols><sheetData>` +
    [titre, ...lignes].map((t, i) => `<row r="${i + 1}">${cellule(t, i ? "texte" : "titre", "A" + (i + 1))}</row>`).join("") + "</sheetData></worksheet>";
}

function styles() {
  const codes = Object.entries(FORMATS);
  const xf = (police, bord, num, extra = "") => `<xf numFmtId="${num}" fontId="${police}" fillId="0" borderId="${bord}" xfId="0"${num ? ' applyNumberFormat="1"' : ""}${extra}`;
  return `${ENTETE}<styleSheet xmlns="${NS}"><numFmts count="${codes.length}">${codes.map(([, c], i) => `<numFmt numFmtId="${164 + i}" formatCode="${xml(c)}"/>`).join("")}</numFmts>` +
    '<fonts count="2"><font><sz val="11"/><name val="Calibri"/><family val="2"/></font><font><b/><sz val="11"/><name val="Calibri"/><family val="2"/></font></fonts>' +
    '<fills count="2"><fill><patternFill patternType="none"/></fill><fill><patternFill patternType="gray125"/></fill></fills>' +
    '<borders count="2"><border><left/><right/><top/><bottom/><diagonal/></border><border><left/><right/><top/><bottom style="thin"><color auto="1"/></bottom><diagonal/></border></borders>' +
    '<cellStyleXfs count="1"><xf numFmtId="0" fontId="0" fillId="0" borderId="0"/></cellStyleXfs>' +
    `<cellXfs count="${STYLES.length}">${xf(0, 0, 0)}/>${xf(1, 1, 0, ' applyFont="1" applyBorder="1" applyAlignment="1"><alignment vertical="center" wrapText="1"/></xf>')}` +
    codes.map((_, i) => xf(0, 0, 164 + i) + "/>").join("") + "</cellXfs>" +
    '<cellStyles count="1"><cellStyle name="Normal" xfId="0" builtinId="0"/></cellStyles></styleSheet>';
}

/** Parties XML du classeur : [chemin, contenu]. */
export function partiesClasseur(data) {
  const feuilles = [
    ["Rangliste", feuille(colonnesClassement(data), data.ranking.rows)],
    ...Object.entries(data.portfolio?.models || {}).map(([m, p]) =>
      [`Portfolio ${m.toUpperCase().replace("P", "+")}`, feuille(COLONNES_PORTEFEUILLE, p.holdings)]),
    ["Methode", feuilleTexte("Methode", lignesMethode(data))],
  ];
  const type = "application/vnd.openxmlformats-officedocument.spreadsheetml";
  return [
    ["[Content_Types].xml", `${ENTETE}<Types xmlns="${NS_PAQUET}/content-types"><Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/><Default Extension="xml" ContentType="application/xml"/><Override PartName="/xl/workbook.xml" ContentType="${type}.sheet.main+xml"/><Override PartName="/xl/styles.xml" ContentType="${type}.styles+xml"/>${feuilles.map((_, i) => `<Override PartName="/xl/worksheets/sheet${i + 1}.xml" ContentType="${type}.worksheet+xml"/>`).join("")}</Types>`],
    ["_rels/.rels", `${ENTETE}<Relationships xmlns="${NS_PAQUET}/relationships"><Relationship Id="rId1" Type="${NS_REL}/officeDocument" Target="xl/workbook.xml"/></Relationships>`],
    ["xl/workbook.xml", `${ENTETE}<workbook xmlns="${NS}" xmlns:r="${NS_REL}"><sheets>${feuilles.map(([nom], i) => `<sheet name="${xml(nom)}" sheetId="${i + 1}" r:id="rId${i + 1}"/>`).join("")}</sheets></workbook>`],
    ["xl/_rels/workbook.xml.rels", `${ENTETE}<Relationships xmlns="${NS_PAQUET}/relationships">${feuilles.map((_, i) => `<Relationship Id="rId${i + 1}" Type="${NS_REL}/worksheet" Target="worksheets/sheet${i + 1}.xml"/>`).join("")}<Relationship Id="rId${feuilles.length + 1}" Type="${NS_REL}/styles" Target="styles.xml"/></Relationships>`],
    ["xl/styles.xml", styles()],
    ...feuilles.map(([, contenu], i) => [`xl/worksheets/sheet${i + 1}.xml`, contenu]),
  ];
}

// ---------------------------------------------------------------- archive ZIP
const TABLE_CRC = Uint32Array.from({ length: 256 }, (_, n) => {
  for (let k = 0; k < 8; k++) n = n & 1 ? 0xedb88320 ^ (n >>> 1) : n >>> 1;
  return n;
});
const crc32 = (octets) => {
  let c = 0xffffffff;
  for (const o of octets) c = TABLE_CRC[(c ^ o) & 0xff] ^ (c >>> 8);
  return (c ^ 0xffffffff) >>> 0;
};

async function compresser(octets) {
  try {
    const flux = new Blob([octets]).stream().pipeThrough(new CompressionStream("deflate-raw"));
    return new Uint8Array(await new Response(flux).arrayBuffer());
  } catch (e) { return null; }       // navigateur ancien : le fichier est rangé sans compression
}

async function zip(parties) {
  const texte = new TextEncoder(), d = new Date();
  const heure = (d.getHours() << 11) | (d.getMinutes() << 5) | (d.getSeconds() >> 1);
  const jour = ((d.getFullYear() - 1980) << 9) | ((d.getMonth() + 1) << 5) | d.getDate();
  const morceaux = [], index = [];
  let position = 0;
  for (const [chemin, contenu] of parties) {
    const nom = texte.encode(chemin), brut = texte.encode(contenu), comprime = await compresser(brut);
    const donnees = comprime || brut;
    const champs = new DataView(new ArrayBuffer(26));    // champs communs à l'en-tête local et à l'index
    [[0, 20], [4, comprime ? 8 : 0], [6, heure], [8, jour], [22, nom.length]].forEach(([o, v]) => champs.setUint16(o, v, true));
    [[10, crc32(brut)], [14, donnees.length], [18, brut.length]].forEach(([o, v]) => champs.setUint32(o, v, true));
    const local = new Uint8Array(30);
    local.set([0x50, 0x4b, 3, 4]); local.set(new Uint8Array(champs.buffer), 4);
    const entree = new Uint8Array(46);
    entree.set([0x50, 0x4b, 1, 2, 20, 0]); entree.set(new Uint8Array(champs.buffer), 6);
    new DataView(entree.buffer).setUint32(42, position, true);
    morceaux.push(local, nom, donnees); index.push(entree, nom);
    position += local.length + nom.length + donnees.length;
  }
  const fin = new DataView(new ArrayBuffer(22));
  fin.setUint32(0, 0x06054b50, true);
  fin.setUint16(8, parties.length, true); fin.setUint16(10, parties.length, true);
  fin.setUint32(12, index.reduce((a, x) => a + x.length, 0), true); fin.setUint32(16, position, true);
  return new Blob([...morceaux, ...index, fin.buffer], { type: "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet" });
}

// ---------------------------------------------------------------- téléchargement
function telecharger(blob, nom) {
  const a = document.createElement("a");
  a.href = URL.createObjectURL(blob);
  a.download = nom;
  document.body.append(a); a.click(); a.remove();
  setTimeout(() => URL.revokeObjectURL(a.href), 60000);
}
export const exporterCsv = (data) => telecharger(new Blob([csv(data)], { type: "text/csv;charset=utf-8" }), "rangliste.csv");
export const exporterExcel = async (data) => telecharger(await zip(partiesClasseur(data)), "rangliste.xlsx");
