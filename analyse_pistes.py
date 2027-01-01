"""Analyse ponctuelle (branche temporaire) : corrections de données et huit pistes pour V1+.

Question : que deviennent les résultats de V1+ sur 2011-2026 si l'on corrige les erreurs de
données relevées le 01/01/2027, puis si l'on applique chacune des pistes 1 à 8 ?

Protocole, rédigé le 01/01/2027 AVANT toute exécution sur les données réelles
-----------------------------------------------------------------------------
Toute la période a déjà été vue, et V1+ a été conçue en la connaissant : rien de ce qui suit ne
vaut validation. Pour limiter le risque de retenir un hasard :

1. Mesure sans la chance du calendrier : chaque stratégie est jouée en 3 tranches d'un tiers,
   revues à des mois décalés (janvier-avril-juillet-octobre, février-mai-août-novembre,
   mars-juin-septembre-décembre, le 15 ou la séance suivante), à partir du jour où les trois
   tranches sont investies. Le calendrier du site est donné à titre d'information.
2. Liste fermée (CORRECTIONS et PISTES ci-dessous) : rien n'est ajouté, retiré ni réglé après
   lecture des résultats.
3. Les corrections ne sont pas jugées sur la performance : elles réparent des erreurs. Réunies,
   elles donnent « V1+ corrigée des erreurs », la base à laquelle chaque piste est comparée.
4. Une piste est retenue si, appliquée seule à cette base :
   a. son rendement annualisé net de frais bat la base sur 2011-2020 ET depuis 2021 ;
   b. il la bat dans au moins 3 des 4 sous-périodes (2011-2014, 2015-2018, 2019-2022, 2023+) ;
   c. sa perte maximale n'est pas plus profonde de plus de 3 points.
   Les deux variantes de la piste 7 comptent comme une seule piste : si les deux passent, on
   garde le rang 100, plus proche de la règle actuelle.
5. V5 = base + toutes les pistes retenues. « Tout » = base + les huit pistes (rang 100 pour la
   piste 7), pour information.
6. Choisir des pistes sur les résultats flatte V5. Pour mesurer ce biais, la même règle est
   appliquée sur une moitié de l'historique (gain dans les deux sous-périodes de la moitié, perte
   maximale tolérée à 3 points près), et la sélection est mesurée sur l'AUTRE moitié, dans les
   deux sens (2011-2018 et 2019 à aujourd'hui).
7. Une stratégie n'est dite meilleure que V1+ que si l'écart de rendement quotidien dépasse deux
   erreurs types (t >= 2). Sinon, c'est un indice, pas une preuve.
8. Rien n'est adopté sur le site par cette analyse.

Mêmes conventions que le backtest du site : décision à la clôture du jour de revue, ordres à la
clôture suivante, 0,10 % de frais par transaction, dividendes réinvestis, mêmes limites
(sociétés sans cours absentes, pas de filtre d'offre de rachat dans l'historique). V1+ jouée au
calendrier du site doit reproduire backtest.run à l'identique.

Corrections
-----------
Liste arrêtée le 01/01/2027 après un inventaire des données (inventaire.py, même branche), qui ne
contient aucun calcul de performance.
- renommees : 32 symboles abandonnés reliés au symbole actuel de la même société (FB -> META,
              UTX -> RTX, PX -> LIN...), avec les comptes de l'ancienne entité quand la société a
              changé d'identifiant SEC. Seuls 22 concernent les secteurs suivis par V1+.
- comptes   : sociétés présentes dans l'historique mais sans comptes, ou avec ceux d'une autre :
              changements d'identifiant SEC (Google -> Alphabet, Disney, Medtronic, Cigna, Apache,
              Xerox, Broadcom, Eaton...) ; sociétés retirées de la cote, que la SEC ôte de sa
              table des symboles (AES, Bio-Techne, Kenvue, Organon) ; symboles repris par une
              autre société (IR avant mars 2020 = Trane, BBT = Truist, DOW avant septembre 2017 =
              cours de DD ; PARA, EP, CPWR et GENZ retirés, sans cours) ; secteur erroné de 19
              anciens membres, déduit du code SIC (Molina classée en financières...).
- dettes    : dette déclarée inconnue quand seule la part à court terme est trouvée alors que la
              société verse des intérêts significatifs ou emprunte à long terme.
- assureurs : marge brute ignorée pour les assureurs santé (les soins remboursés ne figurent pas
              dans le coût des ventes), CVS compris depuis le rachat d'Aetna.
- neutre    : un facteur manquant vaut 50 au lieu d'être ignoré (toujours 4 facteurs sur 5
              exigés).
Sans effet sur l'historique, donc non mesurées : les rapports que la SEC tarde à intégrer et le
filtre des offres de rachat, qui ne concernent que le classement du jour.

Pistes (chacune seule, sur la base corrigée)
--------------------------------------------
- p1_retour    : facteur « rachats » (25 %) élargi. Moyenne des rangs, au sein du secteur, de la
                 variation du nombre d'actions sur un an, du rendement versé (dividendes + rachats
                 - émissions sur 12 mois, rapportés à la capitalisation) et du désendettement
                 (variation de la dette sur un an rapportée aux actifs). Au moins 2 mesures.
- p2_cash      : facteur « qualité » (20 %) fondé sur le cash-flow. Moyenne des rangs, au sein du
                 secteur, de la marge de free cash-flow et du free cash-flow rapporté au capital
                 (dette + fonds propres), en moyenne sur 5 ans au plus, et de la dette nette /
                 EBITDA. Remplace la marge brute et les accruals. Au moins 2 mesures.
- p3_financieres : financières et immobilier réintégrés. Financières : qualité = rentabilité des
                 fonds propres et des actifs, valorisation = bénéfice et fonds propres rapportés au
                 cours. Immobilier : (bénéfice + amortissements) / actifs, dette nette / EBITDA,
                 et (bénéfice + amortissements) / capitalisation. Même plafond de 3 lignes.
- p4_industrie : mesures comparées au sein du groupe d'industries GICS (25 groupes) au lieu du
                 secteur ; le secteur reprend la main sous 8 titres. Le plafond reste par secteur.
- p5_momentum  : poids du momentum divisé par deux (12,5 %, le reste réparti au prorata) quand le
                 S&P 500 est, le jour de la revue, au moins 15 % sous son plus haut d'un an.
- p6_filtre    : pas d'achat d'un titre à risque : résultat opérationnel négatif sur 12 mois, ou
                 free cash-flow négatif (sauf services publics, financières et immobilier), ou
                 nombre d'actions en hausse de plus de 5 % sur un an, ou volatilité parmi les 10 %
                 les plus fortes. Une ligne détenue n'est pas vendue pour ce motif.
- p7_rang100, p7_rang150 : conservation jusqu'au rang 100 ou 150 au lieu de 50 (pendant les 6
                 premiers mois, vente seulement au-delà du rang 150, comme aujourd'hui).
- p8_taille    : poids proportionnels à la racine carrée de la capitalisation, bornés entre la
                 moitié et le double du poids égal.

Impôt (information) : plus-values réalisées taxées à 27,5 % en fin d'année, pertes compensées la
même année seulement, liquidation finale taxée ; dividendes traités comme des plus-values pour
les portefeuilles. Chaque tranche est imposée séparément.

Sorties dans resultats/ : resume.md, tableau.csv, annees.csv, courbes.csv, facteurs.csv,
ventes.csv, verification.json, comparaison.json. Aucune donnée brute.
"""
from __future__ import annotations

import json
import logging
import math
import os
import sys
import time
import traceback
import warnings
from concurrent.futures import ProcessPoolExecutor, ThreadPoolExecutor, as_completed
from dataclasses import dataclass, field, replace
from datetime import datetime, timezone
from pathlib import Path

import numpy as np
import pandas as pd
from pandas.tseries.offsets import BDay

sys.path.insert(0, str(Path(__file__).resolve().parent))
from screener import backtest as B  # noqa: E402
from screener import config as C  # noqa: E402
from screener import features as FT  # noqa: E402
from screener import fundamentals as FD  # noqa: E402
from screener import http  # noqa: E402
from screener import ic as IC  # noqa: E402
from screener import pipeline as PL  # noqa: E402
from screener import prices as P  # noqa: E402
from screener import report as R  # noqa: E402
from screener import scoring as S  # noqa: E402
from screener import sec as SEC  # noqa: E402
from screener import universe as U  # noqa: E402
from screener.portfolio import review_dates  # noqa: E402

log = logging.getLogger("analyse")
OUT = Path(os.environ.get("ANALYSE_OUT", "resultats"))
EXTRA_DIR = Path(os.environ.get("ANALYSE_EXTRA", C.DATA_DIR / "extra_facts"))
HORS_LIGNE = os.environ.get("ANALYSE_HORS_LIGNE") == "1"     # essais sur données fictives
MODELE = "v1p"
SLEEVES = ([1, 4, 7, 10], [2, 5, 8, 11], [3, 6, 9, 12])
HARD_RANK = 150              # vente avant 6 mois seulement au-delà de ce rang (règle de V1+)
SIZE_BOUNDS = (0.5, 2.0)     # en multiples du poids égal
MDD_TOLERANCE = 0.03
T_PREUVE = 2.0
IMPOT = 0.275
BAISSE_SEUIL = -0.15
DAYS_1Y = 252
YEAR_TOL = 45                # jours, pour retrouver le même trimestre k ans plus tôt
BASE_FACTORS = ["momentum", "quality", "value", "buyback", "risk_sec"]

# ----------------------------------------------------------------------------
# Données ajoutées
# ----------------------------------------------------------------------------

EXTRA_CONCEPTS = {
    "equity": {"kind": "instant", "tags": [
        "StockholdersEquity",
        "StockholdersEquityIncludingPortionAttributableToNoncontrollingInterest"]},
    "dividends": {"kind": "duration", "tags": [
        "PaymentsOfDividendsCommonStock", "PaymentsOfDividends", "PaymentsOfOrdinaryDividends",
        "PaymentsOfDividendsAndDividendEquivalentsOnCommonStockAndRestrictedStockUnits"]},
    "repurchases": {"kind": "duration", "tags": [
        "PaymentsForRepurchaseOfCommonStock", "PaymentsForRepurchaseOfEquity",
        "TreasuryStockValueAcquiredCostMethod", "StockRepurchasedAndRetiredDuringPeriodValue",
        "StockRepurchasedDuringPeriodValue"]},
    "issuance": {"kind": "duration", "tags": [
        "ProceedsFromIssuanceOfCommonStock", "ProceedsFromIssuanceOrSaleOfEquity",
        "ProceedsFromIssuanceOfSharesUnderIncentiveAndShareBasedCompensationPlansIncludingStockOptions",
        "ProceedsFromIssuanceOfSharesUnderIncentiveAndShareBasedCompensationPlans",
        "ProceedsFromStockPlans", "ProceedsFromStockOptionsExercised"]},
}

# Ancien symbole -> symbole actuel de la même société
RENOMMEES = {
    "ABC": "COR", "PKI": "RVTY", "ANTM": "ELV", "BLL": "BALL", "GPS": "GAP", "LB": "BBWI",
    "MYL": "VTRS", "CTL": "LUMN", "UTX": "RTX", "ARNC": "HWM", "JEC": "J", "SYMC": "GEN",
    "NLOK": "GEN", "BHGE": "BKR", "FB": "META", "HRS": "LHX", "PX": "LIN", "WYND": "TNL",
    "FBHS": "FBIN", "KORS": "CPRI", "HFC": "DINO", "DWDP": "DD",
    # financières et immobilier : utiles à la piste 3 seulement
    "BK": "BNY", "MMC": "MRSH", "HCP": "DOC", "PEAK": "DOC", "TMK": "GL", "ADS": "BFH",
    "RE": "EG", "WLTW": "WTW", "FLT": "CPAY", "FI": "FISV",
}
# Symboles actuels absents des tables du site : CIK, secteur, groupe d'industries
NOUVEAUX = {
    "GAP": (39911, "Consumer Discretionary", "Distribution spécialisée"),
    "TNL": (1361658, "Consumer Discretionary", "Services aux consommateurs"),
    "FBIN": (1519751, "Industrials", "Biens d'équipement"),
    "DINO": (1915657, "Energy", "Énergie"),
    "BFH": (1101215, "Financials", "Services financiers"),
}
# Nouvelle entité déclarante : ([(ancien CIK, date de bascule)], même société ?). Les comptes
# déposés avant la bascule viennent de l'ancienne entité, les suivants de la nouvelle (dont les
# premiers dépôts sont ceux d'une coquille vide). Dates vérifiées dans l'inventaire.
# « Même société » faux : fusion dont les comptes publiés ensuite sont ceux de l'autre partie
# (Technip, GE Oil & Gas) ; les deux historiques ne sont alors pas mélangés.
def _t(x: str) -> pd.Timestamp:
    return pd.Timestamp(x)


