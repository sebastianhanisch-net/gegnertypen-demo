"""End-to-end mit Streamlits AppTest: jedes Preset, jeder Regler an jedem Rand, der Permalink, das PDF und die Meldung bei veralteten Daten."""

import os

import pytest
from streamlit.testing.v1 import AppTest

import gtp_constants as C
import gtp_presets as P
import gtp_experiments as X

APP_PATH = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "app.py")
TIMEOUT = int(os.environ.get("APPTEST_TIMEOUT", "300"))


def _fresh_app(**query) -> AppTest:
    at = AppTest.from_file(APP_PATH)
    for k, v in query.items():
        at.query_params[k] = v
    at.run(timeout=TIMEOUT)
    assert not at.exception, [str(e) for e in at.exception]
    return at


def _regler(at, key):
    for art in ("slider", "select_slider"):
        try:
            return getattr(at.sidebar, art)(key=key)
        except KeyError:
            continue
    raise AssertionError(key)


def test_app_loads_with_two_tabs_and_all_parts():
    at = _fresh_app()
    assert len(at.tabs) == 2 and at.title[0].value and not at.error
    assert [e.label for e in at.expander if e.label.startswith("So funktioniert")]
    assert [e.label for e in at.expander][-1] == "📐 Mathematische Formulierung"
    assert len(at.metric) == 6 and len(at.get("plotly_chart")) == 2


@pytest.mark.parametrize("name", list(C.PRESETS))
def test_each_preset_runs_and_shows_its_values(name, daten):
    at = _fresh_app()
    at.sidebar.button(key=f"preset_{name}").click().run(timeout=TIMEOUT)
    assert not at.exception
    preset = C.PRESETS[name]
    z = daten[X.schluessel(preset["anteil"], preset["versch"])]
    assert at.metric[0].value == f"{z['gemeinsam']['wert']:.2f} €".replace(".", ",").replace("-", "−")


@pytest.mark.parametrize("state_key", list(P.SETTING_SPECS))
def test_every_slider_value_runs(state_key):
    at = _fresh_app()
    for wert in P.SETTING_SPECS[state_key].choices:
        _regler(at, state_key).set_value(wert).run(timeout=TIMEOUT)
        assert not at.exception and not at.error, (state_key, wert)


def test_all_minima_and_all_maxima_together():
    for rand in ("lo", "hi"):
        at = _fresh_app()
        for state_key, spec in P.SETTING_SPECS.items():
            _regler(at, state_key).set_value(getattr(spec, rand))
        at.run(timeout=TIMEOUT)
        assert not at.exception and not at.error


def test_every_button_click_does_not_raise():
    labels = [b.label for b in _fresh_app().button]
    assert "📄 PDF erstellen" in labels
    for index, label in enumerate(labels):
        at = _fresh_app()
        at.button[index].click().run(timeout=TIMEOUT)
        assert not at.exception, label


def test_permalink_sets_the_sliders():
    at = _fresh_app(anteil="45", versch="0.6", sorten="5", streuung="0.25")
    assert [_regler(at, k).value for k in P.SETTING_SPECS] == [45, 0.6, 5, 0.25]
    assert at.query_params["anteil"] == ["45"] or at.query_params["anteil"] == "45"


def test_permalink_with_nonsense_falls_back_to_the_defaults():
    at = _fresh_app(anteil="abc", versch="", sorten="99")
    assert _regler(at, "anteil_slider").value == C.DEFAULT_ANTEIL and _regler(at, "versch_slider").value == C.DEFAULT_VERSCH
    assert _regler(at, "sorten_slider").value == 5


def test_the_pdf_appears_after_the_click_and_is_dropped_when_the_setting_changes():
    at = _fresh_app()
    assert not at.get("download_button")
    at.button(key="pdf_knopf").click().run(timeout=TIMEOUT)
    assert not at.exception and len(at.get("download_button")) == 1
    data, stand = at.session_state["pdf"]
    assert data.startswith(b"%PDF") and stand == (C.DEFAULT_ANTEIL, C.DEFAULT_VERSCH)
    _regler(at, "anteil_slider").set_value(50).run(timeout=TIMEOUT)
    assert not at.get("download_button")


def test_the_equal_share_note_only_appears_for_two_types_and_full_difference():
    at = _fresh_app()
    assert any("je zur Hälfte" in c.value for c in at.caption)
    _regler(at, "sorten_slider").set_value(3).run(timeout=TIMEOUT)
    assert not any("je zur Hälfte" in c.value for c in at.caption)


def test_stale_data_shows_a_message_instead_of_numbers(monkeypatch):
    import streamlit as st

    st.cache_data.clear()
    monkeypatch.setattr(X, "erzeuger_hash", lambda: "0" * 16)
    try:
        at = AppTest.from_file(APP_PATH)
        at.run(timeout=TIMEOUT)
        assert not at.exception and at.error and "tools/make_data.py" in at.error[0].value and not at.metric
    finally:
        st.cache_data.clear()
