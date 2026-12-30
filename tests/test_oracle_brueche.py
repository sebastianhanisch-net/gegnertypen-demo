"""Orakel 2: die drei Presets in exakten Brüchen mit einem eigenen Simplex (tests/exact_lp.py): keine Gleitkommazahlen, kein Löser, Aufzählung aller Antwortprofile."""

import itertools
from fractions import Fraction as Fr

import pytest

import gtp_constants as C
import gtp_experiments as X
import gtp_game as G
from exact_lp import lp_max_exact


def _brueche(gewinne, p, pflicht=None):
    """Dieselbe Aufzählung in exakten Brüchen (gewinne und p als Fraction). pflicht=(Sorte, Wert als Fraction)."""
    n, K = len(gewinne[0]), len(gewinne)
    s, h = Fr(10), Fr(1, 2)
    best = None
    for profil in itertools.product(list(range(n)) + [None], repeat=K):
        A, b = [[Fr(1)] * n], [Fr(1)]
        for t in range(n):
            z = [Fr(0)] * n
            z[t] = Fr(1)
            A.append(z)
            b.append(Fr(1))
        ziel, konst = [Fr(0)] * n, Fr(0)
        moeglich = True
        for j, (g, pj, t) in enumerate(zip(gewinne, p, profil)):
            for u in range(n):
                if u == t:
                    continue
                z = [Fr(0)] * n                         # Nutzen(u) - Nutzen(t) <= 0
                z[u] -= g[u] + s
                if t is not None:
                    z[t] += g[t] + s
                A.append(z)
                b.append((g[t] if t is not None else Fr(0)) - g[u])
            if t is not None:
                z = [Fr(0)] * n
                z[t] = g[t] + s
                A.append(z)
                b.append(g[t])
                ziel[t] += pj * (s + (1 + h) * g[t])
                konst += -pj * (1 + h) * g[t]
            if pflicht is not None and pflicht[0] == j:
                if t is None:
                    moeglich = moeglich and pflicht[1] <= 0
                else:
                    z = [Fr(0)] * n
                    z[t] = -(s + (1 + h) * g[t])
                    A.append(z)
                    b.append(-(1 + h) * g[t] - pflicht[1])
        if not moeglich:
            continue
        res = lp_max_exact(ziel, A, b, [], [])
        if res is not None and (best is None or res[0] + konst > best):
            best = res[0] + konst
    return best


def _sorten():
    g1 = [Fr(int(x)) for x in C.GEWINN]
    return [g1, g1[::-1]]


def test_hand_values_in_fractions(mini):
    gewinne = [[Fr(int(x)) for x in g] for g in mini]
    assert _brueche(gewinne, [Fr(1, 2), Fr(1, 2)]) == Fr(-20, 3)
    assert _brueche(gewinne, [Fr(4, 5), Fr(1, 5)]) == Fr(-3)


@pytest.mark.parametrize("anteil", [10, 50])
def test_the_joint_plan_of_each_preset(daten, anteil):
    p = [Fr(100 - anteil, 100), Fr(anteil, 100)]
    assert float(_brueche(_sorten(), p)) == pytest.approx(daten[X.schluessel(anteil, 1.0)]["gemeinsam"]["wert"], abs=1e-6)


def test_all_three_plans_of_the_default_preset(daten):
    gewinne, p = _sorten(), [Fr(7, 10), Fr(3, 10)]
    z = daten[X.schluessel(30, 1.0)]
    assert float(_brueche(gewinne, p)) == pytest.approx(z["gemeinsam"]["wert"], abs=1e-6)
    einzel = [float(_brueche(gewinne, p, pflicht=(j, _brueche([g], [Fr(1)])))) for j, g in enumerate(gewinne)]
    assert max(einzel) == pytest.approx(z["einzel"]["wert"], abs=1e-6)
    # höchster Gewinn: der gespeicherte Plan ist für die Sorte mit den größten Gewinnen optimal, und sein Wert auf der Mischung ist der gespeicherte
    hoch = [max(a, b) for a, b in zip(*gewinne)]
    optimum = float(_brueche([hoch], [Fr(1)]))
    assert G.bewerten([float(x) for x in hoch], z["hoch"]["c"])[0] == pytest.approx(optimum, abs=1e-6)
    assert G.mischwert([[float(x) for x in g] for g in gewinne], [float(x) for x in p], z["hoch"]["c"]) == pytest.approx(z["hoch"]["wert"], abs=1e-6)
