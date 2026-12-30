"""Das Spiel: fünf Linien, ein Kontrollteam, mehrere Sorten von Gegnern (nur numpy und Standardbibliothek).

Der Betreiber legt Kontrollwahrscheinlichkeiten c_t fest (Summe höchstens 1). Jede Sorte hat je Linie einen eigenen Gewinn g_t. Ein Gegner kennt c, nicht die heutige
Ziehung, und wählt die Linie mit dem größten Nutzen g_t (1 - c_t) - Strafe c_t oder verzichtet (Nutzen 0). Der Betreiber erhält Strafe c_t - (1 + Folgeschaden) g_t (1 - c_t).
Bei Gleichstand (Abstand höchstens TOL) wählt der Gegner zugunsten des Betreibers."""

from __future__ import annotations

import hashlib

import numpy as np

import gtp_constants as C
from gtp_rng import SplitMix64, exact_log

VERZICHT = -1


def nutzen_gegner(g, c) -> np.ndarray:
    """Nutzen des Gegners je Linie (Euro)."""
    g, c = np.asarray(g, float), np.asarray(c, float)
    return g * (1.0 - c) - C.STRAFE * c


def wert_betreiber(g, c) -> np.ndarray:
    """Ergebnis des Betreibers je Linie, die der Gegner wählt (Euro)."""
    g, c = np.asarray(g, float), np.asarray(c, float)
    return C.STRAFE * c - (1.0 + C.FOLGESCHADEN) * g * (1.0 - c)


def antworten(g, c) -> list[tuple[float, int]]:
    """Alle besten Antworten einer Sorte als (Wert für den Betreiber, Linie oder VERZICHT)."""
    ug, ub = nutzen_gegner(g, c), wert_betreiber(g, c)
    bestes = max(float(ug.max()), 0.0)
    liste = [(float(ub[t]), t) for t in range(len(ug)) if ug[t] >= bestes - C.TOL]
    if 0.0 >= bestes - C.TOL:
        liste.append((0.0, VERZICHT))
    return liste


def bewerten(g, c, zu_gunsten: bool = True) -> tuple[float, int]:
    """(Wert für den Betreiber, gewählte Linie) gegen eine Sorte; bei Gleichstand zugunsten (Standard) oder zu Ungunsten des Betreibers.
    Unter mehreren gleich guten Antworten mit demselben Wert gewinnt der Verzicht, sonst die erste Linie."""
    liste = antworten(g, c)
    ziel = max(v for v, _ in liste) if zu_gunsten else min(v for v, _ in liste)
    gleich = [t for v, t in liste if abs(v - ziel) <= C.TOL]
    return ziel, (VERZICHT if VERZICHT in gleich else min(gleich))


def mischwert(gewinne, p, c) -> float:
    """Mittlerer Wert eines Plans über die Sorten mit den Anteilen p."""
    return float(sum(pi * bewerten(g, c)[0] for g, pi in zip(gewinne, p)))


def sorten_beispiel(delta: float) -> list[np.ndarray]:
    """Die zwei Sorten des Beispiels: Sorte 1 hat die Gewinne GEWINN, Sorte 2 die Mischung aus diesen und ihrer umgekehrten Reihenfolge."""
    g = np.array(C.GEWINN, float)
    return [g.copy(), (1.0 - delta) * g + delta * g[::-1]]


def hoechster_gewinn(gewinne) -> np.ndarray:
    """Je Linie der größte Gewinn über alle Sorten (die zweite einfache Regel plant damit wie mit einer Sorte)."""
    return np.max(np.array(gewinne, float), axis=0)


# --- Zufallsfälle -----------------------------------------------------------------------------------------------------------------------------
def strom(*teile) -> SplitMix64:
    """Eigener Zufallsstrom je Bezeichnung: die ersten 8 Bytes des SHA-256 als Startwert."""
    text = "|".join(str(t) for t in teile)
    return SplitMix64(int.from_bytes(hashlib.sha256(text.encode("utf-8")).digest()[:8], "little"))


def gewinne_zufall(rng: SplitMix64, n: int) -> np.ndarray:
    return np.array([C.GEWINN_MIN + (C.GEWINN_MAX - C.GEWINN_MIN) * rng.random() for _ in range(n)])


def sorten_zufall(rng: SplitMix64, n: int, K: int, delta: float):
    """Gewinn je Linie und Sorte = (1 - delta) Grundgewinn + delta eigene Ziehung; Anteile gleichverteilt auf allen möglichen Aufteilungen."""
    basis = gewinne_zufall(rng, n)
    gewinne = [(1.0 - delta) * basis + delta * gewinne_zufall(rng, n) for _ in range(K)]
    w = np.array([-exact_log(1.0 - rng.random()) for _ in range(K)])
    return gewinne, w / w.sum()


def fall(K: int, delta: float, i: int):
    """Zufallsfall i der zweiten Ansicht (fest durch seine Bezeichnung)."""
    return sorten_zufall(strom(*C.STROM_NAME, K, delta, i), len(C.GEWINN), K, delta)
