"""Point d'entrée : collecte, calculs, backtest, rapports.

    python -m screener.pipeline run              # tout (téléchargements compris)
    python -m screener.pipeline run --offline    # recalcul à partir des données en cache
"""
from __future__ import annotations

import argparse
import json
import logging
import time
from datetime import datetime, timezone

import numpy as np
import pandas as pd
from pandas.tseries.offsets import BDay

from . import audit as A
from . import backtest as B
from . import config as C
from . import features as FT
from . import fundamentals as FD
from . import ic as IC
from . import prices as P
from . import report as R
from . import scoring as S
from . import seances as SE
from . import sec as SEC
from . import universe as U
from .portfolio import next_review, review_dates, review_decision

log = logging.getLogger("screener")


# ----------------------------------------------------------------------------
# Étape 1 : données
# ----------------------------------------------------------------------------

def collect(settings: dict, concepts: dict, offline: bool) -> dict:
    status: dict = {"warnings": []}
    data_cfg = settings["data"]
    if offline:
        current, history = U.load_universe()
        info = pd.read_parquet(C.DATA_DIR / "ticker_info.parquet").set_index("ticker")
        status.update(json.loads((C.DATA_DIR / "collect_status.json").read_text()))
        return {"current": current, "history": history, "info": info, "status": status}

    t0 = time.time()
    current = U.fetch_current_constituents()
    history = U.fetch_membership_history()
    U.save_universe(current, history)
    status["constituents_source"] = current["source"].iloc[0]
    status["history_last_date"] = str(history["date"].iloc[-1].date())
    log.info("Univers : %d membres actuels, historique jusqu'au %s",
             len(current), status["history_last_date"])

    first_needed = (pd.Timestamp(settings["backtest"]["start"]) - pd.Timedelta(days=400))
    tickers = U.all_members_since(history, current, str(first_needed.date()))
    secmap = U.fetch_sec_ticker_map().set_index("ticker")
    cur = current.set_index("ticker")
    info = pd.DataFrame(index=pd.Index(tickers, name="ticker"))
    info["name"] = cur["name"].reindex(tickers)
    info["sector"] = cur["sector"].reindex(tickers)
    info["sub_industry"] = cur["sub_industry"].reindex(tickers)
    info["cik"] = cur["cik"].reindex(tickers).astype("Float64")
    missing = info["cik"].isna()
    info.loc[missing, "cik"] = secmap["cik"].reindex(info.index[missing]).astype("Float64")
    info.loc[info["name"].isna(), "name"] = secmap["title"].reindex(info.index[info["name"].isna()])
    info["current_member"] = info.index.isin(cur.index)

    # Cours
    bench = list(settings["backtest"]["benchmarks"].values()) + [settings["backtest"]["risk_free"]]
    pstat = P.update_prices(tickers + bench, data_cfg["history_start"], data_cfg["price_chunk"],
                            data_cfg["price_pause_seconds"])
    status["prices"] = pstat
    log.info("Cours : %d/%d titres, dernière séance %s", pstat["downloaded"], pstat["requested"],
             pstat["last_date"])
    for b in bench:
        if b in pstat["failed"]:
            status["warnings"].append(f"Indice de référence indisponible : {b}")

    # SEC (avec les anciens CIK des sociétés passées sous une nouvelle entité déclarante)
    preds = C.predecessors()
    own = {int(c) for c in info["cik"].dropna()}
    ciks = sorted(own | {p for c in own for p in preds.get(c, [])})
    sstat = SEC.refresh(ciks, concepts, per_second=data_cfg["sec_requests_per_second"])
    status["sec"] = {k: (v if not isinstance(v, list) else len(v)) for k, v in sstat.items()}
    status["sec"]["errors_sample"] = sstat["errors"][:10]
    status["sec_refreshed_at"] = datetime.now(timezone.utc).isoformat(timespec="seconds")
    log.info("SEC : %d dépôts lus, %d jeux de faits mis à jour, %d erreurs",
             sstat["submissions_ok"], sstat["facts_updated"], len(sstat["errors"]))

    # Anciens membres : le CIK trouvé via la table actuelle de la SEC peut appartenir à une
    # autre société qui a repris le symbole. On ne le garde que si la société déposait déjà
    # des comptes avant la sortie de l'indice.
    exits = exit_dates(history)
    reassigned = []
    for t in info.index[~info["current_member"] & info["cik"].notna()]:
        facts = SEC.load_facts(int(info.at[t, "cik"]))
        ex = exits.get(t)
        if ex is None:
            continue
        if facts is None or facts.empty or facts["filed"].min() > ex:
            info.at[t, "cik"] = pd.NA
            reassigned.append(t)
    status["sec_cik_rejected"] = reassigned
    if reassigned:
        log.info("CIK écartés (symbole repris par une autre société) : %s", ", ".join(reassigned))

    # Secteur des anciens membres : code SIC
    comp = SEC.load_companies().set_index("cik")
    no_sector = info["sector"].isna() & info["cik"].notna()
    sic = info.loc[no_sector, "cik"].map(lambda c: comp["sic"].get(int(c)) if int(c) in comp.index
                                         else None)
    info.loc[no_sector, "sector"] = sic.map(U.sic_to_sector)
    info["sector_source"] = np.where(info["current_member"], "GICS", "SIC (approximation)")

    info.reset_index().to_parquet(C.DATA_DIR / "ticker_info.parquet", index=False)
    status["collect_seconds"] = round(time.time() - t0)
    (C.DATA_DIR / "collect_status.json").write_text(json.dumps(status, default=str))
    return {"current": current, "history": history, "info": info, "status": status}


