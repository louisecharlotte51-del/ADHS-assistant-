"""
Stand 7 – Piktos auf dem Plan „Grüne Adern“ 1:1000 (echte Geometrie aus out7/plan7.json), Designsystem wie piktos3–6.
  K Kreislauf (Herz, Aorta, Adern, Kapillaren, Venen, Niere)   V Verkehr (Bewegungsader, Gegenverkehr, Einbiegen, Rad, Fuß, Eingänge)
  R Regeln (18/14 m, 5 m Einrückung, Platz am Weg, Geschosse, Gewerbe-EG, Axo)   O Öffentlich / halböffentlich / privat
  W Wasser   N Orte
Ausgabe: out7/pikto/pikto_<Serie>.svg/.pdf und out7/pikto_ai/<Serie>/<Kachel>.svg. Aufruf: python3 piktos7.py   (nach stand7_einlesen.py)
"""
import json, os
from shapely.geometry import Polygon, Point, LineString, box
from shapely.ops import unary_union
from shapely import affinity
import piktos3 as P3
import piktos4 as P4
import piktos5 as P5
import piktos6 as P6
from piktos3 import C, geo, linie, kreis, text

HIER = os.path.dirname(os.path.abspath(__file__))
P3.OUT = P4.OUT = os.path.join(HIER, "out7", "pikto")
P4.OUT_AI = os.path.join(HIER, "out7", "pikto_ai")
D = json.load(open(os.path.join(HIER, "out7", "plan7.json")))
HAUS = {h["id"]: Polygon(h["ring"]).buffer(0) for h in D["haeuser"]}
G = {h["id"]: h["G"] for h in D["haeuser"]}
BODEN = [(tuple(b["farbe"]), Polygon(b["ring"]).buffer(0).simplify(0.6), b["wasser"]) for b in sorted(D["boden"], key=lambda b: b["ordnung"])]
P6.BODEN, P6.HAUS, P6.STATION = BODEN, HAUS, []                        # Kachel aus piktos6 zeichnet jetzt Stand 7
Kachel = P6.Kachel
ROEM = {3: "III", 4: "IV", 5: "V", 6: "VI"}

# ---------------------------------------------------------------- Geometrie aus dem Plan
GEB = unary_union(list(HAUS.values()))
QUARTIER = unary_union([GEB.convex_hull.buffer(22), box(-45, 230, 95, 380)])
GRUEN_F = {(0.76, 0.8, 0.58), (0.8, 0.85, 0.67), (0.86, 0.89, 0.75), (0.78, 0.84, 0.67), (0.71, 0.8, 0.56), (0.85, 0.92, 0.77),
           (0.8, 0.84, 0.65), (0.62, 0.74, 0.47), (0.8, 0.86, 0.67), (0.92, 0.96, 0.85)}
ADERN = unary_union([g for f, g, w in BODEN if (f in GRUEN_F or w) and g.area > 150]).intersection(QUARTIER).difference(GEB.buffer(1))
ADERN = unary_union([t for t in getattr(ADERN, "geoms", [ADERN]) if t.area > 300])
WASSER = [g for f, g, w in BODEN if w and g.intersects(QUARTIER.buffer(60))]
def _umschlossen(g):
    ring = g.buffer(8).difference(g)
    return ring.intersection(GEB.buffer(2)).area / ring.area


# Gemeinschaftsgärten = dunkelgrüne Flächen, die von Häusern umschlossen sind (gleiches Grün liegt auch frei in den Adern: das ist öffentlich)
GAERTEN = [g for f, g, w in BODEN if f == (0.56, 0.62, 0.33) and g.area > 300 and g.intersects(QUARTIER) and _umschlossen(g) > 0.5]
PLAETZE = [g for f, g, w in BODEN if f == (0.88, 0.67, 0.47) and g.intersects(QUARTIER)]
EINGAENGE = [g.centroid for f, g, w in BODEN if f == (0.34, 0.38, 0.19) and g.area < 60 and g.intersects(QUARTIER)]
RAD = [g for f, g, w in BODEN if f == (0.49, 0.7, 0.71) and g.intersects(QUARTIER.buffer(30))]
HERZ = (-10.0, -40.0)
NIERE = (180.0, -275.0)
LAB = {l["text"].split(" -")[0].split(" ,")[0]: tuple(l["xy"]) for l in D["labels"]}
BLOECKE = []
_u = unary_union([g.buffer(12) for g in HAUS.values()])
for b in getattr(_u, "geoms", [_u]):
    ids = [i for i, g in HAUS.items() if b.contains(g.representative_point())]
    if len(ids) > 1:
        BLOECKE.append(dict(ids=ids, hof=unary_union([HAUS[i] for i in ids]).convex_hull, mitte=unary_union([HAUS[i] for i in ids]).convex_hull.centroid))
WEST = [g for i, g in HAUS.items() if g.centroid.x < 74 and g.centroid.y > -215]
OST = [g for i, g in HAUS.items() if g.centroid.x > 74 and g.centroid.y > -215]
Y_W = (unary_union(WEST).bounds[1] - 7, unary_union(WEST).bounds[3] + 7)            # Straßen am Süd- und Nordrand West
Y_O = (unary_union(OST).bounds[1] - 7, unary_union(OST).bounds[3] + 7)
X_W, X_O = unary_union(WEST).bounds[0] - 8, unary_union(OST).bounds[2] + 9           # Außenachsen
Y_MITTE_W = 82.0                                                                     # Querstraße zwischen Reihe 2 und 3 (West)
# Bewegungsader: Mitte des Radwegs, aus waagrechten Schnitten durch die Radwegflächen bei x 55–105 gerade ausgeglichen
import numpy as _np
_pk = []
for _y in range(-190, 250, 10):
    _x = unary_union(RAD).intersection(LineString([(55, _y), (105, _y)]))
    if not _x.is_empty and _x.length > 3:
        _pk.append((_y, (_x.bounds[0] + _x.bounds[2]) / 2))
_steig, _off = _np.polyfit([p[0] for p in _pk], [p[1] for p in _pk], 1)
achse_x = lambda y: _off + _steig * y
assert abs(achse_x(75) - 78) < 4, achse_x(75)                                    # Radweg-Mitte bei y = 75 aus dem Schnitt A–A'

SITE = (-205, -315, 300, 380)
GANZ = Kachel(SITE)
SUED = Kachel((-205, -315, 300, 40))


def s(k, x, y, t, size=10, farbe=C["schwarz"]):
    return k.schrift(x, y, t, size, farbe)


def grund(k, blass=0.72, haeuser="grau"):
    return k.plan(blass=blass, haeuser=haeuser, mit_station=False)


# ---------------------------------------------------------------- K Kreislauf
def k1():
    k = GANZ; o = grund(k)
    o += geo(k.g(ADERN), C["salbei"], op=0.55)
    u, v = k.p(*HERZ)
    for r, op in ((30, 0.15), (20, 0.3), (11, 0.6)):
        o += kreis(u, v, r, C["altrosa"], op=op)
    return o + kreis(u, v, 5.5, C["altrosadunkel"]) + s(k, HERZ[0] - 2, HERZ[1] - 52, "Quartiersherz", 11)


AORTA = [(-110, -200), (-62, -120), HERZ, (-52, 40), (-45, 130), (-28, 200), (5, 290), (35, 360)]


