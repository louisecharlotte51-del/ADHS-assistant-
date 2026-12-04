"""
Konzept I Stand 3 – Piktogramm-Serien C und E im Designsystem (gleiche Kachel wie piktos3.py: 6 × 300 px, quer):
  out3/pikto/pikto_C_typologien.svg   Sechs Quartiere, sechs Typologien (Axonometrie aus bebauung3.json, echte Geometrie)
  out3/pikto/pikto_E_dichte.svg       Dichte, Geschossigkeit, Höhe, Material, Gestaltung, Mobilität (Pflicht-Piktos der Auslobung)
Aufruf: python3 piktos3c.py   (nach bebauung3.py)
"""
import json, math, os, random
from shapely.geometry import shape, Polygon, LineString, Point, box
from shapely.geometry.polygon import orient
from shapely.ops import unary_union
from piktos3 import C, T, n, attr, linie, geo, kreis, text, blatt, polys
import felder3 as F3
import plaene as PL
from bebauung import hoehe

HIER = os.path.dirname(os.path.abspath(__file__))
N3 = json.load(open(os.path.join(HIER, "bebauung3.json")))
HS = [dict(h, geo=shape(h["geo"])) for h in N3["haeuser"]]
FE = {nm: P for nm, q, P in F3.FELDER}
QW = N3["kennwerte"]["quartiere"]


# ------------------------------------------------------------------ Axonometrie (Ansicht von Südwesten, Licht von links)
class Axo:
    def __init__(self, ursprung, drehung=-28, hebung=36):
        self.o, self.t = ursprung, math.radians(drehung)
        self.se, self.ce = math.sin(math.radians(hebung)), math.cos(math.radians(hebung))
        self.s, self.dx, self.dy = 1.0, 0.0, 0.0

    def rot(self, x, y):
        x, y = x - self.o.x, y - self.o.y
        return x * math.cos(self.t) - y * math.sin(self.t), x * math.sin(self.t) + y * math.cos(self.t)

    def p(self, x, y, z=0.0):
        xr, yr = self.rot(x, y)
        return self.dx + self.s * xr, self.dy - self.s * (yr * self.se + z * self.ce)

    def tiefe(self, x, y):
        return self.rot(x, y)[1]

    def einpassen(self, punkte3d, rand=16):
        pr = [self.p(*q) for q in punkte3d]
        x0, x1 = min(a for a, b in pr), max(a for a, b in pr)
        y0, y1 = min(b for a, b in pr), max(b for a, b in pr)
        self.s = min((T - 2 * rand) / (x1 - x0), (T - 2 * rand) / (y1 - y0))
        self.dx = T / 2 - self.s * (x0 + x1) / 2
        self.dy = T / 2 - self.s * (y0 + y1) / 2 + 4

    def flaeche(self, g, z=0.0, **kw):
        d = ""
        for p in polys(g):
            for r in [p.exterior, *p.interiors]:
                d += "M" + " L".join(f"{n(a)},{n(b)}" for a, b in (self.p(x, y, z) for x, y in list(r.coords)[:-1])) + "Z"
        return f'<path d="{d}" fill-rule="evenodd"{attr(**kw)}/>' if d else ""

    def linie(self, l, z, farbe, sw, **kw):
        out = ""
        for g in getattr(l, "geoms", [l]):
            if g.geom_type == "LineString" and g.length > 0:
                out += linie([self.p(x, y, z) for x, y in g.coords], farbe, sw, **kw)
        return out


def schatten(g, h, k=0.55):
    """Harter Schatten nach Südosten (Licht von links oben), Länge k·h."""
    d = (k * h * 0.8, -k * h * 0.6)
    teile = [g]
    for p in polys(g):
        cs = list(p.exterior.coords)
        for a, b in zip(cs, cs[1:]):
            teile.append(Polygon([a, b, (b[0] + d[0], b[1] + d[1]), (a[0] + d[0], a[1] + d[1])]).buffer(0))
    return unary_union(teile)