ANCIENS_RENOMMEES = {
    1707925: ([(884905, _t("2019-01-01"))], True),      # Linde plc <- Praxair
    1792044: ([(69499, _t("2015-04-01")), (1623613, _t("2021-01-01"))], True),   # Viatris <- Mylan
    1701605: ([(808362, _t("2017-10-01"))], False),     # Baker Hughes Company <- B. H. Inc.
    1915657: ([(48039, _t("2022-05-09"))], True),       # HF Sinclair <- HollyFrontier
    1666700: ([(29915, _t("2017-11-06"))], True),       # DowDuPont, DuPont <- Dow Chemical
}
ANCIENS_COMPTES = {
    1652044: ([(1288776, _t("2015-10-29"))], True),     # Alphabet <- Google
    1744489: ([(1001039, _t("2019-05-08"))], True),     # Walt Disney
    1613103: ([(64670, _t("2015-06-01"))], True),       # Medtronic plc <- Medtronic Inc.
    1730168: ([(1441634, _t("2016-03-01")), (1649338, _t("2018-06-14"))], True),  # Broadcom <- Avago
    1739940: ([(701221, _t("2019-02-28"))], True),      # Cigna
    1551182: ([(31277, _t("2013-01-01"))], True),       # Eaton plc <- Eaton Corp.
    1585364: ([(820096, _t("2014-01-01"))], True),      # Perrigo plc <- Perrigo Co.
    1841666: ([(6769, _t("2021-05-07"))], True),        # APA <- Apache
    1996862: ([(1144519, _t("2024-02-22"))], True),     # Bunge Global <- Bunge Ltd
    1681459: ([(1135152, _t("2017-03-01"))], False),    # TechnipFMC <- FMC Technologies
    1688568: ([(23082, _t("2017-06-01"))], True),       # DXC <- Computer Sciences
    1770450: ([(108772, _t("2019-11-06"))], True),      # Xerox Holdings <- Xerox Corp.
    2012383: ([(1364742, _t("2024-11-06"))], True),     # BlackRock
    1571949: ([(1174746, _t("2014-01-01"))], True),     # Intercontinental Exchange
}
ANCIENS = {**ANCIENS_RENOMMEES, **ANCIENS_COMPTES}
# Sociétés dont le site a perdu l'identifiant SEC
CIK_RETROUVES = {"AES": 874761, "TECH": 842023, "KVUE": 1944048, "OGN": 1821825,
                 "MKTX": 1278021, "NAVI": 1593538}
# Symboles d'une autre société à l'époque : (ancien, bon symbole, avant cette date)
SYMBOLES_DATES = [("IR", "TT", _t("2020-03-02")), ("DOW", "DD", _t("2017-09-01")),
                  ("BBT", "TFC", _t("2100-01-01"))]
SYMBOLES_RETIRES = {"PARA", "EP", "CPWR", "GENZ"}
# Secteur GICS des anciens membres mal classés par le code SIC
SECTEURS = {
    "AES": "Utilities", "TECH": "Health Care", "KVUE": "Consumer Staples", "OGN": "Health Care",
    "MKTX": "Financials", "NAVI": "Financials", "MOH": "Health Care", "BIO": "Health Care",
    "MTCH": "Communication Services", "TTD": "Communication Services",
    "TRIP": "Consumer Discretionary", "ETSY": "Consumer Discretionary",
    "NWL": "Consumer Discretionary", "GT": "Consumer Discretionary",
    "HOG": "Consumer Discretionary", "POOL": "Consumer Discretionary",
    "LKQ": "Consumer Discretionary", "GHC": "Consumer Discretionary", "BLDR": "Industrials",
    "PBI": "Industrials", "R": "Industrials", "CTVA": "Materials", "NOV": "Energy",
    "FTI": "Energy", "WU": "Information Technology",
}
# Groupe d'industries des anciens membres (piste 4)
_A = {
    "Transport": "AAL ALK R", "Distribution spécialisée":
    "AAP AN ANF BBWI ETSY GME KMX KSS LKQ M POOL SIG TRIP URBN",
    "Services publics": "AES", "Foncières": "AIV ARE MAC SLG VNO",
    "Services financiers": "AMG JEF MKTX NAVI SLM", "Matériaux": "ATI CE CLF CTVA EMN FMC MOS OI",
    "Biens d'équipement": "AYI BLDR FLR FLS ITT", "Assurance": "BHF GNW LNC UNM",
    "Pharmacie et biotechnologies": "BIO NKTR OGN PRGO TECH", "Automobile": "BWA GT HOG",
    "Alimentation, boissons, tabac": "CAG CPB LW TAP", "Énergie": "CNX FTI HP MUR NBR NOV RIG RRC",
    "Produits ménagers": "COTY KVUE", "Biens durables et habillement":
    "CPRI FOSL MAT MHK NWL PVH UA UAA VFC WHR", "Services aux consommateurs": "CZR GHC HRB PENN",
    "Logiciels et services": "DXC EPAM PAYC TDC WU", "Semi-conducteurs": "ENPH SEDG",
    "Banques": "FHN ZION", "Matériel informatique": "IPGP VIAV XRX",
    "Télécommunications": "LUMN", "Équipements et services de santé": "MOH TFX THC XRAY",
    "Médias": "MTCH TTD", "Services aux entreprises": "PBI RHI",
}
GROUPE_ANCIENS = {t: g for g, l in _A.items() for t in l.split()}

ASSUREURS = {731766, 1156039, 1071739, 49071, 1739940, 701221, 1122304, 1179929}
CVS, CVS_DEPUIS = 64803, _t("2018-11-28")      # rachat d'Aetna

_G = {
    "Énergie": ["Integrated Oil & Gas", "Oil & Gas Drilling", "Oil & Gas Equipment & Services",
                "Oil & Gas Exploration & Production", "Oil & Gas Refining & Marketing",
                "Oil & Gas Storage & Transportation", "Coal & Consumable Fuels"],
    "Matériaux": ["Commodity Chemicals", "Construction Materials", "Copper", "Aluminum",
                  "Diversified Chemicals", "Diversified Metals & Mining",
                  "Fertilizers & Agricultural Chemicals", "Gold", "Industrial Gases",
                  "Metal, Glass & Plastic Containers", "Paper Products", "Forest Products",
                  "Paper & Plastic Packaging Products & Materials", "Specialty Chemicals",
                  "Steel", "Silver"],
    "Biens d'équipement": ["Aerospace & Defense", "Agricultural & Farm Machinery",
                           "Building Products", "Construction & Engineering",
                           "Construction Machinery & Heavy Transportation Equipment",
                           "Electrical Components & Equipment", "Heavy Electrical Equipment",
                           "Industrial Conglomerates",
                           "Industrial Machinery & Supplies & Components",
                           "Trading Companies & Distributors"],
    "Services aux entreprises": ["Data Processing & Outsourced Services",
                                 "Diversified Support Services",
                                 "Environmental & Facilities Services",
                                 "Human Resource & Employment Services",
                                 "Research & Consulting Services", "Commercial Printing",
                                 "Office Services & Supplies", "Security & Alarm Services"],
    "Transport": ["Air Freight & Logistics", "Cargo Ground Transportation", "Passenger Airlines",
                  "Passenger Ground Transportation", "Rail Transportation",
                  "Marine Transportation", "Airport Services",
                  "Highways & Railtracks"],
    "Automobile": ["Automobile Manufacturers", "Automotive Parts & Equipment",
                   "Motorcycle Manufacturers", "Tires & Rubber"],
    "Biens durables et habillement": ["Apparel, Accessories & Luxury Goods",
                                      "Consumer Electronics", "Footwear", "Homebuilding",
                                      "Home Furnishings", "Household Appliances",
                                      "Housewares & Specialties", "Leisure Products"],
    "Services aux consommateurs": ["Casinos & Gaming", "Education Services",
                                   "Hotels, Resorts & Cruise Lines", "Leisure Facilities",
                                   "Restaurants", "Specialized Consumer Services"],
    "Distribution spécialisée": ["Apparel Retail", "Automotive Retail", "Broadline Retail",
                                 "Computer & Electronics Retail", "Distributors",
                                 "Home Improvement Retail", "Homefurnishing Retail",
                                 "Other Specialty Retail"],
    "Distribution alimentaire": ["Consumer Staples Merchandise Retail", "Drug Retail",
                                 "Food Distributors", "Food Retail"],
    "Alimentation, boissons, tabac": ["Agricultural Products & Services", "Brewers",
                                      "Distillers & Vintners", "Packaged Foods & Meats",
                                      "Soft Drinks & Non-alcoholic Beverages", "Tobacco"],
    "Produits ménagers": ["Household Products", "Personal Care Products"],
    "Équipements et services de santé": ["Health Care Distributors", "Health Care Equipment",
                                         "Health Care Facilities", "Health Care Services",
                                         "Health Care Supplies", "Health Care Technology",
                                         "Managed Health Care"],
    "Pharmacie et biotechnologies": ["Biotechnology", "Life Sciences Tools & Services",
                                     "Pharmaceuticals"],
    "Logiciels et services": ["Application Software", "IT Consulting & Other Services",
                              "Internet Services & Infrastructure", "Systems Software"],
    "Matériel informatique": ["Communications Equipment", "Electronic Components",
                              "Electronic Equipment & Instruments",
                              "Electronic Manufacturing Services", "Technology Distributors",
                              "Technology Hardware, Storage & Peripherals"],
    "Semi-conducteurs": ["Semiconductor Materials & Equipment", "Semiconductors"],
    "Télécommunications": ["Alternative Carriers", "Integrated Telecommunication Services",
                           "Wireless Telecommunication Services"],
    "Médias": ["Advertising", "Broadcasting", "Cable & Satellite",
               "Interactive Home Entertainment", "Interactive Media & Services",
               "Movies & Entertainment", "Publishing"],
    "Services publics": ["Electric Utilities", "Gas Utilities",
                         "Independent Power Producers & Energy Traders", "Multi-Utilities",
                         "Renewable Electricity", "Water Utilities"],
    "Banques": ["Diversified Banks", "Regional Banks"],
    "Services financiers": ["Asset Management & Custody Banks",
                            "Commercial & Residential Mortgage Finance", "Consumer Finance",
                            "Diversified Capital Markets", "Diversified Financial Services",
                            "Financial Exchanges & Data", "Investment Banking & Brokerage",
                            "Mortgage REITs", "Multi-Sector Holdings", "Specialized Finance",
                            "Transaction & Payment Processing Services"],
    "Assurance": ["Insurance Brokers", "Life & Health Insurance", "Multi-line Insurance",
                  "Property & Casualty Insurance", "Reinsurance"],
}
GROUPE = {sub: g for g, subs in _G.items() for sub in subs}


def groupe_de(sub, sector) -> str | None:
    if isinstance(sub, str) and sub in GROUPE:
        return GROUPE[sub]
    if sector == "Real Estate" and isinstance(sub, str):
        return "Foncières" if "REIT" in sub else "Gestion immobilière"
    return None


def extra_path(cik: int) -> Path:
    return EXTRA_DIR / f"{int(cik)}.parquet"


