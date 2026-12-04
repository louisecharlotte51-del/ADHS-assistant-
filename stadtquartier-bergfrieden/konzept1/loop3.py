"""
Stand 3 – Loop als echter Weg: kürzester Pfad durch den öffentlichen Raum zwischen den Orten (Raster 3 m, Dijkstra).
Häuser, Kanal, Gleise und Bestandsbauten sind gesperrt, Höfe sind erlaubt, aber teurer als Straße, Platz und Park.
Aufruf: python3 loop3.py -> loop3.json (wird von plaene3 gelesen)
"""
import heapq, json, os
import numpy as np
import shapely
from shapely.geometry import shape, LineString, Point
from shapely.ops import unary_union
import felder3 as F3
import plaene as PL
import station as ST
import ufer as U

HIER = os.path.dirname(os.path.abspath(__file__))
R, X0, Y0, X1, Y1 = 3.0, 390990, 5813150, 391620, 5814120
xs, ys = np.arange(X0, X1, R) + R / 2, np.arange(Y0, Y1, R) + R / 2
GX, GY = np.meshgrid(xs, ys)


def maske(g):
    return shapely.contains_xy(g, GX, GY) if not g.is_empty else np.zeros(GX.shape, bool)


hs = json.load(open(os.path.join(HIER, "bebauung3.json")))["haeuser"]
GEB = unary_union([shape(h["geo"]) for h in hs])
FELD = unary_union([P for n, q, P in F3.FELDER])
oeff = unary_union([F3.PLAETZE, unary_union([g for n, g in PL.PARKS]), F3.WALD, PL.ACHSE_EW, U.UFERWEG, U.STEG, U.DECKS,
                    ST.DECKEL, ST.BRUECKE_W, ST.BRUECKE_O, F3.WALDBRUECKE, F3.WEST2.buffer(6), PL.GA.buffer(6), F3.E.KOMTUR_ACHSE.buffer(14)] +
                   [g.buffer(PL.BREITE(n) / 2) for n, g in PL.STRASSEN.items()] + [l.buffer(max(b, 4) / 2) for k, l, b in PL.WEGE])
frei_wasser = unary_union([U.STEG, U.DECKS, F3.WALDBRUECKE, U.BUCHT])
sperre = unary_union([GEB.buffer(3), unary_union([g for g, n in PL.KONTEXT]).difference(F3.WEST2.buffer(5)),
                      PL.WASSER.difference(frei_wasser), ST.EINSCHNITT.union(ST.A100_TROG).difference(ST.DECKEL).difference(ST.BRUECKE_W).difference(ST.BRUECKE_O)])

KOST = np.full(GX.shape, 8.0)          # Umgebung: möglich, aber teuer
KOST[maske(FELD)] = 1.6                # Höfe: halböffentlich, erlaubt (Hofkette)
KOST[maske(oeff)] = 1.0                # Straße, Platz, Park, Wald, Ufer
KOST[maske(sperre)] = np.inf


def zelle(x, y):
    return int((y - Y0) // R), int((x - X0) // R)


def pfad(a, b):
    """Dijkstra mit 8 Nachbarn; Rückgabe als Liste von Weltkoordinaten."""
    ny, nx = KOST.shape
    s, z = zelle(*a), zelle(*b)
    for p in (s, z):
        assert np.isfinite(KOST[p]), f"Ort liegt in gesperrter Fläche: {p}"
    dist = {s: 0.0}
    vor = {}
    q = [(0.0, s)]
    nb = [(-1, -1), (-1, 0), (-1, 1), (0, -1), (0, 1), (1, -1), (1, 0), (1, 1)]
    while q:
        d, u = heapq.heappop(q)
        if u == z:
            break
        if d > dist.get(u, np.inf):
            continue
        for dy, dx in nb:
            v = (u[0] + dy, u[1] + dx)
            if not (0 <= v[0] < ny and 0 <= v[1] < nx) or not np.isfinite(KOST[v]):
                continue
            nd = d + (1.4142 if dy and dx else 1.0) * 0.5 * (KOST[u] + KOST[v])
            if nd < dist.get(v, np.inf):
                dist[v], vor[v] = nd, u
                heapq.heappush(q, (nd, v))
    w, out = z, []
    while w != s:
        out.append((xs[w[1]], ys[w[0]]))
        w = vor[w]
    return [(xs[s[1]], ys[s[0]])] + out[::-1]


_bp, _ep = F3.BAHNHOFSPLATZ.centroid, F3.EINGANGSPLATZ.centroid
STATIONEN = [("Bahnhofsplatz", (_bp.x, _bp.y)), ("Deckel", ST.w(-60, -60)), ("Westachse", (391100, 5813940)),
             ("Schulpark", (F3.ORTE["Schulpark"].x, F3.ORTE["Schulpark"].y)), ("Hauptplatz", (F3.ORTE["Hauptplatz"].x, F3.ORTE["Hauptplatz"].y)),
             ("Waldlichtung", (391150, 5813395)), ("Waldbrücke", (F3.WALDBRUECKE.centroid.x, F3.WALDBRUECKE.centroid.y)),
             ("Badebucht", (U.BUCHT.centroid.x, U.BUCHT.centroid.y + 10)), ("Ufer Ost", (391520, 5813236)),
             ("Gartenplatz", (F3.ORTE["Gartenplatz"].x, F3.ORTE["Gartenplatz"].y)), ("Eingangsplatz", (_ep.x, _ep.y)),
             ("Bahnhofsplatz", (_bp.x, _bp.y))]


def frei_naechst(p):
    """Ort auf die nächste begehbare Zelle schieben."""
    r, c = zelle(*p)
    ok = np.argwhere(np.isfinite(KOST))
    i = np.argmin((ok[:, 0] - r) ** 2 + (ok[:, 1] - c) ** 2)
    return xs[ok[i][1]], ys[ok[i][0]]


if __name__ == "__main__":
    # Skizzenlinie aus felder3 behalten, alle 35 m eine Stütze; nur zwischen benachbarten Stützen um die Häuser herum routen
    skizze = F3.LOOP
    stuetzen = [skizze.interpolate(d) for d in np.arange(0, skizze.length, 35)] + [Point(skizze.coords[-1])]
    stuetzen = [p for i, p in enumerate(stuetzen) if i in (0, len(stuetzen) - 1) or np.isfinite(KOST[zelle(p.x, p.y)])]  # gesperrte Stützen auslassen
    pts = []
    for a, b in zip(stuetzen, stuetzen[1:]):
        seg = pfad(frei_naechst((a.x, a.y)), frei_naechst((b.x, b.y)))
        pts += seg if not pts else seg[1:]
    sauber, wo = [], {}                    # Stichwege (hin und zurück) entfernen: Rücksprung auf eine Zelle der letzten 60 Punkte
    for p in pts:
        k = zelle(*p)
        if k in wo and len(sauber) - wo[k] < 60:
            for q in sauber[wo[k] + 1:]:
                wo.pop(zelle(*q), None)
            sauber = sauber[:wo[k] + 1]
            continue
        wo[k] = len(sauber)
        sauber.append(p)
    pts = sauber
    roh = LineString(pts).simplify(3)
    glatt = LineString(F3.glatt(list(roh.coords), 3))
    konflikt = glatt.intersection(GEB.buffer(0.5)).length
    print("Loop", round(glatt.length), "m · in Häusern", round(konflikt, 1), "m")
    json.dump(dict(loop=[[round(x, 1), round(y, 1)] for x, y in glatt.coords], stationen=[n for n, p in STATIONEN],
                   laenge=round(glatt.length)), open(os.path.join(HIER, "loop3.json"), "w"))
