"""Die Texte der App (ein Teil steht wortgleich in der README; tests/test_claims.py vergleicht)."""

from __future__ import annotations

import gtp_constants as C
from gtp_evaluation import de

EINLEITUNG = (
    "Ein Verkehrsbetrieb hat **ein Kontrollteam** für fünf Linien. Wer ohne Fahrschein fahren will, weiß, wie oft wo kontrolliert wird, sucht sich eine Linie aus oder lässt es. "
    "Neu gegenüber der einfachen Kontrolle: Es gibt **zwei Sorten von Gegnern**, für die sich die Linien verschieden lohnen, und am Tag ist nicht zu erkennen, welche Sorte kommt. "
    "Braucht man den **Einsatzplan, der beide Sorten mit ihren Anteilen einrechnet**, oder genügt eine **einfache Regel**?\n\n"
    "Weiter unten: die zwei Reiter **Welche Regel wann?** und **Viele Fälle**, **🚧 Wo die Annahmen enden** und die **📐 Mathematische Formulierung**."
)

ERKLAERUNG = """
1. Der Betreiber legt für jede Linie eine **Kontrollwahrscheinlichkeit** fest (ein Team, zusammen höchstens 100 %). Jede Sorte kennt diese Wahrscheinlichkeiten genau, aber nicht, wo das Team heute ist.
2. Jeder Gegner nimmt die Linie, die ihm am meisten bringt: ihren Gewinn ohne Kontrolle, **minus 10 Euro Strafe** bei Kontrolle. Lohnt sich keine, **verzichtet** er. Bei Gleichstand wählt er zugunsten des Betreibers.
3. Der Betreiber erhält bei Kontrolle die Strafe und verliert sonst das 1,5-Fache des Gewinns (Folgeschaden 0,5). Gezählt wird in Euro je Tag; negativ heißt Schaden.
4. **Gemeinsamer Plan:** rechnet beide Sorten mit ihren Anteilen ein.
5. **Bester Einzelsorten-Plan:** plant, als gäbe es nur eine der Sorten, und nimmt die für die Mischung bessere.
6. **Höchster Gewinn je Linie:** nimmt je Linie den größten Gewinn beider Sorten und plant wie für eine Sorte, ohne die Anteile.
"""

VERWANDTE = (
    "- [Kontrollspiel: sich festlegen und beobachtet werden](https://sebastianhanisch-kontrollspiel-demo.streamlit.app): dieselbe Fahrkartenkontrolle mit **einer** Sorte; dort steht, was das Festlegen bringt.\n"
    "- [Nicht jeder Plan ist erlaubt](https://sebastianhanisch-kontrollplaene-demo.streamlit.app): wann sich Kontrollwahrscheinlichkeiten überhaupt als Einsatzplan fahren lassen.\n"
    "- [Streifen im Netz](https://sebastianhanisch-streifen-im-netz-demo.streamlit.app): Kontrollen als Wege durch ein Netz.\n"
    "- [Nur wenige Tage gesehen](https://sebastianhanisch-wenige-tage-beobachtet-demo.streamlit.app): was bleibt, wenn der Gegner die Wahrscheinlichkeiten nur schätzen kann.\n"
    "- [Ansagen, die auch als Bluff abschrecken](https://sebastianhanisch-kontrollansagen-demo.streamlit.app): was Ankündigungen von Kontrollen wert sind."
)

ANNAHMEN = """
| Annahme | Was das bedeutet |
|---|---|
| Fünf Linien, ein Team, jede Linie darf an jedem Tag kontrolliert werden | Schichten, Fahrwege und andere Vorgaben an den Einsatzplan sind nicht abgebildet. |
| Die Sorten unterscheiden sich nur im Gewinn je Linie | Damit auch im Schaden (1,5 mal Gewinn); die Strafe ist für alle gleich. |
| Der Betreiber kennt die Gewinne und die Anteile genau | Ungenau bekannte Gewinne sind eine andere Frage. |
| Bei Gleichstand wählt der Gegner zugunsten des Betreibers | Die Pläne liegen auf Gleichständen: Der Plan für die erste Sorte allein bringt gegen sie −3,74 Euro je Tag, bei Gleichstand zu Ungunsten des Betreibers nur −4,87. Eine passende winzige Verschiebung der Wahrscheinlichkeiten holt den Unterschied fast ganz zurück. |
| Der Gegner kennt die Kontrollwahrscheinlichkeiten genau | Wie es mit nur wenigen beobachteten Tagen aussieht, zeigt die Demo „Nur wenige Tage gesehen“. |
| Die Größe des Vorsprungs hängt an der Art der Verschiedenheit und am Anteil | Das Beispiel ist gebaut; zum Vergleich dient der Reiter „Viele Fälle“. |
"""