STATES_VERSION = "4"   # à incrémenter quand le calcul des fondamentaux change


def fact_sources(cik: int, preds: dict) -> list[int]:
    """CIK dont les comptes forment l'historique d'une société : anciens CIK puis le sien."""
    return [*preds.get(int(cik), []), int(cik)]


def merged_facts(cik: int, preds: dict) -> pd.DataFrame | None:
    """Faits XBRL de la société et de ses prédécesseurs. Pour une même période, la première
    valeur publiée (celle de l'ancienne entité) l'emporte, comme partout ailleurs."""
    frames = [f for f in (SEC.load_facts(c) for c in fact_sources(cik, preds))
              if f is not None and not f.empty]
    if not frames:
        return None
    return frames[0] if len(frames) == 1 else pd.concat(frames, ignore_index=True)


def merged_earnings_dates(cik, preds: dict) -> list[pd.Timestamp]:
    out: set = set()
    for c in fact_sources(int(cik), preds):
        out |= set(SEC.earnings_dates(c))
    return sorted(out)


def _states_one(args):
    cik, concepts, preds = args
    facts = merged_facts(cik, preds)
    if facts is None or facts.empty:
        return cik, None, None
    try:
        st = FD.company_states(facts, concepts)
    except Exception as exc:  # noqa: BLE001
        return cik, None, str(exc)
    st.insert(0, "cik", cik)
    return cik, st, None


