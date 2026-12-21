// Mise en allemand des textes que le calcul du soir écrit en français dans ../data/*.json.
// La page allemande lit les mêmes fichiers que la page française : rien n'est recalculé.
// Un texte inconnu (ajouté plus tard au calcul) s'affiche tel quel plutôt que d'être masqué.
// Les codes utilisés par la logique (action, status) ne sont pas traduits ici : voir ACTION et STATUT.

export const MODELE = {
  v1: "V1 Hybrid", v2: "V2 Literatur", v3: "V3 kontrolliertes Risiko", v1p: "V1+ korrigiert",
};

export const FACTEUR = {
  growth: "Wachstum", earnings: "Ergebnisse", momentum: "Momentum", quality: "Qualität", value: "Bewertung",
  risk: "Risiko", buyback: "Aktienrückkäufe", risk_sec: "Risiko (innerhalb des Sektors)",
};

export const MESURE = {
  rev_growth: "Umsatzwachstum über 1 Jahr (gleitende 12 Monate)",
  rev_accel: "Umsatzbeschleunigung (Quartal gegenüber Vorquartal, jeweils zum Vorjahr)",
  oi_change_assets: "Veränderung des operativen Ergebnisses / Bilanzsumme",
  sue: "Standardisierte Ergebnisüberraschung (letztes Quartal)",
  ear: "Kursreaktion auf die letzten Ergebnisse (3 Tage, gegenüber gleichgewichtetem Index)",
  gp_change: "Veränderung von Bruttogewinn / Bilanzsumme über 1 Jahr",
  mom_12_1: "12-Monats-Rendite ohne den letzten Monat",
  mom_6_1: "6-Monats-Rendite ohne den letzten Monat",
  gp_assets: "Bruttogewinn / Bilanzsumme",
  accruals: "(Nettogewinn − operativer Cashflow) / Bilanzsumme",
  leverage: "Nettoverschuldung / EBITDA",
  fcf_yield: "Free-Cashflow-Rendite",
  ebit_ev: "EBIT / Unternehmenswert",
  vol_12m: "Annualisierte Volatilität über 12 Monate",
  net_iss: "Veränderung der Aktienzahl über 1 Jahr (Nettorückkäufe)",
  vol_12m_sec: "Annualisierte Volatilität über 12 Monate, im Sektorvergleich",
};

// Variantes, tests de robustesse et indices du backtest
const SERIE = {
  reference: "Referenz",
  equal_weights: "Gleiche Gewichte (5 × 20\u00a0%)",
  trend_filter: "200-Tage-Linie als Filter",
  fixed_12m: "Feste Haltedauer von 12 Monaten",
  review_shift_1m: "Überprüfungen um einen Monat verschoben",
  positions_15: "15 Positionen",
  positions_30: "30 Positionen",
  weights_a: "Gewichte A (Wachstum 30\u00a0%, Bewertung 10\u00a0%)",
  weights_b: "Gewichte B (Wachstum 20\u00a0%, Qualität 25\u00a0%)",
  sp500: "S&P 500 (Dividenden reinvestiert)",
  equal_weight: "S&P 500 gleichgewichtet",
};
// Libellés courts, écrits au bout des courbes
export const SERIE_COURTE = {
  equal_weights: "Gleiche Gewichte", trend_filter: "200-Tage-Filter", fixed_12m: "Feste 12 Monate",
  sp500: "S&P 500", equal_weight: "Gleichgewichtet",
};

export const ACTION = { garder: "halten", vendre: "verkaufen", acheter: "kaufen" };
export const STATUT = { "réussi": "Erfüllt", "échoué": "Nicht erfüllt", "non évaluable": "Nicht bewertbar" };

