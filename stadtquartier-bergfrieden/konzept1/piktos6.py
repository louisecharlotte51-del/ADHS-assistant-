"""
Stand 6 – Konzept-Piktos auf dem überarbeiteten Plan der Nutzerin (echte Geometrie aus out6/plan6.json statt Schema):
  K  Herzkreislauf      W  Wasser trocken / Starkregen      S  Besondere Orte      M  Vom Gewerbe zum Wald (Axonometrien)
Gleiche Kachel und gleiches Designsystem wie piktos3/4/5. Ausgabe: out6/pikto/pikto_<Serie>.svg und out6/pikto_ai/<Serie>/.
Aufruf: python3 piktos6.py   (nach stand6_einlesen.py, stand6_pruefung.py)
"""
import json, math, os
from shapely.geometry import Polygon, Point, LineString, box
from shapely.ops import unary_union
from shapely import affinity
import piktos3 as P3
import piktos4 as P4
import piktos5 as P5
import stand5_typologie as TY
from piktos3 import C, geo, linie, kreis, text, pfeil, chaikin

HIER = os.path.dirname(os.path.abspath(__file__))
P3.OUT = P4.OUT = os.path.join(HIER, "out6", "pikto")
P4.OUT_AI = os.path.join(HIER, "out6", "pikto_ai")
D = json.load(open(os.path.join(HIER, "out6", "plan6.json")))
PR = json.load(open(os.path.join(HIER, "out6", "pruefung6.json")))
GQ = {h["id"]: (h["q"], h["G"]) for h in PR["haeuser"]}
HAUS = {h["id"]: Polygon(h["ring"]).buffer(0) for h in D["haeuser"] if h["id"] in GQ}
BODEN = [(tuple(b["farbe"]), Polygon(b["ring"]).buffer(0).simplify(0.8), b["wasser"]) for b in sorted(D["boden"], key=lambda b: b["ordnung"])]
STATION = [Polygon(r).buffer(0) for r in D["station"]]
WASSER = [g for f, g, w in BODEN if w]
ader_x = lambda y: 71.6 + 0.121 * y
SITE = (-215, -300, 330, 575)
HERZ = (15, -40)                                    # Mitte: Wasserkette, Erholungsachse und Ader treffen sich am Spielplatz
QMITTE = {"A": (40, 420), "1": (-60, 180), "2": (-130, 20), "3": (-120, -140), "4": (175, 30), "5": (160, -178)}
hex_ = lambda f: "#%02x%02x%02x" % tuple(int(round(c * 255)) for c in f)
hell = lambda f, k=0.55: tuple(c + (1 - c) * k for c in f)


class Kachel:
    """Weltausschnitt (x0, y0, x1, y1) in eine 300er-Kachel, Norden oben, Maßstab einheitlich."""
    def __init__(self, ausschnitt, rand=10):
        x0, y0, x1, y1 = ausschnitt
        self.s = (300 - 2 * rand) / max(x1 - x0, y1 - y0)
        self.ox, self.oy = 150 - self.s * (x0 + x1) / 2, 150 + self.s * (y0 + y1) / 2
        self.rahmen = box(x0 - 50, y0 - 50, x1 + 50, y1 + 50)

    def g(self, geom):
        return affinity.affine_transform(geom, [self.s, 0, 0, -self.s, self.ox, self.oy])

    def p(self, x, y):
        return self.ox + self.s * x, self.oy - self.s * y

    def plan(self, blass=0.55, haeuser="weiss", mit_station=True):
        o = ""
        for f, g, w in BODEN:
            if g.intersects(self.rahmen):
                o += geo(self.g(g.intersection(self.rahmen)), hex_(hell(f, 0.25 if w else blass)))
        for i, g in HAUS.items():
            if g.intersects(self.rahmen):
                o += geo(self.g(g), C["weiss"], C["schwarz"], 0.9) if haeuser == "weiss" else geo(self.g(g), C["grau05"], C["grau40"], 0.6)
        if mit_station:
            for g in STATION:
                o += geo(self.g(g), "#E6C9A8" if haeuser != "weiss" else "#D9B48A", C["anthrazit"], 0.6)
        return o

    def pfeil(self, pts, w=3, farbe=C["altrosa"], glatt=True):
        q = [self.p(*a) for a in pts]
        return pfeil(chaikin(q, 2) if glatt and len(q) > 2 else q, w, farbe)

    def schrift(self, x, y, s, size=11, farbe=C["schwarz"]):
        u, v = self.p(x, y)
        return P5.schrift(u, v, s, size, farbe)