def koerper(ax, g, z0, z1, dach=C["weiss"], dachlinien=None):
    """Prisma: sichtbare Wände (fern zuerst), dann Dach. Wände nach Westen hell, nach Osten grau."""
    out, waende = [], []
    for p in polys(orient(g, 1)):
        for r in [p.exterior, *p.interiors]:
            cs = list(r.coords)
            for a, b in zip(cs, cs[1:]):
                xa, ya = ax.rot(*a)
                xb, yb = ax.rot(*b)
                dxr, dyr = xb - xa, yb - ya
                if dxr <= 1e-6:                       # Außennormale (dy, -dx) zeigt vom Betrachter weg
                    continue
                licht = (b[1] - a[1]) < 0              # Normale nach Westen
                waende.append(((ya + yb) / 2, [ax.p(*a, z0), ax.p(*b, z0), ax.p(*b, z1), ax.p(*a, z1)], licht))
    for _, pts, licht in sorted(waende, key=lambda w: -w[0]):
        out.append(linie(pts, C["schwarz"], 0.9, close=True, join="round").replace('fill="none"', f'fill="{C["weiss"] if licht else C["grau05"]}"'))
    out.append(ax.flaeche(g, z1, fill=dach, stroke=C["schwarz"], sw=1.1, join="round"))
    if dachlinien is not None:
        out.append(ax.linie(dachlinien, z1, C["olivdunkel"], 0.5))
    return "".join(out)


def baum_axo(ax, x, y, r=3.2, h=7.5):
    bx, by = ax.p(x, y, 0)
    kx, ky = ax.p(x, y, h)
    return linie([(bx, by), (kx, ky)], C["olivdunkel"], 0.7) + kreis(kx, ky, max(ax.s * r, 1.6), C["salbei"], C["olivdunkel"], 0.6)


def baeume_in(region, abstand, seed, meide):
    rnd, out = random.Random(seed), []
    x0, y0, x1, y1 = region.bounds
    y = y0
    while y < y1:
        x = x0 + rnd.uniform(0, abstand)
        while x < x1:
            p = Point(x + rnd.uniform(-abstand / 3, abstand / 3), y + rnd.uniform(-abstand / 3, abstand / 3))
            if p.within(region) and not p.within(meide):
                out.append(p)
            x += abstand
        y += abstand * 0.87
    return out


BODEN = {"A": C["sandhell"], "1": C["grau05"], "2": C["salbeihell"], "3": C["salbeihell"], "4": C["salbeihell"], "5": C["sandhell"]}
BAUM = {"A": 16, "1": None, "2": 13, "3": 7.5, "4": 16, "5": 18}


def typ_kachel(feld, q, drehung=-28):
    P = FE[feld]
    hs = [h for h in HS if h["feld"] == feld]
    ax = Axo(P.centroid, drehung)
    umfeld = P.buffer(14, join_style=2)
    top = [(x, y, hoehe(h["g"])) for h in hs for x, y in h["geo"].exterior.coords]
    ax.einpassen([(x, y, 0) for x, y in umfeld.exterior.coords] + top)
    o = [ax.flaeche(umfeld, fill=C["papier"])]
    if q == "3":
        o.append(ax.flaeche(F3.WALD.intersection(umfeld), fill=C["oliv"], op=0.35))
    wasser = PL.WASSER.intersection(umfeld)
    if not wasser.is_empty:
        o.append(ax.flaeche(wasser, -0.5, fill=C["aqua"]))
    o.append(ax.flaeche(P, fill=BODEN[q]))
    if feld == "A.1":
        o.append(ax.flaeche(F3.BAHNHOFSPLATZ, fill=C["sand"], op=0.7))
    o.append(ax.flaeche(P, stroke=C["schwarz"], sw=0.8, dash="5 4"))
    geb = unary_union([h["geo"] for h in hs])
    o.append(ax.flaeche(unary_union([schatten(h["geo"], hoehe(h["g"])) for h in hs]).intersection(umfeld).difference(geb),
                        fill=C["anthrazit"], op=0.2))
    obj = []
    for h in hs:
        z1 = hoehe(h["g"])
        z0 = hoehe(h["sockel"]) if h.get("sockel") else 0.0
        dl = None
        dach = C["weiss"]
        if h["typ"] in ("werkhalle", "gartenhalle", "markthalle"):
            dach = C["salbeihell"] if h["typ"] == "werkhalle" else C["weiss"]
            x0, y0, x1, y1 = h["geo"].bounds
            dl = unary_union([LineString([(x, y0), (x, y1)]) for x in range(int(x0) + 3, int(x1), 6)]).intersection(h["geo"].buffer(-1))
        rang = 0 if h["typ"] in ("werkhalle", "markthalle", "gartenhalle") else 1
        c = h["geo"].centroid
        obj.append((rang, -ax.tiefe(c.x, c.y), koerper(ax, h["geo"], z0, z1, dach, dl)))
    if BAUM[q]:
        region = (umfeld if q == "3" else P).buffer(-2)
        for p in baeume_in(region, BAUM[q], len(feld) * 7 + 3, geb.buffer(4)):
            obj.append((1, -ax.tiefe(p.x, p.y) + 0.01, baum_axo(ax, p.x, p.y, 2.8 if q == "3" else 3.4)))
    for _, _, s in sorted(obj, key=lambda t: (t[0], t[1])):
        o.append(s)
    w = QW[q]
    o.append(text(T - 12, 22, f'GFZ {w["gfz"]:.1f}'.replace(".", ","), 12, C["anthrazit"], anchor="end", weight="bold"))
    return "".join(o)