def build_states(info: pd.DataFrame, concepts: dict) -> pd.DataFrame:
    """États fondamentaux par société, recalculés seulement si les faits SEC ont changé
    (ou si le calcul lui-même a changé). Calcul parallèle sur tous les cœurs."""
    import hashlib
    import os
    from concurrent.futures import ProcessPoolExecutor

    t0 = time.time()
    cache_dir = C.DATA_DIR / "states"
    cache_dir.mkdir(parents=True, exist_ok=True)
    index_path = cache_dir / "index.json"
    index = json.loads(index_path.read_text()) if index_path.exists() else {}
    version = STATES_VERSION + "-" + hashlib.sha1(
        json.dumps(concepts, sort_keys=True).encode()).hexdigest()[:10]
    ciks = sorted({int(c) for c in info["cik"].dropna()})
    preds = C.predecessors()
    todo, frames = [], []
    for cik in ciks:
        paths = [C.DATA_DIR / "sec" / "facts" / f"{c}.parquet" for c in fact_sources(cik, preds)]
        paths = [p for p in paths if p.exists()]
        if not paths:
            continue
        key = version + ":" + ";".join(f"{p.stem}:{p.stat().st_size}:{p.stat().st_mtime_ns}"
                                       for p in paths)
        cp = cache_dir / f"{cik}.parquet"
        if index.get(str(cik)) == key and cp.exists():
            frames.append(pd.read_parquet(cp))
        else:
            todo.append((cik, key))
    log.info("États fondamentaux : %d sociétés à recalculer, %d en cache", len(todo), len(frames))
    keys = dict(todo)
    workers = max(1, (os.cpu_count() or 2))
    with ProcessPoolExecutor(max_workers=workers) as pool:
        for cik, st, err in pool.map(_states_one, [(c, concepts, preds) for c, _ in todo],
                                     chunksize=4):
            if err:
                log.warning("États fondamentaux CIK %s : %s", cik, err)
                continue
            if st is None:
                continue
            st.to_parquet(cache_dir / f"{cik}.parquet", index=False)
            index[str(cik)] = keys[cik]
            frames.append(st)
    index_path.write_text(json.dumps(index))
    frames = [f for f in frames if len(f)]
    states = pd.concat(frames, ignore_index=True) if frames else pd.DataFrame(
        columns=["cik"] + FD.STATE_COLUMNS)
    states["usable_date"] = states["known_date"] + BDay(1)
    states.to_parquet(C.DATA_DIR / "fundamental_states.parquet", index=False)
    log.info("États fondamentaux : %d lignes pour %d sociétés (%.0fs)", len(states),
             states["cik"].nunique(), time.time() - t0)
    return states


def exit_dates(history: pd.DataFrame) -> dict[str, pd.Timestamp]:
    """Date de la dernière sortie de l'indice (première date où le titre est absent)."""
    out: dict[str, pd.Timestamp] = {}
    prev: set[str] = set()
    for d, lst in zip(history["date"], history["tickers"]):
        cur = set(lst)
        for t in prev - cur:
            out[t] = d
        prev = cur
    for t in prev:
        out.pop(t, None)                # toujours membre
    return out


def drop_reused_tickers(info: pd.DataFrame, prices: dict, history: pd.DataFrame) -> list[str]:
    """Anciens symboles réattribués à une autre société : la série Yahoo commence après la
    sortie de l'indice. On les retire pour ne pas mélanger deux entreprises."""
    last_member = exit_dates(history)
    adj = prices["adj_close"]
    dropped = []
    for t in info.index[~info["current_member"]]:
        if t not in adj.columns or t not in last_member:
            continue
        first_valid = adj[t].first_valid_index()
        if first_valid is not None and first_valid > last_member[t]:
            dropped.append(t)
    for name in ("adj_close", "close", "volume"):
        prices[name] = prices[name].drop(columns=[c for c in dropped if c in prices[name]])
    return dropped


def _drop_days(prices: dict, days: list[pd.Timestamp]) -> None:
    for name in ("adj_close", "close", "volume"):
        prices[name] = prices[name].drop(index=[d for d in days if d in prices[name].index])


def drop_open_session(prices: dict, now: datetime | None = None) -> list[pd.Timestamp]:
    """Retire la séance en cours : tant que la Bourse n'a pas fermé, Yahoo donne le dernier
    cours échangé, pas une clôture. GitHub lance parfois l'actualisation du soir avec plus de
    dix heures de retard : les 2 et 15/12/2026, elle est tombée en pleine séance suivante."""
    now = now or datetime.now(timezone.utc)
    days = [d for d in prices["close"].index[-5:] if not SE.is_over(d.date(), now)]
    _drop_days(prices, days)
    return days


