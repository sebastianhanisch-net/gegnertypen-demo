"""Plotly-Abbildungen. Alle Achsen sind gesperrt (fixedrange); die Legende steht unter dem Bild, nicht über den Daten."""

from __future__ import annotations

import plotly.graph_objects as go

import gtp_constants as C
from gtp_evaluation import de


def _sperren(fig):
    fig.update_xaxes(fixedrange=True)
    fig.update_yaxes(fixedrange=True)
    return fig


def _basis(fig, height):
    fig.update_layout(height=height, margin=dict(l=10, r=10, t=10, b=10), plot_bgcolor="rgba(0,0,0,0)", separators=",.",
                      legend=dict(orientation="h", yanchor="top", y=-0.22, x=0))
    return _sperren(fig)


def bild_anteil(anteile, reihen: dict, gewaehlt: int) -> go.Figure:
    """Wert der drei Pläne über dem Anteil der zweiten Sorte; senkrechte Linie beim gewählten Anteil. Die Linien sind verschieden breit
    und gestrichelt, damit man auch übereinanderliegende Kurven sieht."""
    stile = [("gemeinsam", "gemeinsamer Plan", dict(color=C.COLOR_GEMEINSAM, width=8), 0.45),
             ("einzel", "bester Einzelsorten-Plan", dict(color=C.COLOR_EINZEL, width=3, dash="dash"), 1.0),
             ("hoch", "höchster Gewinn je Linie", dict(color=C.COLOR_HOCH, width=3, dash="dot"), 1.0)]
    fig = go.Figure()
    for key, name, linie, deckung in stile:
        fig.add_trace(go.Scatter(x=list(anteile), y=list(reihen[key]), mode="lines+markers", name=name, line=linie, opacity=deckung,
                                 text=[de(v) for v in reihen[key]], hovertemplate="%{x} %: %{text} Euro<extra>" + name + "</extra>"))
    fig.add_vline(x=gewaehlt, line=dict(color="rgba(128,128,128,0.9)", width=1, dash="dash"))
    fig.update_xaxes(title_text="Anteil der zweiten Sorte (%)", tickvals=list(anteile))
    fig.update_yaxes(title_text="Ergebnis (Euro je Tag)")
    return _basis(fig, 400)


def bild_haeufigkeit(links, zaehler, breite: float = 0.1) -> go.Figure:
    """Häufigkeit des Vorsprungs über die Zufallsfälle; feste Achsen, damit die Einstellungen vergleichbar sind."""
    mitte = [a + breite / 2 for a in links]
    namen = [f"{de(a, 1)} bis {de(a + breite, 1)} Euro" for a in links]
    namen[-1] = f"über {de(links[-1], 1)} Euro"
    fig = go.Figure(go.Bar(x=mitte, y=list(zaehler), width=[breite * 0.92] * len(links), marker_color=C.COLOR_BALKEN, customdata=namen,
                           hovertemplate="%{customdata}: %{y} Fälle<extra></extra>"))
    fig.update_xaxes(title_text="Vorsprung des gemeinsamen Plans vor der besseren Regel (Euro je Tag)", range=[0, links[-1] + breite],
                     tickvals=[round(0.2 * i, 1) for i in range(9)], ticktext=[de(0.2 * i, 1) for i in range(9)])
    fig.update_yaxes(title_text="Zufallsfälle", range=[0, 100])
    return _basis(fig, 340)
