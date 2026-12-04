"""
Szene Stand 3 für Blender (blender_k1.py --k3 --diagramm): lokale Koordinaten um ORIGIN (391250, 5813550), Meter, z nach oben.
Quelle: bebauung3.json, felder3 (Plätze, Wald, Wasserader), loop3.json, station, ufer.
Aufruf: python3 szene_k3.py -> 3d/szene_k3.json
"""
import json, os
import numpy as np
import shapely
from shapely.geometry import shape, Polygon, LineString, Point, box
from shapely.ops import unary_union
import plaene as PL
from plaene import PARKS, GEBIET, ST, hoehe
from bebauung import E, HIER
import felder3 as F3
import ufer as U

OX, OY = 391250.0, 5813550.0
OUT = os.path.join(HIER, "3d")
CLIP = box(390900, 5813150, 391620, 5814260)


def ring(p):
    return [[round(x - OX, 2), round(y - OY, 2)] for x, y in list(p.exterior.coords)[:-1]]


def flaeche(g, art, z=0.0):
    g = g.intersection(CLIP).buffer(0)
    out = []
    for p in getattr(g, "geoms", [g]):
        if p.geom_type != "Polygon" or p.area < 1:
            continue
        tri = shapely.constrained_delaunay_triangles(p.simplify(0.3))
        v, f, idx = [], [], {}
        for t in tri.geoms:
            ids = []
            for x, y in list(t.exterior.coords)[:3]:
                k = (round(x, 2), round(y, 2))
                if k not in idx:
                    idx[k] = len(v) // 2
                    v += [round(x - OX, 2), round(y - OY, 2)]
                ids.append(idx[k])
            f += ids
        out.append(dict(art=art, z=z, v=v, f=f))
    return out


hs = json.load(open(os.path.join(HIER, "bebauung3.json")))["haeuser"]
geb = unary_union([shape(h["geo"]) for h in hs])
LOOP = LineString(json.load(open(os.path.join(HIER, "loop3.json")))["loop"])
FELD_U = unary_union([P for n, q, P in F3.FELDER])
strassen = unary_union([g.buffer(PL.BREITE(n) / 2, cap_style=2) for n, g in PL.STRASSEN.items()] +
                       [F3.WEST2.buffer(4, cap_style=2), E.KOMTUR_ACHSE.buffer(11, cap_style=2).intersection(GEBIET.buffer(30))])
grube = ST.EINSCHNITT.union(ST.A100_TROG).intersection(CLIP)
boden = CLIP.difference(grube).difference(U.BUCHT).difference(PL.WASSER)
wald = F3.WALD
parks = unary_union([g for n, g in PARKS if n != "Stadtwald"]).union(PL.ACHSE_EW).difference(wald)
plaetze = F3.PLAETZE.union(U.UFERWEG)
loop = LOOP.buffer(2.0).difference(geb)
bach = F3.WASSERADER.buffer(1.2).difference(geb).difference(grube)

S = dict(flaechen=[], haeuser=[], kontext=[], baeume=[], station={}, kameras={})
F = S["flaechen"]
F += flaeche(boden.difference(FELD_U).difference(strassen).difference(parks).difference(wald).difference(plaetze), "umgebung")
F += flaeche(PL.E.FELD.difference(grube), "feld")
F += flaeche(strassen.difference(grube).difference(plaetze), "asphalt", 0.02)
F += flaeche(FELD_U.difference(geb).difference(plaetze).difference(parks).difference(wald), "garten", 0.03)
F += flaeche(plaetze.difference(grube.difference(ST.DECKEL)), "platz", 0.05)
F += flaeche(parks.difference(plaetze), "wiese", 0.05)
F += flaeche(wald.difference(strassen.difference(F3.WALDBRUECKE)), "wald", 0.06)
F += flaeche(PL.WASSER, "wasser", -1.0)
F += flaeche(bach, "wasser", 0.1)
F += flaeche(loop, "loop", 0.14)
F += flaeche(U.DECKS.union(U.STEG), "bruecke", 0.5)
F += flaeche(F3.WALDBRUECKE.intersection(strassen), "wald", 0.6)
F += flaeche(ST.HANG, "wiese", 0.05)
for b in (ST.BRUECKE_W, ST.BRUECKE_O):
    F += flaeche(b, "bruecke", 0.6)

for h in hs:
    g = shape(h["geo"])
    z0 = round(hoehe(h["sockel"]), 2) if h.get("sockel") else 0.0
    for p in getattr(g, "geoms", [g]):
        S["haeuser"].append(dict(ring=ring(p), g=h["g"], z0=z0, h=round(hoehe(h["g"]), 2), typ=h["typ"], q=h["quartier"], eg=h["eg"]))
for g, n in PL.KONTEXT:
    if g.intersects(CLIP):
        for p in getattr(g, "geoms", [g]):
            if p.geom_type == "Polygon":
                S["kontext"].append(dict(ring=ring(p.simplify(0.4)), h=round(hoehe(n), 1)))

# Bäume: Bestand, Parks locker, Wald dicht, Alleen an Komtur- und Westachse
bm = [(p, 3.2) for p in PL.BAEUME if p.within(CLIP) and not p.within(FELD_U)]
for n, g in PARKS:
    if n != "Stadtwald":
        bm += PL.baumraster(g.difference(wald).buffer(-3), 13, 0.4, seed=len(n) + int(g.area) % 97, aus=bach.buffer(3).union(loop.buffer(2)))