GANZ = Kachel(SITE)


def hof_haeuser(punkt, r=75):
    return [i for i, g in HAUS.items() if GQ[i][0] == "1" and g.distance(Point(punkt)) < r]


# ---------------------------------------------------------------- K Herzkreislauf
def k1():
    k = GANZ; o = k.plan(haeuser="grau")
    for q, z in QMITTE.items():
        a, b = k.p(*HERZ), k.p(*z)
        o += linie([a, b], C["altrosa"], 1.6, dash="4 3")
    u, v = k.p(*HERZ)
    for r, op in ((26, 0.18), (17, 0.3), (10, 0.6)):
        o += kreis(u, v, r, C["altrosa"], op=op)
    return o + kreis(u, v, 5, C["altrosadunkel"]) + k.schrift(HERZ[0] + 60, HERZ[1] - 30, "Herz", 12)


def k2():
    k = GANZ; o = k.plan(haeuser="grau")
    o += geo(box(-5, -5, 305, k.p(0, 548)[1]), C["salbei"], op=0.7)
    o += k.pfeil([(110, 590), (110, 520), (60, 430), (75, 330)], 4, C["altrosa"])
    for x in (-120, 230):
        o += k.pfeil([(x, 585), (x, 500)], 3, C["salbei"])
    o += k.pfeil([(ader_x(330), 330), (ader_x(0), 0), (ader_x(-230), -230)], 3, C["salbei"], glatt=False)
    o += k.pfeil([(-30, 300), (-35, 150), (-20, 0)], 3, C["salbei"])
    return o + k.schrift(-120, 560, "Feld", 11, C["olivdunkel"]) + k.schrift(110, 470, "Lunge", 12)


def k3():
    k = GANZ; o = k.plan(haeuser="grau")
    o += k.pfeil([(75, 440), (ader_x(300), 300), (ader_x(-40), -40), (ader_x(-250), -250)], 6, C["altrosa"], glatt=False)
    o += k.pfeil([(-205, -66), (-60, -66), (HERZ[0], HERZ[1] - 25)], 4, C["altrosa"])
    o += k.pfeil([(HERZ[0] + 60, -110), (210, -116)], 4, C["altrosa"], glatt=False)
    for z in ((-60, 175), (175, 40), (160, -175), (-120, -140)):
        o += k.pfeil([HERZ, ((HERZ[0] + z[0]) / 2, (HERZ[1] + z[1]) / 2 + 10), z], 2.5, C["altrosa"])
    u, v = k.p(*HERZ)
    return o + kreis(u, v, 5, C["altrosadunkel"])


def k4():
    k = GANZ; o = k.plan(haeuser="grau", blass=0.7)
    for f, g, w in BODEN:
        if f in ((0.86, 0.89, 0.75),) and g.area > 4000:               # Hof- und Parkgärten = Mulden
            o += geo(k.g(g), "none", C["aqua"], 1.4, dash="3 2")
    for g in WASSER:
        if g.area < 400 and g.centroid.y > -200:
            c = k.g(g.centroid); o += kreis(c.x, c.y, 3.2, C["aqua"], C["petrol"], 0.8)
    o += linie([k.p(-205, -66), k.p(210, -116)], C["aqua"], 2.2)
    return o


def k5():
    k = GANZ; o = k.plan(haeuser="grau", blass=0.7)
    for g in WASSER:
        o += geo(k.g(g.buffer(1.5)), C["aqua"], C["petrol"], 0.8)
    o += k.pfeil([(-37, 205), (-37, 90), (-20, 10), HERZ], 2.5, C["petrol"])
    o += k.pfeil([HERZ, (55, -45), (ader_x(-60) - 6, -60)], 2.5, C["petrol"])
    o += k.pfeil([(ader_x(-150), -150), (ader_x(-230) + 20, -235), (170, -275)], 3.5, C["petrol"])
    return o + k.schrift(184, -330, "Niere", 11) + k.schrift(-90, 120, "Venen", 11)


