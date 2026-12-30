"""Jede Zahl aus README, App-Texten, Hilfetexten und Preset-Verdikten wird hier aus den vorgerechneten Daten oder neu nachgerechnet.
Dass die Daten von der Rechnung reproduziert werden, prüfen test_measurements.py und die Orakel."""

import re
from pathlib import Path

import numpy as np
import pytest

import gtp_constants as C
import gtp_evaluation as ev
import gtp_experiments as X
import gtp_game as G
import gtp_texts as T

ROOT = Path(__file__).resolve().parent.parent
README = (ROOT / "README.md").read_text(encoding="utf-8")
FLACH = " ".join(README.split())


def _drin(text: str):
    assert " ".join(text.split()) in FLACH, text


def _z(daten, anteil, delta=1.0):
    return ev.zeile(anteil, delta, daten[X.schluessel(anteil, delta)])


def _vorsprung(daten, anteil, delta=1.0):
    return ev.vorsprung(_z(daten, anteil, delta))


def test_example_setting():
    _drin(f"Sorte 1 gewinnt je Linie {T.sorten_text().split(' und ')[0]}, Sorte 2 {T.sorten_text().split(' und ')[1]}")
    assert C.STRAFE == 10 and C.FOLGESCHADEN == 0.5
    _drin("Ein Kontrollteam, fünf Linien, Strafe 10 Euro, Folgeschaden 0,5")


def test_tables_of_the_example(daten):
    for zeile in ev.zeilen_beispiel(daten, ev.README_ANTEILE) + ev.zeilen_delta(daten):
        _drin(zeile)


def test_the_core_message(daten):
    z = _z(daten, 30)
    _drin(f"{ev.de(z['gemeinsam'])} gegen {ev.de(z['hoch'])} (höchster Gewinn) und {ev.de(z['einzel'])} (Einzelsorte)")
    _drin(f"{ev.de(ev.vorsprung(z))} Euro je Tag vor beiden Regeln")
    assert _z(daten, 10)["einzel"] == pytest.approx(_z(daten, 10)["gemeinsam"], abs=C.GLEICH)
    for a in (40, 45, 50):
        assert _z(daten, a)["hoch"] == pytest.approx(_z(daten, a)["gemeinsam"], abs=C.GLEICH), a
    assert ev.vorsprung(_z(daten, 35)) > C.GLEICH


def test_the_largest_lead_on_the_whole_slider_grid(daten):
    alle = {(a, d): _vorsprung(daten, a, d) for a in C.ANTEILE for d in C.VERSCHIEDENHEITEN}
    a, d = max(alle, key=alle.get)
    assert (a, d) == (25, 1.0)
    _drin(f"höchstens {ev.de(alle[(a, d)])} Euro je Tag vor der jeweils besseren Regel (bei 25 % und voller Verschiedenheit)")
    zehner = max(v for (a, _), v in alle.items() if a % 10 == 0)
    _drin(f"In den Schritten 10, 20, 30, 40, 50 % allein sind es höchstens {ev.de(zehner)} Euro")


def test_how_often_a_simple_rule_is_enough_in_the_example(daten):
    alle = [_vorsprung(daten, a, d) for a in C.ANTEILE for d in C.VERSCHIEDENHEITEN]
    knapp = sum(1 for v in alle if v <= C.KNAPP + 1e-9)
    gleich = sum(1 for v in alle if v <= C.GLEICH)
    _drin(f"In {knapp} der {len(alle)} Einstellungen liegt die bessere der zwei Regeln höchstens {ev.de(C.KNAPP, 1)} Euro je Tag hinter dem gemeinsamen Plan, in {gleich} ist sie gleichauf")


