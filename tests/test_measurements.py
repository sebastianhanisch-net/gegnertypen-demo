"""Die vorgerechneten Daten gehören zum aktuellen Rechencode und werden von der Rechnung reproduziert (Stichproben, Toleranz 1e-6)."""

import json

import numpy as np
import pytest

import gtp_experiments as X


@pytest.mark.parametrize("datei", [X.BEISPIEL_DATEI, X.FAELLE_DATEI, X.REIHEN_DATEI], ids=lambda p: p.name)
def test_files_match_the_generator_hash(datei):
    assert json.loads(datei.read_text(encoding="utf-8"))["erzeuger_hash"] == X.erzeuger_hash(), "Quellcode geändert: python tools/make_data.py ausführen"


@pytest.mark.parametrize("anteil,delta", [(10, 1.0), (30, 1.0), (50, 1.0), (30, 0.6), (45, 0.9), (20, 0.2)])
def test_example_cells_are_reproduced(daten, anteil, delta):
    neu, alt = X.beispiel_zelle(anteil, delta), daten[X.schluessel(anteil, delta)]
    for key in ("gemeinsam", "einzel", "hoch"):
        assert neu[key]["wert"] == pytest.approx(alt[key]["wert"], abs=1e-6), key
        assert neu[key]["antwort"] == alt[key]["antwort"], key
        np.testing.assert_allclose(neu[key]["c"], alt[key]["c"], atol=1e-5)
    assert neu["einzel"]["sorte"] == alt["einzel"]["sorte"]
    for key in ("mittel", "sichtbar", "gleich"):
        assert neu[key] == pytest.approx(alt[key], abs=1e-6), key


@pytest.mark.parametrize("K,delta,haelfte,i", [(2, 0.25, False, 3), (2, 1.0, True, 11), (3, 0.5, False, 42), (5, 0.25, False, 7), (5, 1.0, False, 0)])
def test_random_cases_are_reproduced(faelle, K, delta, haelfte, i):
    neu = X.fall_werte(K, delta, i, haelfte)
    alt = faelle[X.schluessel_faelle(K, delta, haelfte)]
    for feld, wert in neu.items():
        assert wert == pytest.approx(alt[feld][i], abs=1e-6), feld


def test_orderings_are_reproduced(reihenfolgen):
    perms = [tuple(p) for p in reihenfolgen["reihenfolgen"]]
    assert len(perms) == 120 and len(set(perms)) == 120
    for i in (0, 57, perms.index((4, 3, 2, 1, 0))):
        neu = X.reihenfolge_werte(perms[i], 30)
        for feld, wert in neu.items():
            assert wert == pytest.approx(reihenfolgen["30"][feld][i], abs=1e-6), feld
