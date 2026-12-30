"""Die gespeicherten Werte gehören zu Plänen, die genau auf den Gleichständen der Gegner liegen: Ein nur ungefähr optimaler Plan bricht diese Gleichstände, und die Bewertung
nach Definition liefert dann einen anderen (zu schlechten) Wert als die Optimierung.

Eigener Rechenweg für den Plan gegen EINE Sorte (Regeln „höchster Gewinn“ und gemittelte Gewinne): Niveaugleichung in Brüchen. Die Sorte erhält auf allen
kontrollierten Linien denselben Nutzen v, also c_t = max(0, (g_t - v) / (g_t + 10)); v ist das kleinste v >= 0, bei dem die Summe höchstens 1 ist. Reicht das Team
schon bei v = 0, bekommt Linie A den Rest (Gleichstandsregel). Kein Löser, keine Gleitkommazahlen."""

from fractions import Fraction as Fr

import numpy as np
import pytest

import gtp_constants as C
import gtp_experiments as X
import gtp_game as G
import gtp_solve as S

GENAU = 1e-8


def _niveau_plan(g):
    g = [Fr(float(x)) for x in g]
    voll = [x / (x + 10) for x in g]
    if sum(voll) <= 1:
        voll[0] += 1 - sum(voll)
        return voll
    ordnung = sorted(range(len(g)), key=lambda t: -g[t])
    for k in range(1, len(g) + 1):
        oben = ordnung[:k]
        v = (sum(g[t] / (g[t] + 10) for t in oben) - 1) / sum(1 / (g[t] + 10) for t in oben)
        if v <= g[oben[-1]] and (k == len(g) or v >= g[ordnung[k]]):
            return [max(Fr(0), (x - v) / (x + 10)) for x in g]
    raise AssertionError("kein Niveau gefunden")


def _wert_in_bruechen(gewinne, p, c) -> float:
    """Bewertung nach Definition in Brüchen: jede Sorte wählt unter ihren besten Antworten die für den Betreiber günstigste."""
    summe = Fr(0)
    for g, pi in zip(gewinne, p):
        g = [Fr(float(x)) for x in g]
        nutzen = [x * (1 - y) - 10 * y for x, y in zip(g, c)]
        bestes = max(max(nutzen), Fr(0))
        rest = Fr(1, 10**12)            # nur gegen die Rundung der Gewinne, weit unter der Schwelle der Demo
        werte = [10 * y - Fr(3, 2) * x * (1 - y) for x, y, u in zip(g, c, nutzen) if bestes - u <= rest]
        if bestes <= rest:
            werte.append(Fr(0))
        summe += Fr(float(pi)) * max(werte)
    return float(summe)


def _mittel(gewinne, p):
    return sum(pi * np.asarray(g, float) for g, pi in zip(gewinne, p))


def _lp_optimum(gewinne, p, pflicht=None):
    return max(S.profil_lp(gewinne, p, prof, pflicht)[0] for prof in S.profile(len(gewinne[0]), len(gewinne)))


def _fall(K, delta, haelfte, i):
    gewinne, p = G.fall(K, delta, i)
    return gewinne, (np.full(K, 1.0 / K) if haelfte else p)


def test_regression_the_highest_gain_plan_keeps_exact_ties(faelle):
    """Fall (2 Sorten, 0,25, Nr. 14): Sorte 1 ist zwischen Linie A und E genau gleichgültig. Ein um 1e-7 Euro gelockerter Plan schob sie auf E (-5,73 statt -5,37)."""
    gewinne, p = G.fall(2, 0.25, 14)
    exakt = _wert_in_bruechen(gewinne, p, _niveau_plan(G.hoechster_gewinn(gewinne)))
    assert exakt == pytest.approx(-5.366573534, abs=1e-8)
    wert, c = S.regel_hoch(gewinne, p)
    assert wert == pytest.approx(exakt, abs=GENAU)
    np.testing.assert_allclose(c, [float(x) for x in _niveau_plan(G.hoechster_gewinn(gewinne))], atol=1e-12)
    assert faelle[X.schluessel_faelle(2, 0.25)]["hoch"][14] == pytest.approx(exakt, abs=GENAU)


@pytest.mark.parametrize("K,delta,haelfte", X.faelle_zellen())
def test_one_type_plans_of_all_random_cases(faelle, K, delta, haelfte):
    """Alle Zufallsfälle: der gespeicherte Wert von „höchster Gewinn“ und „gemittelte Gewinne“ ist der exakte; der Plan bringt nach Definition den Wert der linearen Programme."""
    zelle = faelle[X.schluessel_faelle(K, delta, haelfte)]
    for i in range(C.FAELLE):
        gewinne, p = _fall(K, delta, haelfte, i)
        for feld, g in (("hoch", G.hoechster_gewinn(gewinne)), ("mittel", _mittel(gewinne, p))):
            assert zelle[feld][i] == pytest.approx(_wert_in_bruechen(gewinne, p, _niveau_plan(g)), abs=GENAU), (feld, i)
            wert, c = S.plan_eine_sorte(g)
            assert G.bewerten(g, c)[0] == pytest.approx(wert, abs=GENAU), (feld, i)
            assert wert == pytest.approx(_lp_optimum([g], [1.0]), abs=1e-6), (feld, i)


@pytest.mark.parametrize("anteil", C.ANTEILE_REIHENFOLGEN)
def test_highest_gain_plan_of_all_orderings(reihenfolgen, anteil):
    g = np.array(C.GEWINN, float)
    p = [1 - anteil / 100, anteil / 100]
    for i, perm in enumerate(reihenfolgen["reihenfolgen"]):
        gewinne = [g, g[list(perm)]]
        exakt = _wert_in_bruechen(gewinne, p, _niveau_plan(G.hoechster_gewinn(gewinne)))
        assert reihenfolgen[str(anteil)]["hoch"][i] == pytest.approx(exakt, abs=GENAU), perm


@pytest.mark.parametrize("delta", C.VERSCHIEDENHEITEN)
def test_stored_plans_give_the_value_of_the_linear_programs_in_every_cell(daten, delta):
    """Alle 99 Zellen, alle drei gespeicherten Pläne: Bewertung nach Definition = gespeicherter Wert = Optimum der linearen Programme."""
    gewinne = G.sorten_beispiel(delta)
    hoch = G.hoechster_gewinn(gewinne)
    eigen = [_lp_optimum([g], [1.0]) for g in gewinne]
    for anteil in C.ANTEILE:
        p = [1 - anteil / 100, anteil / 100]
        z = daten[X.schluessel(anteil, delta)]
        for name in ("gemeinsam", "einzel", "hoch"):
            assert G.mischwert(gewinne, p, z[name]["c"]) == pytest.approx(z[name]["wert"], abs=GENAU), (anteil, name)
        assert z["gemeinsam"]["wert"] == pytest.approx(_lp_optimum(gewinne, p), abs=1e-6), anteil
        einzel = max(_lp_optimum(gewinne, p, pflicht=(j, eigen[j])) for j in range(2))
        assert z["einzel"]["wert"] == pytest.approx(einzel, abs=1e-6), anteil
        assert G.bewerten(hoch, z["hoch"]["c"])[0] == pytest.approx(_lp_optimum([hoch], [1.0]), abs=1e-6), anteil
        np.testing.assert_allclose(z["hoch"]["c"], [float(x) for x in _niveau_plan(hoch)], atol=1e-9)