# ------------------------------------------------------------------ Serie E: Pflicht-Piktos Dichte, Geschossigkeit, Höhe, Material, Gestaltung
NAME = {"A": "A", "1": "Q1", "2": "Q2", "3": "Q3", "4": "Q4", "5": "Q5"}


def e1():
    """Dichte: GFZ je Quartier als Stapel von Geschossplatten (1 Platte = GFZ 0,25)."""
    o = []
    reihe = sorted(QW, key=lambda q: -QW[q]["gfz"])
    for i, q in enumerate(reihe):
        x, g = 30 + i * 42, QW[q]["gfz"]
        k = g / 0.25
        for j in range(int(math.ceil(k))):
            hj = 11 * min(1, k - j)
            y = 250 - 12 * j - hj
            o.append(f'<rect x="{x}" y="{n(y)}" width="30" height="{n(hj)}"{attr(C["weiss"] if j % 2 else C["grau05"], C["schwarz"], 0.9)}/>')
        o.append(text(x + 15, 270, NAME[q], 12, weight="bold", anchor="middle"))
        o.append(text(x + 15, 286, f"{g:.1f}".replace(".", ","), 11, anchor="middle"))
    o.append(linie([(20, 251), (282, 251)], C["schwarz"], 1.2))
    o.append(text(20, 30, "GFZ je Quartier", 11, C["grau40"]))
    return "".join(o)


def e2():
    """Geschossigkeit: Felder nach üblicher Geschosszahl, Grauwert wächst mit der Höhe."""
    alle = unary_union(list(FE.values()))
    x0, y0, x1, y1 = alle.bounds
    s = min(260 / (x1 - x0), 262 / (y1 - y0))
    ox, oy = (T - s * (x1 - x0)) / 2, (T - s * (y1 - y0)) / 2

    def tr(g):
        from shapely import affinity
        return affinity.affine_transform(g, [s, 0, 0, -s, ox - s * x0, oy + s * y1])
    o = [geo(tr(PL.WASSER.intersection(box(x0 - 50, y0 - 50, x1 + 50, y1))), C["aqua"])]
    from statistics import median
    for nm, P in FE.items():
        gs = [h["g"] for h in HS if h["feld"] == nm]
        if not gs:
            o.append(geo(tr(P), C["weiss"], C["grau40"], 0.6, dash="3 3"))
            continue
        g = int(median(gs))
        op = 0.12 if g <= 3 else 0.28 if g <= 5 else 0.5 if g <= 7 else 0.75
        o.append(geo(tr(P), C["anthrazit"], C["weiss"], 1.0, op=op))
        c = tr(P.representative_point())
        o.append(text(c.x, c.y + 4, ["", "I", "II", "III", "IV", "V", "VI", "VII", "VIII"][min(g, 8)], 10,
                      C["weiss"] if op >= 0.5 else C["schwarz"], anchor="middle", weight="bold"))
    turm = [h for h in HS if h["typ"] == "hochpunkt"]
    for h in turm:
        c = tr(h["geo"].centroid)
        o.append(kreis(c.x, c.y, 6, C["schwarz"]) + text(c.x + 9, c.y + 4, "XIV", 10, weight="bold"))
    return "".join(o)