def drop_closed_days(prices: dict, benchmarks: list[str]) -> list[pd.Timestamp]:
    """Retire les jours sans Bourse restés au milieu des tables : moins de la moitié des titres
    cotés autour de cette date y ont un cours. La dernière ligne relève de
    drop_incomplete_sessions.

    Yahoo a renvoyé une ligne vide pour le 26/11/2026 (Thanksgiving), restée dans les tables.
    Le 28/12/2026, elle se trouvait exactement 21 séances en arrière, là où le momentum lit son
    cours de référence : aucun titre n'avait plus de momentum, 0 titre classé, et toutes les
    lignes des quatre portefeuilles étaient données à vendre."""
    counts = prices["close"].drop(columns=benchmarks, errors="ignore").notna().sum(axis=1)
    usual = counts.rolling(11, center=True, min_periods=1).median()
    days = [d for d in counts.index[counts < 0.5 * usual] if d != counts.index[-1]]
    _drop_days(prices, days)
    return days


SESSION_MIN_SHARE = 0.98     # part des membres cotés d'habitude qui doivent l'être à la séance


def drop_incomplete_sessions(prices: dict, members: list[str],
                             min_share: float = SESSION_MIN_SHARE) -> list[pd.Timestamp]:
    """Retire les dernières séances où il manque le cours de plus de 2 % des membres actuels
    cotés d'habitude (médiane des cinq séances précédentes).

    À 20 h à New York, Yahoo cesse un moment de renvoyer les cours de la séance du jour pour
    les actions. Le 10/11/2026 à 1 h 19 UTC, la séance du 9 n'en avait que pour l'indice : tous
    les titres étaient exclus du classement du jour (« historique de cours insuffisant ») et
    toutes les lignes du portefeuille données à vendre. Le 11/11/2026 à 1 h 00 UTC, la coupure
    est tombée pendant le téléchargement : cours présents de A à K, absents ensuite, et 193
    titres classés au lieu de 365. Un classement sur une séance incomplète est faux : il
    s'arrête à la dernière séance complète."""
    cols = [t for t in members if t in prices["close"].columns]
    dropped: list[pd.Timestamp] = []
    while cols and len(prices["close"]) > 1:
        counts = prices["close"][cols].iloc[-6:].notna().sum(axis=1)
        usual = float(counts.iloc[:-1].median())
        if not usual > 0 or counts.iloc[-1] >= min_share * usual:
            break
        last = prices["close"].index[-1]
        dropped.append(last)
        for name in ("adj_close", "close", "volume"):
            tab = prices[name]
            prices[name] = tab.iloc[:-1] if tab.index[-1] == last else tab[tab.index < last]
    return dropped


def check_ranking(live: pd.DataFrame, settings: dict) -> None:
    """Refuse un classement manifestement faux : trop peu de titres classés parmi les membres
    des secteurs suivis. Le calcul échoue alors sans rien publier : le site garde ses derniers
    résultats et GitHub signale l'échec, au lieu d'afficher « tout à vendre »."""
    pool = live[~live["sector"].isin(settings["universe"]["excluded_sectors"])]
    n = int(pool[f"eligible_{settings['default_model']}"].sum())
    share = settings["data"].get("min_ranked_share", 0.0)
    if n < share * len(pool):
        top = pd.Series([r for x in pool[f"reasons_{settings['default_model']}"] for r in x])
        why = ", ".join(f"{k} ({v})" for k, v in top.value_counts().head(3).items())
        raise RuntimeError(
            f"Classement anormal, publication refusée : {n} titres classés sur {len(pool)} "
            f"(minimum {share:.0%}). Motifs d'exclusion les plus fréquents : {why}")


# ----------------------------------------------------------------------------
# Étape 2 : scores
# ----------------------------------------------------------------------------

def vetoes_at(vetoes: list[dict], when: pd.Timestamp) -> dict:
    out = {}
    for v in vetoes:
        start = pd.Timestamp(v.get("date", "1900-01-01"))
        until = pd.Timestamp(v["until"]) if v.get("until") else pd.Timestamp("2200-01-01")
        if start <= when <= until:
            out[U.norm_ticker(v["ticker"])] = v.get("reason", "")
    return out


