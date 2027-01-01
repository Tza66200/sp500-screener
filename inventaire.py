"""Inventaire des données (branche temporaire), avant l'analyse des pistes : aucun calcul de
performance. Sert à arrêter la liste des corrections et des étiquettes comptables.

Sorties dans resultats/ : inventaire.csv (un titre par ligne), etiquettes.csv (étiquettes des flux
vers les actionnaires), manquantes.csv (sociétés sans étiquette connue), successeurs.csv (anciens
identifiants SEC : même société ?).
"""
from __future__ import annotations

import logging
import os
import re
import sys
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path

import numpy as np
import pandas as pd
import requests

sys.path.insert(0, str(Path(__file__).resolve().parent))
from screener import config as C  # noqa: E402
from screener import http  # noqa: E402
from screener import pipeline as PL  # noqa: E402
from screener import prices as P  # noqa: E402
from screener import sec as SEC  # noqa: E402
from screener import universe as U  # noqa: E402

log = logging.getLogger("inventaire")
OUT = Path(os.environ.get("ANALYSE_OUT", "resultats"))

# Nouvelle entité déclarante -> ancien identifiant à vérifier
CANDIDATS = {
    1652044: [1288776], 1744489: [1001039], 1613103: [64670], 1730168: [1649338, 1441634],
    1739940: [701221], 1551182: [31277], 1585364: [820096], 1751788: [29915], 1841666: [6769],
    2012383: [1364742], 1996862: [1144519], 1681459: [1135152], 1757898: [1624899, 815065],
    1688568: [23082], 1707925: [884905], 1792044: [1623613, 69499], 1701605: [808362],
    1915657: [48039], 833444: [53669], 1604778: [911160], 1711269: [54476, 1143068],
    1091667: [1091667], 1466258: [1160497], 1666700: [29915, 30554], 1637459: [1545158],
}
AJOUTS = {"GAP": 39911, "TNL": 1361658, "FBIN": 1519751, "DINO": 1915657, "BFH": 1101215,
          "TT": 1466258, "TFC": 92230}
MES_TAGS = {
    "dividendes": ["PaymentsOfDividendsCommonStock", "PaymentsOfDividends",
                   "PaymentsOfOrdinaryDividends",
                   "PaymentsOfDividendsAndDividendEquivalentsOnCommonStockAndRestrictedStockUnits"],
    "rachats": ["PaymentsForRepurchaseOfCommonStock", "PaymentsForRepurchaseOfEquity",
                "TreasuryStockValueAcquiredCostMethod",
                "StockRepurchasedAndRetiredDuringPeriodValue", "StockRepurchasedDuringPeriodValue"],
    "emissions": ["ProceedsFromIssuanceOfCommonStock", "ProceedsFromIssuanceOrSaleOfEquity",
                  "ProceedsFromIssuanceOfSharesUnderIncentiveAndShareBasedCompensationPlansIncludingStockOptions",
                  "ProceedsFromIssuanceOfSharesUnderIncentiveAndShareBasedCompensationPlans",
                  "ProceedsFromStockPlans", "ProceedsFromStockOptionsExercised"],
    "fonds_propres": ["StockholdersEquity",
                      "StockholdersEquityIncludingPortionAttributableToNoncontrollingInterest"],
}
MOTIFS = {"dividendes": r"^(PaymentsOf.*(Dividend|Distribution)|.*DividendsPaid.*)",
          "rachats": r"^(PaymentsForRepurchase.*|.*(TreasuryStock|StockRepurchased).*Value.*)",
          "emissions": r"^ProceedsFrom.*(Stock|Equity|Shares).*",
          "fonds_propres": r"^(StockholdersEquity|PartnersCapital|MembersEquity).*"}


