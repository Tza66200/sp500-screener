"""Calendrier des séances de la Bourse de New York.

Bibliothèque standard seulement : ce module sert aussi, avant toute installation, à décider si
une actualisation planifiée est utile (`python -m screener.seances`).
"""
from __future__ import annotations

import csv
import os
from datetime import date, datetime, timedelta, timezone
from pathlib import Path
from zoneinfo import ZoneInfo

NEW_YORK = ZoneInfo("America/New_York")
CLOSE = (16, 15)      # clôture à 16 h, plus un quart d'heure pour les cours définitifs


def _nth(year: int, month: int, weekday: int, n: int) -> date:
    """n-ième jour de semaine du mois (0 = lundi)."""
    first = date(year, month, 1)
    return first + timedelta(days=(weekday - first.weekday()) % 7 + 7 * (n - 1))


def _easter(year: int) -> date:
    """Dimanche de Pâques (calendrier grégorien)."""
    a, b, c = year % 19, year // 100, year % 100
    d, e = b // 4, b % 4
    g = (8 * b + 13) // 25
    h = (19 * a + b - d - g + 15) % 30
    i, k = c // 4, c % 4
    m = (32 + 2 * e + 2 * i - h - k) % 7
    n = (a + 11 * h + 22 * m) // 451
    month, day = divmod(h + m - 7 * n + 114, 31)
    return date(year, month, day + 1)


def _observed(d: date) -> date:
    """Jour férié fixe : reporté au lundi s'il tombe un dimanche, avancé au vendredi un samedi."""
    return d + timedelta(days={5: -1, 6: 1}.get(d.weekday(), 0))


def holidays(year: int) -> set[date]:
    """Jours de fermeture prévus. Les fermetures exceptionnelles (deuil national, ouragan) n'y
    figurent pas."""
    last_may = date(year, 5, 31)
    out = {
        _nth(year, 1, 0, 3),                                     # Martin Luther King
        _nth(year, 2, 0, 3),                                     # Presidents' Day
        _easter(year) - timedelta(days=2),                       # Vendredi saint
        last_may - timedelta(days=last_may.weekday()),           # Memorial Day
        _observed(date(year, 7, 4)),                             # fête nationale
        _nth(year, 9, 0, 1),                                     # Labor Day
        _nth(year, 11, 3, 4),                                    # Thanksgiving
        _observed(date(year, 12, 25)),                           # Noël
    }
    if date(year, 1, 1).weekday() != 5:      # un 1er janvier tombant un samedi n'est pas avancé
        out.add(_observed(date(year, 1, 1)))
    if year >= 2022:
        out.add(_observed(date(year, 6, 19)))                    # Juneteenth
    return out


def is_session(day: date) -> bool:
    return day.weekday() < 5 and day not in holidays(day.year)


def is_over(day: date, now: datetime) -> bool:
    """La séance de ce jour est-elle terminée ?"""
    ny = now.astimezone(NEW_YORK)
    return day < ny.date() or (day == ny.date() and (ny.hour, ny.minute) >= CLOSE)


def last_session(now: datetime) -> date:
    """Dernière séance terminée."""
    day = now.astimezone(NEW_YORK).date()
    while not (is_session(day) and is_over(day, now)):
        day -= timedelta(days=1)
    return day


def ranked(day: date, history: Path) -> int:
    """Nombre de titres classés dans le classement archivé de ce jour (0 s'il n'existe pas)."""
    path = history / "rankings" / f"{day}.csv"
    if not path.exists():
        return 0
    with path.open(encoding="utf-8", newline="") as f:
        return sum(any(v for k, v in row.items() if k and k.startswith("rank"))
                   for row in csv.DictReader(f))


def main() -> None:
    history = Path(os.environ.get("SCREENER_HISTORY_DIR",
                                  Path(__file__).resolve().parent.parent / "history"))
    day = last_session(datetime.now(timezone.utc))
    n = ranked(day, history)
    print(f"seance={day}")
    print(f"a_jour={'oui' if n else 'non'}")


if __name__ == "__main__":
    main()
