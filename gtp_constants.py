"""Konstanten: feste Annahmen und Messgrößen (oben, im Erzeuger-Hash), danach Regler, Presets und Farben (nur Oberfläche)."""

# --- Modell (Teil des Erzeuger-Hashs der vorgerechneten Daten) ----------------------------------------------------------------------------
LINIEN = ("A", "B", "C", "D", "E")
GEWINN = (9.0, 7.0, 5.0, 4.0, 2.0)          # Gewinn der ersten Sorte je Linie in Euro (gemeinsames Beispiel der Linie)
STRAFE = 10.0                               # Euro, die ein kontrollierter Gegner zahlt
FOLGESCHADEN = 0.5                          # der Betreiber verliert (1 + Folgeschaden) mal den Gewinn
GEWINN_MIN, GEWINN_MAX = 2.0, 10.0          # Zufallsfälle: Gewinn je Linie gleichverteilt in diesem Bereich
TOL = 1e-7                                  # zwei Ziele sind für den Gegner gleich gut, wenn sie höchstens so weit auseinanderliegen (die Pläne selbst sind bis auf Rundung exakt)

# Vorgerechnetes Raster der ersten Ansicht: Anteil der zweiten Sorte in Prozent und ihre Verschiedenheit
ANTEILE = (10, 15, 20, 25, 30, 35, 40, 45, 50)
VERSCHIEDENHEITEN = (0.0, 0.1, 0.2, 0.3, 0.4, 0.5, 0.6, 0.7, 0.8, 0.9, 1.0)

# Zufallsfälle der zweiten Ansicht
SORTEN_ZAHLEN = (2, 3, 5)
VERSCHIEDENHEITEN_ZUFALL = (0.25, 0.5, 1.0)
FAELLE = 100
STROM_NAME = ("gtp", "raster")              # Bezeichnung der Zufallsströme (je Sortenzahl, Verschiedenheit und Fall ein eigener)

# Alle Reihenfolgen der fünf Gewinne als zweite Sorte (README)
ANTEILE_REIHENFOLGEN = (20, 30, 40, 50)

# Schwellen der Auswertung (Euro je Tag)
GLEICH = 0.005                              # darunter gelten zwei Werte als gleich (beide runden auf denselben Cent-Betrag des Unterschieds)
KNAPP = 0.1                                 # bis hierher „fast so gut“

# --- ab hier nicht mehr im Erzeuger-Hash (Oberfläche) ---------------------------------------------------------------------------------------
ANTEIL_MIN, ANTEIL_MAX, ANTEIL_SCHRITT, DEFAULT_ANTEIL = 10, 50, 5, 30
DEFAULT_VERSCH = 1.0
DEFAULT_SORTEN = 2
DEFAULT_VERSCH_ZUFALL = 1.0

COLOR_GEMEINSAM = "#2F6B65"
COLOR_EINZEL = "#c0504d"
COLOR_HOCH = "#d79b00"
COLOR_BALKEN = "#4c78a8"

PRESETS = {
    "Seltene zweite Sorte": {"anteil": 10, "versch": 1.0},
    "Dazwischen": {"anteil": 30, "versch": 1.0},
    "Gleich häufig": {"anteil": 50, "versch": 1.0},
}
PRESET_DEFAULT = "Dazwischen"
PRESET_HELP = {
    "Seltene zweite Sorte": "10 % der Gegner sind von der zweiten Sorte: Der Plan, der nur die erste Sorte kennt, bringt genauso viel wie der gemeinsame Plan.",
    "Dazwischen": "30 % sind von der zweiten Sorte (Voreinstellung): Beide einfachen Regeln liegen hinter dem gemeinsamen Plan, die bessere um 0,30 Euro je Tag.",
    "Gleich häufig": "Die Sorten sind gleich häufig: Der Plan für den höchsten Gewinn je Linie bringt genauso viel wie der gemeinsame Plan.",
}