FORMELN = r"""
**Lesehilfe.** Gegeben sind die Gewinne jeder Sorte je Linie, die Anteile der Sorten, die Strafe und der Folgeschaden. Gesucht sind die Kontrollwahrscheinlichkeiten $c_t$, die das mittlere Ergebnis des Betreibers so groß wie möglich machen, wenn jede Sorte darauf für sich am besten antwortet.

| Symbol | Bedeutung |
|---|---|
| $t = 1, \dots, n$ | Linien (hier $n = 5$); $t = 0$ steht für Verzicht |
| $j = 1, \dots, K$ | Sorten der Gegner |
| $p_j$ | Anteil der Sorte $j$ |
| $g_{jt}$ | Gewinn der Sorte $j$ auf Linie $t$ (Euro) |
| $s$ | Strafe (hier 10 Euro) |
| $h$ | Folgeschaden (hier 0,5) |
| $c_t$ | Kontrollwahrscheinlichkeit auf Linie $t$ |
| $a_{jt} \in \{0, 1\}$ | Sorte $j$ wählt $t$ |
| $w_{jtu}$ | das Produkt $a_{jt}\, c_u$, ausmultipliziert als eigene Variable |

**Nutzen.** Sorte $j$ erhält auf Linie $t$ den Nutzen $U_j(t) = g_{jt} - (g_{jt} + s)\, c_t$, beim Verzicht 0. Der Betreiber erhält auf dieser Linie $s\,c_t - (1+h)\, g_{jt}\,(1 - c_t)$, beim Verzicht 0.

**Gemeinsamer Plan** (ein gemischt-ganzzahliges Programm):
$$\max \sum_{j} p_j \sum_{t=1}^{n} \Big( \big(s + (1+h)\, g_{jt}\big)\, w_{jtt} - (1+h)\, g_{jt}\, a_{jt} \Big)$$
unter
$$\sum_{t=1}^{n} c_t \le 1, \quad 0 \le c_t \le 1, \quad \sum_{t=0}^{n} a_{jt} = 1, \quad \sum_{t=0}^{n} w_{jtu} = c_u, \quad \sum_{u=1}^{n} w_{jtu} \le a_{jt}, \quad 0 \le w_{jtu} \le a_{jt},$$
und, damit die gewählte Linie $t$ wirklich die beste der Sorte $j$ ist (auch gegen den Verzicht, für $t = 0$ gegen alle Linien),
$$g_{jt}\, a_{jt} - (g_{jt}+s)\, w_{jtt} \ge g_{ju}\, a_{jt} - (g_{ju}+s)\, w_{jtu} \quad (u \ne t), \qquad g_{jt}\, a_{jt} - (g_{jt}+s)\, w_{jtt} \ge 0,$$
wobei für $t = 0$ die linke Seite 0 ist. Die Bedingung ist mit $w = a \cdot c$ ausmultipliziert, ohne große Hilfskonstante. Das ist eine Umformulierung der Gegnerbedingung, **nicht** das bekannte Verfahren DOBSS, das eine große Konstante verwendet.

**Plan für eine Sorte.** Je möglicher Antwort ein lineares Programm, die beste gewinnt. Mit mehreren Sorten ist die Aufgabe NP-schwer, schon wenn jede Sorte nur zwei Wahlmöglichkeiten hat.

**Gleichstandsregel.** Gibt es mehrere optimale Pläne, zeigt die Demo den mit der größten Wahrscheinlichkeit auf Linie A, dann auf B und so weiter. Beim Einzelsorten-Plan zählen alle Pläne, die gegen die jeweilige Sorte allein optimal sind; unter ihnen gewinnt der beste auf der Mischung. Die Pläne werden dafür ohne gelockerten Zielwert als Ecken der zulässigen Menge berechnet, weil sie genau auf den Gleichständen der Gegner liegen.

**Literatur.**
- V. Conitzer, T. Sandholm: *Computing the optimal strategy to commit to*, ACM Conference on Electronic Commerce 2006 (Volltext gelesen): Gleichstand zugunsten dessen, der sich festlegt; ein lineares Programm je Antwort; mit mehreren Sorten NP-schwer.
- P. Paruchuri, J. P. Pearce, J. Marecki, M. Tambe, F. Ordóñez, S. Kraus: *Playing games for security: An efficient exact algorithm for solving Bayesian Stackelberg games*, AAMAS 2008 (Volltext gelesen): DOBSS, ein gemischt-ganzzahliges Programm für Sorten mit bekannten Anteilen, dort bis 14 Sorten gemessen.
- Z. Yin, A. X. Jiang, M. P. Johnson, M. Tambe, C. Kiekintveld, K. Leyton-Brown, T. Sandholm, J. P. Sullivan: *TRUSTS: Scheduling randomized patrols for fare inspection in transit systems*, Konferenzfassung 2012 (in Teilen gelesen): Die bekannte Arbeit zur Fahrkartenkontrolle rechnet ein anderes Spiel, nämlich viele Fahrgäste, die je kaufen oder nicht, und die die Kontrollwahrscheinlichkeit genau kennen.

Keine der gelesenen Stellen vergleicht den gemeinsamen Plan mit einfachen Regeln; der Vergleich hier ist eine eigene Messung.
"""