def test_when_the_highest_gain_rule_suffices(daten):
    """Ab 40 % genügt der höchste Gewinn bei voller und etwas kleinerer Verschiedenheit, darunter (außer bei 0) nicht."""
    ab = {}
    for a in (40, 45, 50):
        genuegt = [d for d in C.VERSCHIEDENHEITEN if d > 0 and _z(daten, a, d)["gemeinsam"] - _z(daten, a, d)["hoch"] <= C.GLEICH]
        ab[a] = min(genuegt)
        assert genuegt == [d for d in C.VERSCHIEDENHEITEN if d >= ab[a]], a          # ein zusammenhängender oberer Bereich
    _drin(f"in den Reglerstufen bei 40 % ab δ = {ev.de(ab[40], 1)}, bei 45 % ab {ev.de(ab[45], 1)}, bei 50 % ab {ev.de(ab[50], 1)}")
    weiter = max(_vorsprung(daten, 40, d) for d in C.VERSCHIEDENHEITEN if d < ab[40])
    _drin(f"bei 40 % liegt der gemeinsame Plan dort bis zu {ev.de(weiter)} Euro vor beiden Regeln")
    assert weiter > C.KNAPP
    _drin("Bei 10 % genügt der Einzelsorten-Plan bei jeder Verschiedenheit")
    assert all(_z(daten, 10, d)["gemeinsam"] - _z(daten, 10, d)["einzel"] <= C.GLEICH for d in C.VERSCHIEDENHEITEN)


def test_no_difference_at_delta_zero_and_the_uniform_plan(daten):
    z = daten[X.schluessel(30, 0.0)]
    _drin(f"bringen alle drei Pläne {ev.de(z['gemeinsam']['wert'])} Euro")
    _drin(f"die Gleichverteilung {ev.de(z['gleich'])}")
    assert z["gleich"] == pytest.approx(G.mischwert(G.sorten_beispiel(0.0), [0.7, 0.3], [0.2] * 5), abs=1e-9)


def test_the_tie_rule_sentence(daten):
    c = daten[X.schluessel(10, 1.0)]["einzel"]["c"]
    gegen = G.bewerten([float(g) for g in C.GEWINN], c)[0]
    ungunsten = G.bewerten([float(g) for g in C.GEWINN], c, zu_gunsten=False)[0]
    satz = f"bringt gegen sie {ev.de(gegen)} Euro je Tag, bei Gleichstand zu Ungunsten des Betreibers nur {ev.de(ungunsten)}"
    _drin(satz)
    assert satz in " ".join(T.ANNAHMEN.split())
    # „Eine passende winzige Verschiebung holt den Unterschied fast ganz zurück“: die anderen kontrollierten Linien um 10⁻⁵ Euro unattraktiver als Linie D
    g = np.array(C.GEWINN, float)
    verschoben = np.array(c, float)
    for t in range(len(g)):
        if t != 3 and verschoben[t] > 0:
            verschoben[t] += 1e-5 / (g[t] + C.STRAFE)
    verschoben[3] -= max(verschoben.sum() - 1.0, 0.0)
    assert G.bewerten(g, verschoben, zu_gunsten=False)[0] == pytest.approx(gegen, abs=1e-3)


def test_the_bounds_sentence(daten, faelle):
    w = T.fachteil_werte(daten, faelle)
    _drin(f"zwischen {ev.de(w['sichtbar_max'])} und {ev.de(w['sichtbar_min'])} Euro je Tag")
    im_beispiel, im_zufall = T.mittel_saetze(w)
    _drin(f"ist im Beispiel {im_beispiel} besser als beide einfachen Regeln, in den Zufallsfällen {im_zufall}")
    assert im_beispiel in T.fachteil_zahlen(daten, faelle) and im_zufall in T.fachteil_zahlen(daten, faelle)


