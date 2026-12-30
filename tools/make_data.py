"""Rechnet die Daten unter data/ neu (ein Prozess). Aufruf im Demo-Ordner, mit dem Test-venv:  python tools/make_data.py [beispiel faelle reihenfolgen]

Jede Zeile des Beispiels wird gegengeprüft: der Wert jedes Plans nach der Definition (beste Wahl je Sorte) und gegen die linearen Programme; der gemeinsame Plan
auch gegen die Aufzählung aller Antwortprofile ohne ganzzahliges Programm. In den Zufallsfällen werden keine Pläne gespeichert. Am Ende steht „GESAMT: n Prüfungen, m Fehler“."""

import os
import sys
import time
from pathlib import Path

os.environ.setdefault("OMP_NUM_THREADS", "1")
os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import numpy as np  # noqa: E402

import gtp_experiments as X  # noqa: E402
import gtp_game as G  # noqa: E402
import gtp_solve as S  # noqa: E402

pruefungen = 0
fehler = 0


def pruefe(ok, text):
    global pruefungen, fehler
    pruefungen += 1
    if not ok:
        fehler += 1
        print("FEHLER", text, flush=True)


def aufgezaehlt(gewinne, p):
    return max(S.profil_lp(gewinne, p, prof)[0] for prof in S.profile(5, len(gewinne)))


def main():
    teile = sys.argv[1:] or ["beispiel", "faelle", "reihenfolgen"]
    start = time.time()
    if "beispiel" in teile:
        daten = X.baue_beispiel()
        for key, z in daten.items():
            anteil, delta = int(key.split("|")[0]), float(key.split("|")[1])
            gewinne = G.sorten_beispiel(delta)
            p = np.array([1 - anteil / 100, anteil / 100])
            for name in ("gemeinsam", "einzel", "hoch"):
                pruefe(abs(G.mischwert(gewinne, p, z[name]["c"]) - z[name]["wert"]) < 1e-7, f"{key} {name}: Definition")
            pruefe(abs(aufgezaehlt(gewinne, p) - z["gemeinsam"]["wert"]) < 1e-6, f"{key}: Aufzählung")
            pruefe(abs(S.loese(gewinne, p)[0] - z["gemeinsam"]["wert"]) < 1e-6, f"{key}: ganzzahliges Programm")
            pruefe(abs(S.einzelsorten(gewinne, p)[0] - z["einzel"]["wert"]) < 1e-6, f"{key}: Einzelsorte, lineares Programm")
        X.schreibe(X.BEISPIEL_DATEI, daten)
        print(f"Beispiel geschrieben ({time.time() - start:.0f} s)", flush=True)
    if "faelle" in teile:
        daten = {}
        for K, d, haelfte in X.faelle_zellen():
            t = time.time()
            zelle = X.faelle_zelle(K, d, haelfte)
            daten[X.schluessel_faelle(K, d, haelfte)] = zelle
            for i, (g, e, h) in enumerate(zip(zelle["gemeinsam"], zelle["einzel"], zelle["hoch"])):
                pruefe(g >= max(e, h) - 1e-5, f"K={K} d={d} Fall {i}: gemeinsam unter einer Regel")
            if K == 2:
                for i in range(100):
                    gewinne, p = G.fall(K, d, i)
                    p = np.full(K, 1 / K) if haelfte else p
                    pruefe(abs(aufgezaehlt(gewinne, p) - zelle["gemeinsam"][i]) < 1e-5, f"K={K} d={d} Fall {i}: Aufzählung")
            print(f"Zufallsfälle K={K} delta={d}{' Hälfte' if haelfte else ''}: {time.time() - t:.0f} s", flush=True)
        X.schreibe(X.FAELLE_DATEI, daten)
    if "reihenfolgen" in teile:
        daten = X.baue_reihenfolgen()
        for a in ("20", "30", "40", "50"):
            for i, (g, e, h) in enumerate(zip(daten[a]["gemeinsam"], daten[a]["einzel"], daten[a]["hoch"])):
                pruefe(g >= max(e, h) - 1e-6, f"Reihenfolge {i} Anteil {a}")
        X.schreibe(X.REIHEN_DATEI, daten)
        print("Reihenfolgen geschrieben", flush=True)
    print(f"Laufzeit {time.time() - start:.0f} s")
    print(f"GESAMT: {pruefungen} Prüfungen, {fehler} Fehler")


if __name__ == "__main__":
    main()
