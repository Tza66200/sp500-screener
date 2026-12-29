"""Calendrier des séances et garde-fous sur les cours (incidents du 10/11 au 29/12/2026)."""
from datetime import date, datetime, timezone

import numpy as np
import pandas as pd
import pytest

from screener import pipeline as PL
from screener import prices as P
from screener import seances as SE

BENCH = ["RSP", "^SP500TR", "^IRX"]


def utc(*a):
    return datetime(*a, tzinfo=timezone.utc)


@pytest.mark.parametrize("year,expected", [
    (2021, ["01-01", "01-18", "02-15", "04-02", "05-31", "07-05", "09-06", "11-25", "12-24"]),
    (2024, ["01-01", "01-15", "02-19", "03-29", "05-27", "06-19", "07-04", "09-02", "11-28",
            "12-25"]),
    (2026, ["01-01", "01-19", "02-16", "04-03", "05-25", "06-19", "07-03", "09-07", "11-26",
            "12-25"]),
    (2027, ["01-01", "01-18", "02-15", "03-26", "05-31", "06-18", "07-05", "09-06", "11-25",
            "12-24"]),
    (2028, ["01-17", "02-21", "04-14", "05-29", "06-19", "07-04", "09-04", "11-23", "12-25"]),
])
def test_holidays(year, expected):
    assert sorted(d.strftime("%m-%d") for d in SE.holidays(year)) == expected


def test_last_session():
    assert SE.last_session(utc(2026, 12, 29, 15, 46)) == date(2026, 12, 28)   # Bourse ouverte
    assert SE.last_session(utc(2026, 12, 29, 21, 10)) == date(2026, 12, 28)   # 16 h 10
    assert SE.last_session(utc(2026, 12, 29, 21, 16)) == date(2026, 12, 29)   # 16 h 16
    assert SE.last_session(utc(2026, 12, 30, 4, 22)) == date(2026, 12, 29)    # retard de GitHub
    assert SE.last_session(utc(2026, 11, 27, 4, 31)) == date(2026, 11, 25)    # Thanksgiving
    assert SE.last_session(utc(2027, 1, 4, 5, 0)) == date(2026, 12, 31)       # jour de l'an
    assert SE.last_session(utc(2026, 7, 13, 20, 20)) == date(2026, 7, 13)     # heure d'été


def test_up_to_date_needs_ranked_names(tmp_path):
    d = tmp_path / "rankings"
    d.mkdir()
    assert SE.ranked(date(2026, 12, 24), tmp_path) == 0
    (d / "2026-12-24.csv").write_text("ticker,rank_v1,eligible_v1\nMMM,235.0,True\nAOS,,False\n")
    (d / "2026-12-28.csv").write_text("ticker,rank_v1,eligible_v1\nMMM,,False\nAOS,,False\n")
    assert SE.ranked(date(2026, 12, 24), tmp_path) == 1
    assert SE.ranked(date(2026, 12, 28), tmp_path) == 0      # classement vide : à refaire


def table(days, n=100):
    idx = pd.DatetimeIndex(days)
    names = [f"S{i:03d}" for i in range(n)]
    t = pd.DataFrame(100.0, index=idx, columns=names + BENCH)
    return names, {k: t.copy() for k in ("adj_close", "close", "volume")}


def test_closed_days_are_dropped():
    """Ligne vide du 26/11/2026 : seul l'indice y a un cours."""
    names, prices = table(pd.bdate_range("2026-11-02", "2026-12-28"))
    for t in prices.values():
        t.loc["2026-11-26", names] = np.nan
    assert PL.drop_closed_days(prices, BENCH) == [pd.Timestamp("2026-11-26")]
    assert all(pd.Timestamp("2026-11-26") not in t.index for t in prices.values())
    assert PL.drop_closed_days(prices, BENCH) == []


def test_ordinary_gaps_are_kept():
    names, prices = table(pd.bdate_range("2026-11-02", "2026-12-28"))
    for t in prices.values():
        t.loc["2026-11-20", names[:30]] = np.nan            # quelques titres sans cours
        t.loc["2026-12-10":, names[:10]] = np.nan           # titres retirés de la cote
        t.loc["2026-12-28", names] = np.nan                 # dernière ligne : autre règle
    assert PL.drop_closed_days(prices, BENCH) == []
    assert PL.drop_incomplete_sessions(prices, names) == [pd.Timestamp("2026-12-28")]


def test_open_session_is_dropped():
    days = pd.bdate_range("2026-12-01", "2026-12-15")
    _, prices = table(days)
    assert PL.drop_open_session(prices, utc(2026, 12, 15, 16, 13)) == [pd.Timestamp("2026-12-15")]
    assert all(t.index[-1] == pd.Timestamp("2026-12-14") for t in prices.values())
    _, prices = table(days)
    assert PL.drop_open_session(prices, utc(2026, 12, 15, 21, 30)) == []
    assert len(prices["close"]) == len(days)


def test_abnormal_ranking_is_refused():
    settings = {"default_model": "v3", "universe": {"excluded_sectors": ["Financials"]},
                "data": {"min_ranked_share": 0.7}}

    def live(ranked, n=100):
        return pd.DataFrame({
            "sector": ["Financials"] * 20 + ["Energy"] * n,
            "eligible_v3": [False] * 20 + [i < ranked for i in range(n)],
            "reasons_v3": [["sector"]] * 20 + [[] if i < ranked else ["prices"] for i in range(n)],
        })

    PL.check_ranking(live(92), settings)
    for ranked in (0, 49):                                   # 29/12 et 11/11/2026
        with pytest.raises(RuntimeError, match=f"{ranked} titres classés sur 100"):
            PL.check_ranking(live(ranked), settings)


def test_empty_day_is_not_carried_over(tmp_path, monkeypatch):
    """La série gardée d'un titre retiré de la cote ne ramène pas les jours vides."""
    monkeypatch.setattr(P, "PRICE_DIR", tmp_path)
    days = [d for d in pd.bdate_range("2026-11-16", "2026-12-04") if d != pd.Timestamp("2026-11-26")]
    ghost = pd.Timestamp("2026-11-26")

    def night(names, until, failed, empty=()):
        t = pd.DataFrame(100.0, index=[d for d in days if d <= until], columns=names)
        for d in empty:
            t.loc[d] = np.nan
        tabs = {k: t.sort_index().copy() for k in ("adj_close", "close", "volume")}
        splits = pd.DataFrame(columns=["date", "ticker", "ratio"])
        monkeypatch.setattr(P, "download_all", lambda *a: (tabs, splits, failed))
        P.update_prices(["A", "B", "AES"], "2009-06-01", 40, 0)
        return P.load_prices()["close"]

    assert ghost in night(["A", "B", "AES"], ghost, [], empty=[ghost]).index
    t = night(["A", "B"], pd.Timestamp("2026-12-04"), ["AES"])
    assert ghost not in t.index and len(t) == len(days)
    assert t["AES"].last_valid_index() == pd.Timestamp("2026-11-25")
