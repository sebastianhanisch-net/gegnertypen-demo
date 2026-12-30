"""Die vorgerechneten Daten: Beispiel (Anteil x Verschiedenheit), Zufallsfälle, alle Reihenfolgen der zweiten Sorte; mit Erzeuger-Hash.

Neu rechnen: `python tools/make_data.py` im Demo-Ordner. Die Dateien unter data/ tragen den Hash des Rechencodes; passt er nicht, zeigt die App keine Zahlen."""

from __future__ import annotations

import hashlib
import itertools
import json
from pathlib import Path

import numpy as np

import gtp_constants as C
import gtp_game as G
import gtp_solve as S

ROOT = Path(__file__).resolve().parent
DATEN = ROOT / "data"
BEISPIEL_DATEI = DATEN / "beispiel.json"
FAELLE_DATEI = DATEN / "faelle.json"
REIHEN_DATEI = DATEN / "reihenfolgen.json"
QUELLEN_DES_HASHS = ("gtp_constants.py", "gtp_experiments.py", "gtp_game.py", "gtp_rng.py", "gtp_solve.py")
HASH_ENDE = "# --- ab hier nicht mehr im Erzeuger-Hash"


def erzeuger_hash() -> str:
    h = hashlib.sha256()
    for name in QUELLEN_DES_HASHS:
        text = (ROOT / name).read_text(encoding="utf-8").replace("\r\n", "\n")
        if name == "gtp_constants.py":
            text = text.split(HASH_ENDE)[0]
        h.update(name.encode() + b"\0" + text.encode("utf-8") + b"\0")
    return h.hexdigest()[:16]


def _r(x) -> float:
    return round(float(x), 10) + 0.0


def _liste(c) -> list[float]:
    return [_r(x) for x in c]


def _plan(gewinne, wert, c) -> dict:
    return {"wert": _r(wert), "c": _liste(c), "antwort": [G.bewerten(g, c)[1] for g in gewinne]}


def schluessel(anteil: int, delta: float) -> str:
    return f"{int(anteil)}|{delta:.1f}"


def schluessel_faelle(K: int, delta: float, haelfte: bool = False) -> str:
    return f"{int(K)}|{delta:.2f}" + ("|haelfte" if haelfte else "")


# --- Beispiel --------------------------------------------------------------------------------------------------------------------------------
def beispiel_zelle(anteil: int, delta: float) -> dict:
    """Alle drei Pläne (und die Werte für den Fachteil) für einen Anteil (Prozent) der zweiten Sorte und ihre Verschiedenheit."""
    gewinne = G.sorten_beispiel(delta)
    p = np.array([1.0 - anteil / 100.0, anteil / 100.0])
    wert_g, c_g = S.kanonisch(gewinne, p)
    _, sorte, eigen = S.einzelsorten(gewinne, p)
    wert_e, c_e = S.kanonisch(gewinne, p, pflicht=(sorte, eigen))
    wert_h, c_h = S.regel_hoch(gewinne, p)
    wert_m, _ = S.regel_mittel(gewinne, p)
    einzel = _plan(gewinne, wert_e, c_e)
    einzel["sorte"] = int(sorte)
    return {
        "gemeinsam": _plan(gewinne, wert_g, c_g),
        "einzel": einzel,
        "hoch": _plan(gewinne, wert_h, c_h),
        "mittel": _r(wert_m),
        "sichtbar": _r(S.sichtbar(gewinne, p)),
        "gleich": _r(G.mischwert(gewinne, p, np.full(len(C.GEWINN), 1.0 / len(C.GEWINN)))),
    }


def baue_beispiel() -> dict:
    return {schluessel(a, d): beispiel_zelle(a, d) for a in C.ANTEILE for d in C.VERSCHIEDENHEITEN}


# --- Zufallsfälle -----------------------------------------------------------------------------------------------------------------------------
def fall_werte(K: int, delta: float, i: int, haelfte: bool = False) -> dict:
    """Werte eines Zufallsfalls: gemeinsam, einzel, hoch, mittel und der kleinste Anteil. haelfte: gleiche Anteile statt der gezogenen."""
    gewinne, p = G.fall(K, delta, i)
    if haelfte:
        p = np.full(K, 1.0 / K)
    return {
        "gemeinsam": _r(S.loese(gewinne, p)[0]),
        "einzel": _r(S.einzelsorten(gewinne, p)[0]),
        "hoch": _r(S.regel_hoch(gewinne, p)[0]),
        "mittel": _r(S.regel_mittel(gewinne, p)[0]),
        "kleinster_anteil": _r(p.min()),
    }


def faelle_zellen():
    """Alle Zellen als (K, delta, haelfte); die letzte ist die Gegenprobe mit gleichen Anteilen."""
    return [(K, d, False) for K in C.SORTEN_ZAHLEN for d in C.VERSCHIEDENHEITEN_ZUFALL] + [(2, 1.0, True)]


def faelle_zelle(K: int, delta: float, haelfte: bool = False) -> dict:
    zeilen = [fall_werte(K, delta, i, haelfte) for i in range(C.FAELLE)]
    return {feld: [z[feld] for z in zeilen] for feld in zeilen[0]}


def baue_faelle() -> dict:
    return {schluessel_faelle(K, d, h): faelle_zelle(K, d, h) for K, d, h in faelle_zellen()}


# --- alle Reihenfolgen der zweiten Sorte -------------------------------------------------------------------------------------------------------
def reihenfolge_werte(perm, anteil: int) -> dict:
    g = np.array(C.GEWINN, float)
    gewinne = [g, g[list(perm)]]
    p = np.array([1.0 - anteil / 100.0, anteil / 100.0])
    return {"gemeinsam": _r(S.loese(gewinne, p)[0]), "einzel": _r(S.einzelsorten(gewinne, p)[0]), "hoch": _r(S.regel_hoch(gewinne, p)[0])}


def baue_reihenfolgen() -> dict:
    perms = list(itertools.permutations(range(len(C.GEWINN))))
    out = {"reihenfolgen": [list(p) for p in perms]}
    for a in C.ANTEILE_REIHENFOLGEN:
        zeilen = [reihenfolge_werte(p, a) for p in perms]
        out[str(a)] = {feld: [z[feld] for z in zeilen] for feld in zeilen[0]}
    return out


# --- Dateien ------------------------------------------------------------------------------------------------------------------------------------
def schreibe(pfad: Path, inhalt: dict) -> None:
    pfad.parent.mkdir(parents=True, exist_ok=True)
    daten = {"erzeuger_hash": erzeuger_hash(), "daten": inhalt}
    pfad.write_text(json.dumps(daten, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")


def _lade(pfad: Path):
    try:
        daten = json.loads(pfad.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return None
    return daten["daten"] if daten.get("erzeuger_hash") == erzeuger_hash() else None


def lade_beispiel():
    """Die vorgerechneten Werte oder None (Datei fehlt, ist beschädigt oder gehört zu einem anderen Rechencode)."""
    return _lade(BEISPIEL_DATEI)


def lade_faelle():
    return _lade(FAELLE_DATEI)


def lade_reihenfolgen():
    return _lade(REIHEN_DATEI)