const CRITERE = {
  excess_vs_equal_weight_each_subperiod: "Annualisierte Mehrrendite der Referenz nach Kosten gegenüber dem gleichgewichteten S&P 500, positiv in jedem der beiden Teilzeiträume.",
  factor_ic_12m_positive: "Positive mittlere Rangkorrelation über 12 Monate für jeden verwendeten Faktor.",
  robustness_same_sign: "Mehrrendite nach Kosten gegenüber dem gleichgewichteten Index mit demselben Vorzeichen wie die Referenz in mindestens 4 von 5 Robustheitstests.",
  top20_beats_base_rate_12m: "Die ersten 20 Titel schlagen den gleichgewichteten Durchschnitt des zulässigen Universums über 12 Monate häufiger als die Basisrate (Anteil der Titel des Universums, die ihn schlagen).",
};

// Note propre à un modèle (config/settings.yaml) : la traduction ne vaut que pour ce texte exact.
const NOTE = new Map([[
  "V1+ a été conçue le 5 novembre 2026, après une analyse qui avait vu toute la période 2011-2026 : ses chiffres ne valent pas validation, seul le suivi réel pourra la juger. Mesurée en 3 tranches revues à des mois décalés (sans la chance du calendrier), elle rapportait 14,8 % par an du 16 mai 2011 au 4 novembre 2026, contre 14,1 % pour le S&P 500, avec une pire baisse de −34,0 % : les chiffres ci-dessous, au calendrier du site, sont plus flatteurs d'environ un point par an. Le 10 novembre 2026, avant la première revue suivie, le calcul des rachats a été corrigé : les scissions (FedEx Freight, Becton Dickinson…) étaient comptées comme des rachats de 20 à 25 % des actions. Les chiffres ci-dessous tiennent compte de cette correction ; la mesure en 3 tranches citée plus haut date d'avant et reste à refaire.",
  "V1+ wurde am 5. November 2026 entworfen, nach einer Analyse, die den gesamten Zeitraum 2011–2026 kannte: Die Zahlen sind keine Validierung, nur die Beobachtung unter realen Bedingungen kann das Modell beurteilen. Gemessen in 3 Tranchen, die in versetzten Monaten überprüft werden (ohne Zufallsvorteil durch den Kalender), brachte es vom 16. Mai 2011 bis zum 4. November 2026 14,8\u00a0% pro Jahr, gegenüber 14,1\u00a0% für den S&P 500, bei einem maximalen Rückgang von −34,0\u00a0%: Die Zahlen unten, nach dem Kalender dieser Seite, fallen um etwa einen Prozentpunkt pro Jahr günstiger aus. Am 10. November 2026, vor der ersten beobachteten Überprüfung, wurde die Berechnung der Rückkäufe korrigiert: Abspaltungen (FedEx Freight, Becton Dickinson …) waren als Rückkäufe von 20 bis 25\u00a0% der Aktien gezählt worden. Die Zahlen unten berücksichtigen diese Korrektur; die oben genannte Messung in 3 Tranchen stammt aus der Zeit davor und muss noch wiederholt werden.",
]]);

const SECTEUR = {
  "Communication Services": "Kommunikationsdienste", "Consumer Discretionary": "Nicht-Basiskonsumgüter",
  "Consumer Staples": "Basiskonsumgüter", "Energy": "Energie", "Financials": "Finanzwesen",
  "Health Care": "Gesundheitswesen", "Industrials": "Industrie", "Information Technology": "Informationstechnologie",
  "Materials": "Grundstoffe", "Real Estate": "Immobilien", "Utilities": "Versorger",
};

