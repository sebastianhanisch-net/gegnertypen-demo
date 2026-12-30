"""Verschiedene Gegner: welcher Einsatzplan für zwei Sorten? - interaktive Konzept-Demo
Sebastian Hanisch - Operations Research und Machine Learning

Fahrkartenkontrolle mit fünf Linien und einem Team. Die Gegner gibt es in mehreren Sorten, für die sich die Linien verschieden lohnen. Verglichen werden der gemeinsame Einsatzplan,
der beide Sorten mit ihren Anteilen einrechnet, und zwei einfache Regeln. Alle Werte sind vorgerechnet (data/, neu mit tools/make_data.py).

Lauffähig mit: streamlit run app.py
"""

# ruff: noqa: E402  (die Hilfsimporte stehen absichtlich hinter dem ersten Aufruf von modul_frisch)
import os

os.environ.setdefault("OMP_NUM_THREADS", "1")       # ein BLAS-Thread vor dem ersten numpy-Import: gleiche Rundung auf jedem Rechner
os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")

import modul_frisch

modul_frisch.aktualisieren(__file__)      # vor den Hilfsimporten: nach einem Update neu laden, bevor einzelne Namen importiert werden

import streamlit as st

import gtp_constants as C
import gtp_evaluation as ev
import gtp_experiments as X
import gtp_game as G
import gtp_texts as T
from gtp_layout import dunkles_design, kopf_css
from gtp_pdf_export import bericht
from gtp_presets import (
    bounds,
    init_session_state_defaults,
    load_permalink_settings,
    sidebar_presets,
    sync_query_params,
)
from gtp_visualization import bild_anteil, bild_haeufigkeit

modul_frisch.aktualisieren(__file__)      # zweiter Aufruf: Stand der eben erst geladenen Hilfsmodule merken

st.set_page_config(page_title="Verschiedene Gegner – Sebastian Hanisch", layout="wide")


@st.cache_data(show_spinner=False)
def _beispiel():
    return X.lade_beispiel()


@st.cache_data(show_spinner=False)
def _faelle():
    return X.lade_faelle()


def zeige(verdikt):
    art, text = verdikt
    getattr(st, art)(text)


# Fester Kopf: nur der Titel bleibt beim Scrollen oben (Stylesheet in gtp_layout.py).
st.html(kopf_css(dunkles_design()))
with st.container(key="kopf"):
    st.title("👥 Verschiedene Gegner: welcher Einsatzplan für zwei Sorten?")
st.markdown(T.EINLEITUNG)

with st.expander("So funktioniert der Vergleich der Einsatzpläne", expanded=True):
    st.markdown(T.ERKLAERUNG)

st.caption("🔗 Die Adresszeile oben spiegelt Ihre aktuelle Konfiguration wider – einfach kopieren, um ein Szenario zu teilen.")

load_permalink_settings()
init_session_state_defaults()

with st.sidebar:
    sidebar_presets()  # Schnellstart oben, das aktive Preset ist hervorgehoben
    st.header("⚙️ Welche Regel wann? (Reiter 1)")
    anteil = st.slider("Anteil der zweiten Sorte", *bounds("anteil_slider"), key="anteil_slider", step=C.ANTEIL_SCHRITT, format="%d %%",
                       help="Wie viele der Gegner zur zweiten Sorte gehören. Der Betreiber kennt diesen Anteil.")
    delta = st.select_slider("Verschiedenheit der zweiten Sorte", options=C.VERSCHIEDENHEITEN, key="versch_slider", format_func=lambda d: ev.de(d, 1),
                             help="0: beide Sorten gewinnen auf jeder Linie dasselbe. 1: die zweite hat dieselben fünf Gewinne in umgekehrter Reihenfolge. Dazwischen gemischt.")
    st.header("⚙️ Viele Fälle (Reiter 2)")
    sorten = st.select_slider("Zahl der Sorten", options=C.SORTEN_ZAHLEN, key="sorten_slider", help="Wie viele Sorten von Gegnern in den Zufallsfällen vorkommen.")
    streuung = st.select_slider("Verschiedenheit in den Zufallsfällen", options=C.VERSCHIEDENHEITEN_ZUFALL, key="streu_slider", format_func=lambda d: ev.de(d, 2),
                                help="Wie stark die Gewinne jeder Sorte von gemeinsamen Grundgewinnen abweichen: (1 − Verschiedenheit) · Grundgewinn + Verschiedenheit · eigene Ziehung.")

anteil, delta, sorten, streuung = int(anteil), float(delta), int(sorten), float(streuung)
sync_query_params({"anteil_slider": anteil, "versch_slider": delta, "sorten_slider": sorten, "streu_slider": streuung})