def panel_frame(ctx: FT.Context, when: pd.Timestamp, settings: dict, vetoes: list[dict]
                ) -> pd.DataFrame:
    feats = FT.compute(ctx, when, live=False)
    scored = S.score(feats, settings)
    filt = S.apply_filters(scored, settings, vetoes=vetoes_at(vetoes, when))
    comps = [f"composite_{m}" for m in settings["models"]]
    out = filt[["sector", *C.FACTORS, *comps, "above_sma200"]].copy()
    out["scorable"] = scored["reasons"].map(len) == 0
    out["eligible_base"] = filt["eligible_base"]
    return out


def build_panel(ctx: FT.Context, dates: list[pd.Timestamp], settings: dict, vetoes: list[dict]
                ) -> dict:
    t0 = time.time()
    panel = {}
    for k, d in enumerate(dates):
        panel[d] = panel_frame(ctx, d, settings, vetoes)
        if k % 50 == 0:
            log.info("Scores historiques : %d/%d (%s)", k + 1, len(dates), d.date())
    log.info("Scores historiques calculés pour %d dates (%.0fs)", len(dates), time.time() - t0)
    return panel


def month_ends(cal: pd.DatetimeIndex, start: pd.Timestamp) -> list[pd.Timestamp]:
    s = pd.Series(cal, index=cal)
    s = s[s >= start]
    return list(s.groupby([s.index.year, s.index.month]).max())


def merger_flags(info: pd.DataFrame, when: pd.Timestamp, settings: dict) -> dict:
    forms = settings["data"]["merger_forms"]
    since = when - pd.Timedelta(days=settings["data"]["merger_lookback_days"])
    out = {}
    for t, cik in info["cik"].dropna().items():
        fl = SEC.load_filings(int(cik))
        if fl is None or fl.empty:
            continue
        hit = fl[fl["form"].isin(forms) & (fl["filingDate"] >= since)]
        if len(hit):
            last = hit.sort_values("filingDate").iloc[-1]
            out[t] = f"{last['form']} déposé le {last['filingDate'].date()}"
    return out


def earnings_dates(cik, when: pd.Timestamp) -> tuple[str | None, str | None]:
    if cik is None or pd.isna(cik):
        return None, None
    fl = SEC.load_filings(int(cik))
    if fl is None or fl.empty:
        return None, None
    e = fl[(fl["form"] == "8-K") & fl["items"].fillna("").str.contains("2.02", regex=False)]
    dates = sorted(e["filingDate"].dropna())
    if not dates:
        return None, None
    last = dates[-1]
    cands = [d + pd.Timedelta(days=364) for d in dates
             if when < d + pd.Timedelta(days=364) <= when + pd.Timedelta(days=120)]
    nxt = min(cands) if cands else last + pd.Timedelta(days=91)
    return str(last.date()), str(nxt.date())


# ----------------------------------------------------------------------------
# Programme principal
# ----------------------------------------------------------------------------