def telecharger(ciks_extra: list[int], ciks_complets: list[int], concepts: dict,
                per_second: float) -> dict:
    """Comptes SEC : les étiquettes ajoutées pour les sociétés déjà suivies, toutes les étiquettes
    utiles pour celles qui manquent. Rien n'est écrit dans les fichiers du site."""
    EXTRA_DIR.mkdir(parents=True, exist_ok=True)
    todo = [(c, False) for c in ciks_extra if not extra_path(c).exists()]
    todo += [(c, True) for c in ciks_complets if not extra_path(c).exists()]
    stat = {"demandes": len(todo), "recus": 0, "introuvables": [], "erreurs": [], "noms": {}}
    if not todo:
        return stat
    import requests
    tags_extra = SEC.wanted_tags(EXTRA_CONCEPTS)
    tags_tous = SEC.wanted_tags({**concepts, **EXTRA_CONCEPTS})
    headers = {"User-Agent": http.sec_user_agent(), "Accept-Encoding": "gzip, deflate"}
    limiter, session = http.RateLimiter(per_second), requests.Session()

    def work(item):
        cik, complet = item
        r = http.get(SEC.FACTS_URL.format(cik=cik), headers=headers, limiter=limiter,
                     session=session, allow_404=True)
        if r is None:
            return cik, False
        data = r.json()
        df = SEC.parse_companyfacts(data, tags_tous if complet else tags_extra)
        df.to_parquet(extra_path(cik), index=False)
        if complet:
            stat["noms"][cik] = data.get("entityName")
        return cik, True

    with ThreadPoolExecutor(max_workers=6) as pool:
        futs = {pool.submit(work, x): x for x in todo}
        for k, fut in enumerate(as_completed(futs), 1):
            cik = futs[fut][0]
            try:
                _, ok = fut.result()
                if ok:
                    stat["recus"] += 1
                else:
                    stat["introuvables"].append(cik)
            except Exception as exc:  # noqa: BLE001
                stat["erreurs"].append(f"{cik}: {type(exc).__name__}")
            if k % 100 == 0:
                log.info("Comptes SEC : %d/%d", k, len(todo))
    return stat


def _read(path: Path) -> pd.DataFrame | None:
    return pd.read_parquet(path) if path.exists() else None


def morceaux(cik: int, preds: dict, complets: set[int], anciens: bool) -> list[tuple]:
    """Faits de la société (ceux du site et les étiquettes ajoutées), sous forme de liste
    (faits, première date d'état, dernière date exclue). Avec « anciens », les comptes déposés
    avant la bascule viennent de l'ancienne entité (ANCIENS)."""
    def un(c: int) -> list[pd.DataFrame]:
        out = [] if c in complets else [SEC.load_facts(c)]
        out.append(_read(extra_path(c)))
        return [x for x in out if x is not None and not x.empty]

    def joindre(frames: list) -> pd.DataFrame | None:
        frames = [x for x in frames if len(x)]
        return pd.concat(frames, ignore_index=True) if frames else None

    own = un(cik)
    avant = [x for c in preds.get(cik, []) for x in un(c)]
    if not (anciens and cik in ANCIENS):
        return [(joindre(avant + own), None, None)]
    segments, meme = ANCIENS[cik]
    vieux, prev = [], _t("1900-01-01")
    for c, fin in segments:
        vieux += [x[(x["filed"] >= prev) & (x["filed"] < fin)] for x in un(c)]
        prev = fin
    if meme:
        return [(joindre(vieux + [x[x["filed"] >= prev] for x in own]), None, None)]
    return [(joindre(vieux), None, prev), (joindre(own), prev, None)]


EXTRA_COLS = ["equity", "div_ttm", "rep_ttm", "iss_ttm", "court_terme_seul"]


def etat_ajoute(comp: FD.Company, d: np.datetime64, s: dict) -> dict:
    """Grandeurs ajoutées à l'état du jour d (après Company.state(d), qui a choisi la version des
    comptes connue ce jour-là)."""
    out: dict = {c: None for c in EXTRA_COLS}
    for col, concept in (("div_ttm", "dividends"), ("rep_ttm", "repurchases"),
                         ("iss_ttm", "issuance")):
        p = comp.ttm_now(concept, d)
        out[col] = p[1].val[p[2]] if p else None
    out["court_terme_seul"] = 0.0
    bs = s.get("bs_end")
    if bs is not None and not pd.isna(bs):
        b = np.datetime64(pd.Timestamp(bs).date(), "D")
        out["equity"], _ = comp.instant_at("equity", b, d)
        lt = [comp.instant_at(k, b, d)[0] for k in ("debt_total_lt", "debt_noncurrent")]
        lt += [comp.instant_recent(k, b, d)[0] for k in ("debt_total_lt", "debt_noncurrent")]
        ct = [comp.instant_at(k, b, d)[0] for k in ("debt_current", "short_term_borrowings")]
        if all(x is None for x in lt) and any(x is not None for x in ct) and \
                (comp.has_debt_evidence(d) or comp.material_interest(d, s.get("assets"))):
            out["court_terme_seul"] = 1.0
    return out


def _etats(args):
    cik, concepts, preds, complets, anciens = args
    parts = []
    try:
        for facts, debut, fin in morceaux(cik, preds, complets, anciens):
            if facts is None:
                continue
            comp = FD.Company(facts, {**concepts, **EXTRA_CONCEPTS})
            rows = []
            for ev in comp.event_dates:
                d = np.datetime64(pd.Timestamp(ev).date(), "D")
                s = comp.state(d)
                rows.append({**s, **etat_ajoute(comp, d, s)})
            df = _mise_en_forme(pd.DataFrame(rows))
            if debut is not None:
                df = df[df["known_date"] >= debut]
            if fin is not None:
                df = df[df["known_date"] < fin]
            if len(df):
                parts.append(moyennes(df))
    except Exception as exc:  # noqa: BLE001
        return cik, None, f"{type(exc).__name__}: {exc}"
    if not parts:
        return cik, None, None
    df = pd.concat(parts, ignore_index=True) if len(parts) > 1 else parts[0]
    df.insert(0, "cik", cik)
    return cik, df, None


def _mise_en_forme(df: pd.DataFrame) -> pd.DataFrame:
    """Colonnes et types de fundamentals.company_states, colonnes ajoutées en plus."""
    cols = FD.STATE_COLUMNS + EXTRA_COLS
    for c in cols:
        if c not in df.columns:
            df[c] = None
    df = df[cols].copy()
    dates = ("known_date", "quarter_end", "bs_end", "shares_date", "sue_quarter")
    for c in cols:
        if c in dates:
            df[c] = pd.to_datetime(df[c])
        elif c not in ("revenue_tag", "flags"):
            df[c] = pd.to_numeric(df[c], errors="coerce")
    return df


def etats_ajoutes(ciks: list[int], concepts: dict, preds: dict, complets: set[int],
                  anciens: bool) -> tuple[pd.DataFrame, list[str]]:
    frames, errs = [], []
    args = [(c, concepts, preds, complets, anciens) for c in ciks]
    with ProcessPoolExecutor(max_workers=max(1, os.cpu_count() or 2)) as pool:
        for cik, df, err in pool.map(_etats, args, chunksize=4):
            if err:
                errs.append(f"{cik}: {err}")
            elif df is not None and len(df):
                frames.append(df)
    st = pd.concat(frames, ignore_index=True)
    st["usable_date"] = st["known_date"] + BDay(1)
    return st, errs


def moyennes(df: pd.DataFrame) -> pd.DataFrame:
    """Pour chaque état : free cash-flow rapporté au chiffre d'affaires et au capital, en moyenne
    sur 5 ans au plus, et dette un an plus tôt, avec les seuls états déjà connus."""
    df = df.sort_values("known_date", kind="mergesort").reset_index(drop=True)
    n = len(df)
    q = df["quarter_end"].to_numpy().astype("datetime64[D]")
    b = df["bs_end"].to_numpy().astype("datetime64[D]")
    fcf = (df["cfo_ttm"] - df["capex_ttm"]).to_numpy(dtype=float)
    rev = df["revenue_ttm"].to_numpy(dtype=float)
    debt = df["debt"].where(df["court_terme_seul"] != 1.0).to_numpy(dtype=float)
    cap = debt + df["equity"].to_numpy(dtype=float)
    with np.errstate(invalid="ignore", divide="ignore"):
        marge = np.where(rev > 0, fcf / rev, np.nan)
        roic = np.where(cap > 0, fcf / cap, np.nan)
    m5, r5, dprev, aprev = (np.full(n, np.nan) for _ in range(4))

    def proche(ends: np.ndarray, i: int, k: int) -> int | None:
        if np.isnat(ends[i]):
            return None
        gap = np.abs((ends[:i + 1] - (ends[i] - np.timedelta64(365 * k, "D"))).astype("float"))
        gap = np.where(np.isnat(ends[:i + 1]), np.inf, gap)
        j = int(len(gap) - 1 - np.argmin(gap[::-1]))      # à égalité, le dernier connu
        return j if gap[j] <= YEAR_TOL else None

    for i in range(n):
        for vals, out in ((marge, m5), (roic, r5)):
            if not np.isfinite(vals[i]):
                continue
            pts = [vals[i]]
            for k in range(1, 5):
                j = proche(q, i, k)
                if j is not None and np.isfinite(vals[j]):
                    pts.append(vals[j])
            out[i] = float(np.mean(pts))
        j = proche(b, i, 1)
        if j is not None and j != i:
            dprev[i], aprev[i] = debt[j], df["assets"].iat[j]
    df["marge_fcf_5a"], df["roic_fcf_5a"] = m5, r5
    df["debt_prev"], df["assets_dprev"] = dprev, aprev
    return df


# ----------------------------------------------------------------------------
# Mesures à une date
# ----------------------------------------------------------------------------

def ajouter_mesures(f: pd.DataFrame, when: pd.Timestamp) -> pd.DataFrame:
    """Mesures nécessaires aux corrections et aux pistes, à partir de FT.compute."""
    f = f.copy()
    mc = f["market_cap"].where(f["market_cap"] > 0)
    connu = f["cfo_ttm"].notna()
    flux = {c: f[c].where(f[c].notna() | ~connu, 0.0) for c in ("div_ttm", "rep_ttm", "iss_ttm")}
    f["rendement_verse"] = (flux["div_ttm"].abs() + flux["rep_ttm"].abs() -
                            flux["iss_ttm"].abs()) / mc
    dette = f["debt"].where(f["court_terme_seul"] != 1.0)
    f["hausse_dette"] = (dette - f["debt_prev"]) / f["assets_dprev"].where(f["assets_dprev"] > 0)
    eq = f["equity"].where(f["equity"] > 0)
    act = f["assets"].where(f["assets"] > 0)
    f["roe"], f["roa"] = f["ni_ttm"] / eq, f["ni_ttm"] / act
    f["benefice_cours"], f["fonds_propres_cours"] = f["ni_ttm"] / mc, f["equity"] / mc
    ffo = f["ni_ttm"] + f["dna_ttm"]
    f["ffo_actifs"], f["ffo_cours"] = ffo / act, ffo / mc
    f["fcf_ttm"] = f["cfo_ttm"] - f["capex_ttm"]
    cik = pd.to_numeric(f["cik"], errors="coerce")
    f["assureur"] = cik.isin(ASSUREURS) | ((cik == CVS) & (pd.Timestamp(when) >= CVS_DEPUIS))
    return f


@dataclass(frozen=True)
class Options:
    contexte: str = "site"       # « site », « renommees », « comptes » ou « complet »
    dettes: bool = False
    assureurs: bool = False
    neutre: bool = False
    retour: bool = False         # piste 1
    cash: bool = False           # piste 2
    financieres: bool = False    # piste 3
    industrie: bool = False      # piste 4


def rangs(values: pd.Series, scorable: pd.Series, sectors: pd.Series, groups: pd.Series | None,
          higher: bool, mss: int) -> pd.Series:
    """scoring.ranked au sein du secteur, ou du groupe d'industries s'il compte assez de titres."""
    v = pd.to_numeric(values, errors="coerce").astype(float).where(scorable)
    v = v.replace([np.inf, -np.inf], np.nan)
    out = S.ranked(v, sectors, higher, True, mss)
    if groups is None:
        return out
    g = v.groupby(groups)
    n = g.transform("count")
    p = (g.rank(method="average") - 0.5) / n * 100
    return (p if higher else 100 - p).where(n >= mss, out)


