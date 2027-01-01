"""Inventaire des données, deuxième passe (branche temporaire) : dates de bascule entre anciens et
nouveaux identifiants SEC, et cours des sociétés issues de fusions. Aucun calcul de performance.
"""
from __future__ import annotations

import logging
import os
import sys
from pathlib import Path

import pandas as pd
import requests

sys.path.insert(0, str(Path(__file__).resolve().parent))
from screener import config as C  # noqa: E402
from screener import http  # noqa: E402
from screener import prices as P  # noqa: E402
from screener import sec as SEC  # noqa: E402

log = logging.getLogger("inventaire")
OUT = Path(os.environ.get("ANALYSE_OUT", "resultats"))
PAIRES = [(1652044, 1288776), (1744489, 1001039), (1613103, 64670), (1730168, 1649338),
          (1649338, 1441634), (1739940, 701221), (1551182, 31277), (1585364, 820096),
          (1841666, 6769), (2012383, 1364742), (1996862, 1144519), (1681459, 1135152),
          (1688568, 23082), (1707925, 884905), (1792044, 1623613), (1623613, 69499),
          (1701605, 808362), (1915657, 48039), (833444, 53669), (1770450, 108772),
          (1571949, 1174746), (1666700, 29915)]
SEULES = [874761, 842023, 1944048, 1821825, 1278021, 1593538, 92230, 1466258]


def main() -> None:
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
    OUT.mkdir(parents=True, exist_ok=True)
    C.ensure_dirs()
    concepts = C.concepts()
    tags = SEC.wanted_tags({k: concepts[k] for k in ("assets", "revenue", "net_income",
                                                     "shares_outstanding")})
    headers = {"User-Agent": http.sec_user_agent(), "Accept-Encoding": "gzip, deflate"}
    limiter, session = http.RateLimiter(8), requests.Session()
    faits, noms = {}, {}
    for cik in sorted({c for p in PAIRES for c in p} | set(SEULES)):
        r = http.get(SEC.FACTS_URL.format(cik=cik), headers=headers, limiter=limiter,
                     session=session, allow_404=True)
        if r is None:
            noms[cik] = "introuvable"
            continue
        d = r.json()
        noms[cik] = d.get("entityName")
        faits[cik] = SEC.parse_companyfacts(d, tags)
    dep = []
    for cik, df in faits.items():
        for (filed, form), g in df.groupby(["filed", "form"]):
            a = g[g["concept"] == "assets"].sort_values("end")
            s = g[g["concept"] == "shares_outstanding"].sort_values("end")
            v = g[g["concept"] == "revenue"].sort_values(["end", "start"])
            dep.append({"cik": cik, "nom": noms[cik], "depose": filed.date(), "form": form,
                        "bilan": a["end"].iloc[-1].date() if len(a) else None,
                        "actifs": a["val"].iloc[-1] if len(a) else None,
                        "ca_fin": v["end"].iloc[-1].date() if len(v) else None,
                        "ca": v["val"].iloc[-1] if len(v) else None,
                        "actions": s["val"].iloc[-1] if len(s) else None})
    dep = pd.DataFrame(dep).sort_values(["cik", "depose"])
    res = []
    for new, old in PAIRES:
        if new not in faits or old not in faits:
            log.info("Paire %s <- %s : %s / %s", new, old, noms.get(new), noms.get(old))
            continue
        d0 = pd.Timestamp(faits[new]["filed"].min())
        x = dep[dep["cik"].isin([new, old])].copy()
        when = pd.to_datetime(x["depose"])
        x = x[(when >= d0 - pd.Timedelta(days=200)) & (when <= d0 + pd.Timedelta(days=560))]
        x.insert(0, "paire", f"{new}<-{old}")
        res.append(x)
    pd.concat(res).to_csv(OUT / "bascules.csv", index=False)
    seul = dep[dep["cik"].isin(SEULES)].groupby(["cik", "nom"]).agg(
        premier=("depose", "min"), dernier=("depose", "max"), n=("depose", "size"))
    seul.to_csv(OUT / "seules.csv")
    px = P.load_prices()
    jours = pd.to_datetime(["2010-01-29", "2011-03-31", "2012-03-30", "2013-03-28", "2014-03-31",
                            "2015-01-30", "2016-01-29", "2016-08-31", "2016-09-30", "2017-03-31",
                            "2017-08-31", "2017-09-29", "2018-03-29", "2019-03-29", "2019-06-28"])
    lig = []
    for t in ("JCI", "DD", "TT", "LIN", "VTRS", "BKR", "FTI", "AVGO", "HWM", "DXC", "TFC", "PARA"):
        for nom in ("close", "adj_close"):
            s = px[nom][t].reindex(jours).round(3)
            lig.append({"titre": t, "serie": nom, **{str(d.date()): v for d, v in s.items()}})
    pd.DataFrame(lig).to_csv(OUT / "cours.csv", index=False)
    px["splits"][px["splits"]["ticker"].isin(["JCI", "DD", "TT", "LIN", "VTRS", "BKR", "FTI",
                                              "AVGO", "HWM", "DXC", "GOOGL", "MDT", "AES"])].to_csv(
        OUT / "fractionnements.csv", index=False)
    log.info("Terminé : %d sociétés lues", len(faits))


if __name__ == "__main__":
    main()