def k2():
    k = GANZ; o = grund(k)
    o += geo(k.g(ADERN), C["salbei"], op=0.45)
    o += k.pfeil(AORTA, 7, C["altrosadunkel"])
    u, v = k.p(*HERZ)
    return o + kreis(u, v, 6, C["altrosadunkel"]) + s(k, 95, 300, "Aorta", 12) + text(*k.p(95, 270), "von links unten", 9, C["anthrazit"], anchor="middle") \
        + text(*k.p(95, 245), "nach rechts oben", 9, C["anthrazit"], anchor="middle")


ARME = {"Gewerbeader": [(-28, 195), (-100, 205), (-185, 195)], "Gewerbeader ": [(-28, 195), (30, 170), (80, 158)],
        "Wasserader": [HERZ, (-95, -75), (-190, -62)], "Wasserader ": [HERZ, (10, -110), (55, -175)],
        "Gartenader": [(84, 15), (160, 12), (250, 12)], "Gartenader ": [(84, -68), (160, -72), (250, -70)]}


def k3():
    k = GANZ; o = grund(k)
    o += geo(k.g(ADERN), C["salbei"], C["olivdunkel"], 0.6)
    o += k.pfeil(AORTA, 3.5, C["altrosa"])
    for name, pts in ARME.items():
        o += k.pfeil(pts, 4.5, C["altrosadunkel"])
    for n in ("Gewerbeader", "Wasserader", "Gartenader"):
        x, y = LAB[n]
        o += s(k, x, y + (12 if n != "Wasserader" else -12), n, 9.5)
    return o


def k4():
    k = GANZ; o = grund(k, blass=0.8)
    o += geo(k.g(ADERN), C["salbei"], op=0.55)
    for b in BLOECKE:
        if b["mitte"].y < -215:
            continue
        ziel = b["mitte"]
        rand = ADERN.difference(b["hof"].buffer(2))
        p = rand.boundary.interpolate(rand.boundary.project(ziel)) if not rand.is_empty else ziel
        o += k.pfeil([(p.x, p.y), (ziel.x, ziel.y)], 2.5, C["altrosa"], glatt=False)
        u, v = k.p(ziel.x, ziel.y)
        o += kreis(u, v, 3.2, C["altrosadunkel"])
    return o + s(k, 150, 330, "Kapillaren", 11) + text(*k.p(150, 305), "in jeden Hof", 9, C["anthrazit"], anchor="middle")


VENEN = [[NIERE, (120, -232), (achse_x(-200) + 2, -200), (achse_x(-80) + 2, -80), (achse_x(60) + 2, 60), (achse_x(200) + 2, 200)],
         [(achse_x(-120), -120), (40, -150), (-20, -160), (-110, -150)], [(achse_x(-70), -70), (30, -50), HERZ],
         [(achse_x(-60), -60), (150, -70), (225, -60)], [(achse_x(10), 10), (150, 12), (225, 30)],
         [HERZ, (-50, -20), (-110, 10), (-150, 40)], [(achse_x(140), 140), (0, 160), (-60, 190), (-140, 230)]]


def k5():
    k = GANZ; o = grund(k, blass=0.8)
    for g in WASSER:
        o += geo(k.g(g.buffer(1.5)), C["aqua"], C["petrol"], 0.6)
    for pts in VENEN:
        o += k.pfeil(pts, 2.8 if pts is not VENEN[0] else 4, C["petrol"])
    return o + s(k, NIERE[0] + 30, NIERE[1] - 30, "Niere", 11) + s(k, -125, 95, "Venen", 11)


def k6():
    k = Kachel((NIERE[0] - 90, NIERE[1] - 70, NIERE[0] + 60, NIERE[1] + 80)); o = grund(k, blass=0.6, haeuser="weiss")
    for g in WASSER:
        if g.distance(Point(NIERE)) < 120:
            o += geo(k.g(g), C["aqua"], C["petrol"], 1)
    o += k.pfeil([(NIERE[0] - 5, NIERE[1] - 55), (NIERE[0] - 5, NIERE[1] - 5), (NIERE[0] - 40, NIERE[1] + 45), (NIERE[0] - 85, NIERE[1] + 70)], 4, C["petrol"])
    return o + s(k, NIERE[0] + 15, NIERE[1] - 15, "Stadtbad „Niere“", 11) + s(k, NIERE[0] - 50, NIERE[1] - 62, "Teltowkanal", 10, C["petrol"])


# ---------------------------------------------------------------- V Verkehr
STR = C["anthrazit"]


def strassen(k, w=6, farbe=STR):
    o = linie([k.p(achse_x(-215) - 6.4, -215), k.p(achse_x(265) - 6.4, 265)], farbe, w * 0.5)
    o += linie([k.p(achse_x(-215) + 6.7, -215), k.p(achse_x(265) + 6.7, 265)], farbe, w * 0.5)
    o += linie([k.p(X_W, Y_W[0]), k.p(X_W, Y_W[1])], farbe, w * 0.7) + linie([k.p(X_O, Y_O[0]), k.p(X_O, Y_O[1])], farbe, w * 0.7)
    for y in (Y_W[0], Y_MITTE_W, Y_W[1]):
        o += linie([k.p(X_W, y), k.p(achse_x(y) - 6.4, y)], farbe, w * 0.5)
    for y in Y_O:
        o += linie([k.p(achse_x(y) + 6.7, y), k.p(X_O, y)], farbe, w * 0.5)
    return o


def v1():
    k = GANZ; o = grund(k, blass=0.85)
    for g in RAD:
        o += geo(k.g(g), C["aqua"], op=0.8)
    d = 16                                     # Spuren im Pikto überzeichnet (real ±6,5 m), sonst liegen die Pfeile auf dem Radweg
    for a, b in ((250, 110), (60, -80)):
        o += k.pfeil([(achse_x(a) - d, a), (achse_x(b) - d, b)], 5, C["altrosadunkel"], glatt=False)
        o += k.pfeil([(achse_x(b - 30) + d, b - 30), (achse_x(a - 30) + d, a - 30)], 5, C["altrosadunkel"], glatt=False)
    return o + s(k, -5, 270, "links nur ↓", 10) + s(k, 160, 250, "rechts nur ↑", 10) + s(k, 160, -150, "Rad ⇅ in der Mitte", 9.5, C["petrol"])


def v2():
    k = GANZ; o = grund(k, blass=0.85) + strassen(k, 4, C["grau40"])
    for x, (y0, y1) in ((X_W, Y_W), (X_O, Y_O)):
        ym = (y0 + y1) / 2
        o += k.pfeil([(x - 5, ym + 60), (x - 5, ym - 60)], 3.5, C["altrosadunkel"], glatt=False)
        o += k.pfeil([(x + 5, ym - 60), (x + 5, ym + 60)], 3.5, C["altrosadunkel"], glatt=False)
    return o + s(k, X_W + 40, Y_W[1] + 25, "Gegenverkehr", 9.5) + s(k, X_O - 30, Y_O[1] + 25, "Gegenverkehr", 9.5)


def v3():
    k = GANZ; o = grund(k, blass=0.85) + strassen(k, 4, C["grau40"])
    for y in (Y_W[0], Y_MITTE_W, Y_W[1]):
        o += k.pfeil([(X_W + 8, y), (achse_x(y) - 20, y), (achse_x(y) - 6.4, y - 18)], 3, C["altrosadunkel"])
    for y in Y_O:
        o += k.pfeil([(X_O - 8, y), (achse_x(y) + 20, y), (achse_x(y) + 6.7, y + 18)], 3, C["altrosadunkel"])
    return o + s(k, -60, Y_MITTE_W + 22, "einbiegen →", 9.5) + s(k, 170, Y_O[1] + 20, "← einbiegen", 9.5)