def e3():
    """Höhe: Profil vom Bahnhof bis zum Kanal (West-Strang), 4 px je Meter, Höhenlinien alle 10 m."""
    gy, k = 238, 3.6
    o = []
    for m in (10, 20, 30, 40):
        o.append(linie([(26, gy - k * m), (290, gy - k * m)], C["grau40"], 0.5, dash="2 3"))
        o.append(text(22, gy - k * m + 4, f"{m}", 9, C["grau40"], anchor="end"))
    o.append(text(22, gy - k * 47, "m", 9, C["grau40"], anchor="end"))

    def kl(x0, x1, z0, z1, fill=C["weiss"]):
        return f'<rect x="{n(x0)}" y="{n(gy - k * z1)}" width="{n(x1 - x0)}" height="{n(k * (z1 - z0))}"{attr(fill, C["schwarz"], 1.0)}/>'
    o.append(f'<rect x="28" y="{gy}" width="20" height="12"{attr(C["grau05"], C["grau40"], 0.6)}/>')  # Gleise im Einschnitt
    o.append(kl(52, 64, 0, hoehe(14)) + kl(68, 92, 0, hoehe(7)))                                     # A: Turm + Rand
    o.append(kl(98, 150, 0, hoehe(2), C["salbeihell"]) + kl(106, 120, hoehe(2), hoehe(7)) + kl(130, 144, hoehe(2), hoehe(7)))  # Q1
    o.append(kl(160, 174, 0, hoehe(5)) + kl(182, 196, 0, hoehe(5)))                                  # Q2 Villen
    o.append(kl(206, 216, 0, hoehe(3)) + kl(222, 232, 0, hoehe(4)))                                  # Q3 Waldhäuser
    for x in (200, 219, 238, 246, 254):
        o.append(linie([(x, gy), (x, gy - 22)], C["olivdunkel"], 0.7) + kreis(x, gy - 24, 7, C["salbei"], C["olivdunkel"], 0.6))
    o.append(f'<rect x="264" y="{gy + 4}" width="30" height="14"{attr(C["aqua"])}/>')
    o.append(linie([(20, gy), (264, gy)], C["schwarz"], 1.4))
    for x, s in ((38, "Bahn"), (72, "A"), (124, "Q1"), (178, "Q2"), (219, "Q3"), (278, "Kanal")):
        o.append(text(x, gy + 34, s, 11, weight="bold" if s not in ("Bahn", "Kanal") else None, anchor="middle"))
    o.append(text(58, gy - k * hoehe(14) - 6, f"{hoehe(14):.0f} m".replace(".", ","), 10, anchor="middle"))
    return "".join(o)


