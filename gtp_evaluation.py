"""Kennzahlen und Verdikte (reine Funktionen: die App ruft st.<Art>(Text), die Tests prüfen Schwellen und Zahlen an handgesetzten Werten)."""

from __future__ import annotations

from statistics import median

import gtp_constants as C

REGEL_EINZEL = "bester Einzelsorten-Plan"
REGEL_HOCH = "höchster Gewinn je Linie"


def de(x: float, nd: int = 2) -> str:
    """Zahl mit Dezimalkomma; das Minus als Minuszeichen, eine gerundete Null ohne Vorzeichen."""
    x = float(x)
    if round(x, nd) == 0:
        x = 0.0
    return f"{x:.{nd}f}".replace(".", ",").replace("-", "−")


def zeile(anteil: int, delta: float, zelle: dict) -> dict:
    """Flache Sicht auf eine vorgerechnete Zelle: die drei Werte und die für den Einzelsorten-Plan gewählte Sorte (ab 1)."""
    return {"anteil": int(anteil), "delta": float(delta), "gemeinsam": zelle["gemeinsam"]["wert"], "einzel": zelle["einzel"]["wert"],
            "sorte": zelle["einzel"]["sorte"] + 1, "hoch": zelle["hoch"]["wert"]}


def vorsprung(z: dict) -> float:
    """Wie weit der gemeinsame Plan vor der besseren der zwei einfachen Regeln liegt (Euro je Tag, nie negativ bis auf Rundung)."""
    return max(z["gemeinsam"] - max(z["einzel"], z["hoch"]), 0.0)


def verdict_regel(z: dict) -> tuple[str, str]:
    """Verdikt der ersten Ansicht für eine Einstellung."""
    g, e, h = z["gemeinsam"], z["einzel"], z["hoch"]
    einzel_gleich = g - e <= C.GLEICH
    hoch_gleich = g - h <= C.GLEICH
    einzel_name = f"beste Einzelsorten-Plan (hier Plan für Sorte {z['sorte']})"       # steht nach „der“: schwache Endung
    if einzel_gleich and hoch_gleich:
        return "success", f"**Beide einfachen Regeln genügen:** alle drei Pläne bringen {de(g)} Euro je Tag."
    if einzel_gleich:
        return "success", (f"**Eine einfache Regel genügt:** der {einzel_name} bringt {de(e)} Euro je Tag, so viel wie der gemeinsame Plan. "
                           f"Der Plan für den höchsten Gewinn je Linie liegt {de(g - h)} Euro zurück ({de(h)}).")
    if hoch_gleich:
        return "success", (f"**Eine einfache Regel genügt:** der Plan für den höchsten Gewinn je Linie bringt {de(h)} Euro je Tag, so viel wie der gemeinsame Plan. "
                           f"Der {einzel_name} liegt {de(g - e)} Euro zurück ({de(e)}).")
    bester = max(e, h)
    name = f"{REGEL_EINZEL}, hier für Sorte {z['sorte']}" if e >= h else "Plan für den höchsten Gewinn je Linie"    # ohne Artikel: starke Endung
    abstand = g - bester
    if abstand <= C.KNAPP + 1e-9:
        return "info", (f"**Fast so gut:** die bessere einfache Regel ({name}) liegt {de(abstand)} Euro je Tag hinter dem gemeinsamen Plan "
                        f"({de(bester)} gegen {de(g)}).")
    return "warning", (f"**Beide einfachen Regeln liegen zurück:** die bessere ({name}) um {de(abstand)} Euro je Tag "
                       f"({de(bester)} gegen {de(g)} beim gemeinsamen Plan).")


def vorspruenge(zelle: dict) -> list[float]:
    """Vorsprung des gemeinsamen Plans vor der besseren Regel, je Zufallsfall."""
    return [max(g - max(e, h), 0.0) for g, e, h in zip(zelle["gemeinsam"], zelle["einzel"], zelle["hoch"])]


def vor_einzel(zelle: dict) -> list[float]:
    """Vorsprung nur vor dem Einzelsorten-Plan."""
    return [max(g - e, 0.0) for g, e in zip(zelle["gemeinsam"], zelle["einzel"])]


def kennzahlen(werte: list[float]) -> dict:
    n = len(werte)
    return {"n": n, "median": median(werte), "mittel": sum(werte) / n, "maximum": max(werte),
            "knapp": sum(1 for v in werte if v <= C.KNAPP + 1e-9)}