def moyenne(parts: list[pd.Series], need: int) -> pd.Series:
    df = pd.concat(parts, axis=1)
    return df.mean(axis=1).where(df.notna().sum(axis=1) >= need)


def noter(f: pd.DataFrame, o: Options, settings: dict, groups: pd.Series) -> pd.DataFrame:
    """Facteurs de V1+ selon les options. Sans option, identique à scoring.score puis
    scoring.apply_filters (sans offre de rachat ni veto, comme dans l'historique du site)."""
    st = settings if not o.financieres else \
        {**settings, "universe": {**settings["universe"], "excluded_sectors": []}}
    mss = settings["scoring"]["min_sector_size"]
    f = f.copy()
    if o.dettes:
        bad = f["court_terme_seul"] == 1.0
        f.loc[bad, ["leverage", "ebit_ev"]] = np.nan
    if o.assureurs:
        f.loc[f["assureur"], ["gp_assets", "gp_change"]] = np.nan
    scorable = S.base_exclusions(f, st).map(len) == 0
    sectors = f["sector"].fillna("Inconnu")
    gr = groups.reindex(f.index).where(lambda x: x.notna(), sectors) if o.industrie else None

    def par_secteur(col: str, higher: bool) -> pd.Series:
        return rangs(f[col], scorable, sectors, gr, higher, mss)

    def global_(col: str, higher: bool) -> pd.Series:
        v = pd.to_numeric(f[col], errors="coerce").astype(float).where(scorable)
        return S.percentile(v.replace([np.inf, -np.inf], np.nan), higher)

    out = pd.DataFrame(index=f.index)
    out["sector"] = f["sector"]
    out["momentum"] = moyenne([global_("mom_12_1", True), global_("mom_6_1", True)], 1)
    iss = par_secteur("net_iss", False)
    lev = par_secteur("leverage", False)
    out["buyback"] = iss
    if o.retour:
        desend = par_secteur("hausse_dette", False)
        if o.financieres:
            desend = desend.where(sectors != "Financials")
        out["buyback"] = moyenne([iss, par_secteur("rendement_verse", True), desend], 2)
    if o.cash:
        out["quality"] = moyenne([par_secteur("marge_fcf_5a", True),
                                  par_secteur("roic_fcf_5a", True), lev], 2)
    else:
        out["quality"] = moyenne([par_secteur("gp_assets", True), par_secteur("accruals", False),
                                  lev], 2)
    out["value"] = moyenne([par_secteur("fcf_yield", True), par_secteur("ebit_ev", True)], 1)
    out["risk_sec"] = par_secteur("vol_12m", False)
    if o.financieres:
        fin, immo = sectors == "Financials", sectors == "Real Estate"
        q_fin = moyenne([par_secteur("roe", True), par_secteur("roa", True)], 1)
        v_fin = moyenne([par_secteur("benefice_cours", True),
                         par_secteur("fonds_propres_cours", True)], 1)
        q_immo = moyenne([par_secteur("ffo_actifs", True), lev], 1)
        v_immo = par_secteur("ffo_cours", True)
        out["quality"] = out["quality"].where(~fin, q_fin).where(~immo, q_immo)
        out["value"] = out["value"].where(~fin, v_fin).where(~immo, v_immo)
    u = settings["universe"]
    stale = f["fundamentals_age_days"] > u["max_fundamentals_age_days"]
    liquid = f["dollar_vol_63"] >= u["min_dollar_volume_usd"]
    out["scorable"] = scorable
    out["eligible_base"] = scorable & ~stale.astype(bool) & liquid.astype(bool)
    out["mcap"] = pd.to_numeric(f["market_cap"], errors="coerce").astype(float)
    vol = global_("vol_12m", True)
    hors = sectors.isin(["Utilities", "Financials", "Real Estate"])
    out["a_risque"] = ((f["oi_ttm"] < 0) | ((f["fcf_ttm"] < 0) & ~hors) | (f["net_iss"] > 0.05) |
                       (vol >= 90)).fillna(False).astype(bool)
    return out


def score(df: pd.DataFrame, w: dict, neutre: bool, min_factors: int) -> pd.Series:
    """scoring.composite ; avec « neutre », un facteur manquant vaut 50."""
    weights = pd.Series(w, dtype=float)
    act = list(weights.index)
    x = df[act]
    avail = x.notna()
    ok = avail.sum(axis=1) >= min(min_factors, len(act))
    if neutre:
        return (x.fillna(50.0) * weights[act]).sum(axis=1).where(ok)
    wsum = (avail * weights[act]).sum(axis=1)
    return ((x.fillna(0) * weights[act]).sum(axis=1) / wsum.where(wsum > 0)).where(ok)


def classer(df: pd.DataFrame, w: dict, neutre: bool, min_factors: int) -> pd.DataFrame:
    out = pd.DataFrame(index=df.index)
    out["sector"] = df["sector"]
    out["composite"] = score(df, w, neutre, min_factors)
    elig = df["eligible_base"].astype(bool) & out["composite"].notna()
    out["eligible"] = elig
    out["rank"] = out["composite"].where(elig).rank(ascending=False, method="first")
    out["mcap"], out["a_risque"] = df["mcap"], df["a_risque"]
    return out


# ----------------------------------------------------------------------------
# Stratégies
# ----------------------------------------------------------------------------

@dataclass(frozen=True)
class Strategie:
    cle: str
    nom: str
    famille: str                  # reference, correction, base, piste, ensemble
    opt: Options = field(default_factory=Options)
    momentum_prudent: bool = False
    filtre_achat: bool = False
    conservation: int = 50
    taille: bool = False


CORRIGEE = Options(contexte="complet", dettes=True, assureurs=True, neutre=True)


def appliquer(s: Strategie, piste: str) -> Strategie:
    o = s.opt
    return {"p1_retour": lambda: replace(s, opt=replace(o, retour=True)),
            "p2_cash": lambda: replace(s, opt=replace(o, cash=True)),
            "p3_financieres": lambda: replace(s, opt=replace(o, financieres=True)),
            "p4_industrie": lambda: replace(s, opt=replace(o, industrie=True)),
            "p5_momentum": lambda: replace(s, momentum_prudent=True),
            "p6_filtre": lambda: replace(s, filtre_achat=True),
            "p7_rang100": lambda: replace(s, conservation=100),
            "p7_rang150": lambda: replace(s, conservation=150),
            "p8_taille": lambda: replace(s, taille=True)}[piste]()


PISTES = {
    "p1_retour": "1. Rachats élargis aux dividendes et au désendettement",
    "p2_cash": "2. Qualité fondée sur le cash-flow",
    "p3_financieres": "3. Financières et immobilier réintégrés",
    "p4_industrie": "4. Comparaison par industrie",
    "p5_momentum": "5. Momentum réduit après une forte baisse",
    "p6_filtre": "6. Pas d'achat des profils à risque",
    "p7_rang100": "7. Conservation jusqu'au rang 100",
    "p7_rang150": "7 bis. Conservation jusqu'au rang 150",
    "p8_taille": "8. Poids selon la taille",
}


def strategies() -> dict[str, Strategie]:
    base = Strategie("base", "V1+ corrigée des erreurs", "base", CORRIGEE)
    out = {
        "v1p": Strategie("v1p", "V1+ actuelle", "reference"),
        "c_renommees": Strategie("c_renommees", "Correction : sociétés renommées", "correction",
                                 Options(contexte="renommees")),
        "c_comptes": Strategie("c_comptes", "Correction : comptes manquants", "correction",
                               Options(contexte="comptes")),
        "c_dettes": Strategie("c_dettes", "Correction : dettes", "correction",
                              Options(dettes=True)),
        "c_assureurs": Strategie("c_assureurs", "Correction : assureurs santé", "correction",
                                 Options(assureurs=True)),
        "c_neutre": Strategie("c_neutre", "Correction : facteur manquant neutre", "correction",
                              Options(neutre=True)),
        "base": base,
    }
    for k, nom in PISTES.items():
        out[k] = replace(appliquer(base, k), cle=k, nom=nom, famille="piste")
    return out


def combiner(base: Strategie, pistes: list[str], cle: str, nom: str) -> Strategie:
    s = base
    for p in pistes:
        s = appliquer(s, p)
    return replace(s, cle=cle, nom=nom, famille="ensemble")


# ----------------------------------------------------------------------------
# Simulation (moteur de l'analyse du 04/11/2026, avec poids par la taille, filtre et impôt)
# ----------------------------------------------------------------------------

class Market:
    def __init__(self, adj: pd.DataFrame, rf_daily: pd.Series, ew: str, sp: str):
        self.cal = adj.index
        self.cols = {t: j for j, t in enumerate(adj.columns)}
        self.px = adj.values
        ratio = np.ones_like(self.px)
        with np.errstate(invalid="ignore", divide="ignore"):
            ratio[1:] = self.px[1:] / self.px[:-1]
        self.ratio = np.where(np.isfinite(ratio), ratio, 1.0)
        self.rf = rf_daily.reindex(self.cal).ffill().fillna(0.0).to_numpy(dtype=float)
        self.ew = self.px[:, self.cols[ew]]
        self.sp = self.px[:, self.cols[sp]]
        self.ew_s = pd.Series(self.ew, index=self.cal)
        self.sp_s = pd.Series(self.sp, index=self.cal)

    def baisse(self, d: pd.Timestamp) -> float:
        """Écart du S&P 500 à son plus haut d'un an, le jour d."""
        i = self.cal.get_loc(d)
        w = self.sp[max(0, i - DAYS_1Y + 1):i + 1]
        return float(self.sp[i] / np.nanmax(w) - 1)


def decider(scores: pd.DataFrame, meta: dict, s: Strategie, p: dict, when: pd.Timestamp):
    """portfolio.review_decision (règle « band »), avec le seuil et le filtre de la stratégie."""
    n, cap = p["n_positions"], p["cap"]
    eligible = scores[scores["eligible"]].sort_values("rank")
    keep, reasons = [], {}
    for t, m in meta.items():
        if t not in eligible.index:
            reasons[t] = "n'est plus éligible"
            continue
        rank = eligible.at[t, "rank"]
        young = p["min_hold_days"] and (when - m["entry_date"]).days < p["min_hold_days"]
        if rank <= s.conservation or (young and rank <= HARD_RANK):
            keep.append(t)
        else:
            reasons[t] = f"rang {int(rank)}"
    count: dict[str, int] = {}
    for t in keep:
        sec = eligible.at[t, "sector"]
        count[sec] = count.get(sec, 0) + 1
    buy = []
    for t, row in eligible.iterrows():
        if len(keep) + len(buy) >= n:
            break
        if t in keep or (s.filtre_achat and row["a_risque"]):
            continue
        sec = row["sector"]
        if count.get(sec, 0) >= cap:
            continue
        buy.append(t)
        count[sec] = count.get(sec, 0) + 1
    return keep, buy, reasons


def poids_bornes(raw: np.ndarray, lo: float, hi: float) -> np.ndarray:
    """w = clip(lambda x raw, lo, hi) avec somme 1 (lambda par dichotomie)."""
    a, b = 0.0, hi / raw.min()
    for _ in range(200):
        mid = (a + b) / 2
        if np.clip(mid * raw, lo, hi).sum() < 1.0:
            a = mid
        else:
            b = mid
    w = np.clip(b * raw, lo, hi)
    return w / w.sum()


def poids_taille(target: list[str], scores: pd.DataFrame) -> dict:
    mc = pd.to_numeric(scores["mcap"].reindex(target), errors="coerce").astype(float)
    mc = mc.where(mc > 0)
    med = mc.median()
    raw = np.sqrt(mc.fillna(med if np.isfinite(med) else 1.0).to_numpy())
    n = len(target)
    return dict(zip(target, poids_bornes(raw, SIZE_BOUNDS[0] / n, SIZE_BOUNDS[1] / n)))