bm += PL.baumraster(wald.buffer(-2), 7, 0.85, seed=11, aus=geb.buffer(3).union(loop.buffer(1.5)))
bm += PL.reihe_baeume(E.KOMTUR_ACHSE.intersection(GEBIET.buffer(20)), 13, 7.5) + PL.reihe_baeume(E.KOMTUR_ACHSE.intersection(GEBIET.buffer(20)), 13, -7.5)
bm += PL.reihe_baeume(F3.WEST2, 14, 6)
bm += [(p, 3) for p, r in PL.baumraster(F3.BAHNHOFSPLATZ.buffer(-6), 13, 0.6, seed=5)]
# Morph im Freiraum der Felder: Q1 ohne (Gartendach), Q2 Park, Q3 Wald, Q4/Q5 locker
DICHTE = {"2": (10, 0.75), "3": (6, 0.95), "4": (14, 0.45), "5": (14, 0.45)}
for n, q, P in F3.FELDER:
    if q in DICHTE:
        a_, d_ = DICHTE[q]
        bm += PL.baumraster(P.difference(geb.buffer(4)).buffer(-1.5), a_, d_, seed=len(n) * 13 + 7, aus=loop.buffer(1.5).union(bach.buffer(2)))
S["baeume"] = [[round(p.x - OX, 1), round(p.y - OY, 1), round(6 + r * 2.4, 1)] for p, r in bm
               if not p.within(geb.buffer(2.5)) and not p.within(loop) and not p.within(PL.WASSER)]

_rows = []
for su in np.linspace(-1, 1, 41):                       # Blattdach als Gitterschale (wie Stand 2)
    u = su * ST.DACH_A
    hb = ST.DACH_B * (1 - su ** 2) ** 0.75
    row = []
    for sv in np.linspace(-1, 1, 11):
        x, y = ST.w(u, ST.DACH_VC + sv * hb)
        z = 7 + 15 * (1 - su ** 2) * (1 - 0.45 * sv ** 2) + 4 * np.sin(3 * np.pi * (su + 1) / 2) ** 2 * (1 - abs(su))
        row.append([round(x - OX, 2), round(y - OY, 2), round(float(z), 2)])
    _rows.append(row)
S["station"] = dict(dach_grid=_rows, halle=ring(ST.HALLE), dach=ring(ST.DACH.simplify(0.5)), kioske=[ring(k) for k in ST.KIOSKE],
                    radstation=ring(ST.RADSTATION), grube=[ring(p) for p in getattr(grube, "geoms", [grube])], deckel=ring(ST.DECKEL),
                    bahnsteig=ring(ST.BAHNSTEIG), gleise=[[[round(x - OX, 1), round(y - OY, 1)] for x, y in l.coords] for l in ST.GLEISE], winkel=-26)
S["ufer"] = dict(bucht=ring(U.BUCHT), badeschiff=ring(U.BADESCHIFF), kran=ring(U.KRAN))
S["station"]["stiel"] = ring(ST.STIEL)
# Menschen: Plätze dicht, Loop und Parks locker (lebendig, aber Diagramm)
import random as _r
_rnd = _r.Random(4)
_menschen = []
for flaeche, n in ((F3.BAHNHOFSPLATZ.union(F3.TEPPICH).union(F3.EINGANGSPLATZ), 90), (loop, 160), (parks.difference(geb.buffer(2)), 140),
                   (FELD_U.difference(geb.buffer(3)), 120), (U.UFERWEG, 40)):
    x0, y0, x1, y1 = flaeche.bounds
    k = 0
    while k < n:
        p = Point(_rnd.uniform(x0, x1), _rnd.uniform(y0, y1))
        if p.within(flaeche) and p.intersects(CLIP):
            _menschen.append([round(p.x - OX, 1), round(p.y - OY, 1), round(_rnd.uniform(1.55, 1.85), 2)])
            k += 1
S["menschen"] = _menschen


def kam(name, pos, ziel, linse, z=1.7, zz=None, ortho=None):
    S["kameras"][name] = dict(pos=[round(pos[0] - OX, 1), round(pos[1] - OY, 1), z],
                              ziel=[round(ziel[0] - OX, 1), round(ziel[1] - OY, 1), zz if zz is not None else z], linse=linse, ortho=ortho)


_bp = F3.BAHNHOFSPLATZ.centroid
kam("luft", (391110, 5812960), (391280, 5813600), 50, z=640, zz=0, ortho=1150)                     # Axonometrie von Süden
kam("bahnhofsplatz", ST.w(27, -203), ST.w(30, -60), 16, z=1.7, zz=17)                                 # vom Teppich durchs Tor zu Platz, Turm, Dach
_hp = F3.ORTE["Hauptplatz"]
kam("hauptplatz", (_hp.x + 14, _hp.y - 10), (_hp.x - 80, _hp.y + 12), 20, z=1.7, zz=6)              # im Park: über Bach und Platz zu den Villen
kam("waldhaeuser", (391160, 5813478), (391120, 5813400), 20, z=1.7, zz=5)                             # aus der Lichtung zu den Hausgruppen
_kp = [Point(k["pos"][0] + OX, k["pos"][1] + OY) for k in S["kameras"].values() if not k["ortho"]]
S["baeume"] = [b for b in S["baeume"] if min(Point(b[0] + OX, b[1] + OY).distance(p) for p in _kp) > 12]   # keine Bäume vor der Linse
S["menschen"] = [m for m in S["menschen"] if min(Point(m[0] + OX, m[1] + OY).distance(p) for p in _kp) > 14]
os.makedirs(OUT, exist_ok=True)
json.dump(S, open(os.path.join(OUT, "szene_k3.json"), "w"))
print("Flächen", len(F), "Häuser", len(S["haeuser"]), "Kontext", len(S["kontext"]), "Bäume", len(S["baeume"]))
