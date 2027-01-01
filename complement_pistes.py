"""Complément à analyse_pistes.py (branche temporaire), écrit APRÈS lecture de ses résultats.

Il ne change ni la règle de décision ni son verdict (aucune piste retenue). Il répond à trois
questions restées ouvertes :
1. Que donne chaque piste appliquée seule à V1+ telle qu'elle est sur le site, sans les
   corrections de données ?
2. La règle de dette de la première analyse laissait passer les dettes trouvées mais fausses
   (Eversource, Marriott : étiquette présente, montant dérisoire). Une règle plus stricte change-
   t-elle le résultat ? Dette inconnue si les intérêts des 12 derniers mois dépassent 0,3 % des
   actifs et 15 % de la dette trouvée.
3. Quelle part des écarts tient au hasard ? V1+ est rejouée 300 fois en retirant chaque fois une
   société sur dix, tirée au sort, pour toute la période.

Sorties dans resultats/ : complement.md, complement.csv, dettes_suspectes.csv, hasard.csv,
verification_complement.json.
"""
from __future__ import annotations

import json
import logging
import math
import time
import warnings
from dataclasses import replace

import numpy as np
import pandas as pd

import analyse_pistes as A
from screener import backtest as B
from screener import config as C
from screener import features as FT
from screener import fundamentals as FD
from screener import pipeline as PL
from screener import report as R
from screener.portfolio import review_dates

log = logging.getLogger("complement")
TAUX_MAX = 0.15
N_HASARD, PART_HASARD = 300, 0.10

# --- intérêts des 12 derniers mois, ajoutés aux états
A.EXTRA_COLS = [*A.EXTRA_COLS, "interets_ttm"]
_etat = A.etat_ajoute


def etat_avec_interets(comp, d, s):
    out = _etat(comp, d, s)
    p = comp.ttm_now("interest_expense", d)
    out["interets_ttm"] = abs(p[1].val[p[2]]) if p else None
    return out


A.etat_ajoute = etat_avec_interets


def suspecte(f: pd.DataFrame) -> pd.Series:
    i, dette = f["interets_ttm"], f["debt"]
    return ((i > 0.003 * f["assets"]) & dette.notna() & (i > TAUX_MAX * dette)).fillna(False)