def test_the_random_cases(faelle):
    for zeile in ev.zeilen_zufall(faelle):
        _drin(zeile)
    k2 = [ev.kennzahlen(ev.vorspruenge(faelle[X.schluessel_faelle(2, d)])) for d in C.VERSCHIEDENHEITEN_ZUFALL]
    k5 = [ev.kennzahlen(ev.vorspruenge(faelle[X.schluessel_faelle(5, d)])) for d in C.VERSCHIEDENHEITEN_ZUFALL]
    _drin(f"bei 2 Sorten liegt der Median des Vorsprungs zwischen {ev.de(min(k['median'] for k in k2))} und {ev.de(max(k['median'] for k in k2))} Euro, "
          f"bei 5 Sorten zwischen {ev.de(min(k['median'] for k in k5))} und {ev.de(max(k['median'] for k in k5))} Euro")
    halb = ev.kennzahlen(ev.vorspruenge(faelle[X.schluessel_faelle(2, 1.0, True)]))
    _drin(f"aber beiden Sorten je zur Hälfte, ist der Median {ev.de(halb['median'])} statt {ev.de(k2[-1]['median'])} Euro")
    klein = [sum(1 for v in faelle[X.schluessel_faelle(2, d)]["kleinster_anteil"] if v < 0.1) for d in C.VERSCHIEDENHEITEN_ZUFALL]
    _drin(f"In {min(klein)} bis {max(klein)} von 100 Fällen mit zwei Sorten hat die seltenere weniger als 10 %")


def test_the_orderings_table(reihenfolgen):
    for zeile in ev.zeilen_reihenfolgen(reihenfolgen):
        _drin(zeile)
    assert len(reihenfolgen["reihenfolgen"]) == 120
    _drin("Alle 120 Reihenfolgen")
    umgekehrt = [tuple(p) for p in reihenfolgen["reihenfolgen"]].index((4, 3, 2, 1, 0))
    werte = {a: ev.vorspruenge(reihenfolgen[a]) for a in ("20", "40", "50")}
    rang = 1 + sum(1 for v in werte["20"] if v > werte["20"][umgekehrt] + 1e-6)
    _drin(f"Bei 20 % steht sie auf Rang {rang} von 120, bei 40 und 50 % ist ihr Vorsprung vor beiden Regeln null")
    assert werte["40"][umgekehrt] <= C.GLEICH and werte["50"][umgekehrt] <= C.GLEICH


def test_the_preset_help_texts(daten):
    assert f"um {ev.de(_vorsprung(daten, 30))} Euro je Tag" in C.PRESET_HELP["Dazwischen"]
    assert _z(daten, 10)["gemeinsam"] - _z(daten, 10)["einzel"] <= C.GLEICH          # „genauso viel wie der gemeinsame Plan“
    assert _z(daten, 50)["gemeinsam"] - _z(daten, 50)["hoch"] <= C.GLEICH
    for name, preset in C.PRESETS.items():
        zahlen = re.findall(r"(\d+) %", C.PRESET_HELP[name])
        assert str(preset["anteil"]) in zahlen or not zahlen, name


def test_the_mini_instance(mini):
    import gtp_solve as S

    _drin("Die Regel „höchster Gewinn“ ist bei gleichen Anteilen optimal (−20/3), der Einzelsorten-Plan bringt −15/2; bei einem Fünftel der zweiten Sorte ist es umgekehrt (−3 gegen −20/3)")
    assert S.loese(mini, [0.5, 0.5])[0] == pytest.approx(-20 / 3, abs=1e-6) and S.einzelsorten(mini, [0.5, 0.5])[0] == pytest.approx(-7.5, abs=1e-6)
    assert S.loese(mini, [0.8, 0.2])[0] == pytest.approx(-3.0, abs=1e-6) and S.regel_hoch(mini, [0.8, 0.2])[0] == pytest.approx(-20 / 3, abs=1e-6)


def test_readme_names_what_is_only_measurement():
    _drin("gemessen, nicht bewiesen")


def test_readme_test_count_matches_the_suite():
    treffer = re.search(r"\*\*(\d+) Tests\*\*", README)
    assert treffer, "Testzahl in der README fehlt"
    import subprocess
    import sys

    aus = subprocess.run([sys.executable, "-X", "utf8", "-m", "pytest", "--collect-only", "-q", "-p", "no:cacheprovider", "tests"],
                         cwd=ROOT, capture_output=True, text=True, encoding="utf-8", stdin=subprocess.DEVNULL, timeout=300).stdout
    anzahl = int(re.search(r"(\d+) tests? collected", aus).group(1))
    assert int(treffer.group(1)) == anzahl
