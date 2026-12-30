"""Randfälle: Verschiedenheit 0, eine Sorte, zwei Linien, Gleichstände, Verzicht, unlesbare Adresszeile."""

import numpy as np
import pytest

import gtp_constants as C
import gtp_evaluation as ev
import gtp_experiments as X
import gtp_game as G
import gtp_presets as P
import gtp_solve as S


def test_no_difference_between_the_types_at_delta_zero(daten):
    gewinne = G.sorten_beispiel(0.0)
    np.testing.assert_array_equal(gewinne[0], gewinne[1])
    for anteil in C.ANTEILE:
        z = daten[X.schluessel(anteil, 0.0)]
        for key in ("gemeinsam", "einzel", "hoch"):
            assert z[key]["wert"] == pytest.approx(daten[X.schluessel(10, 0.0)]["gemeinsam"]["wert"], abs=1e-6)


def test_share_zero_gives_the_plan_of_the_first_type():
    gewinne = G.sorten_beispiel(1.0)
    wert, c, _ = S.loese(gewinne, [1.0, 0.0])
    w1, c1 = S.plan_eine_sorte(gewinne[0])
    assert wert == pytest.approx(w1, abs=1e-7)


def test_one_type_and_two_lines():
    """Zwei Linien, ein Team, Gewinne 10 und 10: je 1/2, der Gegner ist gleichgültig und verzichtet (Wert 0)."""
    wert, c = S.plan_eine_sorte(np.array([10.0, 10.0]))
    assert wert == pytest.approx(0.0, abs=1e-9)
    np.testing.assert_allclose(c, [0.5, 0.5], atol=1e-6)


def test_abstain_is_chosen_on_an_exact_tie():
    assert G.bewerten([10.0], [0.5]) == (0.0, G.VERZICHT)                    # Nutzen 0: Verzicht (0) ist besser als die Fahrt (-2,5)
    assert G.bewerten([10.0], [0.4])[1] == 0 and G.bewerten([10.0], [0.6]) == (0.0, G.VERZICHT)


def test_swapping_the_types_and_renaming_the_lines_keeps_the_values(daten):
    gewinne = G.sorten_beispiel(1.0)
    getauscht = S.loese(gewinne[::-1], [0.3, 0.7])[0]
    umbenannt = S.loese([g[::-1] for g in gewinne], [0.7, 0.3])[0]
    wert = daten[X.schluessel(30, 1.0)]["gemeinsam"]["wert"]
    assert getauscht == pytest.approx(wert, abs=1e-6) and umbenannt == pytest.approx(wert, abs=1e-6)


def test_the_highest_gain_plan_does_not_depend_on_the_share(daten):
    for delta in C.VERSCHIEDENHEITEN:
        plaene = [daten[X.schluessel(a, delta)]["hoch"]["c"] for a in C.ANTEILE]
        for c in plaene[1:]:
            np.testing.assert_allclose(c, plaene[0], atol=1e-8)


@pytest.mark.parametrize("roh,erwartet", [("30", 30), ("32", 30), ("33", 35), ("-5", 10), ("999", 50), ("30,0", 30)])
def test_the_share_from_the_address_bar_is_clamped_and_snapped(roh, erwartet):
    assert P.aus_adresse(P.SETTING_SPECS["anteil_slider"], roh) == erwartet


@pytest.mark.parametrize("key,roh,erwartet", [("versch_slider", "0,34", 0.3), ("versch_slider", "7", 1.0), ("sorten_slider", "4", 3), ("streu_slider", "0.6", 0.5)])
def test_other_settings_snap_to_the_allowed_values(key, roh, erwartet):
    assert P.aus_adresse(P.SETTING_SPECS[key], roh) == erwartet


@pytest.mark.parametrize("roh", ["", "abc", "nan", None])
def test_unreadable_values_are_ignored(roh):
    assert P.aus_adresse(P.SETTING_SPECS["anteil_slider"], roh) is None


def test_stale_or_broken_data_is_not_loaded(monkeypatch, tmp_path):
    monkeypatch.setattr(X, "erzeuger_hash", lambda: "0" * 16)
    assert X.lade_beispiel() is None and X.lade_faelle() is None and X.lade_reihenfolgen() is None
    monkeypatch.undo()
    kaputt = tmp_path / "kaputt.json"
    kaputt.write_text("{nicht json", encoding="utf-8")
    monkeypatch.setattr(X, "BEISPIEL_DATEI", kaputt)
    assert X.lade_beispiel() is None
    monkeypatch.setattr(X, "BEISPIEL_DATEI", tmp_path / "fehlt.json")
    assert X.lade_beispiel() is None


def test_classes_of_an_empty_and_an_all_zero_list():
    assert sum(ev.klassen([])[1]) == 0 and ev.klassen([0.0, 0.0])[1][0] == 2