def k6():
    k = GANZ; o = k.plan(haeuser="grau", blass=0.75)
    farbe = {"A": C["sandhell"], "1": C["grau05"], "2": C["salbeihell"], "3": C["oliv"], "4": C["salbei"], "5": C["aquahell"]}
    wort = {"A": "Ankommen", "1": "Arbeiten", "2": "Treffen", "3": "Atmen", "4": "Ernten", "5": "Baden"}
    for q in farbe:
        hs = [g for i, g in HAUS.items() if GQ[i][0] == q]
        if hs:
            land = unary_union(hs).convex_hull.buffer(10)
            o += geo(k.g(land), farbe[q], C["schwarz"], 0.8, dash="5 4", op=0.85)
            c = land.centroid
            o += k.schrift(c.x, c.y - 4, wort[q], 11)
    return o


# ---------------------------------------------------------------- W Wasser
def w1():
    return GANZ.plan(blass=0.45)


def w2():
    k = GANZ; o = k.plan(blass=0.45)
    for g in WASSER:
        o += geo(k.g(g.buffer(3)), C["aqua"], C["petrol"], 0.6)
    for f, g, w in BODEN:
        if f in ((0.95, 0.93, 0.84), (0.96, 0.84, 0.84)) and g.centroid.y < 0:          # Erholungsachse und Sportpark fluten
            o += geo(k.g(g), C["aqua"], op=0.55)
    for x in range(20, 300, 26):
        o += linie([(x, 0), (x - 6, 14)], C["petrol"], 1)
    return o


def w5():
    """Hofteich Q1: ein Hof deines Plans, Dachwasser über Rinnen in den Gartenteich."""
    mitte = (-115, 147)
    k = Kachel((mitte[0] - 70, mitte[1] - 70, mitte[0] + 70, mitte[1] + 70))
    o = k.plan(blass=0.3)
    teich = min((g for g in WASSER if g.area < 400), key=lambda g: g.distance(Point(mitte)))
    c = teich.centroid
    for i in hof_haeuser(mitte, 60):
        h = HAUS[i].centroid
        o += k.pfeil([(h.x, h.y), (c.x + (h.x - c.x) * 0.3, c.y + (h.y - c.y) * 0.3)], 2.2, C["petrol"], glatt=False)
    return o + geo(k.g(teich.buffer(1.5)), C["aqua"], C["petrol"], 1)


def w6():
    k = Kachel((110, -360, 250, -220))
    o = k.plan(blass=0.3)
    for (x, y), s in (((184, -262), "Klären"), ((150, -300), "Sitzen"), ((220, -300), "Baden"), ((184, -345), "Boote")):
        o += k.schrift(x, y, s, 12, C["petrol"])
    return o


# ---------------------------------------------------------------- S Besondere Orte
def ort(ausschnitt, etiketten, extra=None):
    k = Kachel(ausschnitt)
    o = k.plan(blass=0.25)
    if extra:
        o += extra(k)
    for x, y, s in etiketten:
        o += k.schrift(x, y, s, 11)
    return o


# ---------------------------------------------------------------- M Morph (Axonometrien mit deinen Häusern)
def gruppe(q, punkt=None, r=1e9):
    return [i for i, g in HAUS.items() if GQ[i][0] == q and (punkt is None or g.distance(Point(punkt)) < r)]


def axo(ids, baeume=0, boden=C["salbeihell"], seed=1):
    hs = [dict(g=HAUS[i], G=GQ[i][1], stuetzen=False) for i in ids]
    feld = unary_union([h["g"] for h in hs]).convex_hull.buffer(8, join_style=2)
    return TY.axo(hs, feld, baeume, boden, seed)


# ---------------------------------------------------------------- P Öffentlich – halböffentlich – halbprivat – privat (Regelwerk Kapitel P)
STUFE = {"oeff": "#E3E8CB", "halboeff": "#F2ECD6", "halbpriv": "#F8DEDF", "priv": "#F1BABC", "haus": C["altrosa"]}
S6 = json.load(open(os.path.join(HIER, "out6", "szene6.json")))