def main() -> None:
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
    logging.getLogger("yfinance").setLevel(logging.CRITICAL)
    warnings.filterwarnings("ignore", category=RuntimeWarning)
    warnings.filterwarnings("ignore", category=FutureWarning)
    t0 = time.time()
    A.OUT.mkdir(parents=True, exist_ok=True)
    C.ensure_dirs()
    settings, protocol, concepts = C.settings(), C.protocol(), C.concepts()
    D = A.preparer(settings, concepts)
    bt = settings["backtest"]
    commun = dict(current=D["current"], excluded_sectors=settings["universe"]["excluded_sectors"],
                  earnings={}, market=bt["benchmarks"]["equal_weight"])
    ctx = {k: FT.Context(prices=D["prices"] if k == "site" else D["prices2"], states=D["etats"][k],
                         info=D["info"][k], history=D["history"][k], **commun)
           for k in ("site", "complet")}
    cal = ctx["site"].calendar
    groups = A.groupes_industrie(D["info"]["complet"])
    pf = C.portfolio_params(settings, protocol["variants"]["reference"], A.MODELE)
    W = {k: v for k, v in C.model_weights(settings, A.MODELE).items() if v > 0}
    k = (1 - W["momentum"] / 2) / (1 - W["momentum"])
    prudent = {f: (w / 2 if f == "momentum" else w * k) for f, w in W.items()}
    rules = {"n_positions": pf["n_positions"], "min_hold_days": pf["min_hold_days"],
             "cost_per_trade": pf["cost_per_trade"],
             "cap": max(1, math.floor(pf["n_positions"] * pf["max_sector_fraction"] + 1e-9))}
    min_f, day = settings["scoring"]["min_factors"], pf["review_day"]
    start = pd.Timestamp("2011-03-15")             # première revue de la première analyse
    mids = [d for d in review_dates(cal[:-1], list(range(1, 13)), day, pd.Timestamp(bt["start"]))
            if d >= start]
    adj = D["prices2"]["adj_close"].ffill()
    bench = {b: adj[v] for b, v in bt["benchmarks"].items()}
    rf = D["prices2"]["close"][bt["risk_free"]].ffill() / 100 / 252
    mk = A.Market(adj, rf, bt["benchmarks"]["equal_weight"], bt["benchmarks"]["sp500"])
    site_revs = review_dates(cal[:-1], pf["review_months"], day, start)
    sleeves = [review_dates(cal[:-1], m, day, start) for m in A.SLEEVES]

    feats, cache = {}, {}

    def mesures(key, d):
        if (key, d) not in feats:
            feats[(key, d)] = A.ajouter_mesures(FT.compute(ctx[key], d, live=False), d)
        return feats[(key, d)]

    def classement(s: A.Strategie, d, strict: bool) -> pd.DataFrame:
        o = replace(s.opt, neutre=False)
        if (o, strict, d) not in cache:
            f = mesures(o.contexte, d)
            if strict:
                f = f.copy()
                f.loc[suspecte(f), "court_terme_seul"] = 1.0    # traitée comme une dette inconnue
            cache[(o, strict, d)] = A.noter(f, o, settings, groups)
        w = prudent if s.momentum_prudent and mk.baisse(d) <= A.BAISSE_SEUIL else W
        return A.classer(cache[(o, strict, d)], w, s.opt.neutre, min_f)

    v1p = A.Strategie("v1p", "V1+ actuelle", "reference")
    base = A.strategies()["base"]
    jeux = [(v1p, False), (replace(v1p, cle="dettes_strict", nom="V1+ avec la règle de dette stricte",
                                   opt=A.Options(dettes=True)), True),
            (base, False), (replace(base, cle="base_strict",
                                    nom="V1+ corrigée, règle de dette stricte"), True)]
    jeux += [(replace(A.appliquer(v1p, p), cle=p, nom=n), False) for p, n in A.PISTES.items()]
    huit = [p for p in A.PISTES if p != "p7_rang150"]
    jeux += [(A.combiner(v1p, huit, "tout", "Les huit pistes ensemble"), False)]

    res, net, site, rangs = {}, {}, {}, {}
    for s, strict in jeux:
        rk = {d: classement(s, d, strict) for d in mids}
        if s.cle == "v1p":
            rangs = rk
        res[s.cle] = A.tranches(s.cle, mk, rk, s, rules, sleeves)
        net[s.cle] = A.tranches(s.cle, mk, rk, s, rules, sleeves, A.IMPOT)
        site[s.cle] = A.simuler(s.cle, mk, rk, s, rules, site_revs)
        log.info("%s simulée (%.0fs)", s.cle, time.time() - t0)
    common = max(r.investies for r in res.values())
    fin = res["v1p"].equity.index[-1]
    ans = (fin - common).days / 365.25
    per = {"totale": (common, None), "2011-2020": (common, "2020-12-31"), "2021+": ("2021-01-01", None),
           "2011-2014": (common, "2014-12-31"), "2015-2018": ("2015-01-01", "2018-12-31"),
           "2019-2022": ("2019-01-01", "2022-12-31"), "2023+": ("2023-01-01", None)}
    sp = mk.sp_s
    rows = []
    for s, _ in jeux:
        r = res[s.cle]
        m = A.mesurer(r, mk, bench, rf, common, None)
        row = {"cle": s.cle, "nom": s.nom, **{f"r_{p}": A.cagr(r.equity, a, b) for p, (a, b) in per.items()}}
        row.update({x: m.get(x) for x in ("volatility", "sharpe", "max_drawdown", "beta_sp",
                                          "te_sp500", "ventes_par_an", "valeur_finale", "part_3ans_sp")})
        row["t_v1p"] = A.tstat(r.equity, res["v1p"].equity, common)[1]
        row["t_sp500"] = A.tstat(r.equity, sp, common)[1]
        row["net_impot"] = float((net[s.cle].net_final / net[s.cle].equity.loc[common:].iloc[0]) ** (1 / ans) - 1)
        row["site"] = B._cagr(site[s.cle].equity)
        row["tranches_gagnantes"] = int(sum(A.cagr(u.equity, common) > A.cagr(v.equity, common)
                                            for u, v in zip(r.sleeves, res["v1p"].sleeves)))
        rows.append(row)
    e = sp.loc[common:]
    rows.append({"cle": "sp500", "nom": "S&P 500", **{f"r_{p}": A.cagr(sp, a, b) for p, (a, b) in per.items()},
                 "max_drawdown": A.perte_max(sp, common), "valeur_finale": float(e.iloc[-1] / e.iloc[0]),
                 "site": B._cagr(sp.loc[site["v1p"].equity.index[0]:])})
    t = pd.DataFrame(rows)
    t.to_csv(A.OUT / "complement.csv", index=False)

    # Dettes suspectes : mois éligibles concernés, et détail des étiquettes au dernier état
    compte: dict = {}
    for d in mids:
        f = mesures("complet", d)
        el = A.noter(f, replace(A.CORRIGEE, neutre=False), settings, groups)["eligible_base"]
        for x in f.index[suspecte(f) & el]:
            c = compte.setdefault(x, {"mois": 0, "deja": 0, "premier": d})
            c["mois"] += 1
            c["deja"] += int(f.at[x, "court_terme_seul"] == 1.0)
            c["dernier"], c["dette"], c["interets"], c["actifs"] = (
                d, f.at[x, "debt"], f.at[x, "interets_ttm"], f.at[x, "assets"])
    det = []
    preds = C.predecessors()
    for x, c in sorted(compte.items(), key=lambda q: -q[1]["mois"]):
        cik = int(D["info"]["complet"].at[x, "cik"])
        ligne = {"titre": x, "cik": cik, **c}
        faits = A.morceaux(cik, preds, set(), False)[0][0] if len(det) < 45 else None
        if faits is not None:
            comp = FD.Company(faits, {**concepts, **A.EXTRA_CONCEPTS})
            j = np.datetime64(pd.Timestamp(c["dernier"]).date(), "D")
            s_ = comp.state(j)
            fin_bilan = s_.get("bs_end")
            if fin_bilan is None or pd.isna(fin_bilan):      # comptes d'une ancienne entité
                det.append(ligne)
                continue
            b = np.datetime64(pd.Timestamp(fin_bilan).date(), "D")
            for q in ("debt_total_lt", "debt_noncurrent", "debt_current", "short_term_borrowings"):
                v, tag = comp.instant_at(q, b, j)
                ligne[q] = v
                lst = dict(comp.instants.get(q) or [])
                m_ = lst.get(FD.MERGED)
                i_ = m_.near(b, j, 3) if m_ is not None else None
                ligne[q + "_etiquette"] = m_.tags[i_] if i_ is not None and m_.tags is not None else tag
        det.append(ligne)
    pd.DataFrame(det).to_csv(A.OUT / "dettes_suspectes.csv", index=False)
    log.info("Dettes suspectes : %d titres, %d mois-titres", len(det), sum(c["mois"] for c in compte.values()))

    # Hasard : une société sur dix retirée au sort
    rng = np.random.default_rng(20270101)
    tous = sorted({x for r in rangs.values() for x in r.index[r["eligible"]]})
    vals = []
    for n in range(N_HASARD):
        out = set(rng.choice(tous, size=int(PART_HASARD * len(tous)), replace=False))
        rk = {}
        for d, r in rangs.items():
            q = r[~r.index.isin(out)].copy()
            q["rank"] = q["composite"].where(q["eligible"]).rank(ascending=False, method="first")
            rk[d] = q
        e_ = A.tranches("h", mk, rk, v1p, rules, sleeves).equity
        vals.append({"essai": n, "rendement": A.cagr(e_, common), "depuis_2021": A.cagr(e_, "2021-01-01"),
                     "perte_max": A.perte_max(e_, common)})
    h = pd.DataFrame(vals)
    h.to_csv(A.OUT / "hasard.csv", index=False)
    q = h["rendement"].quantile([0.05, 0.25, 0.5, 0.75, 0.95])
    log.info("Hasard : %d essais en %.0fs", N_HASARD, time.time() - t0)

    L = ["# Complément : chaque piste seule sur V1+ actuelle\n",
         "Écrit après lecture des résultats de la première analyse ; ne change pas son verdict.\n",
         "| Version | Rendement/an | Écart V1+ | 2011-2020 | 2021+ | 2011-2014 | 2015-2018 | 2019-2022 | 2023+ | "
         "Volatilité | Perte max | Ventes/an | 10 000 $ | Après impôt | t contre V1+ | t contre S&P | Tranches | Site |",
         "|" + "---|" * 18]
    ref = t.loc[0, "r_totale"]
    for _, r in t.iterrows():
        L.append(f"| {r['nom']} | {A.pc(r['r_totale'])} | {A.pc(r['r_totale'] - ref, 2, True)} | " +
                 " | ".join(A.pc(r[f"r_{p}"]) for p in list(per)[1:]) +
                 f" | {A.pc(r.get('volatility'))} | {A.pc(r['max_drawdown'])} | {A.nb(r.get('ventes_par_an'), 0)} | "
                 f"{A.nb(10000 * r['valeur_finale'], 0)} | {A.pc(r.get('net_impot'))} | {A.nb(r.get('t_v1p'), 1, True)} | "
                 f"{A.nb(r.get('t_sp500'), 1, True)} | {A.nb(r.get('tranches_gagnantes'), 0)} | {A.pc(r['site'])} |")
    L += ["\n## Hasard\n", f"{N_HASARD} essais de V1+ en retirant une société sur dix au hasard : "
          f"de {A.pc(q[0.05])} à {A.pc(q[0.95])} par an dans 90 % des cas (médiane {A.pc(q[0.5])}, "
          f"moitié centrale {A.pc(q[0.25])} à {A.pc(q[0.75])}, écart-type {A.pc(h['rendement'].std(), 2)}).\n",
          "## Dettes suspectes\n",
          f"{len(det)} titres éligibles, {sum(c['mois'] for c in compte.values())} mois-titres, dont "
          f"{sum(c['deja'] for c in compte.values())} déjà repérés par la première règle."]
    (A.OUT / "complement.md").write_text("\n".join(L) + "\n", encoding="utf-8")
    (A.OUT / "verification_complement.json").write_text(json.dumps(R.clean({
        "etats": A.comparer_etats(D["states"], D["etats"]["site"]), "debut": common, "fin": fin,
        "duree": round(time.time() - t0)}), ensure_ascii=False), encoding="utf-8")
    log.info("Terminé en %.0fs", time.time() - t0)


if __name__ == "__main__":
    main()
