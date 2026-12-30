"""Die drei Einsatzpläne: gemeinsamer Plan, bester Einzelsorten-Plan, Plan für den höchsten Gewinn je Linie (scipy, HiGHS).

Die App rechnet hier nichts live; gtp_experiments benutzt diese Funktionen beim Vorrechnen, die Tests prüfen die gespeicherten Werte auf anderen Wegen.

Gemeinsamer Plan: ein gemischt-ganzzahliges Programm ohne große Hilfskonstante. a[j][t] sagt, ob Sorte j die Linie t wählt (t = n: Verzicht), w[j][t][u] = a[j][t] c[u]
ist die ausmultiplizierte Kontrollwahrscheinlichkeit. Danach wird für die gefundenen Antworten ein lineares Programm nachgerechnet.
Die gespeicherten Pläne (Gleichstandsregel) kommen aus kanonisch: Aufzählung der Ecken je Antwortprofil, ohne Löser."""

from __future__ import annotations

import itertools

import numpy as np
from scipy.optimize import Bounds, LinearConstraint, linprog, milp
from scipy.sparse import csr_matrix

import gtp_constants as C
import gtp_game as G

TEAMS = 1.0
_WERT_TOL = 1e-6
_ECKE_TOL = 1e-9        # Rechenrundung beim Lösen der Eckengleichungen


def _parameter(g):
    """Gegnernutzen = gu + c (gk - gu), Betreiberwert = bu + c (bk - bu)."""
    g = np.asarray(g, float)
    s = np.full(len(g), C.STRAFE)
    return s, -(1.0 + C.FOLGESCHADEN) * g, -s, g


def profil_lp(gewinne, p, profil, pflicht=None):
    """LP bei festem Antwortprofil (je Sorte eine Linie, -1 = Verzicht). Rückgabe (Wert, c) oder (-inf, None).

    pflicht=(Sorte, Wert): der Betreiberwert gegen diese Sorte muss mindestens Wert sein."""
    n = len(gewinne[0])
    a, b, obj, konst = _ungleichungen(gewinne, p, profil, pflicht)
    if a is None:
        return -np.inf, None
    res = linprog(obj, A_ub=a, b_ub=b, bounds=[(0, 1)] * n, method="highs")
    if res.status != 0:
        return -np.inf, None
    return float(-(obj @ res.x) + konst), res.x


def _ungleichungen(gewinne, p, profil, pflicht=None):
    """Das Antwortprofil als A c <= b (mit Summe c <= 1) und der Wert darauf: -(obj @ c) + konst. A ist None, wenn die Pflicht beim Verzicht nicht erfüllbar ist."""
    n = len(gewinne[0])
    a, b = [np.ones(n)], [TEAMS]
    obj, konst = np.zeros(n), 0.0
    for th, (g, pi, j) in enumerate(zip(gewinne, p, profil)):
        bk, bu, gk, gu = _parameter(g)
        diff = gk - gu
        for t in range(n):
            if t == j:
                continue
            z = np.zeros(n)
            z[t] += diff[t]
            if j >= 0:
                z[j] -= diff[j]
            a.append(z)
            b.append((gu[j] if j >= 0 else 0.0) - gu[t])
        if j >= 0:
            z = np.zeros(n)
            z[j] = -diff[j]
            a.append(z)
            b.append(gu[j])
            obj[j] -= pi * (bk[j] - bu[j])
            konst += pi * bu[j]
        if pflicht is not None and pflicht[0] == th:
            if j >= 0:
                z = np.zeros(n)
                z[j] = -(bk[j] - bu[j])
                a.append(z)
                b.append(bu[j] - pflicht[1])
            elif pflicht[1] > _ECKE_TOL:
                return None, None, None, None
    return np.array(a), np.array(b), obj, konst


