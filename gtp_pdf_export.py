"""PDF-Bericht der aktuellen Einstellung (fpdf2, Standardschrift). Erst auf Klick erzeugt."""

from __future__ import annotations

from fpdf import FPDF

# Zeichen, die die Standardschrift (Latin-1) nicht kennt
ERSATZ = {"→": "->", "≤": "<=", "≥": ">=", "−": "-", "–": "-", "„": '"', "“": '"', "×": "x", "…": "...", "\u00a0": " "}


def latin1(text: str) -> str:
    for alt, neu in ERSATZ.items():
        text = text.replace(alt, neu)
    return text.replace("**", "").encode("latin-1", "replace").decode("latin-1")


def bericht(titel: str, kopf: list[str], spalten: list[str], tabelle: list[list[str]], verdikt: str) -> bytes:
    """`kopf`: Sätze zur Einstellung; `tabelle`: Zeilen mit je einer Zelle pro Spalte; `verdikt`: Text (Fettdruck-Sterne werden entfernt)."""
    pdf = FPDF(orientation="L")
    pdf.set_auto_page_break(auto=True, margin=15)
    pdf.add_page()
    pdf.set_font("Helvetica", "B", 15)
    pdf.multi_cell(0, 8, latin1(titel), new_x="LMARGIN", new_y="NEXT")
    pdf.set_font("Helvetica", "", 10)
    for satz in kopf:
        pdf.multi_cell(0, 5, latin1(satz), new_x="LMARGIN", new_y="NEXT")
    pdf.ln(3)
    breite = [42] + [(pdf.epw - 42) / (len(spalten) - 1)] * (len(spalten) - 1)
    pdf.set_font("Helvetica", "B", 9)
    for text, w in zip(spalten, breite):
        pdf.cell(w, 7, latin1(text), border=1)
    pdf.ln()
    pdf.set_font("Helvetica", "", 9)
    for reihe in tabelle:
        for text, w in zip(reihe, breite):
            pdf.cell(w, 6, latin1(text), border=1)
        pdf.ln()
    pdf.ln(3)
    pdf.set_font("Helvetica", "", 11)
    pdf.multi_cell(0, 6, latin1(verdikt), new_x="LMARGIN", new_y="NEXT")
    pdf.ln(3)
    pdf.set_font("Helvetica", "I", 8)
    pdf.multi_cell(0, 4, latin1("Demo von Sebastian Hanisch, sebastianhanisch.net. Gewinne, Strafe, Folgeschaden und Anteile sind erfundene Modellannahmen, keine Aussagen über "
                                "echte Fahrgäste oder Betriebe. Die Werte sind vorgerechnet."), new_x="LMARGIN", new_y="NEXT")
    return bytes(pdf.output())