def v4():
    k = GANZ; o = grund(k, blass=0.85)
    for g in RAD:
        o += geo(k.g(g.buffer(1.2)), C["aqua"], C["petrol"], 0.5)
    return o + s(k, 150, 300, "Rad", 12, C["petrol"]) + text(*k.p(150, 275), "Achse + Park", 9, C["anthrazit"], anchor="middle")


def v5():
    k = GANZ; o = grund(k, blass=0.9)
    for f, g, w in BODEN:
        if f == (0.93, 0.93, 0.94) and g.intersects(QUARTIER) and g.difference(GEB.buffer(1.5)).area > 20:   # Grau im Plan = Fußweg
            o += geo(k.g(g.difference(GEB.buffer(1.5))), C["anthrazit"], op=0.3)
    return o + s(k, 150, 300, "Fußwege", 12)


def v6():
    k = Kachel((-200, 60, 75, 330)); o = grund(k, blass=0.8, haeuser="weiss")
    for p in EINGAENGE:
        if k.rahmen.contains(p):
            u, v = k.p(p.x, p.y)
            o += kreis(u, v, 4.5, C["altrosadunkel"])
    return o + s(k, -65, 75, "Eingänge am Weg", 10)


# ---------------------------------------------------------------- R Regeln
def masskette(x0, y0, x1, y1, t, seite=1):
    o = linie([(x0, y0), (x1, y1)], C["schwarz"], 0.8)
    for x, y in ((x0, y0), (x1, y1)):
        o += linie([(x - 3, y + 3), (x + 3, y - 3)], C["schwarz"], 1)
    xm, ym = (x0 + x1) / 2, (y0 + y1) / 2
    return o + text(xm + (8 * seite if x0 == x1 else 0), ym + (4 if x0 == x1 else -5 * seite), t, 11, C["schwarz"], weight="bold",
                    anchor="start" if x0 == x1 and seite > 0 else "end" if x0 == x1 else "middle")


def r1():
    """Draufsicht Block: außen an der Achse 18 m, innen 14 m."""
    o = geo(box(0, 0, 300, 300), C["weiss"]) + geo(box(0, 0, 40, 300), C["grau05"])
    o += P6.P3.linie([(20, 40), (20, 260)], C["grau40"], 1, dash="6 5")
    o += k_pf([(13, 200), (13, 100)]) + k_pf([(27, 100), (27, 200)])
    o += geo(box(52, 40, 106, 260), C["weiss"], C["schwarz"], 1.5)                 # 18 m = 54
    o += geo(box(106, 40, 250, 82), C["weiss"], C["schwarz"], 1.5) + geo(box(106, 218, 250, 260), C["weiss"], C["schwarz"], 1.5)  # 14 m = 42
    o += geo(box(106, 82, 250, 218), C["salbeihell"])
    o += masskette(52, 30, 106, 30, "18 m") + masskette(262, 40, 262, 82, "14 m")
    return o + text(20, 285, "Achse", 10, C["anthrazit"], anchor="middle") + text(178, 155, "Hof", 12, C["olivdunkel"], anchor="middle")


def k_pf(pts, w=3, farbe=C["altrosadunkel"]):
    return P3.pfeil(pts, w, farbe)


def r2():
    """Eingang: Haus 5 m hinter der Baugrenze eingerückt."""
    o = geo(box(0, 0, 300, 300), C["weiss"]) + geo(box(0, 230, 300, 300), C["grau05"])
    o += geo(box(40, 60, 260, 215), "none", C["altrosa"], 1.2, dash="6 4")
    haus = Polygon([(40, 60), (260, 60), (260, 215), (175, 215), (175, 200), (125, 200), (125, 215), (40, 215)])
    o += geo(haus, C["weiss"], C["schwarz"], 1.5) + geo(box(125, 200, 175, 215), C["sandhell"])
    o += P3.linie([(140, 222), (150, 205), (160, 222)], None, None, close=True).replace('fill="none"', f'fill="{C["olivdunkel"]}"')
    o += masskette(185, 200, 185, 215, "5 m")
    return o + text(150, 48, "Baugrenze", 10, C["altrosadunkel"], anchor="middle") + text(150, 268, "Weg", 10, C["anthrazit"], anchor="middle") \
        + text(150, 140, "Haus", 12, C["anthrazit"], anchor="middle")


def r3():
    """Baufeld dockt an den Weg, die Ecke wird ein Platz zum Wasser."""
    o = geo(box(0, 0, 300, 300), C["weiss"])
    o += geo(Polygon([(0, 210), (300, 150), (300, 190), (0, 250)]), C["salbeihell"]) + P3.linie([(0, 230), (300, 170)], C["aqua"], 3)
    o += geo(Polygon([(40, 40), (190, 40), (190, 120), (110, 120), (110, 175), (40, 190)]), C["weiss"], C["schwarz"], 1.5)
    o += geo(Polygon([(110, 120), (190, 120), (190, 160), (110, 175)]), "#F3C75B", C["ocker"], 0.8)
    for x in (130, 160):
        o += kreis(x, 140, 4, C["altrosadunkel"])
    o += k_pf([(150, 150), (175, 200)], 3, C["petrol"])
    return o + text(150, 100, "Haus", 11, C["anthrazit"], anchor="middle") + P5.schrift(225, 120, "Platz", 11) \
        + text(225, 135, "Läden im EG", 9, C["anthrazit"], anchor="middle") + text(250, 230, "Wasservene", 10, C["petrol"], anchor="middle")


GFARBE = {3: C["salbei"], 4: "#F3D9A6", 5: C["rosahell"], 6: C["altrosa"]}


def r4():
    k = GANZ; o = grund(k, blass=0.85)
    for i, g in HAUS.items():
        o += geo(k.g(g), GFARBE[G[i]], C["schwarz"], 0.4)
    for j, Gs in enumerate((6, 5, 4, 3)):
        o += geo(box(206, 210 + j * 18, 220, 222 + j * 18), GFARBE[Gs], C["schwarz"], 0.4) + text(225, 220 + j * 18, ROEM[Gs], 11, C["schwarz"], weight="bold")
    return o


def r5():
    k = Kachel((-200, 60, 100, 340)); o = grund(k, blass=0.75)
    S7 = json.load(open(os.path.join(HIER, "out7", "szene7.json")))
    for kp in S7["koerper"]:
        if kp["ebene"] == "EG_Gewerbe":
            o += geo(k.g(Polygon(kp["ring"]).buffer(0)), C["rosahell"], C["altrosadunkel"], 0.8)
    for g in PLAETZE:
        if k.rahmen.intersects(g):
            o += geo(k.g(g), "#F3C75B", op=0.9)
    return o + s(k, LAB["Gewerbeader"][0], LAB["Gewerbeader"][1], "Gewerbeader", 10.5)


def r6():
    import stand5_typologie as TY
    b = min(BLOECKE, key=lambda b: b["mitte"].distance(Point(100, 70)))          # Block an der Bewegungsader
    hs = [dict(g=HAUS[i], G=G[i], stuetzen=False) for i in b["ids"]]
    return TY.axo(hs, b["hof"].buffer(6), 10, C["salbeihell"], seed=7)