// Les 163 sous-secteurs GICS (structure de mars 2023)
export const SOUS_SECTEUR = {
  // Énergie
  "Oil & Gas Drilling": "Öl- und Gasbohrungen",
  "Oil & Gas Equipment & Services": "Öl- und Gasausrüstung und -dienste",
  "Integrated Oil & Gas": "Integrierte Öl- und Gaskonzerne",
  "Oil & Gas Exploration & Production": "Exploration und Förderung von Öl und Gas",
  "Oil & Gas Refining & Marketing": "Raffination und Vermarktung von Öl und Gas",
  "Oil & Gas Storage & Transportation": "Lagerung und Transport von Öl und Gas",
  "Coal & Consumable Fuels": "Kohle und andere Brennstoffe",
  // Matériaux
  "Commodity Chemicals": "Grundchemikalien",
  "Diversified Chemicals": "Diversifizierte Chemie",
  "Fertilizers & Agricultural Chemicals": "Düngemittel und Agrochemikalien",
  "Industrial Gases": "Industriegase",
  "Specialty Chemicals": "Spezialchemikalien",
  "Construction Materials": "Baustoffe",
  "Metal, Glass & Plastic Containers": "Behälter aus Metall, Glas und Kunststoff",
  "Paper & Plastic Packaging Products & Materials": "Verpackungen aus Papier und Kunststoff",
  "Aluminum": "Aluminium",
  "Diversified Metals & Mining": "Diversifizierte Metalle und Bergbau",
  "Copper": "Kupfer",
  "Gold": "Gold",
  "Precious Metals & Minerals": "Edelmetalle und Mineralien",
  "Silver": "Silber",
  "Steel": "Stahl",
  "Forest Products": "Forstprodukte",
  "Paper Products": "Papierprodukte",
  // Industrie
  "Aerospace & Defense": "Luft- und Raumfahrt, Verteidigung",
  "Building Products": "Bauprodukte",
  "Construction & Engineering": "Bau- und Ingenieurwesen",
  "Electrical Components & Equipment": "Elektrische Komponenten und Geräte",
  "Heavy Electrical Equipment": "Elektrische Großanlagen",
  "Industrial Conglomerates": "Industriekonglomerate",
  "Construction Machinery & Heavy Transportation Equipment": "Baumaschinen und schwere Nutzfahrzeuge",
  "Agricultural & Farm Machinery": "Landmaschinen",
  "Industrial Machinery & Supplies & Components": "Industriemaschinen, -bedarf und -komponenten",
  "Trading Companies & Distributors": "Handelsunternehmen und Distributoren",
  "Commercial Printing": "Druckereien",
  "Environmental & Facilities Services": "Umwelt- und Gebäudedienstleistungen",
  "Office Services & Supplies": "Bürodienstleistungen und Bürobedarf",
  "Diversified Support Services": "Diverse Unternehmensdienstleistungen",
  "Security & Alarm Services": "Sicherheits- und Alarmdienste",
  "Human Resource & Employment Services": "Personaldienstleistungen",
  "Research & Consulting Services": "Forschung und Beratung",
  "Data Processing & Outsourced Services": "Datenverarbeitung und Outsourcing",
  "Air Freight & Logistics": "Luftfracht und Logistik",
  "Passenger Airlines": "Fluggesellschaften",
  "Marine Transportation": "Seetransport",
  "Rail Transportation": "Schienenverkehr",
  "Cargo Ground Transportation": "Straßengüterverkehr",
  "Passenger Ground Transportation": "Personenverkehr auf der Straße",
  "Airport Services": "Flughafendienste",
  "Highways & Railtracks": "Straßen und Schienenwege",
  "Marine Ports & Services": "Häfen und Hafendienste",
  // Consommation discrétionnaire
  "Automotive Parts & Equipment": "Autoteile und -ausrüstung",
  "Tires & Rubber": "Reifen und Gummi",
  "Automobile Manufacturers": "Automobilhersteller",
  "Motorcycle Manufacturers": "Motorradhersteller",
  "Consumer Electronics": "Unterhaltungselektronik",
  "Home Furnishings": "Wohnungseinrichtung",
  "Homebuilding": "Wohnungsbau",
  "Household Appliances": "Haushaltsgeräte",
  "Housewares & Specialties": "Haushaltswaren und Spezialartikel",
  "Leisure Products": "Freizeitprodukte",
  "Apparel, Accessories & Luxury Goods": "Bekleidung, Accessoires und Luxusgüter",
  "Footwear": "Schuhe",
  "Textiles": "Textilien",
  "Casinos & Gaming": "Casinos und Glücksspiel",
  "Hotels, Resorts & Cruise Lines": "Hotels, Resorts und Kreuzfahrten",
  "Leisure Facilities": "Freizeiteinrichtungen",
  "Restaurants": "Restaurants",
  "Education Services": "Bildungsdienste",
  "Specialized Consumer Services": "Spezialisierte Verbraucherdienste",
  "Distributors": "Großhändler",
  "Broadline Retail": "Einzelhandel mit breitem Sortiment",
  "Apparel Retail": "Bekleidungseinzelhandel",
  "Computer & Electronics Retail": "Computer- und Elektronikhandel",
  "Home Improvement Retail": "Baumärkte",
  "Other Specialty Retail": "Sonstiger Fachhandel",
  "Automotive Retail": "Kfz-Einzelhandel",
  "Homefurnishing Retail": "Einrichtungshandel",
  // Consommation de base
  "Drug Retail": "Apotheken und Drogerien",
  "Food Distributors": "Lebensmittelgroßhandel",
  "Food Retail": "Lebensmitteleinzelhandel",
  "Consumer Staples Merchandise Retail": "Einzelhandel mit Basiskonsumgütern",
  "Brewers": "Brauereien",
  "Distillers & Vintners": "Spirituosen und Wein",
  "Soft Drinks & Non-alcoholic Beverages": "Alkoholfreie Getränke",
  "Agricultural Products & Services": "Agrarprodukte und -dienste",
  "Packaged Foods & Meats": "Verpackte Lebensmittel und Fleisch",
  "Tobacco": "Tabak",
  "Household Products": "Haushaltsprodukte",
  "Personal Care Products": "Körperpflegeprodukte",
  // Santé
  "Health Care Equipment": "Medizintechnik",
  "Health Care Supplies": "Medizinischer Bedarf",
  "Health Care Distributors": "Medizin- und Pharmagroßhandel",
  "Health Care Services": "Gesundheitsdienste",
  "Health Care Facilities": "Gesundheitseinrichtungen",
  "Managed Health Care": "Krankenversicherer (Managed Care)",
  "Health Care Technology": "Gesundheitstechnologie",
  "Biotechnology": "Biotechnologie",
  "Pharmaceuticals": "Pharma",
  "Life Sciences Tools & Services": "Instrumente und Dienste für Biowissenschaften",
  // Finance
  "Diversified Banks": "Diversifizierte Banken",
  "Regional Banks": "Regionalbanken",
  "Diversified Financial Services": "Diversifizierte Finanzdienste",
  "Multi-Sector Holdings": "Branchenübergreifende Beteiligungsgesellschaften",
  "Specialized Finance": "Spezialfinanzierung",
  "Commercial & Residential Mortgage Finance": "Gewerbliche und private Hypothekenfinanzierung",
  "Transaction & Payment Processing Services": "Transaktions- und Zahlungsabwicklung",
  "Consumer Finance": "Konsumentenfinanzierung",
  "Asset Management & Custody Banks": "Vermögensverwaltung und Depotbanken",
  "Investment Banking & Brokerage": "Investmentbanking und Wertpapierhandel",
  "Diversified Capital Markets": "Diversifizierte Kapitalmarktdienste",
  "Financial Exchanges & Data": "Börsen und Finanzdaten",
  "Mortgage REITs": "Hypotheken-REITs",
  "Insurance Brokers": "Versicherungsmakler",
  "Life & Health Insurance": "Lebens- und Krankenversicherung",
  "Multi-line Insurance": "Mehrspartenversicherung",
  "Property & Casualty Insurance": "Schaden- und Unfallversicherung",
  "Reinsurance": "Rückversicherung",
  // Technologies de l'information
  "IT Consulting & Other Services": "IT-Beratung und sonstige Dienste",
  "Internet Services & Infrastructure": "Internetdienste und -infrastruktur",
  "Application Software": "Anwendungssoftware",
  "Systems Software": "Systemsoftware",
  "Communications Equipment": "Kommunikationstechnik",
  "Technology Hardware, Storage & Peripherals": "Hardware, Speicher und Peripheriegeräte",
  "Electronic Equipment & Instruments": "Elektronische Geräte und Instrumente",
  "Electronic Components": "Elektronische Bauteile",
  "Electronic Manufacturing Services": "Elektronik-Auftragsfertigung",
  "Technology Distributors": "Technologiegroßhandel",
  "Semiconductor Materials & Equipment": "Halbleitermaterialien und -ausrüstung",
  "Semiconductors": "Halbleiter",
  // Communication
  "Alternative Carriers": "Alternative Netzbetreiber",
  "Integrated Telecommunication Services": "Integrierte Telekommunikationsdienste",
  "Wireless Telecommunication Services": "Mobilfunk",
  "Advertising": "Werbung",
  "Broadcasting": "Rundfunk",
  "Cable & Satellite": "Kabel und Satellit",
  "Publishing": "Verlagswesen",
  "Movies & Entertainment": "Film und Unterhaltung",
  "Interactive Home Entertainment": "Videospiele und interaktive Unterhaltung",
  "Interactive Media & Services": "Interaktive Medien und Dienste",
  // Services aux collectivités
  "Electric Utilities": "Stromversorger",
  "Gas Utilities": "Gasversorger",
  "Multi-Utilities": "Mehrspartenversorger",
  "Water Utilities": "Wasserversorger",
  "Independent Power Producers & Energy Traders": "Unabhängige Stromerzeuger und Energiehändler",
  "Renewable Electricity": "Strom aus erneuerbaren Energien",
  // Immobilier
  "Diversified REITs": "Diversifizierte REITs",
  "Industrial REITs": "Industrie-REITs",
  "Hotel & Resort REITs": "Hotel- und Resort-REITs",
  "Office REITs": "Büro-REITs",
  "Health Care REITs": "Gesundheitsimmobilien-REITs",
  "Multi-Family Residential REITs": "Wohn-REITs (Mehrfamilienhäuser)",
  "Single-Family Residential REITs": "Wohn-REITs (Einfamilienhäuser)",
  "Retail REITs": "Einzelhandels-REITs",
  "Other Specialized REITs": "Sonstige spezialisierte REITs",
  "Self-Storage REITs": "Selfstorage-REITs",
  "Telecom Tower REITs": "Funkmasten-REITs",
  "Timber REITs": "Forst-REITs",
  "Data Center REITs": "Rechenzentrums-REITs",
  "Diversified Real Estate Activities": "Diversifizierte Immobilienaktivitäten",
  "Real Estate Operating Companies": "Immobilienbetreiber",
  "Real Estate Development": "Immobilienentwicklung",
  "Real Estate Services": "Immobiliendienstleistungen",
};