def run(offline: bool = False) -> None:
    C.ensure_dirs()
    settings, protocol, concepts = C.settings(), C.protocol(), C.concepts()
    vetoes = C.vetoes()
    data = collect(settings, concepts, offline)
    info, current, history, status = data["info"], data["current"], data["history"], data["status"]

    states = build_states(info, concepts)
    prices = P.load_prices()
    dropped = drop_reused_tickers(info, prices, history)
    if dropped:
        log.info("Symboles réattribués écartés : %s", ", ".join(dropped))
    bt = settings["backtest"]
    unfinished = drop_open_session(prices)
    if unfinished:
        log.info("Séance en cours ignorée : %s", ", ".join(str(d.date()) for d in unfinished))
    closed = drop_closed_days(prices, [*bt["benchmarks"].values(), bt["risk_free"]])
    if closed:
        log.info("Jours sans Bourse retirés des cours : %s",
                 ", ".join(str(d.date()) for d in closed))
    # Un jour férié n'est pas une séance incomplète : il est retiré sans alerte
    incomplete = [d for d in drop_incomplete_sessions(prices, current["ticker"].tolist())
                  if SE.is_session(d.date())]
    if incomplete:
        note = "Cours du {} incomplets chez Yahoo : classement arrêté au {}".format(
            ", ".join(d.strftime("%d/%m/%Y") for d in sorted(incomplete)),
            prices["close"].index[-1].strftime("%d/%m/%Y"))
        status["warnings"] = [*status.get("warnings", []), note]
        log.warning(note)

    preds = C.predecessors()
    earn = {float(c): merged_earnings_dates(c, preds) for c in info["cik"].dropna().unique()}
    log.info("Communiqués de résultats : %d dates pour %d sociétés",
             sum(len(v) for v in earn.values()), sum(1 for v in earn.values() if v))
    ctx = FT.Context(prices=prices, states=states, info=info, history=history, current=current,
                     excluded_sectors=settings["universe"]["excluded_sectors"], earnings=earn,
                     market=settings["backtest"]["benchmarks"]["equal_weight"])
    cal = ctx.calendar
    today = cal[-1]

    # Classement courant (membres actuels, OPA et vetos)
    live_feats = FT.compute(ctx, today, live=True)
    live_scored = S.score(live_feats, settings)
    merger = merger_flags(info.reindex(live_scored.index), today, settings)
    live_vetoes = vetoes_at(vetoes, today)
    live = S.apply_filters(live_scored, settings, merger=merger, vetoes=live_vetoes)
    for m in settings["models"]:
        live[f"reason_text_{m}"] = [S.reason_text(r, merger, live_vetoes, t)
                                    for t, r in zip(live.index, live[f"reasons_{m}"])]
    live["reason_text"] = live[f"reason_text_{settings['default_model']}"]
    # Rapport déposé mais pas encore intégré aux données XBRL de la SEC : on le signale.
    pending = 0
    for t, c in live["cik"].items():
        if pd.isna(c) or pd.isna(live.at[t, "known_date"]):
            continue
        fl = SEC.load_filings(int(c))
        if fl is None or fl.empty:
            continue
        per = fl[fl["form"].isin(SEC.PERIODIC_FORMS)]["filingDate"].max()
        if pd.notna(per) and per > live.at[t, "known_date"] + pd.Timedelta(days=2):
            note = f"Dernier rapport pas encore intégré aux données XBRL de la SEC (déposé le {per.date()})"
            live.at[t, "flags"] = " | ".join(
                x for x in (live.at[t, "flags"], note) if isinstance(x, str) and x)
            pending += 1
    status["filings_pending_xbrl"] = pending
    ed = {t: earnings_dates(c, today) for t, c in live["cik"].items()}
    live["last_earnings"] = [ed[t][0] for t in live.index]
    live["next_earnings_est"] = [ed[t][1] for t in live.index]
    log.info("Classement du %s : %s sur %d", today.date(),
             ", ".join(f"{m} {int(live[f'eligible_{m}'].sum())} éligibles" for m in settings["models"]),
             len(live))
    check_ranking(live, settings)

    # Scores historiques
    bt_start = pd.Timestamp(settings["backtest"]["start"])
    rev_months = sorted({m for m in settings["portfolio"]["review_months"]} |
                        {m for v in protocol.get("robustness", {}).values()
                         for m in v.get("review_months", [])})
    all_reviews = review_dates(cal[:-1], rev_months, settings["portfolio"]["review_day"], bt_start)
    dates = sorted(set(month_ends(cal, bt_start)) | set(all_reviews))
    panel = build_panel(ctx, dates, settings, vetoes)

    # Première revue avec assez de titres éligibles
    min_elig = settings["backtest"]["min_eligible"]
    elig_counts = {d: int(df["eligible_base"].sum()) for d, df in panel.items()}
    valid_start = next((d for d in sorted(elig_counts) if elig_counts[d] >= min_elig), None)
    if valid_start is None:
        raise RuntimeError("Jamais assez de titres éligibles pour lancer le backtest")

    adj = prices["adj_close"].ffill()
    bench_series = {k: adj[v] for k, v in settings["backtest"]["benchmarks"].items() if v in adj}
    rf = settings["backtest"]["risk_free"]
    rf_daily = (prices["close"][rf].ffill() / 100 / 252) if rf in prices["close"] else \
        pd.Series(0.0, index=cal)

    runs: dict[str, B.Result] = {}
    groups = {"variants": protocol["variants"], "robustness": protocol.get("robustness", {})}
    models = protocol["models"]
    for model in models:
        for group, specs in groups.items():
            for name, overrides in specs.items():
                params = C.portfolio_params(settings, overrides, model)
                revs = [r for r in review_dates(cal[:-1], params["review_months"],
                                                params["review_day"], valid_start) if r in panel]
                runs[f"{model}:{name}"] = B.run(f"{model}:{name}", panel, adj, params, revs,
                                                settings["scoring"]["min_factors"])
        log.info("Backtests %s : %d revues pour la référence", model,
                 len(runs[f"{model}:reference"].reviews))

    ic_end = today if protocol["holdout"]["revealed"] else pd.Timestamp(protocol["design_period"]["end"])
    ic_panel = {d: df for d, df in panel.items() if d in set(month_ends(cal, valid_start))}
    ic_obs = IC.ic_observations(ic_panel, adj, protocol["ic_horizons_months"], ic_end,
                                columns=C.FACTORS + [f"composite_{m}" for m in models])
    success = {m: IC.success_rates(ic_panel, adj, C.model_weights(settings, m),
                                   settings["scoring"]["min_factors"],
                                   protocol["success_horizons_months"], ic_end,
                                   protocol["success_top_n"]) for m in models}

    # Portefeuille modèle courant et revue hypothétique : classement du jour, ancienneté des
    # lignes à la date de la prochaine revue (durée minimale de détention)
    nrev = next_review(today, settings["portfolio"]["review_months"],
                       settings["portfolio"]["review_day"])
    portfolios = {}
    for model in models:
        ref = runs[f"{model}:reference"]
        ref_params = C.portfolio_params(settings, protocol["variants"]["reference"], model)
        held = {t: h["bought_review"] for t, h in ref.holdings.items()}
        entries = {t: h["entry_date"] for t, h in ref.holdings.items()}
        view = live[[f"eligible_{model}", f"rank_{model}", "sector"]].rename(
            columns={f"eligible_{model}": "eligible", f"rank_{model}": "rank"})
        hypo = review_decision(view, held, ref_params, len(ref.reviews), entries, nrev)
        portfolios[model] = {"result": ref, "hypo": hypo, "params": ref_params}

    audit = A.build(info=info, prices=prices, history=history, live=live, states=states,
                    elig_counts=elig_counts, status=status, dropped=dropped,
                    start=str(valid_start.date()))
    R.dump("diagnostics.json", A.diagnostics(
        live, SEC.load_tags, set(settings["universe"]["excluded_sectors"])))
    R.write_all(settings=settings, protocol=protocol, live=live, runs=runs, groups=groups,
                bench=bench_series, rf_daily=rf_daily, ic_obs=ic_obs, success=success,
                audit=audit, status=status, portfolios=portfolios, next_review_date=nrev,
                today=today, valid_start=valid_start, prices=prices, panel_dates=len(panel))
    trades = R.export_trades(runs=runs, models=models,
                             labels={m: settings["models"][m]["label"] for m in models},
                             bench=bench_series, info=info, protocol=protocol)
    log.info("Ventes exportées : %d lignes", len(trades))
    log.info("Terminé.")


def main() -> None:
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
    logging.getLogger("yfinance").setLevel(logging.CRITICAL)
    ap = argparse.ArgumentParser()
    ap.add_argument("command", choices=["run"])
    ap.add_argument("--offline", action="store_true", help="recalcul sans téléchargement")
    args = ap.parse_args()
    run(offline=args.offline)


if __name__ == "__main__":
    main()