def cloture(mk: Market, t: str, m: dict, i: int, reason: str) -> dict:
    j = mk.cols[t]
    p0, p1 = mk.px[m["entry_pos"], j], mk.px[i, j]
    ok = bool(p0) and np.isfinite(p0) and np.isfinite(p1)
    rel = float(p1 / p0 - mk.ew[i] / mk.ew[m["entry_pos"]]) if ok else None
    return {"ticker": t, "entry": mk.cal[m["entry_pos"]], "exit": mk.cal[i],
            "return": float(p1 / p0 - 1) if ok else None, "ecart_ew": rel, "reason": reason,
            "sector": m["sector"]}


def simuler(nom: str, mk: Market, ranks: dict, s: Strategie, p: dict, reviews: list,
            impot: float = 0.0) -> B.Result:
    """Simulation quotidienne. Avec les règles de V1+ et sans impôt, reproduit backtest.run."""
    cal, cols, ratio, cost_rate = mk.cal, mk.cols, mk.ratio, p["cost_per_trade"]
    review_pos = {cal.get_loc(r): r for r in reviews if r in ranks}
    if not review_pos:
        raise ValueError("Aucune date de revue avec des classements")
    first = min(review_pos)
    values: dict[str, float] = {}
    base: dict[str, float] = {}            # prix de revient fiscal de chaque ligne
    meta: dict[str, dict] = {}
    cash, realise = 1.0, 0.0
    eq = np.full(len(cal), np.nan)
    res = B.Result(name=nom, params={}, equity=pd.Series(dtype=float))
    res.journal, res.secteurs = [], []
    pending, idx = None, -1
    for i in range(first, len(cal)):
        if i > first:
            for t in values:
                values[t] *= ratio[i, cols[t]]
        if impot and i > first and cal[i].year != cal[i - 1].year:
            du = max(realise, 0.0) * impot
            realise = 0.0
            total = cash + sum(values.values())
            if du > 0 and total > 0:
                k = 1.0 - du / total
                cash *= k
                values = {t: v * k for t, v in values.items()}
                base = {t: v * k for t, v in base.items()}
        if pending is not None and pending[0] == i:
            _, keep, buy, reasons, rdate, ridx, scores = pending
            target = keep + buy
            total = cash + sum(values.values())
            if s.taille and target:
                w = poids_taille(target, scores)
                traded = sum(abs(w[t] * total - values.get(t, 0.0)) for t in target)
                traded += sum(v for t, v in values.items() if t not in target)
                cost = traded * cost_rate
                total -= cost
                nouveau = {t: w[t] * total for t in target}
            else:
                tgt = total / len(target) if target else 0.0
                traded = sum(abs(tgt - values.get(t, 0.0)) for t in target)
                traded += sum(v for t, v in values.items() if t not in target)
                cost = traded * cost_rate
                total -= cost
                tgt = total / len(target) if target else 0.0
                nouveau = {t: tgt for t in target}
            sold = []
            for t in list(values):
                if t not in target:
                    m = meta.pop(t)
                    res.positions.append(cloture(mk, t, m, i, reasons.get(t, "")))
                    sold.append(t)
                    realise += values[t] - base.pop(t)
                    del values[t]
            for t in target:
                if t not in meta:
                    meta[t] = {"bought_review": ridx, "entry_pos": i, "entry_date": cal[i],
                               "sector": scores.at[t, "sector"] if t in scores.index else None}
                v0, v1 = values.get(t, 0.0), nouveau[t]
                if v1 < v0:
                    realise += (v0 - v1) * (1.0 - base[t] / v0)
                    base[t] *= v1 / v0
                else:
                    base[t] = base.get(t, 0.0) + (v1 - v0)
                values[t] = v1
            if s.taille:
                cash = total - sum(values[t] for t in target)
            else:
                cash = total - (nouveau[target[0]] if target else 0.0) * len(target)
            res.turnover.append((cal[i], traded / 2 / (total + cost) if total > 0 else 0.0))
            res.reviews.append({"review_date": rdate, "executed": cal[i], "buy": list(buy),
                                "sell": sold, "holdings": list(target), "cost": cost})
            post = cash + sum(values.values())
            res.secteurs.append((cal[i], {t: (meta[t]["sector"], values[t] / post)
                                          for t in target} if post > 0 else {}))
            pending = None
        eq[i] = cash + sum(values.values())
        if i + 1 < len(cal) and i in review_pos:
            idx += 1
            rdate = review_pos[i]
            scores = ranks[rdate]
            keep, buy, reasons = decider(scores, meta, s, p, rdate)
            pending = (i + 1, keep, buy, reasons, rdate, idx, scores)
    res.equity = pd.Series(eq, index=cal).dropna()
    last = len(cal) - 1
    latent = sum(values.values()) - sum(base.values())
    res.net_final = eq[last] - impot * max(realise + latent, 0.0)
    for t, m in meta.items():
        res.holdings[t] = {"entry_date": m["entry_date"], "sector": m["sector"],
                           "weight": values[t] / eq[last] if eq[last] else None}
        p0, p1 = mk.px[m["entry_pos"], cols[t]], mk.px[last, cols[t]]
        res.holdings[t]["ecart_ew"] = float(p1 / p0 - mk.ew[last] / mk.ew[m["entry_pos"]]) \
            if p0 and np.isfinite(p0) and np.isfinite(p1) else None
    return res


def tranches(nom: str, mk: Market, ranks: dict, s: Strategie, p: dict, sleeve_reviews: list,
             impot: float = 0.0) -> B.Result:
    """Trois portefeuilles d'un tiers, revus à des mois décalés ; avant sa première revue, une
    tranche attend en bons du Trésor."""
    sl = [simuler(f"{nom}:t{k + 1}", mk, ranks, s, p, revs, impot)
          for k, revs in enumerate(sleeve_reviews)]
    cal = mk.cal
    i0 = min(cal.get_loc(x.equity.index[0]) for x in sl)
    idx = cal[i0:]
    parts, nets = [], 0.0
    for x in sl:
        i_s = cal.get_loc(x.equity.index[0])
        growth = np.cumprod(np.r_[1.0, 1.0 + mk.rf[i0 + 1:i_s + 1]])
        v = np.empty(len(idx))
        v[:i_s - i0 + 1] = growth / 3.0
        e = x.equity.to_numpy()
        v[i_s - i0:] = growth[-1] / 3.0 * e / e[0]
        parts.append(pd.Series(v, index=idx))
        nets += growth[-1] / 3.0 * x.net_final / e[0]
    total = sum(parts)
    out = B.Result(name=nom, params={}, equity=total)
    share = [q / total for q in parts]
    out.turnover = [(d, x * float(sh.asof(d))) for a, sh in zip(sl, share) for d, x in a.turnover]
    out.positions = [q for a in sl for q in a.positions]
    out.secteurs = [x for a in sl for x in a.secteurs]
    out.sleeves, out.net_final = sl, nets
    out.investies = max(x.equity.index[0] for x in sl)
    return out


# ----------------------------------------------------------------------------
# Mesures de performance
# ----------------------------------------------------------------------------

def mesurer(res: B.Result, mk: Market, bench: dict, rf_daily: pd.Series, start, end) -> dict:
    a = max(pd.Timestamp(start), res.equity.index[0])
    m = B.metrics(res, bench, rf_daily, str(a.date()), end)
    if not m:
        return {}
    b = pd.Timestamp(end) if end else res.equity.index[-1]
    e = res.equity.loc[a:b]
    years = (e.index[-1] - e.index[0]).days / 365.25
    r = e.pct_change().dropna()
    rs = mk.sp_s.reindex(e.index).pct_change().reindex(r.index)
    m["beta_sp"] = float(r.cov(rs) / rs.var()) if rs.var() > 0 else None
    bs = mk.sp_s.reindex(e.index)
    rel = ((e / e.shift(756)) / (bs / bs.shift(756))).dropna()
    m["part_3ans_sp"] = float((rel > 1).mean()) if len(rel) else None
    cl = [q for q in res.positions if a <= q["exit"] <= b]
    gaps = [q["ecart_ew"] for q in cl if q.get("ecart_ew") is not None]
    m["lignes_bat_ew"] = float(np.mean([x > 0 for x in gaps])) if gaps else None
    m["lignes_moins_20"] = float(np.mean([x < -0.20 for x in gaps])) if gaps else None
    n_sl = len(getattr(res, "sleeves", None) or [0])          # ventes par an et par tranche
    m["ventes_par_an"] = len(cl) / years / n_sl if years > 0 else None
    m["valeur_finale"] = float(e.iloc[-1] / e.iloc[0])
    return m


def tstat(e1: pd.Series, e2: pd.Series, start, end=None) -> tuple[float | None, float | None]:
    a, b = pd.Timestamp(start), (pd.Timestamp(end) if end else None)
    x, y = e1.loc[a:b].align(e2.loc[a:b], join="inner")
    d = (x.pct_change() - y.pct_change()).dropna()
    if len(d) < 60 or d.std() == 0:
        return None, None
    return float(d.mean() * 252), float(d.mean() / d.std() * math.sqrt(len(d)))


def cagr(e: pd.Series, a, b=None) -> float | None:
    x = e.loc[pd.Timestamp(a):(pd.Timestamp(b) if b else None)]
    return B._cagr(x) if len(x) > 60 else None


def perte_max(e: pd.Series, a, b=None) -> float:
    x = e.loc[pd.Timestamp(a):(pd.Timestamp(b) if b else None)]
    return float((x / x.cummax() - 1).min())


def juger(res: dict, pistes: list[str], deb: pd.Timestamp, periodes: list[tuple],
          sous: list[tuple], besoin: int, fin=None) -> tuple[list[str], dict]:
    """Règle 4 (ou 6 sur une moitié) : renvoie les pistes retenues et le détail."""
    base = res["base"].equity
    detail, ok = {}, []
    for p in pistes:
        e = res[p].equity
        per = [cagr(e, a, b) - cagr(base, a, b) for a, b in periodes]
        sp = [cagr(e, a, b) - cagr(base, a, b) for a, b in sous]
        dd = perte_max(e, deb, fin) - perte_max(base, deb, fin)
        bon = all(x > 0 for x in per) and sum(x > 0 for x in sp) >= besoin and \
            dd >= -MDD_TOLERANCE
        detail[p] = {"periodes": per, "sous_periodes": sp, "ecart_perte_max": dd,
                     "retenue": bool(bon)}
        if bon:
            ok.append(p)
    if "p7_rang100" in ok and "p7_rang150" in ok:
        ok.remove("p7_rang150")
        detail["p7_rang150"]["retenue"] = False
    return ok, detail


def succes(frames: dict, dates: list, adj: pd.DataFrame, fin: pd.Timestamp, h: int = 12,
           top: int = 20) -> dict:
    """Comme ic.success_rates, pour un score déjà calculé (colonne « composite »)."""
    cal, rows = adj.index, []
    for d in dates:
        sc = frames[d]["composite"].where(frames[d]["eligible"]).dropna()
        tick = [t for t in sc.index if t in adj.columns]
        fwd = d + pd.DateOffset(months=h)
        if len(tick) < 5 * top or fwd > fin:
            continue
        p0, p1 = (cal.searchsorted(x, side="right") - 1 for x in (d, fwd))
        ret = (adj.iloc[p1][tick] / adj.iloc[p0][tick] - 1).dropna()
        s2 = sc.loc[ret.index]
        mean = ret.mean()
        best = ret.loc[s2.sort_values(ascending=False).index[:top]]
        rows.append((float((ret > mean).mean()), float((best > mean).mean()),
                     float(best.mean() - mean), float(s2.rank().corr(ret.rank()))))
    if not rows:
        return {}
    a = np.array(rows)
    n = len(a)
    return {"n_mois": n, "taux_de_base": float(a[:, 0].mean()), "taux_top20": float(a[:, 1].mean()),
            "ecart_top20": float(a[:, 2].mean()), "ic12": float(a[:, 3].mean()),
            "t_ic12": float(a[:, 3].mean() / a[:, 3].std(ddof=1) * math.sqrt(max(n / h, 1)))}


