"""Verdikte an von Hand gesetzten Werten: jede Zahl im Text und jede Schwelle steht hier."""

import gtp_evaluation as ev


def _z(g, e, h, sorte=1):
    return {"anteil": 30, "delta": 1.0, "gemeinsam": g, "einzel": e, "hoch": h, "sorte": sorte}


def test_german_numbers():
    assert ev.de(-5.814) == "−5,81" and ev.de(0.3, 1) == "0,3" and ev.de(-0.001) == "0,00" and ev.de(2, 0) == "2"


def test_all_three_equal():
    art, text = ev.verdict_regel(_z(-3.74, -3.74, -3.74))
    assert art == "success" and "Beide einfachen Regeln genügen" in text and "−3,74" in text


def test_only_the_single_type_plan_is_enough():
    art, text = ev.verdict_regel(_z(-4.72, -4.72, -6.12, sorte=1))
    assert art == "success" and "Eine einfache Regel genügt" in text and "der beste Einzelsorten-Plan (hier Plan für Sorte 1)" in text
    assert "liegt 1,40 Euro zurück (−6,12)" in text


def test_only_the_highest_gain_plan_is_enough():
    art, text = ev.verdict_regel(_z(-6.12, -8.62, -6.12, sorte=2))
    assert art == "success" and "höchsten Gewinn je Linie bringt −6,12" in text and "Der beste Einzelsorten-Plan (hier Plan für Sorte 2) liegt 2,50 Euro zurück (−8,62)" in text


def test_the_limit_for_equal_is_inclusive():
    assert ev.verdict_regel(_z(-4.0, -4.005, -5.0))[0] == "success"      # 0,005: gleich
    assert ev.verdict_regel(_z(-4.0, -4.006, -5.0))[0] == "info"         # darüber: nur noch fast so gut


def test_nearly_enough_up_to_ten_cents():
    art, text = ev.verdict_regel(_z(-4.0, -4.1, -5.0))
    assert art == "info" and "(bester Einzelsorten-Plan, hier für Sorte 1)" in text and "liegt 0,10 Euro" in text and "(−4,10 gegen −4,00)" in text
    assert ev.verdict_regel(_z(-4.0, -4.11, -5.0))[0] == "warning"


def test_both_behind_names_the_better_rule():
    art, text = ev.verdict_regel(_z(-5.814, -6.667, -6.115))
    assert art == "warning" and "Plan für den höchsten Gewinn je Linie) um 0,30 Euro" in text and "(−6,12 gegen −5,81 beim gemeinsamen Plan)" in text
    assert "die bessere (bester Einzelsorten-Plan, hier für Sorte 1) um 0,40 Euro" in ev.verdict_regel(_z(-5.0, -5.4, -6.0))[1]


def test_lead_is_measured_against_the_better_rule():
    assert abs(ev.vorsprung(_z(-5.0, -5.4, -6.0)) - 0.4) < 1e-12
    assert ev.vorsprung(_z(-5.0, -5.0, -6.0)) == 0.0
    zelle = {"gemeinsam": [-1.0, -2.0], "einzel": [-1.5, -2.0], "hoch": [-1.2, -3.0]}
    assert ev.vorspruenge(zelle) == [0.19999999999999996, 0.0] and ev.vor_einzel(zelle) == [0.5, 0.0]


def test_summary_and_classes():
    k = ev.kennzahlen([0.0, 0.1, 0.2, 0.9])
    assert k == {"n": 4, "median": 0.15000000000000002, "mittel": 0.3, "maximum": 0.9, "knapp": 2}
    links, zaehler = ev.klassen([0.0, 0.1, 0.1000001, 0.25, 1.55, 9.0])
    assert links[0] == 0.0 and links[-1] == 1.5 and len(links) == 16
    assert zaehler[0] == 2 and zaehler[1] == 1 and zaehler[2] == 1 and zaehler[15] == 2 and sum(zaehler) == 6


def test_verdict_of_the_random_cases():
    viel = {"n": 100, "median": 0.02, "maximum": 1.0, "knapp": 50}
    art, text = ev.verdict_faelle(viel, 2, 44)
    assert art == "success" and "In 50 von 100 Zufallsfällen mit 2 Sorten" in text and "höchstens 0,1 Euro" in text and "0,02 Euro" in text and "1,00 Euro" in text
    assert "Einzelsorten-Plan allein liegt in 44 von 100" in text
    wenig = {"n": 100, "median": 0.38, "maximum": 1.46, "knapp": 49}
    art, text = ev.verdict_faelle(wenig, 5, 12)
    assert art == "info" and "In 49 von 100" in text and "in den übrigen 51 weiter" in text and "in 12 von 100" in text