def milp_plan(gewinne, p, pflicht=None):
    """Gemeinsamer Plan als gemischt-ganzzahliges Programm. Rückgabe (Wert, c, Antwortprofil)."""
    liste = [_parameter(g) for g in gewinne]
    n, K = len(gewinne[0]), len(liste)
    J = n + 1
    block = J + J * n
    N = n + K * block
    zeilen, spalten, werte, lo, hi = [], [], [], [], []
    nr = 0

    def neb(eintraege, unten, oben):
        nonlocal nr
        for sp, v in eintraege:
            zeilen.append(nr)
            spalten.append(sp)
            werte.append(v)
        lo.append(unten)
        hi.append(oben)
        nr += 1

    obj = np.zeros(N)
    ganz = np.zeros(N)
    neb([(t, 1.0) for t in range(n)], -np.inf, TEAMS)
    for th, ((bk, bu, gk, gu), pi) in enumerate(zip(liste, p)):
        off = n + th * block

        def A(j, off=off):
            return off + j

        def W(j, t, off=off):
            return off + J + j * n + t

        diff = gk - gu
        ganz[off:off + J] = 1
        neb([(A(j), 1.0) for j in range(J)], 1.0, 1.0)
        for t in range(n):
            neb([(W(j, t), 1.0) for j in range(J)] + [(t, -1.0)], 0.0, 0.0)
        for j in range(J):
            neb([(W(j, t), 1.0) for t in range(n)] + [(A(j), -TEAMS)], -np.inf, 0.0)
            for t in range(n):
                neb([(W(j, t), 1.0), (A(j), -1.0)], -np.inf, 0.0)
        wert_th = []
        for j in range(n):
            obj[A(j)] -= pi * bu[j]
            obj[W(j, j)] -= pi * (bk[j] - bu[j])
            wert_th += [(A(j), float(bu[j])), (W(j, j), float(bk[j] - bu[j]))]
        if pflicht is not None and pflicht[0] == th:
            neb(wert_th, pflicht[1] - 1e-7, np.inf)
        for j in range(J):
            eigen = [(A(j), float(gu[j])), (W(j, j), float(diff[j]))] if j < n else []
            for t in range(n):
                if t == j:
                    continue
                neb(eigen + [(A(j), -float(gu[t])), (W(j, t), -float(diff[t]))], 0.0, np.inf)
            if j < n:
                neb(eigen, 0.0, np.inf)
    matrix = csr_matrix((werte, (zeilen, spalten)), shape=(nr, N))
    nebenbed = LinearConstraint(matrix, lo, hi)
    opt = {"time_limit": 60.0, "mip_rel_gap": 1e-9}
    res = milp(obj, integrality=ganz, bounds=Bounds(np.zeros(N), np.ones(N)), constraints=nebenbed, options=opt)
    if res.status != 0:
        res = milp(obj, integrality=ganz, bounds=Bounds(np.zeros(N), np.ones(N)), constraints=nebenbed, options={**opt, "presolve": False})
    if res.status != 0:
        raise RuntimeError(f"kein bewiesenes Optimum: {res.message}")
    profil = []
    for th in range(K):
        off = n + th * block
        j = int(np.argmax(res.x[off:off + J]))
        profil.append(j if j < n else -1)
    return float(-(obj @ res.x)), res.x[:n], tuple(profil)


def loese(gewinne, p, pflicht=None):
    """Bester Plan (Wert, c, Antwortprofil): das ganzzahlige Programm findet die Antworten, das lineare Programm dieses Profils liefert Wert und c.
    Der Wert des ganzzahligen Programms hat eine gröbere Genauigkeit (bis etwa 1e-6 Euro) und dient nur, wenn das lineare Programm scheitert."""
    wert, c, profil = milp_plan(gewinne, p, pflicht)
    wert_lp, c_lp = profil_lp(gewinne, p, profil, pflicht)
    if c_lp is not None and wert_lp >= wert - 1e-4:
        wert, c = wert_lp, c_lp
    return float(wert), np.clip(c, 0.0, 1.0), profil


def profile(n: int, K: int):
    return itertools.product(list(range(n)) + [-1], repeat=K)