# ----------------------------------------------------------------------------
# Rapport
# ----------------------------------------------------------------------------

def pc(x, d=1, plus=False) -> str:
    if x is None or (isinstance(x, float) and not np.isfinite(x)):
        return "–"
    return R.fr(100 * x, d, plus) + " %"


def nb(x, d=1, plus=False) -> str:
    if x is None or (isinstance(x, float) and not np.isfinite(x)):
        return "–"
    return R.fr(x, d, plus)


def resume(path: Path, c: dict) -> None:
    L: list[str] = []
    a = L.append
    a("# Corrections de données et huit pistes pour V1+\n")
    a(f"Données jusqu'au {c['fin']}. Mesure en 3 tranches à partir du {c['debut']}. Protocole "
      "fixé le 01/01/2027 avant exécution (en-tête d'analyse_pistes.py). Toute la période a déjà "
      "été vue : ces résultats sont des indices, pas des preuves.\n")
    a("## 1. Vérification\n")
    for k, v in c["verification"].items():
        a(f"- {k} : {v}")
    a("\n## 2. Résultats (3 tranches, nets de frais)\n")
    a("| Stratégie | Rendement/an | 2011-2020 | 2021+ | Volatilité | Sharpe | Perte max | Bêta | "
      "Écart S&P | 3 ans battant le S&P | Ventes/an | 10 000 $ deviennent | Après impôt/an | "
      "t contre V1+ | t contre la base | Au calendrier du site |")
    a("|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|")
    for r in c["lignes"]:
        x = r["totale"]
        a(f"| {r['nom']} | {pc(x.get('cagr'))} | {pc((r.get('2011-2020') or {}).get('cagr'))} | "
          f"{pc((r.get('2021+') or {}).get('cagr'))} | {pc(x.get('volatility'))} | "
          f"{nb(x.get('sharpe'), 2)} | {pc(x.get('max_drawdown'))} | {nb(x.get('beta_sp'), 2)} | "
          f"{pc(x.get('excess_sp500'), 1, True)} | {pc(x.get('part_3ans_sp'), 0)} | "
          f"{nb(x.get('ventes_par_an'), 0)} | {nb(10000 * (x.get('valeur_finale') or 0), 0)} | "
          f"{pc(r.get('net_impot'))} | {nb(r.get('t_v1p'), 1, True)} | "
          f"{nb(r.get('t_base'), 1, True)} | {pc(r.get('site_cagr'))} |")
    a("\n## 3. Pistes : écart de rendement annualisé avec la base corrigée\n")
    a("| Piste | Totale | 2011-2020 | 2021+ | " + " | ".join(c["noms_sous"]) +
      " | Perte max | Tranches gagnantes | Calendrier du site | Verdict |")
    a("|---|---|---|---|" + "---|" * len(c["noms_sous"]) + "---|---|---|---|")
    for p, d in c["verdicts"].items():
        a(f"| {c['noms'][p]} | {pc(d['totale'], 2, True)} | {pc(d['periodes'][0], 2, True)} | "
          f"{pc(d['periodes'][1], 2, True)} | " +
          " | ".join(pc(x, 2, True) for x in d["sous_periodes"]) +
          f" | {pc(d['ecart_perte_max'], 1, True)} | {d['tranches_gagnantes']}/3 | "
          f"{pc(d['site'], 2, True)} | {'retenue' if d['retenue'] else 'écartée'} |")
    a(f"\n**V5 =** base corrigée + {', '.join(c['noms'][p] for p in c['retenues']) or 'aucune piste'}."
      "\n")
    a("## 4. Sélection sur une moitié, mesure sur l'autre\n")
    for t in c["croisee"]:
        a(f"- {t}")
    a("\n## 5. Pouvoir prédictif (12 mois)\n")
    a("| Score ou facteur | Corrélation de rang | t | Top 20 battant l'univers (taux de base) |")
    a("|---|---|---|---|")
    for r in c["facteurs"]:
        a(f"| {r['nom']} | {nb(r.get('ic12'), 3, True)} | {nb(r.get('t_ic12'), 1, True)} | "
          f"{pc(r.get('taux_top20'))} ({pc(r.get('taux_de_base'))}) |")
    a("\n## 6. Secteurs (poids moyen aux revues)\n")
    secs = c["secteurs_cols"]
    a("| Stratégie | " + " | ".join(secs) + " |")
    a("|---|" + "---|" * len(secs))
    for nom, row in c["secteurs"].items():
        a(f"| {nom} | " + " | ".join(pc(row.get(s), 0) for s in secs) + " |")
    a("\n## 7. Données\n")
    for k, v in c["notes"].items():
        a(f"- {k} : {v}")
    path.write_text("\n".join(L) + "\n", encoding="utf-8")


# ----------------------------------------------------------------------------
# Programme principal
# ----------------------------------------------------------------------------

def _historique(history: pd.DataFrame, renommer: dict, dates: bool) -> pd.DataFrame:
    """Composition de l'indice avec les bons symboles."""
    h = history.copy()
    out = []
    for when, liste in zip(h["date"], h["tickers"]):
        l = set(liste)
        if dates:
            l = {t for t in l if t not in SYMBOLES_RETIRES}
            for faux, bon, avant in SYMBOLES_DATES:
                if faux in l and when < avant:
                    l = (l - {faux}) | {bon}
        out.append(sorted({renommer.get(t, t) for t in l}))
    h["tickers"] = out
    return h


def _fiches(info: pd.DataFrame, nouveaux: bool, comptes: bool) -> pd.DataFrame:
    """Identifiant SEC et secteur des titres, complétés ou corrigés."""
    out = info.copy()
    out["cik"] = pd.to_numeric(out["cik"], errors="coerce").astype(float)
    out["sector"] = out["sector"].astype(object)
    if comptes:
        for t, c in CIK_RETROUVES.items():
            if t in out.index and pd.isna(out.at[t, "cik"]):
                out.at[t, "cik"] = float(c)
        for t, sec in SECTEURS.items():
            if t in out.index and not bool(out.at[t, "current_member"]):
                out.at[t, "sector"] = sec
    if nouveaux:
        add = {t: v for t, v in NOUVEAUX.items() if t not in out.index}
        if add:
            plus = pd.DataFrame({"name": list(add), "sector": [v[1] for v in add.values()],
                                 "cik": [float(v[0]) for v in add.values()],
                                 "current_member": False}, index=pd.Index(list(add), name="ticker"))
            out = pd.concat([out, plus.reindex(columns=out.columns)])
            out["cik"] = out["cik"].astype(float)
    return out


def preparer(settings: dict, concepts: dict) -> dict:
    """Données du site, telles que pipeline.run les prépare, puis données corrigées."""
    data = PL.collect(settings, concepts, offline=True)
    info, current, history = data["info"], data["current"], data["history"]
    states = PL.build_states(info, concepts)
    prices = P.load_prices()
    bt = settings["backtest"]
    PL.drop_reused_tickers(info, prices, history)
    PL.drop_open_session(prices)
    PL.drop_closed_days(prices, [*bt["benchmarks"].values(), bt["risk_free"]])
    PL.drop_incomplete_sessions(prices, current["ticker"].tolist())
    cal = prices["adj_close"].index
    notes: dict = {}

    # Cours des symboles ajoutés
    ren = dict(RENOMMEES)
    if HORS_LIGNE and os.environ.get("ANALYSE_RENOMMEES"):
        ren = json.loads(os.environ["ANALYSE_RENOMMEES"])
    tables = {k: prices[k] for k in ("adj_close", "close", "volume")}
    splits2 = prices["splits"]
    manquants = [t for t in NOUVEAUX if t not in tables["adj_close"].columns]
    if manquants and not HORS_LIGNE:
        got = P._download_chunk(manquants, settings["data"]["history_start"])
        for src, dst in P.FIELDS.items():
            tables[dst] = pd.concat([tables[dst], got[src].reindex(cal)], axis=1)
        sp = got.get("Stock Splits")
        if sp is not None:
            long = sp.stack().rename("ratio").reset_index()
            long.columns = ["date", "ticker", "ratio"]
            splits2 = pd.concat([splits2, long[long["ratio"].fillna(0) > 0]], ignore_index=True)
    prices2 = {**tables, "splits": splits2}
    suivis = [o for o, n in ren.items() if n in tables["adj_close"].columns
              and tables["adj_close"][n].notna().sum() > 250]
    notes["Symboles reliés avec des cours"] = f"{len(suivis)} sur {len(ren)}" + (
        "" if len(suivis) == len(ren) else " ; sans cours : " +
        ", ".join(sorted(set(ren) - set(suivis))))

    infos = {"site": info, "renommees": _fiches(info, True, False),
             "comptes": _fiches(info, False, True), "complet": _fiches(info, True, True)}
    histos = {"site": history, "renommees": _historique(history, ren, False),
              "comptes": _historique(history, {}, True), "complet": _historique(history, ren, True)}

    # Comptes : étiquettes ajoutées ; comptes complets des sociétés absentes et anciens identifiants
    preds = C.predecessors()
    ciks = sorted({int(c) for c in infos["complet"]["cik"].dropna()} |
                  {int(c) for c in info["cik"].dropna()})
    connus = {c for c in ciks if (C.DATA_DIR / "sec" / "facts" / f"{c}.parquet").exists()}
    complets = sorted({c for c in ciks if c not in connus} |
                      {c for k, (seg, _) in ANCIENS.items() if k in ciks for c, _ in seg})
    extra = sorted(connus | {c for k in ciks for c in preds.get(k, [])})
    if not HORS_LIGNE:
        t0 = time.time()
        stat = telecharger(extra, complets, concepts, settings["data"]["sec_requests_per_second"])
        log.info("Comptes SEC : %d reçus sur %d en %.0fs, %d introuvables, %d erreurs",
                 stat["recus"], stat["demandes"], time.time() - t0, len(stat["introuvables"]),
                 len(stat["erreurs"]))
        notes["Comptes SEC téléchargés"] = f"{stat['recus']} sur {stat['demandes']}, " \
            f"{len(stat['introuvables'])} introuvables, {len(stat['erreurs'])} erreurs"
        notes["Comptes complets ajoutés"] = ", ".join(
            f"{n} ({c})" for c, n in sorted(stat["noms"].items(), key=lambda x: str(x[1])))
        if stat["demandes"] and stat["recus"] < 0.97 * stat["demandes"]:
            raise RuntimeError("Trop de comptes SEC manquants : " + notes["Comptes SEC téléchargés"])
    t0 = time.time()
    neufs, errs = etats_ajoutes(ciks, concepts, preds, set(complets), True)
    touches = [c for c in ciks if c in ANCIENS and c in connus]
    bruts = etats_ajoutes(touches, concepts, preds, set(complets), False)[0] if touches else \
        neufs.iloc[:0]
    log.info("États recalculés : %d lignes pour %d sociétés en %.0fs, %d erreurs", len(neufs),
             neufs["cik"].nunique(), time.time() - t0, len(errs))
    for e in errs[:5]:
        log.warning("États : %s", e)
    notes["Erreurs de calcul des états"] = len(errs)
    du_site = set(states["cik"].unique())

    def etats(corriges: set[int], tous: bool) -> pd.DataFrame:
        """États d'un contexte : anciennes entités réunies pour les CIK « corriges » seulement."""
        sans = {c for c in touches if c not in corriges}
        df = pd.concat([neufs[~neufs["cik"].isin(sans)], bruts[bruts["cik"].isin(sans)]],
                       ignore_index=True)
        if tous:
            return df
        # Contexte du site : mêmes sociétés et mêmes dates de dépôt que le site
        cles = pd.MultiIndex.from_frame(states[["cik", "known_date"]])
        ici = pd.MultiIndex.from_frame(df[["cik", "known_date"]])
        return df[df["cik"].isin(du_site) & ici.isin(cles)]

    etats_ctx = {"site": etats(set(), False), "renommees": etats(set(ANCIENS_RENOMMEES), True),
                 "comptes": etats(set(ANCIENS_COMPTES) | {1666700}, True),
                 "complet": etats(set(ANCIENS), True)}
    return {"current": current, "states": states, "prices": prices, "prices2": prices2,
            "info": infos, "history": histos, "etats": etats_ctx, "notes": notes,
            "renommees": ren}