# ---------------------------------------------------------------- O öffentlich / halböffentlich / privat
STUFE = {"oeff": "#E3E8CB", "halb": "#F2C46B", "priv": C["altrosa"]}


def zonen(k, legende=False, nacht=False):
    o = geo(k.g(QUARTIER.intersection(k.rahmen)), STUFE["oeff"])
    o += grund(k, blass=0.85).replace("<path", '<path opacity="0.35"', 0)
    for g in GAERTEN:
        if g.intersects(k.rahmen):
            o += geo(k.g(g), C["anthrazit"] if nacht else STUFE["halb"], C["schwarz"], 0.8, dash="4 3")
    for g in HAUS.values():
        if g.intersects(k.rahmen):
            o += geo(k.g(g), STUFE["priv"], C["schwarz"], 0.4)
    if legende:
        for j, (kk, t) in enumerate((("oeff", "öffentlich"), ("halb", "halböffentlich"), ("priv", "privat"))):
            o += geo(box(200, 222 + j * 17, 213, 233 + j * 17), STUFE[kk], C["schwarz"], 0.4) + text(218, 231 + j * 17, t, 10, C["schwarz"])
    return o


GARTEN_K = Kachel((90, -95, 250, 125))


def o1():
    return zonen(GANZ, legende=True)


def o2():
    k = GARTEN_K; o = zonen(k)
    for g in GAERTEN:
        c = g.centroid
        o += s(k, c.x, c.y, "offen", 9.5)
    return o + kreis(270, 30, 12, "#F6D365", C["ocker"], 1) + text(270, 55, "Tag", 10, C["anthrazit"], anchor="middle")


def o3():
    k = GARTEN_K; o = zonen(k, nacht=True)
    for g in GAERTEN:
        u, v = k.p(g.centroid.x, g.centroid.y)
        o += geo(box(u - 6, v - 2, u + 6, v + 8), C["weiss"]) + P3.linie([(u - 4, v - 2), (u - 4, v - 8), (u + 4, v - 8), (u + 4, v - 2)], C["weiss"], 2)
    return o + geo(Point(270, 30).buffer(12).difference(Point(276, 25).buffer(11)), C["anthrazit"]) + text(270, 55, "abends zu", 10, C["anthrazit"], anchor="middle")


def o4():
    b = min(BLOECKE, key=lambda b: b["mitte"].distance(Point(-110, 250)))
    c = b["mitte"]
    k = Kachel((c.x - 80, c.y - 80, c.x + 80, c.y + 80)); o = zonen(k)
    o += k.pfeil([(c.x - 85, c.y - 20), (c.x - 10, c.y - 5), (c.x + 20, c.y + 15), (c.x + 85, c.y + 25)], 3.5, C["altrosadunkel"])
    o += k.pfeil([(c.x + 10, c.y - 85), (c.x, c.y - 10), (c.x - 5, c.y + 85)], 3.5, C["altrosadunkel"])
    return o + s(k, c.x, c.y + 8, "Hof", 11)


def o5():
    k = Kachel((-140, 60, 60, 260)); o = zonen(k)
    for g in PLAETZE:
        if g.intersects(k.rahmen):
            o += geo(k.g(g), "#F3C75B", C["ocker"], 0.6)
    return o + s(k, -40, 150, "Plätze zur Wasservene", 9.5)


def o6():
    o = geo(box(0, 0, 300, 300), C["weiss"])
    stufen = [("Ader / Weg", "oeff", 0), ("Hof", "oeff", 1), ("Platz", "oeff", 2), ("Garten", "halb", 3), ("Wohnung", "priv", 4)]
    for t, st, j in stufen:
        x = 18 + j * 54
        o += geo(box(x, 200 - j * 22, x + 50, 230), STUFE[st], C["schwarz"], 0.5) + text(x + 25, 246, t, 10, C["schwarz"], anchor="middle")
    o += P3.linie([(18, 262), (282, 262)], C["anthrazit"], 0.8)
    return o + text(18, 278, "öffentlich", 10, C["anthrazit"]) + text(282, 278, "privat", 10, C["anthrazit"], anchor="end") \
        + text(150, 60, "Gemeinschaftsgarten:", 11, C["schwarz"], weight="bold", anchor="middle") + text(150, 78, "tagsüber offen, abends zu", 11, C["anthrazit"], anchor="middle")


# ---------------------------------------------------------------- W Wasser
def w1():
    k = GANZ; o = grund(k, blass=0.85)
    for b in BLOECKE:
        o += geo(k.g(b["hof"]), "none", C["aqua"], 1, dash="3 2")
    for g in WASSER:
        o += geo(k.g(g.buffer(1.5)), C["aqua"], C["petrol"], 0.6)
    return o + s(k, 150, 330, "Becken in jedem Hof", 10)


def w2():
    k = SUED; o = grund(k, blass=0.8)
    for g in WASSER:
        o += geo(k.g(g.buffer(1.5)), C["aqua"], C["petrol"], 0.6)
    for pts in VENEN:
        if pts[0][1] < 40:
            o += k.pfeil(pts, 3, C["petrol"])
    return o + s(k, NIERE[0] + 20, NIERE[1] - 25, "Niere", 10)


def w3():
    k = GANZ; o = grund(k, blass=0.85)
    o += geo(k.g(ADERN), C["aquahell"], C["aqua"], 0.6)
    for g in WASSER:
        o += geo(k.g(g.buffer(5)), C["aqua"], op=0.9)
    return o + s(k, 150, 330, "Starkregen", 11) + text(*k.p(150, 305), "Adern fluten", 9, C["anthrazit"], anchor="middle")


def w6():
    k = Kachel((-90, -120, 70, 40)); o = grund(k, blass=0.6, haeuser="weiss")
    for g in WASSER:
        if g.intersects(k.rahmen):
            o += geo(k.g(g), C["aqua"], C["petrol"], 0.8)
    u, v = k.p(*HERZ)
    for r in (34, 26, 18):
        o += kreis(u, v, r, "none", C["altrosa"], 1.2, dash="3 3")
    return o + s(k, HERZ[0], HERZ[1] - 52, "Herzteich + Sitzstufen", 10)


# ---------------------------------------------------------------- N Orte
def ort(ausschnitt, labels):
    k = Kachel(ausschnitt); o = grund(k, blass=0.35, haeuser="weiss")
    for x, y, t in labels:
        o += s(k, x, y, t, 10.5)
    return o


