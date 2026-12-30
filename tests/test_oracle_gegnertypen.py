"""Orakel 1: die vorgerechneten Werte durch Aufzählung aller Antwortprofile (je Sorte eine Linie oder Verzicht), je Profil ein lineares Programm in einer ANDEREN Form als die Demo:
zusätzliche Variable v je Sorte (bester Nutzen), v >= Nutzen jeder Linie und >= 0, Nutzen der gewählten Linie >= v. Kein ganzzahliges Programm. Orakel 2 (Brüche) steht in test_oracle_brueche.py."""

import itertools

import numpy as np
import pytest
from scipy.optimize import linprog

import gtp_constants as C
import gtp_experiments as X
import gtp_game as G

S_, H_ = 10.0, 0.5


def _aufzaehlen(gewinne, p, pflicht=None):
    n, K = len(gewinne[0]), len(gewinne)
    best = -np.inf
    for profil in itertools.product(list(range(n)) + [None], repeat=K):
        nvar = n + K                                    # c_1..c_n, v_1..v_K
        A, b = [[1.0] * n + [0.0] * K], [1.0]
        ziel, konst = np.zeros(nvar), 0.0
        for j, (g, pj, t) in enumerate(zip(gewinne, p, profil)):
            for u in range(n):                          # v_j >= g_u - (g_u + s) c_u
                z = [0.0] * nvar
                z[u] = -(g[u] + S_)
                z[n + j] = -1.0
                A.append(z)
                b.append(-g[u])
            z = [0.0] * nvar
            if t is None:                               # v_j <= 0 (Verzicht ist beste Antwort)
                z[n + j] = 1.0
                A.append(z)
                b.append(0.0)
            else:                                       # g_t - (g_t + s) c_t >= v_j
                z[t] = g[t] + S_
                z[n + j] = 1.0
                A.append(z)
                b.append(g[t])
                ziel[t] += pj * (S_ + (1 + H_) * g[t])
                konst += -pj * (1 + H_) * g[t]
            if pflicht is not None and pflicht[0] == j:
                if t is None:
                    if pflicht[1] > 1e-7:
                        break
                else:
                    z = [0.0] * nvar
                    z[t] = -(S_ + (1 + H_) * g[t])
                    A.append(z)
                    b.append(-(1 + H_) * g[t] - pflicht[1] + 1e-7)
        else:
            res = linprog(-ziel, A_ub=A, b_ub=b, bounds=[(0, 1)] * n + [(0, None)] * K, method="highs")
            if res.status == 0:
                best = max(best, float(-res.fun + konst))
    return best


def test_oracle_on_the_mini_instance_by_hand(mini):
    assert _aufzaehlen(mini, [0.5, 0.5]) == pytest.approx(-20 / 3, abs=1e-9)
    assert _aufzaehlen(mini, [0.8, 0.2]) == pytest.approx(-3.0, abs=1e-9)


@pytest.mark.parametrize("anteil,delta", [(15, 0.3), (25, 0.6), (35, 0.8), (45, 0.9), (20, 0.0)])
def test_example_cells_by_enumeration(daten, anteil, delta):
    gewinne = G.sorten_beispiel(delta)
    p = [1 - anteil / 100, anteil / 100]
    z = daten[X.schluessel(anteil, delta)]
    assert _aufzaehlen(gewinne, p) == pytest.approx(z["gemeinsam"]["wert"], abs=1e-6)
    einzel = max(_aufzaehlen(gewinne, p, pflicht=(j, _aufzaehlen([g], [1.0]))) for j, g in enumerate(gewinne))
    assert einzel == pytest.approx(z["einzel"]["wert"], abs=1e-6)


@pytest.mark.parametrize("K,delta,faelle_nr", [(2, 0.25, range(3)), (2, 1.0, range(3)), (2, 0.5, range(97, 100)), (3, 1.0, range(1))])
def test_random_cases_by_enumeration(faelle, K, delta, faelle_nr):
    zelle = faelle[X.schluessel_faelle(K, delta)]
    for i in faelle_nr:
        gewinne, p = G.fall(K, delta, i)
        assert _aufzaehlen(gewinne, p) == pytest.approx(zelle["gemeinsam"][i], abs=1e-6), i
        einzel = max(_aufzaehlen(gewinne, p, pflicht=(j, _aufzaehlen([g], [1.0]))) for j, g in enumerate(gewinne))
        assert einzel == pytest.approx(zelle["einzel"][i], abs=1e-5), i


def test_random_plans_never_beat_the_joint_plan(daten):
    """Zufällige Pläne, nach Definition bewertet: keiner darf über dem gespeicherten gemeinsamen Plan liegen."""
    rng = G.strom("test", "plaene")
    gewinne, p = G.sorten_beispiel(1.0), [0.7, 0.3]
    wert = daten[X.schluessel(30, 1.0)]["gemeinsam"]["wert"]
    for _ in range(2000):
        e = np.array([-np.log(1 - rng.random()) for _ in range(5)])
        assert G.mischwert(gewinne, p, e / e.sum()) <= wert + 1e-6