def comparer_etats(a: pd.DataFrame, b: pd.DataFrame) -> str:
    """Les états recalculés du contexte « site » doivent être ceux du site."""
    cols = ["revenue_ttm", "oi_ttm", "gross_profit_ttm", "ni_ttm", "cfo_ttm", "capex_ttm",
            "assets", "debt", "cash", "shares"]
    x = a.drop_duplicates(["cik", "known_date"], keep="last")
    y = b.drop_duplicates(["cik", "known_date"], keep="last")
    m = x.merge(y, on=["cik", "known_date"], how="outer", suffixes=("_a", "_b"), indicator=True)
    both = m[m["_merge"] == "both"]
    diff = np.zeros(len(both), dtype=bool)
    for c in cols:
        u = pd.to_numeric(both[f"{c}_a"], errors="coerce").to_numpy(dtype=float)
        v = pd.to_numeric(both[f"{c}_b"], errors="coerce").to_numpy(dtype=float)
        same = (np.isnan(u) & np.isnan(v)) | (np.abs(u - v) <= 1e-9 * np.maximum(np.abs(u), 1))
        diff |= ~same
    return (f"{len(both)} états communs, {int(diff.sum())} différents, "
            f"{int((m['_merge'] == 'left_only').sum())} du site seul, "
            f"{int((m['_merge'] == 'right_only').sum())} ajoutés")