// ---------------------------------------------------------------- phrases composées
const jour = (iso) => iso.split("-").reverse().join(".");            // 2026-12-17 -> 17.12.2026
const jourBarres = (s) => s.replaceAll("/", ".");                    // 17/12/2026 -> 17.12.2026

// Premier motif qui correspond ; sinon le texte d'origine.
function parMotif(motifs, texte) {
  const t = String(texte ?? "");
  for (const [re, de] of motifs) {
    const m = t.match(re);
    if (m) return typeof de === "function" ? de(...m.slice(1)) : de;
  }
  return t;
}

// Début du motif d'exclusion « données insuffisantes », que app.js doit reconnaître
export const DONNEES_INSUFFISANTES = "Unzureichende Daten für dieses Modell";

const MOTIF_EXCLUSION = [      // screener/scoring.py, REASONS
  [/^Secteur hors univers V1/, "Sektor außerhalb des V1-Universums (Finanzwesen, Immobilien)"],
  [/^Historique de cours insuffisant/, "Unzureichende Kurshistorie (weniger als 12 Monate)"],
  [/^Données SEC introuvables$/, "SEC-Daten nicht auffindbar"],
  [/^Autre catégorie d'actions de la même société$/, "Andere Aktiengattung desselben Unternehmens"],
  [/^Fondamentaux de plus de 6 mois$/, "Fundamentaldaten älter als 6 Monate"],
  [/^Données insuffisantes pour ce modèle \(moins de (\d+) facteurs\)$/, (n) => `${DONNEES_INSUFFISANTES} (weniger als ${n} Faktoren)`],
  [/^Liquidité insuffisante$/, "Unzureichende Liquidität"],
  [/^Cours sous la moyenne mobile 200 jours$/, "Kurs unter der 200-Tage-Linie"],
  [/^Offre de rachat en cours \((.+) déposé le (\d{4}-\d\d-\d\d)\)$/, (f, d) => `Laufendes Übernahmeangebot (${f}, eingereicht am ${jour(d)})`],
  [/^Offre de rachat en cours$/, "Laufendes Übernahmeangebot"],
  [/^Veto qualitatif(?: : (.*))?$/, (motif) => "Qualitatives Veto" + (motif ? `: ${motif}` : "")],
];

const MOTIF_VENTE = [          // screener/portfolio.py, review_decision
  [/^n'est plus éligible$/, "nicht mehr zulässig"],
  [/^détention de 12 mois échue$/, "Haltedauer von 12 Monaten abgelaufen"],
  [/^sorti du top (\d+) \(rang (\d+)\)$/, (n, r) => `aus den Top ${n} gefallen (Rang ${r})`],
  [/^tombé au-delà du rang (\d+) \(rang (\d+)\) avant (\d+) mois de détention$/, (h, r, m) => `vor Ablauf von ${m} Monaten hinter Rang ${h} gefallen (Rang ${r})`],
];

// L'audit retire la parenthèse finale des signalements : elle est donc facultative ici.
const SIGNALEMENT = [          // screener/fundamentals.py, features.py et pipeline.py
  [/^CA : étiquettes XBRL différentes entre les deux années$/, "Umsatz: unterschiedliche XBRL-Tags in den beiden Jahren"],
  [/^Résultat opérationnel absent : avant impôts \+ intérêts utilisé$/, "Operatives Ergebnis fehlt: Ergebnis vor Steuern plus Zinsen verwendet"],
  [/^Résultat opérationnel absent : résultat avant impôts utilisé$/, "Operatives Ergebnis fehlt: Ergebnis vor Steuern verwendet"],
  [/^Dette à long terme : dernier montant publié(?: \((\d{4}-\d\d-\d\d)\))?$/, (d) => "Langfristige Schulden: letzter veröffentlichter Betrag" + (d ? ` (${jour(d)})` : "")],
  [/^Dette introuvable dans les données XBRL( \(inconnue\))?$/, (p) => "Schulden in den XBRL-Daten nicht auffindbar" + (p ? " (unbekannt)" : "")],
  [/^Aucune dette déclarée : supposée nulle$/, "Keine Schulden ausgewiesen: als null angenommen"],
  [/^Actions : nombre dilué incohérent/, "Aktien: verwässerte Anzahl unplausibel (mehr als das 20-Fache des Deckblatts), verworfen"],
  [/^Actions : page de garde incomplète( \(plusieurs catégories\))?$/, (p) => "Aktien: Deckblatt unvollständig" + (p ? " (mehrere Gattungen)" : "")],
  [/^Actions : moyenne diluée du trimestre utilisée$/, "Aktien: verwässerter Quartalsdurchschnitt verwendet"],
  [/^Nombre d'actions incohérent/, "Aktienzahl unplausibel (Handelsvolumen oder Historie): Marktkapitalisierung und Bewertung gelten als unbekannt"],
  [/^Dernier rapport pas encore intégré aux données XBRL de la SEC(?: \(déposé le (\d{4}-\d\d-\d\d)\))?$/, (d) => "Letzter Bericht noch nicht in die XBRL-Daten der SEC übernommen" + (d ? ` (eingereicht am ${jour(d)})` : "")],
];

const ALERTE = [               // screener/pipeline.py, status["warnings"]
  [/^Indice de référence indisponible : (.+)$/, (i) => `Vergleichsindex nicht verfügbar: ${i}`],
  [/^Cours du (.+) incomplets chez Yahoo : classement arrêté au (.+)$/, (d, a) => `Kurse vom ${jourBarres(d)} bei Yahoo unvollständig: Rangliste mit Stand vom ${jourBarres(a)}`],
];

// Détail chiffré d'un critère (screener/report.py, evaluate_criteria)
const DETAIL = {
  excess_vs_equal_weight_each_subperiod: (t) => t.replaceAll(/ %\/an/g, "\u00a0% pro Jahr").replaceAll(" ; ", "; "),
  factor_ic_12m_positive: (t, facteurs) => t.split(/, (?=\p{L})/u).map((bout) => {
    const m = bout.match(/^(.+) ([+−]?\d+,\d+)$/);
    const cle = m && Object.keys(facteurs).find((f) => facteurs[f] === m[1]);
    return cle ? `${FACTEUR[cle] ?? m[1]} ${m[2]}` : bout;
  }).join(", "),
  robustness_same_sign: (t) => t.replace(/^(\d+) test\(s\) sur (\d+) de même signe$/, "$1 von $2 Tests mit gleichem Vorzeichen"),
  top20_beats_base_rate_12m: (t) => t.replace(/^top 20 : (.+?) % ; taux de base : (.+?) %$/, "Top 20: $1\u00a0%; Basisrate: $2\u00a0%"),
};
const DETAIL_VIDE = { "sous-périodes incomplètes": "unvollständige Teilzeiträume", "historique insuffisant": "unzureichende Historie" };

// ---------------------------------------------------------------- application aux données chargées
const secteur = (s) => SECTEUR[s] ?? s;
const cles = (objet, dico) => Object.fromEntries(Object.entries(objet || {}).map(([k, v]) => [k, dico[k] ?? v]));
const renommer = (objet, motifs) => Object.fromEntries(Object.entries(objet || {}).map(([k, v]) => [parMotif(motifs, k), v]));

/** Remplace, dans les données chargées, les textes français par leur version allemande. */
export function enAllemand({ meta, ranking, portfolio, backtest, factors, audit, ...reste }) {
  const facteursFr = meta.factor_labels;
  for (const [cle, m] of Object.entries(meta.models)) {
    m.label = MODELE[cle] ?? m.label;
    // Note modifiée depuis la traduction : on montre l'original, en le signalant (voir app.js)
    m.note_fr = Boolean(m.note) && !NOTE.has(m.note);
    m.note = NOTE.get(m.note) ?? m.note;
  }
  meta.factor_labels = cles(meta.factor_labels, FACTEUR);
  meta.metric_labels = cles(meta.metric_labels, MESURE);
  meta.warnings = (meta.warnings || []).map((w) => parMotif(ALERTE, w));

  for (const r of ranking?.rows || []) {
    r.sector = secteur(r.sector);
    r.sub_industry = SOUS_SECTEUR[r.sub_industry] ?? r.sub_industry;
    r.flags = r.flags ? r.flags.split(" | ").map((f) => parMotif(SIGNALEMENT, f)).join(" | ") : "";
    for (const mr of Object.values(r.models)) mr.reasons = (mr.reasons || []).map((x) => parMotif(MOTIF_EXCLUSION, x));
  }
  for (const p of Object.values(portfolio?.models || {})) {
    for (const h of p.holdings) { h.sector = secteur(h.sector); h.sell_reason = parMotif(MOTIF_VENTE, h.sell_reason); }
    for (const b of p.hypothetical_buys) b.sector = secteur(b.sector);
  }
  if (backtest?.per_model) {
    backtest.labels = cles(backtest.labels, { ...SERIE, ...MODELE });
    for (const pm of Object.values(backtest.per_model)) {
      for (const c of pm.criteria) {
        c.text = CRITERE[c.id] ?? c.text;
        c.detail = DETAIL_VIDE[c.detail] ?? DETAIL[c.id]?.(c.detail, facteursFr) ?? c.detail;
      }
    }
  }
  if (factors?.labels) {
    factors.labels = Object.fromEntries(Object.entries(factors.labels).map(([k, v]) =>
      [k, FACTEUR[k] ?? (k.startsWith("composite_") && MODELE[k.slice(10)] ? `Score ${MODELE[k.slice(10)]}` : v)]));
  }
  if (audit) {
    audit.eligibility_today = renommer(audit.eligibility_today, MOTIF_EXCLUSION);
    audit.flags = renommer(audit.flags, SIGNALEMENT);
  }
  return { meta, ranking, portfolio, backtest, factors, audit, ...reste };
}
