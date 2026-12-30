"""Permalink (Begrenzen und Einrasten), Presets (Schnellstart in der Seitenleiste, aktives Preset hervorgehoben)."""

from collections.abc import Callable
from dataclasses import dataclass

import streamlit as st

import gtp_constants as C


@dataclass(frozen=True)
class SettingSpec:
    url_param: str
    caster: Callable
    default: object
    lo: float | None = None
    hi: float | None = None
    choices: tuple = ()      # erlaubte Werte; ein Wert aus der Adresszeile rastet auf den nächsten ein


ANTEIL_WERTE = tuple(range(C.ANTEIL_MIN, C.ANTEIL_MAX + 1, C.ANTEIL_SCHRITT))

SETTING_SPECS = {
    "anteil_slider": SettingSpec("anteil", int, C.DEFAULT_ANTEIL, C.ANTEIL_MIN, C.ANTEIL_MAX, ANTEIL_WERTE),
    "versch_slider": SettingSpec("versch", float, C.DEFAULT_VERSCH, C.VERSCHIEDENHEITEN[0], C.VERSCHIEDENHEITEN[-1], C.VERSCHIEDENHEITEN),
    "sorten_slider": SettingSpec("sorten", int, C.DEFAULT_SORTEN, C.SORTEN_ZAHLEN[0], C.SORTEN_ZAHLEN[-1], C.SORTEN_ZAHLEN),
    "streu_slider": SettingSpec("streuung", float, C.DEFAULT_VERSCH_ZUFALL, C.VERSCHIEDENHEITEN_ZUFALL[0], C.VERSCHIEDENHEITEN_ZUFALL[-1],
                                C.VERSCHIEDENHEITEN_ZUFALL),
}
PRESET_KEYS = {"anteil": "anteil_slider", "versch": "versch_slider", "sorten": "sorten_slider", "streuung": "streu_slider"}


def init_session_state_defaults():
    for state_key, spec in SETTING_SPECS.items():
        if state_key not in st.session_state:
            st.session_state[state_key] = spec.default


def bounds(state_key):
    spec = SETTING_SPECS[state_key]
    return spec.lo, spec.hi


def aus_adresse(spec: SettingSpec, roh):
    """Wert aus der Adresszeile: in den Reglerbereich begrenzt und auf den nächsten erlaubten Wert eingerastet; None, wenn unlesbar."""
    try:
        wert = float(str(roh).replace(",", "."))
    except (ValueError, TypeError):
        return None
    if wert != wert:      # NaN
        return None
    return spec.caster(min(spec.choices, key=lambda c: abs(c - min(max(wert, spec.lo), spec.hi))))


def load_permalink_settings():
    """Einmal je Sitzung: Werte aus der Adresszeile übernehmen."""
    if "permalink_loaded" in st.session_state:
        return
    qp = st.query_params
    for state_key, spec in SETTING_SPECS.items():
        if spec.url_param in qp:
            wert = aus_adresse(spec, qp[spec.url_param])
            if wert is not None:
                st.session_state[state_key] = wert
    st.session_state["permalink_loaded"] = True


def sync_query_params(values):
    """`values`: {state_key: aktueller Wert}; die Adresszeile spiegelt die Konfiguration."""
    try:
        for state_key, value in values.items():
            st.query_params[SETTING_SPECS[state_key].url_param] = str(value)
    except Exception:
        pass


def apply_preset(name):
    """Setzt JEDEN Regler: ein Preset ohne Eintrag für einen Regler meint dessen Standardwert (wie `aktives_preset`)."""
    for key, state_key in PRESET_KEYS.items():
        st.session_state[state_key] = C.PRESETS[name].get(key, SETTING_SPECS[state_key].default)


def aktives_preset():
    """Name des Presets, dessen Werte GENAU den aktuellen Einstellungen entsprechen, sonst None (zustandslos)."""
    preset_key_of = {state_key: key for key, state_key in PRESET_KEYS.items()}
    for name, preset in C.PRESETS.items():
        if all(
            st.session_state.get(state_key, spec.default) == preset.get(preset_key_of.get(state_key), spec.default)
            for state_key, spec in SETTING_SPECS.items()
        ):
            return name
    return None


def sidebar_presets():
    """Schnellstart oben in der Seitenleiste; das aktive Preset ist hervorgehoben (`type="primary"`)."""
    st.header("🎯 Schnellstart")
    st.caption("Ein Beispielszenario laden:")
    aktiv = aktives_preset()
    for name in C.PRESETS:
        st.button(
            name, width="stretch", on_click=apply_preset, args=(name,), help=C.PRESET_HELP.get(name, ""), key=f"preset_{name}",
            type="primary" if aktiv == name else "secondary",
        )
