"""Presets: Vollständigkeit, gültige Werte, Voreinstellung, und dass jedes Preset das zeigt, was sein Hilfetext sagt."""

import gtp_constants as C
import gtp_evaluation as ev
import gtp_experiments as X
import gtp_presets as P


def test_every_preset_has_help_and_only_known_keys():
    assert set(C.PRESETS) == set(C.PRESET_HELP)
    for name, preset in C.PRESETS.items():
        assert set(preset) <= set(P.PRESET_KEYS), name
        assert C.PRESET_HELP[name]


def test_preset_values_are_allowed():
    for preset in C.PRESETS.values():
        for key, value in preset.items():
            assert value in P.SETTING_SPECS[P.PRESET_KEYS[key]].choices, (key, value)


def test_the_default_preset_equals_the_default_settings():
    preset = C.PRESETS[C.PRESET_DEFAULT]
    for key, state_key in P.PRESET_KEYS.items():
        assert preset.get(key, P.SETTING_SPECS[state_key].default) == P.SETTING_SPECS[state_key].default


def test_setting_specs_cover_every_preset_key():
    assert set(P.PRESET_KEYS.values()) == set(P.SETTING_SPECS)


def test_the_slider_values_are_exactly_the_precomputed_grid(daten, faelle):
    assert tuple(P.SETTING_SPECS["anteil_slider"].choices) == C.ANTEILE
    assert set(daten) == {X.schluessel(a, d) for a in C.ANTEILE for d in C.VERSCHIEDENHEITEN}
    assert set(faelle) == {X.schluessel_faelle(*z) for z in X.faelle_zellen()}


def test_every_preset_shows_what_its_help_says(daten):
    verdikte = {}
    for name, preset in C.PRESETS.items():
        anteil, delta = preset["anteil"], preset["versch"]
        verdikte[name] = ev.verdict_regel(ev.zeile(anteil, delta, daten[X.schluessel(anteil, delta)]))
    art, text = verdikte["Seltene zweite Sorte"]
    assert art == "success" and "Einzelsorten-Plan (hier Plan für Sorte 1) bringt" in text
    art, text = verdikte["Dazwischen"]
    assert art == "warning" and "um 0,30 Euro" in text
    art, text = verdikte["Gleich häufig"]
    assert art == "success" and "höchsten Gewinn je Linie bringt" in text