# ================================================================ Stand 7b (Rückmeldung 03.12. abends)
def _blatt_n(datei, titel, untertitel, kacheln):
    """Wie piktos3.blatt, aber für 1–7 Kacheln (Reihenvorschau; die Einzelkacheln liegen in out7/pikto_ai)."""
    T, G, KOPF, H = P3.T, P3.G, P3.KOPF, P3.H
    W = G + len(kacheln) * (T + G)
    o = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{P3.n(W / 2)}mm" height="{P3.n(H / 2)}mm" viewBox="0 0 {W} {H}" font-family=\'{P3.FONT}\'>',
         f'<defs><clipPath id="k"><rect width="{T}" height="{T}"/></clipPath></defs>',
         f'<rect width="{W}" height="{H}" fill="{C["papier"]}"/>',
         text(G, 58, titel, 34, C["altrosadunkel"], weight=500), text(G, 90, untertitel, 18, C["altrosadunkel"])]
    for i, (kt, satz, body) in enumerate(kacheln):
        x = G + i * (T + G)
        o.append(f'<g transform="translate({x},{KOPF})"><rect width="{T}" height="{T}" fill="{C["weiss"]}"/>'
                 f'<g clip-path="url(#k)">{body}</g><rect width="{T}" height="{T}"{P3.attr(stroke=C["grau40"], sw=0.6)}/></g>')
        o.append(text(x, KOPF + T + 28, kt.upper(), 14, weight="bold", ls="0.06em"))
        for j, z in enumerate(P3.umbruch(satz)):
            o.append(text(x, KOPF + T + 49 + 17 * j, z, 13))
    o.append("</svg>")
    pfad = os.path.join(P3.OUT, datei)
    open(pfad, "w", encoding="utf-8").write("\n".join(o))
    return pfad


P3.blatt = _blatt_n


import piktos3c as P3c
from shapely.geometry.polygon import orient

S7 = json.load(open(os.path.join(HIER, "out7", "szene7.json")))
KOERPER = {}
for _k in S7["koerper"]:
    KOERPER.setdefault(_k["id"], []).append(_k)
GEWERBE_IDS = {i for i, g in HAUS.items() if g.centroid.x < 74 and g.centroid.y > 84}            # Gewerbeader oben (wie stand7_modell)
_ACHSEN = [LineString([(X_W, -300), (X_W, 400)]), LineString([(X_O, -300), (X_O, 400)]),
           LineString([(achse_x(-300), -300), (achse_x(400), 400)])]
VORNE_IDS = {i for i, g in HAUS.items() if min(g.distance(l) for l in _ACHSEN) < 22 and g.centroid.y > -215}   # vordere Häuser an den Achsen
SCHULE_IDS, HALLE_ID = {24, 29, 32}, 44                                                     # Häuser am Schulhof (Plan: „Schul-Kapillar“)
BAD_IDS = {i for i, g in HAUS.items() if g.distance(Point(NIERE)) < 70}
GEWERBEHOEFE = []
for _b in BLOECKE:
    _ids = [i for i in _b["ids"] if i in GEWERBE_IDS]
    if len(_ids) >= 2:
        _h = unary_union([HAUS[i] for i in _ids]).convex_hull.buffer(-1).difference(GEB.buffer(1.5))
        GEWERBEHOEFE += [t for t in getattr(_h, "geoms", [_h]) if t.area > 150]
GELB = "#F3C75B"


def nutzung(i):
    """Nutzung eines Hauses: (EG, OG)."""
    if i in SCHULE_IDS:
        return "Schule", "Schule"
    if i == HALLE_ID:
        return "Eventhalle", "Eventhalle"
    if i in BAD_IDS:
        return "Bad", "Bad"
    return ("Gewerbe" if i in GEWERBE_IDS | VORNE_IDS else "Wohnen"), "Wohnen"


NFARBE = {"Gewerbe": C["altrosa"], "Wohnen": C["weiss"], "Schule": "#F3D9A6", "Eventhalle": C["petrol"], "Bad": C["aqua"]}


def k1b():
    """Herz + Grünverbindungen zum Kanal und zu den Parks links und rechts."""
    k = GANZ; o = grund(k)
    o += geo(k.g(ADERN), C["salbei"], op=0.55)
    wege = {"West": [HERZ, (-95, -75), (-160, -64), (-202, -60)], "Ost": [HERZ, (60, -62), (160, -72), (297, -70)],
            "Kanal": [HERZ, (10, -110), (50, -190), (95, -262), (125, -312)]}
    for pts in wege.values():
        o += k.pfeil(pts, 9, C["oliv"])
    u, v = k.p(*HERZ)
    for r, op in ((30, 0.15), (20, 0.3), (11, 0.6)):
        o += kreis(u, v, r, C["altrosa"], op=op)
    o += kreis(u, v, 5.5, C["altrosadunkel"])
    return o + s(k, HERZ[0] - 2, HERZ[1] + 42, "Quartiersherz", 10.5) + s(k, -150, -40, "Park West", 9.5, C["olivdunkel"]) \
        + s(k, 240, -50, "Park Ost", 9.5, C["olivdunkel"]) + s(k, 40, -290, "Teltowkanal", 9.5, C["petrol"])


def k_bewegung():
    """Bewegungsader neben der Aorta: Rückgrat für Auto, Rad und Fuß."""
    k = GANZ; o = grund(k, blass=0.85)
    o += geo(k.g(ADERN), C["salbei"], op=0.35) + k.pfeil(AORTA, 4, C["salbei"])
    y0, y1 = -215, 335
    band = Polygon([(achse_x(y0) - 22, y0), (achse_x(y1) - 22, y1), (achse_x(y1) + 22, y1), (achse_x(y0) + 22, y0)])   # im Pikto überzeichnet (real ca. 25 m)
    o += geo(k.g(band), C["anthrazit"], op=0.85)
    o += linie([k.p(achse_x(y0), y0), k.p(achse_x(y1), y1)], C["aqua"], 2.2)
    o += k.pfeil([(achse_x(300) - 12, 300), (achse_x(-180) - 12, -180)], 1.8, C["weiss"], glatt=False)
    o += k.pfeil([(achse_x(-180) + 12, -180), (achse_x(300) + 12, 300)], 1.8, C["weiss"], glatt=False)
    return o + s(k, 175, 300, "Bewegungsader", 11) + text(*k.p(175, 276), "Auto · Rad · Fuß", 9, C["anthrazit"], anchor="middle") \
        + s(k, -110, 300, "Aorta", 10, C["olivdunkel"])


def v_aussen_einbiegen():
    """Außenachsen mit Gegenverkehr + Querstraßen, die nur zur Bewegungsader hin führen."""
    k = GANZ; o = grund(k, blass=0.85) + strassen(k, 4, C["grau40"])
    for x, (y0, y1) in ((X_W, Y_W), (X_O, Y_O)):
        ym = (y0 + y1) / 2
        o += k.pfeil([(x - 6, ym + 70), (x - 6, ym - 70)], 3.5, C["altrosadunkel"], glatt=False)
        o += k.pfeil([(x + 6, ym - 70), (x + 6, ym + 70)], 3.5, C["altrosadunkel"], glatt=False)
    for y in (Y_W[0], Y_MITTE_W, Y_W[1]):
        o += k.pfeil([(X_W + 12, y), (achse_x(y) - 20, y), (achse_x(y) - 6.4, y - 18)], 3, C["altrosa"])
    for y in Y_O:
        o += k.pfeil([(X_O - 12, y), (achse_x(y) + 20, y), (achse_x(y) + 6.7, y + 18)], 3, C["altrosa"])
    o += k.pfeil([(achse_x(250) - 6.4, 250), (achse_x(-150) - 6.4, -150)], 2.5, C["anthrazit"], glatt=False)
    o += k.pfeil([(achse_x(-150) + 6.7, -150), (achse_x(250) + 6.7, 250)], 2.5, C["anthrazit"], glatt=False)
    return o + s(k, X_W + 45, Y_W[1] + 25, "Gegenverkehr ⇅", 9) + s(k, X_O - 35, Y_O[1] + 25, "Gegenverkehr ⇅", 9) \
        + s(k, -70, Y_MITTE_W + 18, "einbiegen →", 9) + s(k, 175, Y_O[1] - 22, "← einbiegen", 9)