daten, faelle = _beispiel(), _faelle()
if daten is None or faelle is None:
    st.error("Die vorgerechneten Daten (data/) fehlen oder gehören zu einem anderen Rechencode: `python tools/make_data.py` ausführen.")
    st.stop()

reiter_regel, reiter_faelle = st.tabs(["1 Welche Regel wann?", "2 Viele Fälle"])

# --- Reiter 1 ---------------------------------------------------------------------------------------------------------------------------------
with reiter_regel:
    st.subheader("🔬 Experiment: Welche Regel wann?")
    zelle = daten[X.schluessel(anteil, delta)]
    z = ev.zeile(anteil, delta, zelle)
    spalten = st.columns(3)
    spalten[0].metric("Gemeinsamer Plan", f"{ev.de(z['gemeinsam'])} €", help="Ergebnis des Betreibers in Euro je Tag (negativ = Schaden): der beste Plan, der beide Sorten mit ihren Anteilen einrechnet.")
    for spalte, name, key, hilfe in (
        (spalten[1], "Bester Einzelsorten-Plan", "einzel", f"Geplant, als gäbe es nur eine Sorte; gezeigt wird die für die Mischung bessere Wahl (hier Sorte {z['sorte']})."),
        (spalten[2], "Höchster Gewinn je Linie", "hoch", "Geplant wie für eine Sorte, deren Gewinn je Linie der größte beider Sorten ist. Anteile spielen keine Rolle."),
    ):
        abstand = z["gemeinsam"] - z[key]
        spalte.metric(name, f"{ev.de(z[key])} €", help=hilfe,
                      delta="gleichauf" if abstand <= C.GLEICH else f"-{ev.de(abstand)} €",
                      delta_color="off" if abstand <= C.GLEICH else "normal")
    st.caption("Die Angabe unter einer Regel zeigt, wie weit sie hinter dem gemeinsamen Plan liegt.")
    reihen = {k: [daten[X.schluessel(a, delta)][k]["wert"] for a in C.ANTEILE] for k in ("gemeinsam", "einzel", "hoch")}
    st.plotly_chart(bild_anteil(C.ANTEILE, reihen, anteil), width="stretch", key="anteil_chart")
    st.caption("Ergebnis des Betreibers je Plan über dem Anteil der zweiten Sorte, bei der gewählten Verschiedenheit. "
               "Das Beispiel ist gebaut; wie es in Zufallsfällen aussieht, zeigt der Reiter „Viele Fälle“.")

    st.markdown("#### ❓ Kernfrage: Genügt eine einfache Regel?")
    verdikt = ev.verdict_regel(z)
    zeige(verdikt)

    gewinne = G.sorten_beispiel(delta)
    antworten = {k: zelle[k]["antwort"] for k in ("gemeinsam", "einzel", "hoch")}

    def linie(j):
        return "Verzicht" if j == G.VERZICHT else f"Linie {C.LINIEN[j]}"

    spaltennamen = ["Linie", "Gewinn Sorte 1 (€)", "Gewinn Sorte 2 (€)", "gemeinsamer Plan", "bester Einzelsorten-Plan", "höchster Gewinn je Linie"]
    tabelle = [[C.LINIEN[t], ev.de(gewinne[0][t], 1), ev.de(gewinne[1][t], 1)] + [f"{ev.de(100 * zelle[k]['c'][t], 1)} %" for k in ("gemeinsam", "einzel", "hoch")]
               for t in range(len(C.LINIEN))]
    tabelle += [[f"Sorte {s + 1} wählt", "", ""] + [linie(antworten[k][s]) for k in ("gemeinsam", "einzel", "hoch")] for s in range(2)]
    st.markdown("**Kontrollwahrscheinlichkeiten der drei Pläne**")
    st.dataframe([dict(zip(spaltennamen, reihe)) for reihe in tabelle], hide_index=True, width="stretch")
    st.caption("Wahrscheinlichkeit, mit der das Team heute auf der Linie ist (Summe 100 %), und welche Linie jede Sorte daraufhin wählt. "
               "Bei mehreren gleich guten Plänen steht der mit der größten Wahrscheinlichkeit auf Linie A, dann B und so weiter.")

    pdf_kopf = [f"Anteil der zweiten Sorte {anteil} %, Verschiedenheit {ev.de(delta, 1)}. Ein Team, fünf Linien, Strafe {ev.de(C.STRAFE, 0)} Euro, Folgeschaden {ev.de(C.FOLGESCHADEN, 1)}.",
                f"Ergebnis des Betreibers in Euro je Tag: gemeinsamer Plan {ev.de(z['gemeinsam'])}, bester Einzelsorten-Plan {ev.de(z['einzel'])}, höchster Gewinn je Linie {ev.de(z['hoch'])}."]
    stand = (anteil, delta)
    if st.button("📄 PDF erstellen", key="pdf_knopf"):
        st.session_state["pdf"] = (bericht("Verschiedene Gegner: welcher Einsatzplan für zwei Sorten?", pdf_kopf, spaltennamen, tabelle, verdikt[1]), stand)
    if st.session_state.get("pdf", (None, None))[1] == stand:
        st.download_button("📥 PDF herunterladen", st.session_state["pdf"][0], file_name="verschiedene-gegner.pdf", mime="application/pdf", key="pdf_laden")