def zonen():
    """Zonen in Weltkoordinaten nach P1: halböffentlich (Hofgärten, Parkfeld, Gartenfelder, Wassergarten), halbprivat (Terrassen auf dem
    Q1-Rücksprung, Mietergärten Q4), privat (Wohnhäuser + 3-m-Vorzone). Alles andere im Gebiet ist öffentlich."""
    eg = unary_union([Polygon(k["ring"]).buffer(0) for k in S6["koerper"] if k["ebene"] == "EG_Gewerbe"])
    og = unary_union([Polygon(k["ring"]).buffer(0) for k in S6["koerper"] if k["ebene"].startswith("OG_")])
    wohnen = unary_union([g for i, g in HAUS.items() if GQ[i][0] not in ("1", "N")] + [og])
    q4 = unary_union([g for i, g in HAUS.items() if GQ[i][0] == "4"])
    felder = [Polygon(r).buffer(0) for r in D["felder"]]
    hof = [g for f, g, w in BODEN if f == (0.86, 0.89, 0.75) and g.area > 4000]
    q5 = unary_union([g for i, g in HAUS.items() if GQ[i][0] == "5"]).convex_hull.buffer(10)
    halboeff = unary_union(hof + [f for f in felder if f.centroid.x > 90 and f.centroid.y > -140] + [q5])
    halbpriv = unary_union([eg.difference(og), q4.buffer(7).difference(q4.buffer(3)).intersection(halboeff)])
    priv = unary_union([g for i, g in HAUS.items() if GQ[i][0] not in ("1", "N")]).buffer(3).difference(unary_union([eg, og]))
    gebiet = unary_union(list(HAUS.values()) + STATION).convex_hull.buffer(25)
    return dict(oeff=gebiet, halboeff=halboeff.difference(priv), halbpriv=halbpriv.difference(wohnen), priv=priv.difference(wohnen),
                haus=wohnen, gewerbe=eg)


Z = zonen()


def zonen_kachel(k, legende=False):
    o = k.plan(blass=0.85, haeuser="grau")
    for name in ("oeff", "halboeff", "halbpriv", "priv"):
        o += geo(k.g(Z[name].intersection(k.rahmen)), STUFE[name], op=0.92)
    o += geo(k.g(Z["halboeff"].intersection(k.rahmen)), stroke=C["ocker"], sw=0.8)          # Gärten im Kleinen lesbar machen
    o += geo(k.g(Z["gewerbe"].intersection(k.rahmen)), C["grau05"], C["schwarz"], 0.6)
    o += geo(k.g(Z["haus"].intersection(k.rahmen)), STUFE["haus"], C["schwarz"], 0.6)
    for g in WASSER:
        if g.intersects(k.rahmen):
            o += geo(k.g(g), C["aqua"])
    if legende:
        o += geo(box(4, 4, 92, 74), C["weiss"], C["grau40"], 0.6)
        for j, (name, wort) in enumerate((("oeff", "öffentlich"), ("halboeff", "halböffentlich"), ("halbpriv", "halbprivat"), ("priv", "privat"))):
            y = 20 + j * 16
            o += geo(box(8, y - 9, 22, y + 2), STUFE[name], C["schwarz"], 0.6) + text(27, y, wort, 10, C["schwarz"])
    return o


def schnitt_streifen(stufen, haus=None):
    """Schemaschnitt: Geländestreifen in Zonenfarben von links nach rechts, Haus am Ende, Mensch geht hinein."""
    o = geo(box(0, 0, 300, 300), C["weiss"]) + linie([(0, 200), (300, 200)], C["schwarz"], 1.5)
    x = 0
    for name, breite, wort in stufen:
        o += geo(box(x, 200, x + breite, 214), STUFE[name]) + P5.schrift(x + breite / 2, 232, wort, 10)
        x += breite
    if haus:
        o += geo(box(*haus), C["weiss"], C["schwarz"], 1.5) + geo(box(haus[0], haus[1], haus[2], haus[1] + 4), C["salbei"])
    return o


def p2():
    o = schnitt_streifen([("oeff", 85, "Ader"), ("halboeff", 85, "Hofgarten"), ("halbpriv", 50, "Terrasse"), ("priv", 80, "Wohnung")], (220, 80, 300, 200))
    o += P5.pfeil([(20, 186), (120, 186), (200, 186), (238, 150)], 3, C["altrosa"])
    return o + text(150, 50, "immer Stufe für Stufe", 12, C["anthrazit"], anchor="middle")


