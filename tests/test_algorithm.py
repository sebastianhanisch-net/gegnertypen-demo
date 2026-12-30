"""Kern gegen die Handrechnung der Mini-Instanz (drei Linien, zwei Sorten) und eine Gitter-Gegenprobe nach der Definition.

Handrechnung: Auf einer Linie mit Gewinn 10 bringt die Fahrt 10 - 20 x (x = Kontrollwahrscheinlichkeit dort), der Betreiber bekommt dann 25 x - 15.
* Plan für Sorte 1: a = b = 1/2. Sorte 1 verzichtet (0), Sorte 2 nimmt die unkontrollierte Linie C (-15).
* Höchster Gewinn je Linie: 10, 10, 10, also 1/3 je Linie: beide Sorten fahren, Betreiber 25/3 - 15 = -20/3, bei jedem Anteil.
* Je die Hälfte: Einzelsorten-Plan -15/2, höchster Gewinn -20/3 (optimal).
* Sorte 2 nur 1/5: Einzelsorten-Plan 0 * 4/5 - 15 / 5 = -3 (optimal), höchster Gewinn bleibt -20/3."""

from fractions import Fraction as Fr

import numpy as np
import pytest

import gtp_game as G
import gtp_solve as S

HALB = [0.5, 0.5]
FUENFTEL = [0.8, 0.2]


def test_definition_of_the_response_on_the_plan_for_sorte_1(mini):
    plan = [0.5, 0.5, 0.0]
    assert G.bewerten(mini[0], plan) == (pytest.approx(0.0), -1)      # Sorte 1 verzichtet (Gleichstand zugunsten des Betreibers)
    assert G.bewerten(mini[1], plan) == (pytest.approx(-15.0), 2)     # Sorte 2 nimmt C
    assert G.mischwert(mini, HALB, plan) == pytest.approx(-15 / 2)
    assert G.mischwert(mini, FUENFTEL, plan) == pytest.approx(-3.0)
    assert G.mischwert(mini, HALB, [0.0, 0.5, 0.5]) == pytest.approx(-15 / 2)
    assert G.mischwert(mini, HALB, [1 / 3] * 3) == pytest.approx(-20 / 3)
    assert G.mischwert(mini, FUENFTEL, [1 / 3] * 3) == pytest.approx(-20 / 3)


def test_the_tie_can_go_against_the_operator(mini):
    assert G.bewerten(mini[0], [0.5, 0.5, 0.0], zu_gunsten=False)[0] == pytest.approx(25 * 0.5 - 15)


def test_hand_values_of_the_three_plans_with_equal_shares(mini):
    wert, c, _ = S.loese(mini, HALB)
    assert wert == pytest.approx(-20 / 3, abs=1e-6)
    np.testing.assert_allclose(c, [1 / 3] * 3, atol=1e-6)
    assert S.einzelsorten(mini, HALB)[0] == pytest.approx(-15 / 2, abs=1e-6)
    wert_h, c_h = S.regel_hoch(mini, HALB)
    assert wert_h == pytest.approx(-20 / 3, abs=1e-6)
    np.testing.assert_allclose(c_h, [1 / 3] * 3, atol=1e-6)
    assert S.regel_mittel(mini, HALB)[0] == pytest.approx(-90 / 11, abs=1e-6)          # mittlere Sorte 5, 10, 5: Plan 3/11, 5/11, 3/11
    assert S.sichtbar(mini, HALB) == pytest.approx(0.0, abs=1e-9)


def test_hand_values_when_the_second_type_is_rare(mini):
    assert S.loese(mini, FUENFTEL)[0] == pytest.approx(-3.0, abs=1e-6)
    wert, sorte, eigen = S.einzelsorten(mini, FUENFTEL)
    assert (wert, sorte, eigen) == (pytest.approx(-3.0, abs=1e-6), 0, pytest.approx(0.0, abs=1e-9))
    assert S.regel_hoch(mini, FUENFTEL)[0] == pytest.approx(-20 / 3, abs=1e-6)


@pytest.mark.parametrize("p", [HALB, FUENFTEL, [0.3, 0.7]])
def test_no_plan_on_a_fine_grid_beats_the_joint_plan(mini, p):
    """Gitter mit Nenner 60 (enthält 1/2 und 1/3), Bewertung nach Definition: ohne Löser."""
    raster = [np.array([float(Fr(i, 60)), float(Fr(j, 60)), float(Fr(60 - i - j, 60))]) for i in range(61) for j in range(61 - i)]
    bestes = max(G.mischwert(mini, p, c) for c in raster)
    assert S.loese(mini, p)[0] >= bestes - 1e-9
    assert S.loese(mini, p)[0] <= bestes + 0.3      # das Gitter verfehlt das Optimum höchstens um eine Gitterweite


def test_tie_rule_takes_the_most_on_the_first_line():
    """Drei Linien mit 2 Euro Gewinn: Schwelle 2/12 je Linie, zusammen 1/2 < 1, der Wert ist 0 und viele Pläne sind optimal.
    Die Regel nimmt die größte Wahrscheinlichkeit auf A, dann auf B."""
    wert, c = S.plan_eine_sorte(np.array([2.0, 2.0, 2.0]))
    assert wert == pytest.approx(0.0, abs=1e-9)
    np.testing.assert_allclose(c, [2 / 3, 1 / 6, 1 / 6], atol=1e-6)