def _ecken(a, b):
    """Alle Ecken von {c >= 0, a c <= b}: je n Bedingungen als Gleichungen gelöst, behalten wird, was alle Bedingungen erfüllt."""
    n = a.shape[1]
    a = np.vstack([a, -np.eye(n)])
    b = np.concatenate([b, np.zeros(n)])
    wahl = np.array(list(itertools.combinations(range(len(b)), n)))
    m, r = a[wahl], b[wahl]
    regulaer = np.abs(np.linalg.det(m)) > 1e-8
    x = np.linalg.solve(m[regulaer], r[regulaer][..., None])[..., 0]
    return x[(x @ a.T - b).max(axis=1) <= _ECKE_TOL]


def kanonisch(gewinne, p, pflicht=None):
    """Bester Plan mit Gleichstandsregel: Rückgabe (Wert, c). Unter allen optimalen Plänen die größte Wahrscheinlichkeit auf Linie A, dann auf B und so weiter.

    Ohne Löser und ohne gelockerten Zielwert: Für jedes Antwortprofil werden die Ecken der zulässigen Menge berechnet; der Plan ist eine dieser Ecken. Er liegt damit
    bis auf Rechenrundung genau auf den Gleichständen der Gegner, und seine Bewertung nach Definition (gtp_game) ergibt den Wert der Optimierung. Ein nur
    ungefähr optimaler Plan (Zielwert um 1e-7 gelockert) würde diese Gleichstände brechen. Der Aufwand wächst mit (n+1)^K, gedacht für ein oder zwei Sorten."""
    n = len(gewinne[0])
    plaene, werte = [], []
    for prof in profile(n, len(gewinne)):
        a, b, obj, konst = _ungleichungen(gewinne, p, prof, pflicht)
        if a is None:
            continue
        x = _ecken(a, b)
        if len(x):
            plaene.append(x)
            werte.append(konst - x @ obj)
    if not plaene:
        raise RuntimeError("kein zulässiges Antwortprofil gefunden")
    x, w = np.vstack(plaene), np.concatenate(werte)
    wert = float(w.max())
    x = x[w >= wert - _ECKE_TOL]
    for t in range(n):
        x = x[x[:, t] >= x[:, t].max() - _ECKE_TOL]
    return wert, np.clip(x[0], 0.0, 1.0)


# --- die drei Regeln ----------------------------------------------------------------------------------------------------------------------------
def plan_eine_sorte(g):
    """Plan, wenn es nur eine Sorte gäbe: (Wert gegen sie, c nach der Gleichstandsregel)."""
    return kanonisch([g], [1.0])


def regel_hoch(gewinne, p):
    """„Höchster Gewinn je Linie“: Plan für eine Sorte mit diesen Gewinnen (ohne Anteile), bewertet auf der echten Mischung. Rückgabe (Wert, c)."""
    _, c = plan_eine_sorte(G.hoechster_gewinn(gewinne))
    return G.mischwert(gewinne, p, c), c


def regel_mittel(gewinne, p):
    """Plan für die nach Anteilen gemittelten Gewinne (nur im Fachteil): (Wert auf der Mischung, c)."""
    _, c = plan_eine_sorte(sum(pi * np.asarray(g, float) for g, pi in zip(gewinne, p)))
    return G.mischwert(gewinne, p, c), c


def einzelsorten(gewinne, p):
    """„Bester Einzelsorten-Plan“: unter allen Plänen, die gegen irgendeine einzelne Sorte optimal sind, der mit dem höchsten Wert auf der Mischung;
    bei Gleichstand die kleinste Sortennummer. Rückgabe (Wert, Sorte ab 0, eigener Wert dieser Sorte)."""
    kandidaten = []
    for th, g in enumerate(gewinne):
        eigen = loese([g], [1.0])[0]
        kandidaten.append((loese(gewinne, p, pflicht=(th, eigen))[0], eigen))
    bestes = max(w for w, _ in kandidaten)
    sorte = next(i for i, (w, _) in enumerate(kandidaten) if w >= bestes - _WERT_TOL)
    return kandidaten[sorte][0], sorte, kandidaten[sorte][1]


def sichtbar(gewinne, p) -> float:
    """Obergrenze: Wert, wenn der Betreiber die Sorte sähe und für jede einzeln festlegen könnte."""
    return float(sum(pi * loese([g], [1.0])[0] for g, pi in zip(gewinne, p)))