def r_tiefe_eingang():
    """Bautiefe 18/14 m und Eingang 5 m hinter der Baugrenze in einem Bild."""
    o = geo(box(0, 0, 300, 300), C["weiss"]) + geo(box(0, 0, 40, 300), C["grau05"]) + geo(box(40, 268, 300, 300), C["grau05"])
    o += P6.P3.linie([(20, 30), (20, 268)], C["grau40"], 1, dash="6 5")
    o += k_pf([(13, 190), (13, 90)]) + k_pf([(27, 90), (27, 190)])
    o += geo(box(52, 30, 106, 250), C["weiss"], C["schwarz"], 1.5)                                   # 18 m = 54 (3 px/m)
    o += geo(box(106, 30, 250, 72), C["weiss"], C["schwarz"], 1.5)                                   # 14 m = 42
    unten = Polygon([(106, 208), (250, 208), (250, 250), (205, 250), (205, 235), (165, 235), (165, 250), (106, 250)])   # Eingang 5 m = 15 zurück
    o += geo(box(106, 72, 250, 208), C["salbeihell"]) + geo(unten, C["weiss"], C["schwarz"], 1.5) + geo(box(165, 235, 205, 250), C["sandhell"])
    o += P6.P3.linie([(106, 250), (262, 250)], C["altrosa"], 1.2, dash="6 4")
    o += P3.linie([(177, 258), (185, 243), (193, 258)], None, None, close=True).replace('fill="none"', f'fill="{C["olivdunkel"]}"')
    o += masskette(52, 20, 106, 20, "18 m") + masskette(262, 30, 262, 72, "14 m") + masskette(214, 235, 214, 250, "5 m")
    return o + text(20, 290, "Achse", 10, C["anthrazit"], anchor="middle") + text(178, 145, "Hof", 12, C["olivdunkel"], anchor="middle") \
        + text(150, 288, "Weg", 10, C["anthrazit"], anchor="middle") + text(285, 262, "Baugrenze", 8.5, C["altrosadunkel"], anchor="end")


def r_oeffentliche_eg():
    """Öffentliche Erdgeschosse: Gewerbe oben und vorne, Läden an den Plätzen zur Wasserader."""
    k = GANZ; o = grund(k, blass=0.8)
    for g in WASSER:
        if g.intersects(QUARTIER):
            o += geo(k.g(g.buffer(2)), C["aqua"], C["petrol"], 0.5)
    for g in PLAETZE:
        o += geo(k.g(g), GELB, C["ocker"], 0.5)
    for i, g in HAUS.items():
        if nutzung(i)[0] == "Gewerbe":
            o += geo(k.g(g), C["altrosa"], C["altrosadunkel"], 0.5)
    for g in PLAETZE:
        if g.area > 150:
            u, v = k.p(g.centroid.x, g.centroid.y)
            o += kreis(u, v, 2.2, C["altrosadunkel"])
    x, y = LAB["Gewerbeader"]
    o += s(k, x, y + 14, "Gewerbeader", 9.5) + s(k, LAB["Wasserader"][0], LAB["Wasserader"][1] - 10, "Wasserader", 9.5, C["petrol"])
    for j, (f, t) in enumerate(((C["altrosa"], "Gewerbe im EG"), (GELB, "Platz mit Läden"), (C["aqua"], "Wasserader"))):
        o += geo(box(196, 12 + j * 16, 208, 22 + j * 16), f, C["schwarz"], 0.4) + text(213, 21 + j * 16, t, 9, C["schwarz"])
    return o


# ---------------------------------------------------------------- Öffentlichkeit neu
def zonen(k, legende=False, nacht=False):
    o = geo(k.g(QUARTIER.intersection(k.rahmen)), STUFE["oeff"])
    for g in WASSER:
        if g.intersects(k.rahmen) and g.intersects(QUARTIER):
            o += geo(k.g(g.buffer(1)), C["aquahell"], C["aqua"], 0.5)
    for g in GAERTEN + GEWERBEHOEFE:
        if g.intersects(k.rahmen):
            o += geo(k.g(g), C["anthrazit"] if nacht else STUFE["halb"], C["schwarz"], 0.8, dash="4 3")
    for g in HAUS.values():
        if g.intersects(k.rahmen):
            o += geo(k.g(g), STUFE["priv"], C["schwarz"], 0.4)
    if legende:
        for j, (kk, t) in enumerate((("oeff", "öffentlich + Wasser"), ("halb", "halböffentlich"), ("priv", "privat"))):
            o += geo(box(188, 12 + j * 16, 200, 22 + j * 16), STUFE[kk], C["schwarz"], 0.4) + text(205, 21 + j * 16, t, 9, C["schwarz"])
    return o


def schloss(u, v, f=0.7):
    return geo(box(u - 6 * f, v - 2 * f, u + 6 * f, v + 8 * f), C["weiss"]) + P3.linie(
        [(u - 4 * f, v - 2 * f), (u - 4 * f, v - 8 * f), (u + 4 * f, v - 8 * f), (u + 4 * f, v - 2 * f)], C["weiss"], 1.6 * f)


def o_ganz():
    k = GANZ; o = zonen(k, legende=True)
    return o + s(k, -110, -84, "Wasserader öffentlich", 8.5, C["petrol"])


def o_tag():
    k = GANZ; o = zonen(k)
    return o + kreis(270, 30, 12, "#F6D365", C["ocker"], 1) + text(270, 55, "tags offen", 10, C["anthrazit"], anchor="middle")


def o_nacht():
    k = GANZ; o = zonen(k, nacht=True)
    for g in GAERTEN + GEWERBEHOEFE:
        if g.area > 250:
            u, v = k.p(g.centroid.x, g.centroid.y)
            o += schloss(u, v, 0.55)
    return o + geo(Point(270, 30).buffer(12).difference(Point(276, 25).buffer(11)), C["anthrazit"]) + text(270, 55, "nachts zu", 10, C["anthrazit"], anchor="middle")


def o_gewerbehof():
    b = min(BLOECKE, key=lambda b: b["mitte"].distance(Point(-110, 250)))
    c = b["mitte"]
    k = Kachel((c.x - 80, c.y - 80, c.x + 80, c.y + 80)); o = zonen(k)
    o += k.pfeil([(c.x - 85, c.y - 20), (c.x - 10, c.y - 5), (c.x + 20, c.y + 15), (c.x + 85, c.y + 25)], 3.5, C["altrosadunkel"])
    o += k.pfeil([(c.x + 10, c.y - 85), (c.x, c.y - 10), (c.x - 5, c.y + 85)], 3.5, C["altrosadunkel"])
    return o + s(k, c.x, c.y + 8, "Gewerbehof", 10.5) + geo(Point(270, 30).buffer(12).difference(Point(276, 25).buffer(11)), C["anthrazit"]) \
        + text(270, 55, "nachts zu", 10, C["anthrazit"], anchor="middle")