def p3():
    o = geo(box(0, 0, 300, 300), C["weiss"])
    for i, (x0, titel) in enumerate(((10, "Belag"), (108, "Stufe"), (206, "Hecke"))):
        o += linie([(x0, 200), (x0 + 84, 200)], C["schwarz"], 1.5)
        o += geo(box(x0, 200, x0 + 42, 212), STUFE["oeff"]) + geo(box(x0 + 42, 200, x0 + 84, 212), STUFE["halboeff"])
        if i == 0:
            for xx in range(x0 + 44, x0 + 84, 6):
                o += linie([(xx, 200), (xx, 206)], C["anthrazit"], 0.8)
        if i == 1:
            o += geo(box(x0 + 42, 188, x0 + 84, 200), STUFE["halboeff"], C["schwarz"], 1.2)
            o += text(x0 + 63, 182, "15–45 cm", 10, C["anthrazit"], anchor="middle")
        if i == 2:
            o += geo(affinity.scale(Point(x0 + 50, 178).buffer(12), 0.9, 1.25), C["salbei"], C["olivdunkel"], 1)
            o += linie([(x0 + 70, 200), (x0 + 70, 160)], C["anthrazit"], 0.6, dash="2 2") + text(x0 + 66, 156, "≤ 1,2 m", 10, C["anthrazit"], anchor="end")
        o += P5.schrift(x0 + 42, 240, titel, 11)
    return o + text(150, 60, "kein Zaun", 13, C["altrosadunkel"], weight="bold", anchor="middle") + text(150, 78, "außer Kita, Badearm, Bahn", 11, C["anthrazit"], anchor="middle")


def p4():
    o = geo(box(0, 0, 300, 300), C["weiss"]) + linie([(0, 200), (300, 200)], C["schwarz"], 1.5)
    o += geo(box(0, 200, 130, 214), STUFE["oeff"]) + geo(box(130, 200, 172, 214), STUFE["priv"])
    o += geo(box(172, 60, 290, 200), C["weiss"], C["schwarz"], 1.5) + geo(box(172, 172, 290, 178), C["schwarz"])
    for y in (95, 133):
        o += linie([(172, y), (290, y)], C["schwarz"], 1)
    o += geo(box(176, 180, 194, 194), C["aquahell"], C["schwarz"], 0.8)
    o += geo(affinity.scale(Point(150, 188).buffer(10), 1.2, 1.1), C["salbei"], C["olivdunkel"], 1)
    o += linie([(296, 200), (296, 178)], C["anthrazit"], 0.8) + text(294, 214, "0,6–0,9 m", 10, C["anthrazit"], anchor="end")
    o += text(151, 232, "3 m", 10, C["anthrazit"], anchor="middle") + P5.schrift(65, 232, "Weg", 10)
    o += linie([(185, 187), (60, 160)], C["altrosa"], 1.2, dash="3 3") + text(60, 150, "Augen auf den Weg", 10, C["altrosadunkel"])
    return o


def p5():
    mitte = (-115, 147)
    k = Kachel((mitte[0] - 75, mitte[1] - 75, mitte[0] + 75, mitte[1] + 75))
    o = zonen_kachel(k)
    for a, z in (((-185, 215), (-150, 185)), ((-50, 80), (-80, 110))):
        o += k.pfeil([a, z], 3, C["altrosa"], glatt=False)
    return o + k.schrift(-115, 150, "Hofgarten", 11)


def p6():
    k = Kachel((100, -110, 250, 40))
    o = zonen_kachel(k)
    return o + k.schrift(150, -40, "Gemeinschaftsgarten", 10)


def main_p():
    return P4.serie("pikto_P_oeffentlich_privat.svg", "Öffentlich, halböffentlich, privat", "Vier Stufen – vom Weg bis zur Wohnung (Regelwerk Kapitel P)", [
        ("P1 Das ganze Quartier", "Öffentlich bis an die Felder, Gärten halböffentlich, Häuser privat.", zonen_kachel(GANZ, legende=True)),
        ("P2 Trichter", "Vom Weg über den Garten zur Terrasse: keine Sprünge.", p2()),
        ("P3 Schwellen", "Belag, Stufe oder Hecke zeigen die Grenze, kein Zaun.", p3()),
        ("P4 Wohnen im EG", "Hochparterre oder 3 m Vorzone, Fenster zum Weg.", p4()),
        ("P5 Hof in Q1", "Hofgarten halböffentlich, Terrasse auf dem Gewerbe halbprivat.", p5()),
        ("P6 Gartenstadt Q4", "Wege öffentlich, Gemeinschaftsgarten halböffentlich.", p6())], "P")