def main() -> None:
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
    logging.getLogger("yfinance").setLevel(logging.CRITICAL)
    OUT.mkdir(parents=True, exist_ok=True)
    C.ensure_dirs()
    settings, concepts = C.settings(), C.concepts()
    data = PL.collect(settings, concepts, offline=True)
    info, current, history = data["info"], data["current"], data["history"]
    states = PL.build_states(info, concepts)
    prices = P.load_prices()
    bt = settings["backtest"]
    dropped = PL.drop_reused_tickers(info, prices, history)
    PL.drop_open_session(prices)
    PL.drop_closed_days(prices, [*bt["benchmarks"].values(), bt["risk_free"]])
    PL.drop_incomplete_sessions(prices, current["ticker"].tolist())
    adj, cal = prices["adj_close"], prices["adj_close"].index
    comp = SEC.load_companies().drop_duplicates("cik").set_index("cik")

    # Cours des symboles ajoutés
    lot = [t for t in AJOUTS if t not in adj.columns]
    ajout = P._download_chunk(lot, settings["data"]["history_start"]) if lot else {}
    for t in lot:
        s = ajout.get("Close", pd.DataFrame()).get(t)
        log.info("Cours ajoutés %s : %s", t, "absents" if s is None or s.notna().sum() == 0 else
                 f"{s.first_valid_index().date()} à {s.last_valid_index().date()}, "
                 f"{int(s.notna().sum())} séances")

    # 1. Un titre par ligne
    mois = [d for d in PL.month_ends(cal, pd.Timestamp("2011-03-01"))]
    membres = {d: set(U.members_at(history, current, d)) for d in mois}
    st = states.sort_values("usable_date")
    dates_etats = {float(c): g["known_date"].to_numpy() for c, g in st.groupby("cik")}
    lignes = []
    for t in sorted(set().union(*membres.values()) | set(info.index)):
        mm = [d for d in mois if t in membres[d]]
        cik = info.at[t, "cik"] if t in info.index else None
        cik = None if cik is None or pd.isna(cik) else int(cik)
        col = adj[t].dropna() if t in adj.columns else pd.Series(dtype=float)
        ks = dates_etats.get(float(cik)) if cik else None
        sans, avec = [], 0
        for d in mm:
            i = cal.get_loc(d)
            if len(col) and i >= 252 and col.index[0] <= cal[i - 252] and col.index[-1] >= d:
                avec += 1
                k = ks[ks < np.datetime64(d)] if ks is not None else []
                if not len(k) or (d - pd.Timestamp(k.max())).days > 183:
                    sans.append(d)
        lignes.append({
            "titre": t, "nom": info.at[t, "name"] if t in info.index else None, "cik": cik,
            "secteur": info.at[t, "sector"] if t in info.index else None,
            "sic": comp["sic"].get(cik) if cik else None,
            "activite": comp["sic_description"].get(cik) if cik and "sic_description" in comp else None,
            "nom_sec": comp["name"].get(cik) if cik and "name" in comp else None,
            "membre_actuel": bool(info.at[t, "current_member"]) if t in info.index else None,
            "mois_membre": len(mm), "membre_debut": mm[0].date() if mm else None,
            "membre_fin": mm[-1].date() if mm else None,
            "cours_debut": col.index[0].date() if len(col) else None,
            "cours_fin": col.index[-1].date() if len(col) else None,
            "etats_debut": pd.Timestamp(ks.min()).date() if ks is not None else None,
            "mois_avec_cours": avec, "mois_sans_comptes": len(sans),
            "sans_comptes_debut": sans[0].date() if sans else None,
            "sans_comptes_fin": sans[-1].date() if sans else None,
            "symbole_repris": t in dropped})
    inv = pd.DataFrame(lignes)
    inv.to_csv(OUT / "inventaire.csv", index=False)
    log.info("Inventaire : %d titres, %d avec des mois sans comptes", len(inv),
             int((inv["mois_sans_comptes"] > 0).sum()))

    # 2. Étiquettes des flux vers les actionnaires, et anciens identifiants
    headers = {"User-Agent": http.sec_user_agent(), "Accept-Encoding": "gzip, deflate"}
    limiter, session = http.RateLimiter(settings["data"]["sec_requests_per_second"]), requests.Session()
    ciks = {int(c) for c in info["cik"].dropna()} | set(AJOUTS.values()) | set(CANDIDATS) | \
        {c for v in CANDIDATS.values() for c in v}

    def lire(cik: int):
        r = http.get(SEC.FACTS_URL.format(cik=cik), headers=headers, limiter=limiter,
                     session=session, allow_404=True)
        if r is None:
            return cik, None
        d = r.json()
        ug = (d.get("facts") or {}).get("us-gaap") or {}
        tags = []
        for tag, node in ug.items():
            for fam, motif in MOTIFS.items():
                if re.match(motif, tag):
                    ents = [e for u, l in (node.get("units") or {}).items() if u == "USD"
                            for e in l if (e.get("form") or "") in SEC.PERIODIC_FORMS]
                    if ents:
                        tags.append((fam, tag, len(ents), min(e["end"] for e in ents),
                                     max(e["end"] for e in ents)))
        act = {}
        for e in sorted(((ug.get("Assets") or {}).get("units") or {}).get("USD") or [],
                        key=lambda x: x.get("filed") or ""):
            if (e.get("form") or "") in SEC.PERIODIC_FORMS:
                act.setdefault(e["end"], (e["val"], e["filed"]))
        return cik, {"nom": d.get("entityName"), "tags": tags, "actifs": act}

    brut, err = {}, []
    with ThreadPoolExecutor(max_workers=6) as pool:
        futs = {pool.submit(lire, c): c for c in sorted(ciks)}
        for fut in as_completed(futs):
            try:
                c, v = fut.result()
                brut[c] = v
            except Exception as exc:  # noqa: BLE001
                err.append(f"{futs[fut]}: {type(exc).__name__}")
    log.info("Comptes lus : %d sur %d, introuvables %s, erreurs %s", len(brut), len(ciks),
             [c for c, v in brut.items() if v is None], err[:10])

    rows = [(c, v["nom"], *x) for c, v in brut.items() if v for x in v["tags"]]
    tg = pd.DataFrame(rows, columns=["cik", "nom", "famille", "etiquette", "n", "debut", "fin"])
    tg["recent"] = tg["fin"] >= "2025-01-01"
    res = tg.groupby(["famille", "etiquette"]).agg(
        societes=("cik", "nunique"), recentes=("recent", "sum"), valeurs=("n", "sum")).reset_index()
    res["suivie"] = [e in MES_TAGS[f] for f, e in zip(res["famille"], res["etiquette"])]
    res.sort_values(["famille", "societes"], ascending=[True, False]).to_csv(
        OUT / "etiquettes.csv", index=False)
    manq = []
    for fam, mes in MES_TAGS.items():
        ok = set(tg[(tg["famille"] == fam) & tg["etiquette"].isin(mes)]["cik"])
        for c, v in brut.items():
            if v and c not in ok:
                autres = sorted([x for x in v["tags"] if x[0] == fam], key=lambda x: -x[2])[:4]
                manq.append({"famille": fam, "cik": c, "nom": v["nom"],
                             "autres": "; ".join(f"{x[1]} ({x[2]}, {x[3]}..{x[4]})" for x in autres)})
    pd.DataFrame(manq).to_csv(OUT / "manquantes.csv", index=False)

    suc = []
    for new, olds in CANDIDATS.items():
        for old in olds:
            a, b = brut.get(new), brut.get(old)
            if not a or not b:
                suc.append({"nouveau": new, "ancien": old, "nom_nouveau": a and a["nom"],
                            "nom_ancien": b and b["nom"]})
                continue
            com = sorted(set(a["actifs"]) & set(b["actifs"]))
            egal = [e for e in com if abs(a["actifs"][e][0] / b["actifs"][e][0] - 1) < 0.005]
            suc.append({
                "nouveau": new, "ancien": old, "nom_nouveau": a["nom"], "nom_ancien": b["nom"],
                "premier_depot_nouveau": min((x[1] for x in a["actifs"].values()), default=None),
                "premier_bilan_nouveau": min(a["actifs"], default=None),
                "dernier_depot_ancien": max((x[1] for x in b["actifs"].values()), default=None),
                "premier_bilan_ancien": min(b["actifs"], default=None),
                "dernier_bilan_ancien": max(b["actifs"], default=None),
                "bilans_communs": len(com), "actifs_identiques": len(egal),
                "exemple": "; ".join(f"{e}: {a['actifs'][e][0]:.3g} / {b['actifs'][e][0]:.3g}"
                                     for e in com[:3])})
    pd.DataFrame(suc).to_csv(OUT / "successeurs.csv", index=False)
    log.info("Terminé")


if __name__ == "__main__":
    main()