def o_stufen():
    o = geo(box(0, 0, 300, 300), C["weiss"])
    stufen = [("Ader", "oeff", 0, "Wasser"), ("Platz", "oeff", 1, ""), ("Gewerbe-", "halb", 2, "hof"), ("Garten", "halb", 3, ""), ("Wohnung", "priv", 4, "")]
    for t, st, j, t2 in stufen:
        x = 18 + j * 54
        o += geo(box(x, 200 - j * 22, x + 50, 230), STUFE[st], C["schwarz"], 0.5) + text(x + 25, 246, t, 9.5, C["schwarz"], anchor="middle") \
            + (text(x + 25, 258, t2, 9.5, C["schwarz"], anchor="middle") if t2 else "")
    o += P3.linie([(18, 270), (282, 270)], C["anthrazit"], 0.8)
    return o + text(18, 286, "öffentlich", 10, C["anthrazit"]) + text(282, 286, "privat", 10, C["anthrazit"], anchor="end") \
        + text(150, 60, "halböffentlich:", 11, C["schwarz"], weight="bold", anchor="middle") + text(150, 78, "tagsüber offen, nachts zu", 11, C["anthrazit"], anchor="middle")


# ---------------------------------------------------------------- Axonometrien: Typologien + Nutzung
def _mix(a, b, t):
    a, b = [int(a[i:i + 2], 16) for i in (1, 3, 5)], [int(b[i:i + 2], 16) for i in (1, 3, 5)]
    return "#" + "".join(f"{round(x + (y - x) * t):02X}" for x, y in zip(a, b))


def prisma(ax, g, z0, z1, farbe, sw=0.9):
    """Wie piktos3c.koerper, aber mit Nutzungsfarbe: Westwände hell, Ostwände dunkler, Dach in der Farbe."""
    out, waende = [], []
    for p in P3.polys(orient(g, 1)):
        for r in [p.exterior, *p.interiors]:
            cs = list(r.coords)
            for a, b in zip(cs, cs[1:]):
                xa, ya = ax.rot(*a)
                xb, yb = ax.rot(*b)
                if xb - xa <= 1e-6:
                    continue
                waende.append(((ya + yb) / 2, [ax.p(*a, z0), ax.p(*b, z0), ax.p(*b, z1), ax.p(*a, z1)], (b[1] - a[1]) < 0))
    for _, pts, licht in sorted(waende, key=lambda w: -w[0]):
        out.append(linie(pts, C["schwarz"], sw, close=True, join="round").replace('fill="none"', f'fill="{farbe if licht else _mix(farbe, "#46494B", 0.18)}"'))
    out.append(ax.flaeche(g, z1, fill=farbe, stroke=C["schwarz"], sw=sw * 1.2, join="round"))
    return "".join(out)


def axo(ids, feld, drehung=-28, sw=0.9, boden=True, rand=16):
    ax = P3c.Axo(feld.centroid, drehung)
    ax.einpassen([(x, y, 0) for x, y in feld.exterior.coords] + [(x, y, max(k["z1"] for k in KOERPER[i])) for i in ids for x, y in HAUS[i].exterior.coords], rand)
    o = [ax.flaeche(feld, fill=C["salbeihell"])]
    if boden:
        for g in ADERN.geoms if hasattr(ADERN, "geoms") else [ADERN]:
            if g.intersects(feld):
                o.append(ax.flaeche(g.intersection(feld), fill=C["salbei"], op=0.6))
        for liste, f in ((PLAETZE, GELB), (GAERTEN, C["oliv"]), (WASSER, C["aqua"])):
            for g in liste:
                if g.intersects(feld):
                    o.append(ax.flaeche(g.intersection(feld), fill=f))
    obj = []
    for i in ids:
        eg, og = nutzung(i)
        teile = sorted(KOERPER[i], key=lambda k: k["z0"])
        z_eg = 5.0 if eg == "Gewerbe" else 4.2
        s_ = ""
        z1 = max(k["z1"] for k in teile)
        if eg == og:
            s_ = prisma(ax, HAUS[i], 0, z1, NFARBE[eg], sw)
        else:
            s_ = prisma(ax, HAUS[i], 0, z_eg, NFARBE[eg], sw) + prisma(ax, HAUS[i], z_eg, z1, NFARBE[og], sw)
        c = HAUS[i].centroid
        obj.append((-ax.tiefe(c.x, c.y), s_))
    for _, s_ in sorted(obj, key=lambda t: t[0]):
        o.append(s_)
    return ax, "".join(o)


def typ_axo(ids, titel_zusatz):
    feld = unary_union([HAUS[i] for i in ids]).convex_hull.buffer(14, join_style=2)
    ax, o = axo(ids, feld)
    return o + text(150, 290, titel_zusatz, 9.5, C["anthrazit"], anchor="middle")


def _block(nahe):
    return min(BLOECKE, key=lambda b: b["mitte"].distance(Point(*nahe)))["ids"]


def t_klammern():
    return typ_axo(_block((-12, -157)), "Häuser wie Klammern, offen zum Wasser")


def t_gartenhoefe():
    return typ_axo(sorted(i for i in _block((119, 26)) if i in {17, 19, 20, 22, 25, 27, 28}) or _block((119, 26)), "geschlossene Höfe um den Garten")


def t_gewerbehoefe():
    return typ_axo([i for i in (10, 11, 12, 13, 15) if i in HAUS], "kleine Teile, enge Fugen, Gewerbe unten")