def groupes_industrie(info: pd.DataFrame) -> pd.Series:
    """Groupe GICS des membres actuels ; table manuelle pour les anciens ; à défaut, groupe
    majoritaire des membres actuels de même code SIC (4, 3 puis 2 chiffres) et même secteur."""
    sub = info["sub_industry"] if "sub_industry" in info else pd.Series(None, index=info.index)
    g = pd.Series([groupe_de(x, sec) for x, sec in zip(sub, info["sector"])], index=info.index,
                  dtype=object)
    for t in g.index[g.isna()]:
        if t in GROUPE_ANCIENS:
            g[t] = GROUPE_ANCIENS[t]
        elif t in NOUVEAUX:
            g[t] = NOUVEAUX[t][2]
    comp = SEC.load_companies().drop_duplicates("cik")
    sic = dict(zip(comp["cik"].astype(int), pd.to_numeric(comp["sic"], errors="coerce")))
    code = pd.Series([sic.get(int(c), np.nan) if pd.notna(c) else np.nan for c in info["cik"]],
                     index=info.index, dtype=float)
    ref = pd.DataFrame({"g": g, "sic": code, "sec": info["sector"]}).dropna()
    for t in g.index[g.isna()]:
        if pd.isna(code[t]) or not isinstance(info.at[t, "sector"], str):
            continue
        for div in (1, 10, 100):
            hit = ref[(ref["sic"] // div == code[t] // div) & (ref["sec"] == info.at[t, "sector"])]
            if len(hit):
                g[t] = hit["g"].mode().iat[0]
                break
    return g


def main() -> None:
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
    logging.getLogger("yfinance").setLevel(logging.CRITICAL)
    warnings.filterwarnings("ignore", category=RuntimeWarning)
    warnings.filterwarnings("ignore", category=FutureWarning)
    t0 = time.time()
    OUT.mkdir(parents=True, exist_ok=True)
    C.ensure_dirs()
    settings, protocol, concepts = C.settings(), C.protocol(), C.concepts()
    if C.vetoes():
        raise RuntimeError("Cette analyse suppose qu'aucun veto n'est actif")
    D = preparer(settings, concepts)
    notes, verif = D["notes"], {}
    verif["États comptables du site recalculés"] = comparer_etats(D["states"], D["etats"]["site"])
    log.info("États : %s", verif["États comptables du site recalculés"])

    commun = dict(current=D["current"], excluded_sectors=settings["universe"]["excluded_sectors"],
                  earnings={}, market=settings["backtest"]["benchmarks"]["equal_weight"])
    ctx = {k: FT.Context(prices=D["prices"] if k == "site" else D["prices2"], states=D["etats"][k],
                         info=D["info"][k], history=D["history"][k], **commun) for k in D["etats"]}
    # Contexte du site tel quel : sert de témoin
    ctx_site = FT.Context(prices=D["prices"], states=D["states"], info=D["info"]["site"],
                          history=D["history"]["site"], **commun)
    cal = ctx["site"].calendar
    today = cal[-1]
    groups = groupes_industrie(D["info"]["complet"])
    pf = C.portfolio_params(settings, protocol["variants"]["reference"], MODELE)
    if pf.get("holding") != "band" or pf.get("trend_filter") or pf["hold_rank"] != 50 or \
            pf["hold_rank"] * pf["hard_exit_mult"] != HARD_RANK:
        raise RuntimeError("Les règles de V1+ ont changé : revoir l'analyse")
    W = {k: v for k, v in C.model_weights(settings, MODELE).items() if v > 0}
    if set(W) != set(BASE_FACTORS):
        raise RuntimeError(f"Facteurs de V1+ inattendus : {sorted(W)}")
    k = (1 - W["momentum"] / 2) / (1 - W["momentum"])
    W_PRUDENT = {f: (w / 2 if f == "momentum" else w * k) for f, w in W.items()}
    rules = {"n_positions": pf["n_positions"], "min_hold_days": pf["min_hold_days"],
             "cost_per_trade": pf["cost_per_trade"],
             "cap": max(1, math.floor(pf["n_positions"] * pf["max_sector_fraction"] + 1e-9))}
    min_f = settings["scoring"]["min_factors"]
    day, bt_start = pf["review_day"], pd.Timestamp(settings["backtest"]["start"])

    month_ends = sorted(PL.month_ends(cal, bt_start))
    mids = review_dates(cal[:-1], list(range(1, 13)), day, bt_start)
    dates = sorted(set(month_ends) | set(mids))
    feats: dict = {}
    cache: dict = {}

    def mesures(key: str, d: pd.Timestamp) -> pd.DataFrame:
        if (key, d) not in feats:
            feats[(key, d)] = ajouter_mesures(FT.compute(ctx[key], d, live=False), d)
        return feats[(key, d)]

    def notes_de(o: Options, d: pd.Timestamp) -> pd.DataFrame:
        o2 = replace(o, neutre=False)
        if (o2, d) not in cache:
            cache[(o2, d)] = noter(mesures(o.contexte, d), o2, settings, groups)
        return cache[(o2, d)]

    # Contrôle 1 : facteurs et éligibilité identiques à ceux du site
    worst, bad = 0.0, 0
    for d in (dates[0], dates[len(dates) // 3], dates[2 * len(dates) // 3], dates[-1]):
        ref = PL.panel_frame(ctx_site, d, settings, [])
        mine = notes_de(Options(), d).reindex(ref.index)
        for c in BASE_FACTORS:
            x, y = ref[c].astype(float).to_numpy(), mine[c].astype(float).to_numpy()
            same = np.isnan(x) & np.isnan(y)
            df = np.where(same, 0.0, np.abs(x - y))
            bad += int(np.isnan(df).sum())
            worst = max(worst, float(np.nanmax(df)))
        bad += int((ref["eligible_base"].astype(bool) != mine["eligible_base"].astype(bool)).sum())
    verif["Facteurs de V1+ reproduits (4 dates)"] = f"écart max {worst:.1e}, cases différentes : {bad}"
    log.info("Contrôle des facteurs : %s", verif["Facteurs de V1+ reproduits (4 dates)"])

    min_elig = settings["backtest"]["min_eligible"]
    shifted = protocol.get("robustness", {}).get("review_shift_1m", {}).get("review_months", [])
    official = sorted(set(month_ends) | set(review_dates(
        cal[:-1], sorted(set(pf["review_months"]) | set(shifted)), day, bt_start)))
    valid_start = next(d for d in official
                       if int(notes_de(Options(), d)["eligible_base"].sum()) >= min_elig)
    adj = D["prices2"]["adj_close"].ffill()
    bench = {k_: adj[v] for k_, v in settings["backtest"]["benchmarks"].items() if v in adj}
    rf_sym = settings["backtest"]["risk_free"]
    rf_daily = D["prices2"]["close"][rf_sym].ffill() / 100 / 252
    mk = Market(adj, rf_daily, settings["backtest"]["benchmarks"]["equal_weight"],
                settings["backtest"]["benchmarks"]["sp500"])
    mid_dates = [d for d in mids if d >= valid_start]
    site_revs = review_dates(cal[:-1], pf["review_months"], day, valid_start)
    sleeve_revs = [review_dates(cal[:-1], m, day, valid_start) for m in SLEEVES]
    calmes = {d: mk.baisse(d) for d in mid_dates}
    notes["Revues où le momentum est réduit (piste 5)"] = ", ".join(
        str(d.date()) for d in mid_dates if calmes[d] <= BAISSE_SEUIL) or "aucune"

    rank_cache: dict = {}

    def rangs_de(s: Strategie, ds: list) -> dict:
        key = (s.opt, s.momentum_prudent)
        store = rank_cache.setdefault(key, {})
        for d in ds:
            if d not in store:
                w = W_PRUDENT if s.momentum_prudent and mk.baisse(d) <= BAISSE_SEUIL else W
                store[d] = classer(notes_de(s.opt, d), w, s.opt.neutre, min_f)
        return store

    strat = strategies()
    # Contrôle 2 : V1+ au calendrier du site reproduit backtest.run
    panel = {d: PL.panel_frame(ctx_site, d, settings, []) for d in site_revs}
    ref = B.run("v1p:site", panel, D["prices"]["adj_close"].ffill(), pf, site_revs, min_f)
    sim = simuler("v1p:site", mk, rangs_de(strat["v1p"], site_revs), strat["v1p"], rules, site_revs)
    x, y = sim.equity.align(ref.equity, join="outer")
    verif["V1+ au calendrier du site"] = (
        f"écart relatif max {float((x / y - 1).abs().max()):.1e} avec backtest.run, "
        f"{len(sim.positions)} ventes contre {len(ref.positions)}, rendement annualisé "
        f"{pc(B._cagr(sim.equity), 2)} depuis le {sim.equity.index[0].date()}")
    log.info("V1+ : %s", verif["V1+ au calendrier du site"])

    res, site, net = {}, {}, {}

    def jouer(s: Strategie) -> None:
        t = time.time()
        rk = rangs_de(s, mid_dates)
        res[s.cle] = tranches(s.cle, mk, rk, s, rules, sleeve_revs)
        net[s.cle] = tranches(f"{s.cle}:impot", mk, rk, s, rules, sleeve_revs, IMPOT)
        site[s.cle] = simuler(f"{s.cle}:site", mk, rk, s, rules, site_revs)
        log.info("%s : simulée en %.0fs", s.cle, time.time() - t)

    for s in strat.values():
        jouer(s)
    common = max(r.investies for r in res.values())
    fin18, deb19 = "2018-12-31", "2019-01-01"
    periodes = [(common, "2020-12-31"), ("2021-01-01", None)]
    sous = [(common, "2014-12-31"), ("2015-01-01", fin18), (deb19, "2022-12-31"),
            ("2023-01-01", None)]
    retenues, verdicts = juger(res, list(PISTES), common, periodes, sous, 3)
    base = strat["base"]
    strat["v5"] = combiner(base, retenues, "v5", "V5 (base + pistes retenues)")
    strat["tout"] = combiner(base, [p for p in PISTES if p != "p7_rang150"], "tout",
                             "Base + les huit pistes")
    for c in ("v5", "tout"):
        jouer(strat[c])
    for p, d in verdicts.items():
        d["totale"] = cagr(res[p].equity, common) - cagr(res["base"].equity, common)
        d["site"] = B._cagr(site[p].equity) - B._cagr(site["base"].equity)
        d["tranches_gagnantes"] = int(sum(
            cagr(u.equity, common) > cagr(v.equity, common)
            for u, v in zip(res[p].sleeves, res["base"].sleeves)))

    # Règle 6 : sélection sur une moitié, mesure sur l'autre
    croisee, croisee_txt = [], []
    for nom, appr, test in (("2011-2018", sous[:2], sous[2:]), ("2019 à aujourd'hui", sous[2:], sous[:2])):
        sel, _ = juger(res, list(PISTES), appr[0][0], appr, appr, 2, appr[1][1])
        cle = "sel_" + nom[:4]
        strat[cle] = combiner(base, sel, cle, f"Sélection faite sur {nom}")
        jouer(strat[cle])
        a, b = test[0][0], test[1][1]
        vals = {q: cagr(res[q].equity, a, b) for q in (cle, "base", "v1p")}
        _, t_ = tstat(res[cle].equity, res["base"].equity, a, b)
        croisee.append({"apprentissage": nom, "pistes": sel, "test": [str(a)[:10], b], **vals, "t": t_})
        croisee_txt.append(
            f"Pistes choisies sur {nom} : {', '.join(PISTES[p] for p in sel) or 'aucune'}. Mesurées "
            f"sur l'autre moitié : {pc(vals[cle])} par an, contre {pc(vals['base'])} pour la base et "
            f"{pc(vals['v1p'])} pour V1+ actuelle (t {nb(t_, 1, True)}).")

    # Tableaux
    per = {"totale": (common, None), "2011-2020": periodes[0], "2021+": periodes[1],
           **{f"{str(a)[:4]}-{(b or str(today))[:4]}": (a, b) for a, b in sous}}
    corrections = ["c_renommees", "c_comptes", "c_dettes", "c_assureurs", "c_neutre"]
    montrer = ["v1p", *corrections, "base", *PISTES, "v5", "tout"]
    lignes, rows = [], []
    ans = (res["v1p"].equity.index[-1] - common).days / 365.25
    for cle in montrer:
        r = res[cle]
        met = {p: mesurer(r, mk, bench, rf_daily, a, b) for p, (a, b) in per.items()}
        d1, t1_ = tstat(r.equity, res["v1p"].equity, common)
        d2, t2_ = tstat(r.equity, res["base"].equity, common)
        e_net = net[cle]
        # après impôt : de la mise en place des trois tranches à la liquidation finale
        net_cagr = float((e_net.net_final / e_net.equity.loc[common:].iloc[0]) ** (1 / ans) - 1)
        lignes.append({"cle": cle, "nom": strat[cle].nom, **met, "t_v1p": t1_, "ecart_v1p": d1,
                       "t_base": t2_, "ecart_base": d2, "net_impot": net_cagr,
                       "site_cagr": B._cagr(site[cle].equity)})
        for p, m in met.items():
            rows.append({"strategie": cle, "nom": strat[cle].nom, "calendrier": "tranches",
                         "periode": p, **{q: m.get(q) for q in (
                             "cagr", "volatility", "sharpe", "max_drawdown", "beta_sp",
                             "excess_sp500", "excess_equal_weight", "te_sp500", "part_3ans_sp",
                             "lignes_bat_ew", "lignes_moins_20", "hit_rate", "turnover_per_year",
                             "ventes_par_an", "valeur_finale")}})
        ms = mesurer(site[cle], mk, bench, rf_daily, valid_start, None)
        rows.append({"strategie": cle, "nom": strat[cle].nom, "calendrier": "site",
                     "periode": "totale", **{q: ms.get(q) for q in (
                         "cagr", "volatility", "sharpe", "max_drawdown", "excess_sp500",
                         "excess_equal_weight", "ventes_par_an")}})
    for bk, nom in (("sp500", "S&P 500"), ("equal_weight", "S&P 500 équipondéré")):
        ser = bench[bk].dropna()
        pseudo = B.Result(name=bk, params={}, equity=ser.loc[common:])
        met = {p: mesurer(pseudo, mk, bench, rf_daily, a, b) for p, (a, b) in per.items()}
        # fonds indiciel gardé jusqu'au bout : impôt à la sortie seulement
        v = met["totale"]["valeur_finale"]
        lignes.append({"cle": bk, "nom": nom, **met,
                       "net_impot": (v - IMPOT * max(v - 1, 0)) ** (1 / ans) - 1,
                       "site_cagr": B._cagr(ser.loc[site["v1p"].equity.index[0]:])})
        for p, m in met.items():
            rows.append({"strategie": bk, "nom": nom, "calendrier": "tranches", "periode": p,
                         **{q: m.get(q) for q in ("cagr", "volatility", "sharpe", "max_drawdown",
                                                  "valeur_finale")}})
    pd.DataFrame(rows).to_csv(OUT / "tableau.csv", index=False)

    an = {}
    for cle in montrer:
        an[cle] = res[cle].equity.loc[common:]
    for bk in ("sp500", "equal_weight"):
        an[bk] = bench[bk].loc[common:].dropna()
    fin_an = pd.DataFrame({c: e.groupby(e.index.year).last() for c, e in an.items()})
    debut = pd.DataFrame({c: [e.iloc[0]] for c, e in an.items()}, index=[common.year - 1])
    pd.concat([debut, fin_an]).pct_change().dropna().to_csv(OUT / "annees.csv", index_label="annee")
    pd.DataFrame({c: B.weekly(e / e.iloc[0]) for c, e in an.items()}).sort_index().to_csv(
        OUT / "courbes.csv", index_label="date")

    # Pouvoir prédictif, fins de mois
    me = [d for d in month_ends if d >= valid_start]
    fact = []
    for cle in montrer:
        if cle in corrections:
            continue
        s = strat[cle]
        fact.append({"nom": f"Score {s.nom}", **succes(rangs_de(s, me), me, adj, today)})
    o1, o2 = replace(CORRIGEE, retour=True), replace(CORRIGEE, cash=True)
    for nom, o, col in (("Rachats (base)", CORRIGEE, "buyback"), ("Rachats élargis", o1, "buyback"),
                        ("Qualité (base)", CORRIGEE, "quality"),
                        ("Qualité fondée sur le cash-flow", o2, "quality"),
                        ("Momentum", CORRIGEE, "momentum"), ("Valorisation", CORRIGEE, "value"),
                        ("Risque au sein du secteur", CORRIGEE, "risk_sec")):
        fr = {}
        for d in me:
            z = notes_de(o, d)
            fr[d] = pd.DataFrame({"composite": z[col], "eligible": z["eligible_base"]})
        fact.append({"nom": nom, **succes(fr, me, adj, today)})
    pd.DataFrame(fact).to_csv(OUT / "facteurs.csv", index=False)

    # Secteurs
    sect = {}
    for cle in ("v1p", "base", *PISTES, "v5", "tout"):
        acc, n = {}, 0
        for d, hold in res[cle].secteurs:
            if d < common or not hold:
                continue
            n += 1
            for sec, w in hold.values():
                q = sec if isinstance(sec, str) else "Inconnu"
                acc[q] = acc.get(q, 0.0) + w
        sect[strat[cle].nom] = {q: v / max(n, 1) for q, v in acc.items()}
    cols = sorted({q for r in sect.values() for q in r},
                  key=lambda q: -np.mean([r.get(q, 0) for r in sect.values()]))

    # Notes sur les données
    try:
        z = {d: mesures("complet", d) for d in me}
        el = {d: notes_de(CORRIGEE, d)["eligible_base"] for d in me}
        cov = {c: float(np.mean([z[d][c][el[d]].notna().mean() for d in me])) for c in (
            "net_iss", "rendement_verse", "hausse_dette", "marge_fcf_5a", "roic_fcf_5a")}
        notes["Couverture des mesures ajoutées (titres éligibles)"] = ", ".join(
            f"{c} {pc(v, 0)}" for c, v in cov.items())
        ct = {}
        for d in me:
            for t in z[d].index[(z[d]["court_terme_seul"] == 1.0) & el[d]]:
                ct[t] = ct.get(t, 0) + 1
        notes["Dette à long terme introuvable (titres éligibles, mois concernés)"] = \
            f"{len(ct)} titres, {sum(ct.values())} mois-titres : " + ", ".join(
                f"{t} ({n})" for t, n in sorted(ct.items(), key=lambda q: -q[1])[:25])
        nouveaux = {}
        for d in me:
            a0 = notes_de(Options(), d)["eligible_base"]
            a1 = el[d]
            for t in a1.index[a1]:
                if not bool(a0.get(t, False)):
                    nouveaux[t] = nouveaux.get(t, 0) + 1
        notes["Titres-mois éligibles ajoutés par les corrections"] = (
            f"{sum(nouveaux.values())} sur {sum(int(x.sum()) for x in el.values())} : " + ", ".join(
                f"{t} ({n})" for t, n in sorted(nouveaux.items(), key=lambda q: -q[1])[:60]))
        o3 = replace(CORRIGEE, financieres=True)
        notes["Titres éligibles en moyenne"] = (
            f"site {np.mean([notes_de(Options(), d)['eligible_base'].sum() for d in me]):.0f}, base "
            f"corrigée {np.mean([el[d].sum() for d in me]):.0f}, avec financières et immobilier "
            f"{np.mean([notes_de(o3, d)['eligible_base'].sum() for d in me]):.0f}")
        risk = [notes_de(CORRIGEE, d) for d in me]
        notes["Part des titres éligibles écartés à l'achat par la piste 6"] = pc(float(np.mean(
            [r_["a_risque"][r_["eligible_base"]].mean() for r_ in risk])), 0)
        vus = sorted({t for d in me for t in el[d].index[el[d]]})
        gi = groups.reindex(vus)
        notes["Groupes d'industries"] = (f"{gi.nunique()} groupes ; titres éligibles sans groupe : "
                                         + (", ".join(gi.index[gi.isna()]) or "aucun"))
    except Exception:  # noqa: BLE001
        log.error("Notes sur les données : échec\n%s", traceback.format_exc())

    lignes_det = {cle: {"lignes": [{"titre": t, **h} for t, h in site[cle].holdings.items()]}
                  for cle in ("v1p", "base", "v5")}
    noms = D["info"]["complet"]["name"]
    pd.DataFrame([{"strategie": cle, "tranche": k_ + 1, "titre": q["ticker"],
                   "societe": noms.get(q["ticker"]), "secteur": q["sector"],
                   "achat": q["entry"].date(), "vente": q["exit"].date(),
                   "rendement": q["return"], "ecart_equipondere": q["ecart_ew"],
                   "motif": q["reason"]}
                  for cle in montrer if cle not in corrections
                  for k_, sl in enumerate(res[cle].sleeves) for q in sl.positions]).to_csv(
        OUT / "ventes.csv", index=False)
    verif["Stratégies simulées"] = len(res)
    verif["Durée (s)"] = round(time.time() - t0)
    (OUT / "verification.json").write_text(json.dumps(R.clean(verif), ensure_ascii=False, indent=1),
                                           encoding="utf-8")
    (OUT / "comparaison.json").write_text(json.dumps(R.clean({
        "genere_le": datetime.now(timezone.utc).isoformat(timespec="seconds"), "fin": today,
        "debut": common, "premiere_revue": valid_start, "lignes": lignes, "verdicts": verdicts,
        "retenues": retenues, "croisee": croisee, "facteurs": fact, "secteurs": sect,
        "notes": notes, "verification": verif, "portefeuilles": lignes_det,
        "poids": {"v1p": W, "prudent": W_PRUDENT}}), ensure_ascii=False, indent=1),
        encoding="utf-8")
    resume(OUT / "resume.md", {
        "fin": today.date(), "debut": common.date(), "verification": verif, "lignes": lignes,
        "verdicts": verdicts, "noms": PISTES, "retenues": retenues, "croisee": croisee_txt,
        "noms_sous": ["2011-2014", "2015-2018", "2019-2022", "2023+"], "facteurs": fact,
        "secteurs": sect, "secteurs_cols": cols, "notes": notes})
    log.info("Terminé en %.0fs", time.time() - t0)


if __name__ == "__main__":
    main()