# --- Reiter 2 ---------------------------------------------------------------------------------------------------------------------------------
with reiter_faelle:
    st.subheader("🔬 Experiment: Viele Fälle")
    st.caption(f"{C.FAELLE} Zufallsfälle je Einstellung: Grundgewinne und eigene Gewinne jeder Sorte je Linie gleichverteilt zwischen {ev.de(C.GEWINN_MIN, 0)} und "
               f"{ev.de(C.GEWINN_MAX, 0)} Euro, die **Anteile der Sorten zufällig**, sonst wie im ersten Reiter. Die Verschiedenheit ist hier anders gebaut als im Beispiel "
               "(Mischung aus gemeinsamem und eigenem Gewinn statt umgekehrter Reihenfolge). Alles ist vorgerechnet.")
    zelle_f = faelle[X.schluessel_faelle(sorten, streuung)]
    werte = ev.vorspruenge(zelle_f)
    k = ev.kennzahlen(werte)
    spalten = st.columns(3)
    spalten[0].metric("Median des Vorsprungs", f"{ev.de(k['median'])} €", help="Die Hälfte der Fälle liegt darunter. Vorsprung = gemeinsamer Plan minus bessere der zwei einfachen Regeln, Euro je Tag.")
    spalten[1].metric(f"Höchstens {ev.de(C.KNAPP, 1)} € Vorsprung", f"{k['knapp']} von {k['n']}", help="So oft liegt die bessere einfache Regel höchstens so weit hinter dem gemeinsamen Plan.")
    spalten[2].metric("Größter Vorsprung", f"{ev.de(k['maximum'])} €", help="Der Fall, in dem das Einrechnen aller Sorten am meisten bringt.")
    links, zaehler = ev.klassen(werte)
    st.plotly_chart(bild_haeufigkeit(links, zaehler), width="stretch", key="faelle_chart")
    st.caption("Wie oft welcher Vorsprung vorkommt (Klassen zu 0,1 Euro).")
    zeige(ev.verdict_faelle(k, sorten, ev.kennzahlen(ev.vor_einzel(zelle_f))["knapp"]))
    klein = sum(1 for v in zelle_f["kleinster_anteil"] if v < 0.1)
    st.caption(f"Die Anteile sind zufällig: In {klein} von {C.FAELLE} Fällen dieser Einstellung hat die seltenste Sorte weniger als 10 %.")
    if sorten == 2 and streuung == 1.0:
        halb = ev.kennzahlen(ev.vorspruenge(faelle[X.schluessel_faelle(2, 1.0, True)]))
        st.caption(f"Gegenprobe mit denselben Gewinnen, aber beiden Sorten je zur Hälfte: Median {ev.de(halb['median'])} Euro, höchstens {ev.de(C.KNAPP, 1)} Euro Vorsprung in "
                   f"{halb['knapp']} von {halb['n']} Fällen.")

# --- Verwandte Demos, Grenzen, Formeln -----------------------------------------------------------------------------------------------------------
st.markdown("---")
st.subheader("🔗 Verwandte Demos")
st.markdown(T.VERWANDTE)

st.subheader("🚧 Wo die Annahmen enden")
st.markdown(T.ANNAHMEN)

with st.expander("📐 Mathematische Formulierung"):
    st.markdown(T.FORMELN)
    st.markdown(T.fachteil_zahlen(daten, faelle))

st.markdown("---")
st.caption(
    "Diese Demo ist Teil des Portfolios von [Sebastian Hanisch](https://sebastianhanisch.net) – "
    "Operations Research und Machine Learning ([Über mich](https://sebastianhanisch.net/ueber-mich.html)). "
    "Mehr zu den Demos: [Interaktive Demos](https://sebastianhanisch.net/demos.html)."
)