def main():
    out = [main_p(), P4.serie("pikto_K_kreislauf.svg", "Herzkreislauf", "Das Quartier funktioniert wie ein Körper – auf deinem Plan", [
        ("K1 Herz", "Die Mitte am Spielplatz: Wasserkette, Achse und Ader treffen sich.", k1()),
        ("K2 Lunge", "Vom Feld über den Kreisel: Frischluft und Menschen kommen an.", k2()),
        ("K3 Arterien", "Ader, Achse und Wege bringen Menschen in jedes Quartier.", k3()),
        ("K4 Kapillaren", "Hofgärten und Mulden nehmen den Regen auf.", k4()),
        ("K5 Venen und Niere", "Wasserkette, Ader, dann reinigt das Fingerbecken.", k5()),
        ("K6 Organe", "Jedes Quartier hat eine Aufgabe.", k6())], "K"),
        P4.serie("pikto_W_wasser.svg", "Wasser: trocken und nach Starkregen", "Regen bleibt im Quartier, sichtbar und nutzbar", [
            ("W1 Trocken", "Teiche klein, Achse und Sportpark sind trocken nutzbar.", w1()),
            ("W2 Nach Starkregen", "Teiche steigen, Achse und Sportpark nehmen Wasser auf.", w2()),
            ("W3 Kaskade", "Vom Dach bis in den Kanal, Stufe für Stufe bergab.", P5.w3()),
            ("W4 Retentionsweg", "Neben jedem Weg eine Mulde mit Bäumen.", P5.w4()),
            ("W5 Hofteich", "In jedem Hof fließt das Dachwasser in den Gartenteich.", w5()),
            ("W6 Fingerbecken", "Vier Arme am Kanal: klären, sitzen, baden, Boote.", w6())], "W"),
        P4.serie("pikto_S_orte.svg", "Besondere Orte", "Wo das Quartier sich trifft", [
            ("S1 Ankunft am Kreisel", "Vom Bahnsteig über den Ring auf den Bahnhofsplatz.",
             ort((-40, 340, 200, 580), [(110, 560, "Kreisel"), (45, 395, "Bahnhofsplatz")])),
            ("S2 Mitte am Spielplatz", "Spielplatz, Achse und Ader: hier ist das Herz.",
             ort((-70, -95, 80, 55), [(16, -2, "Spielplatz"), (-20, -80, "Erholungsachse")])),
            ("S3 Sportpark", "Spielfelder am Rand, offen für Schule und Verein.",
             ort((225, -130, 345, -10), [(286, 0, "Sportpark")])),
            ("S4 Lichtungen im Stadtwald", "Drei Lichtungen mit Pavillons im Wald.",
             ort((-215, -290, 45, -160), [(-122, -210, "Lichtung"), (-60, -212, "Lichtung")])),
            ("S5 Gemeinschaftsgärten", "Gärten zwischen den Zeilen der Gartenstadt.",
             ort((95, -115, 265, 110), [(150, 40, "Garten"), (200, -60, "Garten")])),
            ("S6 Wassergarten am Becken", "Drei Häuser, Wassergärten und das Fingerbecken.",
             ort((70, -355, 240, -135), [(160, -150, "Wassergarten"), (184, -320, "Becken")]))], "S"),
        P4.serie("pikto_M_morph.svg", "Vom Gewerbe zum Wald", "Die Körnung wird feiner – deine Häuser als Volumen", [
            ("M1 Gewerbehof Q1", "Höfe mit Gartenteich, EG Gewerbe, 6 Geschosse.", axo(hof_haeuser((-115, 147), 60), boden=C["grau05"])),
            ("M2 Park Q2", "Häuser im Park, 5 Geschosse.", axo(gruppe("2"), 12, seed=3)),
            ("M3 Gartenstadt Q4", "Zeilen mit Gemeinschaftsgärten, 4 Geschosse.", axo(gruppe("4", (170, -60), 70), 14, seed=4)),
            ("M4 Waldhäuser Q3", "Kleine Häuser zwischen Bäumen, 3–4 Geschosse.", axo(gruppe("3", (-135, -128), 60), 7.5, seed=5)),
            ("M5 Wassergarten Q5", "Drei Häuser am Becken, 4 Geschosse.", axo(gruppe("5"), boden=C["aquahell"])),
            ("M6 Bahnhof", "Häuser am Bahnhofsplatz, 3–5 Geschosse.", axo(gruppe("A"), boden=C["sandhell"]))], "M")]
    print(*out, sep="\n")


if __name__ == "__main__":
    main()