def muster(x, y, w, h, art):
    o = []
    r = lambda f: f'<rect x="{x}" y="{y}" width="{w}" height="{h}"{attr(f, C["schwarz"], 0.8)}/>'
    if art == "klinker":
        o.append(r(C["sandhell"]))
        for j, yy in enumerate(range(y + 6, y + h, 6)):
            o.append(linie([(x, yy), (x + w, yy)], C["anthrazit"], 0.4))
            for xx in range(x + (6 if j % 2 else 0), x + w, 12):
                o.append(linie([(xx, yy - 6), (xx, yy)], C["anthrazit"], 0.4))
    elif art == "blech":
        o.append(r(C["grau05"]))
        for xx in range(x + 3, x + w, 3):
            o.append(linie([(xx, y), (xx, y + h)], C["grau40"], 0.5))
        o.append(f'<rect x="{x}" y="{y + h * 0.55}" width="{w}" height="{h * 0.2}"{attr(C["wassergrau"], C["schwarz"], 0.6)}/>')
    elif art == "holz_hell":
        o.append(r(C["sand"]))
        for xx in range(x + 7, x + w, 7):
            o.append(linie([(xx, y), (xx, y + h)], C["anthrazit"], 0.4))
    elif art == "laerche":
        o.append(r("#C9B99C"))
        for yy in range(y + 5, y + h, 5):
            o.append(linie([(x, yy), (x + w, yy)], C["anthrazit"], 0.4))
    elif art == "putz":
        o.append(r(C["weiss"]))
        rnd = random.Random(4)
        for _ in range(120):
            o.append(kreis(x + rnd.uniform(2, w - 2), y + rnd.uniform(2, h - 2), 0.6, C["grau40"]))
    elif art == "beton":
        o.append(r(C["wassergrau"]))
        for yy in range(y, y + h, 20):
            for xx in range(x, x + w, 26):
                o.append(f'<rect x="{xx}" y="{yy}" width="26" height="20"{attr(stroke=C["grau40"], sw=0.5)}/>')
                o.append(kreis(xx + 5, yy + 5, 0.9, C["grau40"]) + kreis(xx + 21, yy + 15, 0.9, C["grau40"]))
    return "".join(o)