def klassen(werte: list[float], breite: float = 0.1, obergrenze: float = 1.6):
    """Häufigkeiten je Klasse (0, breite], ... für das Bild; die erste Klasse enthält auch die 0, die letzte alles darüber."""
    anzahl = int(round(obergrenze / breite))
    zaehler = [0] * anzahl
    for v in werte:
        i = 0 if v <= breite + 1e-9 else int((v - 1e-9) // breite)
        zaehler[min(i, anzahl - 1)] += 1
    return [round(i * breite, 10) for i in range(anzahl)], zaehler


# --- Tabellenzeilen der README (tests/test_claims.py baut sie aus den Daten neu und sucht sie im Text) -------------------------------------

README_ANTEILE = (10, 20, 30, 40, 50)
README_DELTAS = (0.2, 0.4, 0.6, 0.8, 1.0)


def _prozent(zaehler: int, n: int) -> str:
    return f"{int(100 * zaehler / n + 0.5)} %"


def zeilen_beispiel(daten: dict, anteile=C.ANTEILE) -> list[str]:
    """Je Anteil eine Zeile bei voller Verschiedenheit: die drei Werte und der Vorsprung vor der besseren Regel."""
    aus = []
    for a in anteile:
        z = zeile(a, 1.0, daten[f"{a}|1.0"])
        aus.append(f"| {a} % | {de(z['gemeinsam'])} | {de(z['einzel'])} | {de(z['hoch'])} | {de(vorsprung(z))} |")
    return aus


def zeilen_delta(daten: dict) -> list[str]:
    """Je Anteil eine Zeile: Vorsprung vor der besseren Regel über die Verschiedenheit."""
    return [f"| {a} % | " + " | ".join(de(vorsprung(zeile(a, d, daten[f"{a}|{d:.1f}"]))) for d in README_DELTAS) + " |" for a in C.ANTEILE]


def zeilen_reihenfolgen(reihen: dict, anteile=(20, 30, 40, 50)) -> list[str]:
    """Alle Reihenfolgen der Gewinne als zweite Sorte: Median, Maximum und Anteil bis KNAPP; dahinter der Rang der umgekehrten Reihenfolge."""
    perms = [tuple(p) for p in reihen["reihenfolgen"]]
    umgekehrt = perms.index((4, 3, 2, 1, 0))
    aus = []
    for a in anteile:
        zelle = reihen[str(a)]
        beide, einzel = vorspruenge(zelle), vor_einzel(zelle)
        k, e = kennzahlen(beide), kennzahlen(einzel)
        rang = 1 + sum(1 for v in beide if v > beide[umgekehrt] + 1e-6)
        aus.append(f"| {a} % | {de(k['median'])} / {de(k['maximum'])} / {_prozent(k['knapp'], k['n'])} | {de(e['median'])} / {de(e['maximum'])} | {rang} |")
    return aus


ZUFALL_ZELLEN = ((2, 0.25, False), (2, 0.5, False), (2, 1.0, False), (2, 1.0, True), (3, 0.25, False), (3, 0.5, False), (3, 1.0, False),
                 (5, 0.25, False), (5, 0.5, False), (5, 1.0, False))


def zeile_zufall(faelle: dict, K: int, delta: float, haelfte: bool) -> str:
    zelle = faelle[f"{K}|{delta:.2f}" + ("|haelfte" if haelfte else "")]
    k, e = kennzahlen(vorspruenge(zelle)), kennzahlen(vor_einzel(zelle))
    mittel = [sum(zelle[n]) / len(zelle[n]) for n in ("gemeinsam", "einzel", "hoch")]
    name = f"{de(delta).rstrip('0').rstrip(',')}" + (", je die Hälfte" if haelfte else "")
    return (f"| {K} | {name} | {de(mittel[0])} | {de(mittel[1])} | {de(mittel[2])} | {de(k['mittel'])} / {de(k['median'])} / {de(k['maximum'])} "
            f"| {k['knapp']} von {k['n']} | {de(e['mittel'])} / {de(e['median'])} |")


def zeilen_zufall(faelle: dict) -> list[str]:
    return [zeile_zufall(faelle, *z) for z in ZUFALL_ZELLEN]


def verdict_faelle(k: dict, K: int, einzel_knapp: int) -> tuple[str, str]:
    """Verdikt der zweiten Ansicht: in wie vielen Fällen die bessere der zwei Regeln fast genügt. Welche die bessere ist, steht je Fall erst nach dem Ausrechnen beider
    fest, deshalb nennt der Text auch, wie oft der Einzelsorten-Plan allein so nah liegt (einzel_knapp)."""
    kopf = f"In {k['knapp']} von {k['n']} Zufallsfällen mit {K} Sorten liegt die bessere einfache Regel höchstens {de(C.KNAPP, 1)} Euro je Tag hinter dem gemeinsamen Plan"
    rest = (f"der Median des Vorsprungs ist {de(k['median'])} Euro, der größte Fall {de(k['maximum'])} Euro. "
            f"Welche Regel die bessere ist, steht erst fest, wenn man beide gerechnet hat; der Einzelsorten-Plan allein liegt in {einzel_knapp} von {k['n']} Fällen so nah.")
    if 2 * k["knapp"] >= k["n"]:
        return "success", f"**In der Mehrheit der Fälle kommt die bessere Regel nah heran.** {kopf}; {rest}"
    return "info", f"**Hier lohnt der gemeinsame Plan öfter.** {kopf}, in den übrigen {k['n'] - k['knapp']} weiter; {rest}"