def u_nutzung():
    """Ganzes Quartier als Axo, Häuser nach Nutzung gefärbt, oben beschriftet."""
    ids = [i for i in HAUS if HAUS[i].centroid.y > -300]
    feld = QUARTIER.convex_hull.intersection(box(*SITE)).buffer(0)
    ax, o = axo(ids, feld, sw=0.35, rand=10)
    ziele = [("Gewerbe + Wohnen", HAUS[min(GEWERBE_IDS, key=lambda i: HAUS[i].centroid.distance(Point(LAB["Gewerbeader"])))], 22),
             ("Schule", HAUS[29], 16), ("Gemeinschaftsgarten", max(GAERTEN, key=lambda g: g.area), 0),
             ("Quartiersherz", Point(HERZ).buffer(1), 0), ("Wohnen", HAUS[min(HAUS, key=lambda i: HAUS[i].distance(Point(-120, -120)))], 16),
             ("Eventhalle", HAUS[HALLE_ID], 14), ("Stadtbad „Niere“", HAUS[min(BAD_IDS, key=lambda i: HAUS[i].distance(Point(NIERE)))] if BAD_IDS else Point(NIERE).buffer(1), 12),
             ("Activity / Sport", Point(LAB["Aktivity-Kapillar"]).buffer(1), 0)]
    o += ""
    versatz, hoch = {"Stadtbad „Niere“": 26}, {"Gemeinschaftsgarten": 42}
    for f, g, w in BODEN:                                                       # Sport- und Spielflächen am Ostrand
        if g.distance(Point(LAB["Aktivity-Kapillar"])) < 45 and f not in ((1, 1, 1),) and g.area < 6000:
            o += ax.flaeche(g, fill="#%02X%02X%02X" % tuple(round(255 * x) for x in f))
    for name, g, z in ziele:
        c = g.centroid
        u, v = ax.p(c.x, c.y, z)
        ly = v + versatz[name] + 8 if name in versatz else v - hoch.get(name, 22)
        o += P3.linie([(u, v), (u, ly - 9 if name in versatz else ly + 2)], C["schwarz"], 0.6) + kreis(u, v, 1.3, C["schwarz"])
        o += text(u, ly - 1, name, 7.5, C["schwarz"], weight="bold", anchor="middle").replace("<text ", '<text paint-order="stroke" stroke="#FFFFFF" stroke-width="2.5" stroke-linejoin="round" ')
    leg = [(C["altrosa"], "Gewerbe im EG"), (C["weiss"], "Wohnen"), ("#F3D9A6", "Schule"), (C["petrol"], "Eventhalle"), (C["aqua"], "Bad / Wasser"),
           (C["oliv"], "Gemeinschaftsgarten"), (GELB, "Platz")]
    for j, (f, t) in enumerate(leg):
        x, y = 8 + (j // 4) * 82, 8 + (j % 4) * 12
        o += geo(box(x, y, x + 9, y + 8), f, C["schwarz"], 0.4) + text(x + 13, y + 7.5, t, 8, C["schwarz"])
    return o


def main():
    x, y = LAB["Schul"]
    out = [P4.serie("pikto_K_kreislauf.svg", "Herzkreislauf", "Herz, Aorta, Bewegungsader, Adern, Kapillaren, Venen und Niere", [
        ("K1 Herz", "Das Herz im Park verbindet zum Kanal und zu den Parks links und rechts.", k1b()),
        ("K2 Aorta", "Die Hauptader fließt von links unten nach rechts oben.", k2()),
        ("K3 Bewegungsader", "Das Rückgrat für Auto, Rad und Fuß von Nord nach Süd.", k_bewegung()),
        ("K4 Adern", "Gewerbe-, Wasser- und Gartenader gehen vom Herz aus.", k3()),
        ("K5 Kapillaren", "Kleine Wege und Becken führen in jeden Hof.", k4()),
        ("K6 Venen", "Wasserwege laufen von der Niere in die Höfe.", k5()),
        ("K7 Niere", "Das Stadtbad am Kanal reinigt das Wasser.", k6())], "K"),
        P4.serie("pikto_V_verkehr.svg", "Erschließung", "Bewegungsader, Außenachsen und Einbiegen", [
            ("V1 Bewegungsader", "Links nur nach Süden, rechts nur nach Norden, Rad in der Mitte.", v1()),
            ("V2 Außenachsen + Einbiegen", "Außen Gegenverkehr, die Querstraßen führen nur zur Bewegungsader.", v_aussen_einbiegen()),
            ("V3 Rad", "Der Radweg läuft durch die Achse und den Park.", v4()),
            ("V4 Fuß", "Fußwege verbinden Höfe, Adern und Plätze.", v5()),
            ("V5 Eingänge", "Jedes Haus hat seinen Eingang am Weg.", v6())], "V"),
        P4.serie("pikto_R_regeln.svg", "Regeln für die Häuser", "Bautiefe, Eingang, Höhen, öffentliches Erdgeschoss", [
            ("R1 Bautiefe + Eingang", "An der Achse 18 m tief, innen 14 m. Am Eingang 5 m hinter der Baugrenze.", r_tiefe_eingang()),
            ("R2 Geschosse", "VI an den Achsen, IV–V innen, III am Wasser.", r4()),
            ("R3 Öffentliches Erdgeschoss", "Gewerbe oben und vorne, Läden an den Plätzen zur Wasserader.", r_oeffentliche_eg())], "R"),
        P4.serie("pikto_T_typologien.svg", "Drei Typologien", "Klammern, Gartenhöfe, Gewerbehöfe", [
            ("T1 Klammern", "Unten am Wasser öffnen sich die Häuser wie Klammern.", t_klammern()),
            ("T2 Gartenhöfe", "In der Mitte blockige Höfe um den Gemeinschaftsgarten.", t_gartenhoefe()),
            ("T3 Gewerbehöfe", "Oben kleinteilig und eng, Gewerbe im Erdgeschoss.", t_gewerbehoefe())], "T"),
        P4.serie("pikto_U_nutzung.svg", "Was wo passiert", "Nutzungen im Quartier", [
            ("U1 Nutzungen", "Gewerbe oben und vorne, Wohnen, Schule, Gärten, Halle und Bad.", u_nutzung())], "U"),
        P4.serie("pikto_O_oeffentlichkeit.svg", "Öffentlich, halböffentlich, privat", "Wer darf wann wohin", [
            ("O1 Das ganze Quartier", "Adern, Wasser und Plätze sind öffentlich. Gärten und Gewerbehöfe halböffentlich.", o_ganz()),
            ("O2 Tagsüber", "Gärten und Gewerbehöfe sind tagsüber offen.", o_tag()),
            ("O3 Nachts", "Nachts werden Gärten und Gewerbehöfe abgeschlossen.", o_nacht()),
            ("O4 Gewerbehof", "Tagsüber durchwegbar, nachts zu.", o_gewerbehof()),
            ("O5 Von außen nach innen", "Ader, Platz, Gewerbehof, Garten, Wohnung.", o_stufen())], "O"),
        P4.serie("pikto_W_wasser.svg", "Wasser", "Becken, Wasserwege, Starkregen", [
            ("W1 Becken im Hof", "Jeder Hof hat ein Retentionsbecken.", w1()),
            ("W2 Wasserwege", "Die Becken sind über Wasserwege verbunden.", w2()),
            ("W3 Starkregen", "Nach Starkregen nehmen die Adern das Wasser auf.", w3()),
            ("W4 Kaskade", "Vom Dach über den Hof in die Ader und den Kanal.", P5.w3()),
            ("W5 Retentionsweg", "Neben dem Weg eine Mulde mit Bäumen.", P5.w4()),
            ("W6 Herzteich", "Im Herz sammelt sich das Wasser vor den Stufen.", w6())], "W"),
        P4.serie("pikto_N_orte.svg", "Besondere Orte", "Wo das Quartier sich trifft", [
            ("N1 Gewerbeader", "Werkstätten und Läden an der grünen Ader.", ort((-150, 120, 40, 310), [(LAB["Gewerbeader"][0], LAB["Gewerbeader"][1], "Gewerbeader")])),
            ("N2 Quartiersherz", "Sitzstufen unter dem Dach, mitten im Park.", ort((-90, -120, 70, 40), [(HERZ[0], HERZ[1] - 48, "Quartiersherz")])),
            ("N3 Schul-Kapillar", "Die Schule öffnet ihren Hof zur Ader.", ort((x - 70, y - 70, x + 70, y + 70), [(x, y, "Schule")])),
            ("N4 Aktivity-Kapillar", "Sport und Spiel am Ostrand.", ort((LAB["Aktivity-Kapillar"][0] - 70, LAB["Aktivity-Kapillar"][1] - 70,
                                                                          LAB["Aktivity-Kapillar"][0] + 70, LAB["Aktivity-Kapillar"][1] + 70),
                                                                         [(LAB["Aktivity-Kapillar"][0], LAB["Aktivity-Kapillar"][1] - 40, "Sport")])),
            ("N5 Waterfront Eventhalle", "Halle und Park am Wasser.", ort((80, -220, 250, -50), [(LAB["Waterfront Eventhalle"][0], LAB["Waterfront Eventhalle"][1], "Eventhalle")])),
            ("N6 Stadtbad „Niere“", "Baden am Kanal, das Wasser wird gereinigt.", ort((NIERE[0] - 85, NIERE[1] - 75, NIERE[0] + 65, NIERE[1] + 75), [(NIERE[0], NIERE[1], "Stadtbad")]))], "N")]
    print(*out, sep="\n")


if __name__ == "__main__":
    main()