def e4():
    """Material: ein Fassadenmaterial je Quartier."""
    felder = [("A", "Klinker hell", "klinker"), ("Q1", "Blech + Glas", "blech"), ("Q2", "Holz hell", "holz_hell"),
              ("Q3", "Lärche", "laerche"), ("Q4", "Kalkputz", "putz"), ("Q5", "Beton + Holz", "beton")]
    o = []
    for i, (q, name, art) in enumerate(felder):
        x, y = 20 + (i % 3) * 92, 18 + (i // 3) * 138
        o.append(muster(x, y, 78, 90, art))
        o.append(text(x, y + 106, q, 11, weight="bold") + text(x, y + 121, name, 11))
    return "".join(o)


def e5():
    """Gestaltung: Fassadenansicht mit hohem Erdgeschoss, wechselnden Abschnitten und Dachgarten."""
    k, gy, x0 = 4.4, 250, 22
    o = []
    eg, og, n_og = 4.5, 3.1, 5
    segs = [(x0, 120, 5), (x0 + 120, 136, 4)]
    for xs, w, raster in segs:
        o.append(f'<rect x="{xs}" y="{n(gy - k * (eg + n_og * og))}" width="{w}" height="{n(k * (eg + n_og * og))}"{attr(C["weiss"], C["schwarz"], 1.1)}/>')
        o.append(f'<rect x="{xs + 4}" y="{n(gy - k * eg + 4)}" width="{w - 8}" height="{n(k * eg - 4)}"{attr(C["wassergrau"], C["schwarz"], 0.7)}/>')
        for j in range(n_og):
            y = gy - k * (eg + (j + 1) * og) + 3
            fw = (w - 8) / raster
            for m in range(raster):
                o.append(f'<rect x="{n(xs + 6 + m * fw)}" y="{n(y)}" width="{n(fw * (0.5 if raster == 5 else 0.7))}" height="{n(k * og * 0.6)}"{attr(C["grau05"], C["schwarz"], 0.6)}/>')
    top = gy - k * (eg + n_og * og)
    o.append(f'<rect x="{x0 + 14}" y="{n(top - k * 3)}" width="{220}" height="{n(k * 3)}"{attr(C["weiss"], C["schwarz"], 1.0)}/>')
    for x in range(x0 + 8, x0 + 250, 18):
        o.append(kreis(x, top - 2, 4, C["salbei"], C["olivdunkel"], 0.6))
    o.append(linie([(12, gy), (290, gy)], C["schwarz"], 1.4))
    o.append(linie([(x0 + 120, top - 30), (x0 + 120, gy + 8)], C["altrosadunkel"], 1.0, dash="4 3"))
    o.append(text(x0 + 120, top - 36, "neuer Abschnitt alle 15–25 m", 10, C["altrosadunkel"], anchor="middle"))
    o.append(text(x0 + 6, gy + 18, "EG 4,5 m hoch, offen", 10))
    o.append(text(x0 + 6, top - k * 3 - 8, "Dachgarten", 10))
    return "".join(o)


def e6():
    """Mobilität: je 10 Wohnungen 3 Stellplätze in der Quartiersgarage und 20 Radplätze am Haus."""
    o = [text(20, 34, "10 Wohnungen", 11, weight="bold")]
    for i in range(10):
        x = 20 + i * 26
        o.append(f'<path d="M{x},{70} L{x + 9},{60} L{x + 18},{70} L{x + 18},{84} L{x},{84}Z"{attr(C["weiss"], C["schwarz"], 1.0)}/>')
    o.append(text(20, 122, "3 Autos in der Garage am Rand", 11, weight="bold"))
    for i in range(3):
        x = 20 + i * 40
        o.append(f'<rect x="{x}" y="134" width="30" height="16" rx="4"{attr(C["grau05"], C["schwarz"], 1.0)}/>'
                 + kreis(x + 7, 151, 3.5, C["schwarz"]) + kreis(x + 23, 151, 3.5, C["schwarz"]))
    o.append(text(20, 190, "20 Räder am Haus", 11, weight="bold"))
    for i in range(20):
        x, y = 26 + (i % 10) * 26, 210 + (i // 10) * 30
        o.append(kreis(x, y, 5.5, stroke=C["altrosa"], sw=1.2) + kreis(x + 12, y, 5.5, stroke=C["altrosa"], sw=1.2)
                 + linie([(x, y), (x + 6, y - 6), (x + 12, y)], C["altrosa"], 1.2))
    return "".join(o)


def main():
    q = {"A": "A.1", "1": "1.2", "2": "2.5", "3": "3.1", "4": "4.3", "5": "5.2"}
    pc = blatt("pikto_C_typologien.svg", "Sechs Quartiere, sechs Typologien", "Vom geschlossenen Werk zum offenen Wald – jede Form folgt ihrer Nutzung", [
        ("A Platzrahmen", "Häuser rahmen den Bahnhofsplatz, der Turm markiert die Ankunft.", typ_kachel(q["A"], "A", 62)),
        ("Q1 Werkhallen + Dachriegel", "Hallen füllen das Feld, Wohnriegel stehen auf dem Gartendach.", typ_kachel(q["1"], "1")),
        ("Q2 Villen im Park", "Einzelhäuser am Feldrand, die Mitte bleibt Park.", typ_kachel(q["2"], "2")),
        ("Q3 Waldhäuser", "Kleine Hausgruppen stehen zwischen den Bäumen.", typ_kachel(q["3"], "3")),
        ("Q4 Gartenzeilen", "Freie Zeilen, dazwischen Gärten wie in der Kolonie.", typ_kachel(q["4"], "4")),
        ("Q5 Terrassen", "Zeilen parallel zum Kanal, Gassen führen zum Wasser.", typ_kachel(q["5"], "5"))])
    pe = blatt("pikto_E_dichte.svg", "Dichte, Höhe, Material", "Geschossigkeit und Gestaltung auf einen Blick", [
        ("E1 Dichte", "Am Bahnhof am dichtesten, zum Wald hin lockerer.", e1()),
        ("E2 Geschossigkeit", "Sieben Geschosse am Werk, drei bis vier im Wald.", e2()),
        ("E3 Höhe", "Ein Hochpunkt am Bahnhof, zum Wasser hin niedrig.", e3()),
        ("E4 Material", "Jedes Quartier hat sein Material, Holz zum Wald.", e4()),
        ("E5 Gestaltung", "Hohes Erdgeschoss, wechselnde Fassaden, grünes Dach.", e5()),
        ("E6 Mobilität", "Wenige Autos am Rand, viele Räder direkt am Haus.", e6())])
    print(pc, pe, sep="\n")


if __name__ == "__main__":
    main()