def fachteil_werte(daten: dict, faelle: dict) -> dict:
    """Zwei Zahlen für den Fachteil, aus den vorgerechneten Daten: die Spanne der Obergrenze und wie oft der Plan für die mittlere Sorte beide Regeln schlägt."""
    sichtbar = [z["sichtbar"] for z in daten.values()]
    im_beispiel = sum(1 for z in daten.values() if z["mittel"] > max(z["einzel"]["wert"], z["hoch"]["wert"]) + 1e-6)
    zufall = [zelle for key, zelle in faelle.items() if not key.endswith("haelfte")]
    im_zufall = sum(1 for zelle in zufall for m, e, h in zip(zelle["mittel"], zelle["einzel"], zelle["hoch"]) if m > max(e, h) + 1e-6)
    return {"sichtbar_min": min(sichtbar), "sichtbar_max": max(sichtbar), "beispiel": im_beispiel, "beispiel_von": len(daten),
            "zufall": im_zufall, "zufall_von": sum(len(z["mittel"]) for z in zufall)}


def mittel_saetze(w: dict) -> tuple[str, str]:
    im_beispiel = f"in keiner der {w['beispiel_von']} Einstellungen" if w["beispiel"] == 0 else f"in {w['beispiel']} von {w['beispiel_von']} Einstellungen"
    return im_beispiel, f"in {w['zufall']} von {w['zufall_von']} Fällen"


def fachteil_zahlen(daten: dict, faelle: dict) -> str:
    w = fachteil_werte(daten, faelle)
    im_beispiel, im_zufall = mittel_saetze(w)
    return (
        f"**Zwei Vergleichsgrößen.** Könnte der Betreiber die Sorte vorab erkennen und für jede einzeln festlegen, läge das Ergebnis im Beispiel (alle Einstellungen des ersten Reiters) "
        f"zwischen {de(w['sichtbar_max'])} und {de(w['sichtbar_min'])} Euro je Tag; diese Wahl hat er nicht. Für die nach Anteilen **gemittelten Gewinne** zu planen, ist im Beispiel "
        f"{im_beispiel} besser als beide einfachen Regeln, in den Zufallsfällen {im_zufall}."
    )


def sorten_text() -> str:
    """Die Gewinne der zwei Sorten bei voller Verschiedenheit, als Text für README und Tests."""
    erste = ", ".join(de(g, 0) for g in C.GEWINN)
    zweite = ", ".join(de(g, 0) for g in C.GEWINN[::-1])
    return f"{erste} Euro und {zweite} Euro"
