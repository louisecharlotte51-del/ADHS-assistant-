"""
Konzept I „Grüne Adern“ – Piktogramm-Serien im Designsystem „Südring Tempelhof“ (Komponente Konzeptdiagramm):
6 quadratische Kacheln 300 × 300 px je Blatt (quer), Titel + 1 Satz je Kachel, 1 px = 0,5 mm.
  out3/pikto/pikto_A_areal.svg   Das Areal in sechs Bildern
  out3/pikto/pikto_B_regeln.svg  Regelwerk Baufeld
  out3/pikto/pikto_D_hoefe.svg   Hoftypen und Grünräume
Maßstäbe: Serie A ~0,27 px/m (Areal 500 × 1000 m), Grundrisse B/D 2,4 px/m, Schnitte (B4, D2) 3,0 px/m.
Aufruf: python3 piktos3.py
"""
import math, os, random
from shapely.geometry import Polygon, LineString, Point, box
from shapely.ops import unary_union, substring

HIER = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HIER, "out3", "pikto")

C = dict(papier="#FEFEFD", weiss="#FFFFFF", anthrazit="#46494B", schwarz="#1E2022", grau05="#F0F1F2", grau40="#A3A8AB",
         wassergrau="#D1D5D7", sandhell="#F2ECD6", sand="#E6DACB", rosasehrhell="#F8DEDF", rosahell="#F1BABC",
         altrosa="#C4797F", altrosadunkel="#8F4F56", salbeihell="#E3E8CB", salbei="#CDD5A5", oliv="#A1AC67",
         olivdunkel="#6A7340", aquahell="#CFE5E6", aqua="#8FBFC2", petrol="#5E8898", ocker="#D19E63")
FONT = '"Helvetica Neue", Helvetica, Arial, sans-serif'
T, G, KOPF, FUSS = 300, 32, 110, 90          # Kachel, Bundsteg, Kopf, Textzone
W, H = 6 * T + 7 * G, KOPF + T + FUSS


# ------------------------------------------------------------------ SVG-Grundbausteine
def n(v):
    return f"{v:.1f}".rstrip("0").rstrip(".")


def attr(fill="none", stroke=None, sw=None, dash=None, op=None, cap=None, join=None):
    a = f' fill="{fill}"'
    if stroke:
        a += f' stroke="{stroke}" stroke-width="{n(sw)}"'
    if dash:
        a += f' stroke-dasharray="{dash}"'
    if op is not None:
        a += f' fill-opacity="{op}"'
    if cap:
        a += f' stroke-linecap="{cap}"'
    if join:
        a += f' stroke-linejoin="{join}"'
    return a


def linie(pts, stroke, sw, close=False, **kw):
    d = "M" + " L".join(f"{n(x)},{n(y)}" for x, y in pts) + ("Z" if close else "")
    return f'<path d="{d}"{attr(stroke=stroke, sw=sw, **kw)}/>'


def polys(g):
    if g.is_empty:
        return []
    if g.geom_type == "Polygon":
        return [g]
    if hasattr(g, "geoms"):
        return [p for x in g.geoms for p in polys(x)]
    return []


def geo(g, fill="none", stroke=None, sw=None, **kw):
    d = ""
    for p in polys(g):
        for ring in [p.exterior, *p.interiors]:
            d += "M" + " L".join(f"{n(x)},{n(y)}" for x, y in list(ring.coords)[:-1]) + "Z"
    return f'<path d="{d}" fill-rule="evenodd"{attr(fill, stroke, sw, **kw)}/>' if d else ""


def kreis(cx, cy, r, fill="none", stroke=None, sw=None, **kw):
    return f'<circle cx="{n(cx)}" cy="{n(cy)}" r="{n(r)}"{attr(fill, stroke, sw, **kw)}/>'


def text(x, y, s, size=10, fill=C["anthrazit"], weight=None, anchor=None, ls=None, extra=""):
    a = f' font-weight="{weight}"' if weight else ""
    a += f' text-anchor="{anchor}"' if anchor else ""
    a += f' letter-spacing="{ls}"' if ls else ""
    return f'<text x="{n(x)}" y="{n(y)}" font-size="{size}" fill="{fill}"{a}{extra}>{s}</text>'


def ring(x0, y0, x1, y1, t):
    return box(x0, y0, x1, y1).difference(box(x0 + t, y0 + t, x1 - t, y1 - t))


def haus(g):                       # Neubau: weiß, schwarze Kontur 1,5
    return geo(g, C["weiss"], C["schwarz"], 1.5)


def bestand(g):                    # Kontext: Grau 05, Linie 0,6 Grau 40
    return geo(g, C["grau05"], C["grau40"], 0.6)


def baum(x, y, r):
    return kreis(x, y, r, C["salbei"], C["olivdunkel"], 0.8)


def ort(x, y, r=8):                # Aufenthaltszone + gestrichelter Ortsring
    return kreis(x, y, r, C["rosahell"], op=0.55) + kreis(x, y, r + 5, stroke=C["altrosadunkel"], sw=1.2, dash="6 4")


def baufeld(g):
    return geo(g, stroke=C["schwarz"], sw=0.8, dash="5 4")


def chaikin(pts, k=3, closed=False):
    for _ in range(k):
        seq = pts + [pts[0]] if closed else pts
        q = [] if closed else [pts[0]]
        for (ax, ay), (bx, by) in zip(seq, seq[1:]):
            q += [(0.75 * ax + 0.25 * bx, 0.75 * ay + 0.25 * by), (0.25 * ax + 0.75 * bx, 0.25 * ay + 0.75 * by)]
        pts = q if closed else q + [pts[-1]]
    return pts


def spitze(base, tip, w, col):
    L, hw = 2.2 * w + 2.5, 1.4 * w + 1.6
    ux, uy = tip[0] - base[0], tip[1] - base[1]
    m = math.hypot(ux, uy)
    ux, uy = ux / m, uy / m
    bx, by = tip[0] - ux * L, tip[1] - uy * L
    return linie([tip, (bx - uy * hw, by + ux * hw), (bx + uy * hw, by - ux * hw)], None, None, close=True).replace('fill="none"', f'fill="{col}"')


def pfeil(pts, w=3, col=C["altrosa"]):
    """Linie mit runden Knicken und geschlossener Spitze (Haupt 7 px, Neben 3 px)."""
    ls = LineString(pts)
    L = 2.2 * w + 2.5
    body = substring(ls, 0, ls.length - L + 1)
    base = ls.interpolate(ls.length - L)
    return (linie(list(body.coords), col, w, join="round", cap="butt") + spitze((base.x, base.y), pts[-1], w, col))


def baeume(region, r, anzahl, seed, meide=None, dicht=0.95):
    rng, pts, versuche = random.Random(seed), [], 0
    x0, y0, x1, y1 = region.bounds
    while len(pts) < anzahl and versuche < anzahl * 400:
        versuche += 1
        x, y, rr = rng.uniform(x0, x1), rng.uniform(y0, y1), r * rng.uniform(0.8, 1.15)
        p = Point(x, y)
        if not region.contains(p) or (meide is not None and meide.distance(p) < rr + 1.5):
            continue
        if any(math.hypot(x - a, y - b) < (rr + c) * dicht for a, b, c in pts):
            continue
        pts.append((x, y, rr))
    return "".join(baum(*p) for p in pts)


def nordpfeil(x=284, y=12):
    return (linie([(x, y), (x + 4.5, y + 12), (x, y + 9), (x - 4.5, y + 12)], None, None, close=True).replace('fill="none"', f'fill="{C["anthrazit"]}"')
            + text(x, y + 23, "N", 9, anchor="middle", weight="bold"))


def linse(cx, cy, hl, hh, adern=4):
    """Blattdach der S-Bahn-Station: Linse aus zwei Bögen, Mittelrippe + Blattadern als Dachlinien."""
    d = f"M{n(cx - hl)},{n(cy)} Q{n(cx)},{n(cy - 2 * hh)} {n(cx + hl)},{n(cy)} Q{n(cx)},{n(cy + 2 * hh)} {n(cx - hl)},{n(cy)}Z"
    o = f'<path d="{d}"{attr(C["weiss"], C["schwarz"], 1.5)}/>' + linie([(cx - hl, cy), (cx + hl, cy)], C["schwarz"], 0.8)
    for k in range(1, adern + 1):
        x = cx - hl + 2 * hl * k / (adern + 1)
        xe = x + hl * 0.28
        t = (xe - cx + hl) / (2 * hl)
        dy = 4 * hh * t * (1 - t) * 0.8
        o += linie([(xe, cy - dy), (x, cy), (xe, cy + dy)], C["schwarz"], 0.8)
    return o


def umbruch(s, maxz=46):
    if len(s) <= 40:
        return [s]
    w = s.split()
    i = min(range(1, len(w)), key=lambda i: max(len(" ".join(w[:i])), len(" ".join(w[i:]))))
    zeilen = [" ".join(w[:i]), " ".join(w[i:])]
    assert all(len(z) <= maxz for z in zeilen), zeilen
    return zeilen


def blatt(datei, titel, untertitel, kacheln):
    o = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{n(W / 2)}mm" height="{n(H / 2)}mm" viewBox="0 0 {W} {H}" font-family=\'{FONT}\'>',
         f'<defs><clipPath id="k"><rect width="{T}" height="{T}"/></clipPath></defs>',
         f'<rect width="{W}" height="{H}" fill="{C["papier"]}"/>',
         text(G, 58, titel, 34, C["altrosadunkel"], weight=500), text(G, 90, untertitel, 18, C["altrosadunkel"])]
    assert len(kacheln) == 6
    for i, (kt, satz, body) in enumerate(kacheln):
        x = G + i * (T + G)
        o.append(f'<g transform="translate({x},{KOPF})"><rect width="{T}" height="{T}" fill="{C["weiss"]}"/>'
                 f'<g clip-path="url(#k)">{body}</g><rect width="{T}" height="{T}"{attr(stroke=C["grau40"], sw=0.6)}/></g>')
        o.append(text(x, KOPF + T + 28, kt.upper(), 14, weight="bold", ls="0.06em"))
        for j, z in enumerate(umbruch(satz)):
            o.append(text(x, KOPF + T + 49 + 17 * j, z, 13))
    o.append("</svg>")
    os.makedirs(OUT, exist_ok=True)
    pfad = os.path.join(OUT, datei)
    with open(pfad, "w", encoding="utf-8") as fh:
        fh.write("\n".join(o))
    return pfad


# ------------------------------------------------------------------ Serie A: Areal-Schema (Kachelkoordinaten, Norden oben)
XW, XE, XM, SB = 82, 218, 150, 3.5          # Arealkanten, Achse Komturstraße, halbe Straßenbreite


def ufer_n(x):                               # Nordkante Teltowkanal (Diagonale)
    return 282 - 32 / 300 * x


KANAL = Polygon([(-10, ufer_n(-10)), (310, ufer_n(310)), (310, ufer_n(310) + 16), (-10, ufer_n(-10) + 16)])
AREAL = Polygon([(XW, 40), (XE, 40), (XE, ufer_n(XE)), (XW, ufer_n(XW))])
PLATZ_A = box(122, 40, 178, 80)
QA = [ring(84, 44, 118, 86, 7), ring(182, 44, 216, 86, 7), box(122, 80, 138, 88), box(162, 80, 178, 88)]
Q1 = [ring(86, 98, 110, 132, 6), ring(114, 98, 138, 132, 6)]
Q2_PARK = box(XW, 138, 146, 176)
Q2 = [box(86, 141, 95, 150), box(86, 165, 95, 174), box(118, 166, 127, 175), box(130, 152, 139, 161)]
Q4_HOF = box(174, 110, 204, 166)
Q4 = [unary_union([box(164, 100, 214, 110), box(204, 110, 214, 150)]), unary_union([box(164, 166, 200, 176), box(164, 126, 174, 166)])]
ACHSE = box(XW, 180, XE, 192)
Q3 = [box(96, 200, 103, 207), box(112, 197, 119, 204), box(128, 201, 135, 208), box(104, 214, 111, 221),
      box(122, 216, 129, 223), box(114, 232, 121, 239), box(128, 244, 135, 251)]
WALD = Polygon([(XW, 212), (XW, ufer_n(XW)), (140, ufer_n(140))])
Q5 = [ring(158, 198, 180, 224, 6), ring(194, 198, 216, 224, 6), box(196, 230, 216, 248)]
UFERPARK = box(154, 230, 192, 300).intersection(AREAL)
BRUECKE_Y = (236, 246)
P_ANKUNFT, P_HAUPT, P_UFER, P_GARTEN = (150, 60), (112, 157), (178, 253), (189, 137)


def kontext():
    frei = box(-5, 38, 305, 305).difference(AREAL.buffer(9, join_style=2)).difference(KANAL.buffer(4))
    o = ""
    for x0 in (2, 38, 230, 266):
        for y0 in range(42, 300, 34):
            g = box(x0, y0, x0 + 30, y0 + 28).intersection(frei)
            if g.area > 150:
                o += bestand(g)
    return o


def bahn():
    o = linie([(-5, 10), (305, 10), (305, 36), (-5, 36)], None, None, close=True).replace('fill="none"', f'fill="{C["grau05"]}"')
    for y in (10, 36):
        o += linie([(-5, y), (305, y)], C["grau40"], 0.6)
    for y in (17, 20, 26, 29):
        o += linie([(-5, y), (305, y)], C["grau40"], 0.6)
    return o + linse(XM, 23, 40, 10, adern=3)


def strassen(breit=False):
    hb = 5.5 if breit else SB
    o = ""
    for x0, x1 in ((74, 80), (220, 226)):
        o += geo(box(x0, 36, x1, ufer_n(x0) + 2), C["wassergrau"])
    hs = box(XM - hb, 88, XM + hb, 305)
    o += geo(hs, C["wassergrau"], C["grau40"] if breit else None, 0.8)
    return o


def kanal(hs=True):
    o = geo(KANAL, C["aqua"])
    for dy in (0, 16):
        o += linie([(-10, ufer_n(-10) + dy), (310, ufer_n(310) + dy)], C["petrol"], 0.8)
    if hs:                                    # Straßenbrücke über den Kanal
        o += geo(box(XM - SB, ufer_n(XM) - 1, XM + SB, ufer_n(XM) + 17), C["wassergrau"])
        for x in (XM - SB - 1, XM + SB + 1):
            o += linie([(x, ufer_n(x) - 2), (x, ufer_n(x) + 18)], C["schwarz"], 0.8)
    return o


def bruecke(y0, y1, x0=XM - SB - 2, x1=XM + SB + 2):
    return linie([(x0, y0), (x1, y0)], C["schwarz"], 0.8) + linie([(x0, y1), (x1, y1)], C["schwarz"], 0.8)


def gebaeude(stil=None, ohne=()):
    """Alle Neubauten des Schemas; stil: dict Quartier -> 'grau' für Kontextdarstellung."""
    stil = stil or {}
    o = ""
    for q, gs in (("A", QA), ("1", Q1), ("2", Q2), ("4", Q4), ("3", Q3), ("5", Q5)):
        for g in gs:
            if any(g.equals(x) for x in ohne):
                continue
            o += bestand(g) if stil.get(q) == "grau" else haus(g)
    return o


def a1():
    grau = {q: "grau" for q in "A45"}
    o = kontext() + bahn()
    o += geo(unary_union([Q2_PARK, ACHSE]), C["salbeihell"]) + geo(WALD, C["salbeihell"])
    o += strassen() + kanal()
    o += gebaeude(grau)
    o += baeume(Q2_PARK, 3.2, 6, 3, meide=unary_union(Q2).buffer(1))
    o += baeume(WALD.buffer(-1), 3.6, 40, 5, dicht=0.8)
    o += baeume(box(XW, 196, 138, 270).intersection(AREAL).difference(WALD), 3.2, 9, 8, meide=unary_union(Q3).buffer(1))
    return o


def a2():
    zug = unary_union([WALD, Polygon([(XW, 228), (120, 226), (140, 236), (146, 236), (146, 246), (140, 262), (XW, 268)]),
                       box(XM - SB - 1, BRUECKE_Y[0], XM + SB + 1, BRUECKE_Y[1])]).intersection(AREAL.buffer(0.1))
    o = kontext() + bahn()
    o += geo(unary_union([Q2_PARK, ACHSE]), C["salbeihell"])
    o += strassen() + kanal()
    o += geo(UFERPARK, C["salbeihell"]) + geo(zug, C["salbei"])
    o += bruecke(*BRUECKE_Y)
    o += gebaeude()
    o += baeume(zug.buffer(-1.5), 3.5, 60, 11, meide=unary_union(Q3).buffer(1.5), dicht=0.8)
    o += baeume(UFERPARK.buffer(-2), 3.4, 7, 12, dicht=0.9)
    return o


def a3():
    wege = [(150, 42), (142, 62), (142, 90), (142, 126), (126, 146), P_HAUPT, (122, 172), (140, 186), (142, 212), (143, 232),
            (150, 241), (164, 246), P_UFER, (188, 244), (187, 226), (187, 204), (194, 188), (207, 170), (202, 152), P_GARTEN,
            (172, 120), (158, 104), (158, 82), (158, 62)]
    loop = chaikin(wege, 3, closed=True)
    lr = LineString(loop + [loop[0]])
    o = kontext() + bahn() + geo(PLATZ_A, C["sandhell"])
    o += strassen() + kanal()
    o += gebaeude()
    o += "".join(ort(*p) for p in (P_ANKUNFT, P_HAUPT, P_UFER, P_GARTEN))
    o += linie(loop, C["altrosa"], 7, close=True, join="round")
    s = lr.project(Point(158, 92))
    o += spitze((lr.interpolate(s + 4).x, lr.interpolate(s + 4).y), (lr.interpolate(s - 6).x, lr.interpolate(s - 6).y), 7, C["altrosa"])
    o += bruecke(236, 247, XM - SB - 3, XM + SB + 3)
    return o


def a4():
    lauf = chaikin([(XM, 33), (XM, 62), (142, 82), (142, 128), (126, 146), P_HAUPT, (126, 172), (140, 186), (142, 214),
                    (146, 238), (162, 242), (172, 248), (176, ufer_n(176) + 6)], 3)
    o = kontext() + bahn()
    o += geo(unary_union([Q2_PARK, ACHSE, UFERPARK]), C["salbeihell"])
    o += strassen() + kanal()
    o += gebaeude()
    o += pfeil(lauf, 4, C["aqua"])
    for x, y, r in ((XM, 60, 7), (P_HAUPT[0], P_HAUPT[1], 8), (140, 186, 6), (166, 244, 6.5)):
        o += kreis(x, y, r, C["aquahell"], C["petrol"], 0.8)
    o += linse(XM, 23, 40, 10, adern=3)
    return o


def a5():
    hub_n, hub_s = box(162, 82, 176, 96), box(155, 249, 169, 263)
    wege = [[(80, 94), (146, 94)], [(112, 94), (112, 136)], [(80, 158), (106, 158)], [(154, 118), (176, 118)],
            [(80, 186), (220, 186)], [(80, 210), (142, 210)], [(154, 228), (218, 228)], [(187, 192), (187, 255)],
            [(XW, ufer_n(XW) - 3), (XE, ufer_n(XE) - 3)], [(142, 92), (142, 240)], [(214, 156), (220, 156)]]
    o = kontext() + bahn() + geo(PLATZ_A, C["sandhell"])
    o += strassen(breit=True) + kanal()
    for w in wege:
        o += linie(w, C["sand"], 2.2, cap="round")
    o += gebaeude(ohne=[QA[3]])
    for hb in (hub_n, hub_s):
        x0, y0, x1, y1 = hb.bounds
        o += geo(hb, C["anthrazit"]) + text((x0 + x1) / 2, y1 - 3.6, "M", 10, C["weiss"], weight="bold", anchor="middle")
    return o


def a6():
    luecken = unary_union([box(150, y - 5, 230, y + 5) for y in (118, 211)] + [box(185, 90, 191, 180), box(194, 40, 200, 90)])
    ost = [g.difference(luecken) for g in QA[1:2] + Q4 + Q5]
    west = unary_union([box(XW, 92, 146, 178), box(XW, 194, 146, 300)]).intersection(AREAL)
    o = kontext() + bahn()
    o += geo(unary_union([west, ACHSE]), C["salbeihell"])
    o += geo(unary_union([Q4_HOF, box(164, 202, 174, 220), box(200, 202, 210, 220)]), C["rosahell"], op=0.55)
    o += strassen() + kanal()
    o += "".join(haus(g) for g in QA[:1] + QA[2:] + Q1 + Q2 + Q3)
    o += "".join(haus(g) for g in ost)
    for y in (118, 186, 211):
        o += pfeil([(236, y), (156, y)], 3)
    return o


# ------------------------------------------------------------------ Serie B: Regeln für jedes Baufeld (2,4 px/m)
P = [(56, 88), (246, 82), (243, 226), (59, 231)]          # Baufeld ~80 × 60 m, Kanten 0 N, 1 O, 2 S, 3 W
FELD = Polygon(P)
MX, MY = FELD.centroid.x, FELD.centroid.y


def kante(i):
    return P[i], P[(i + 1) % 4]


def normale(i):                    # nach außen
    (ax, ay), (bx, by) = kante(i)
    dx, dy = bx - ax, by - ay
    m = math.hypot(dx, dy)
    nx, ny = dy / m, -dx / m
    mx, my = (ax + bx) / 2, (ay + by) / 2
    if (mx + nx - MX) ** 2 + (my + ny - MY) ** 2 < (mx - MX) ** 2 + (my - MY) ** 2:
        nx, ny = -nx, -ny
    return nx, ny, dx / m, dy / m


def band(i, w, innen=False, ext=80, ab=0):
    (ax, ay), (bx, by) = kante(i)
    nx, ny, ux, uy = normale(i)
    s = -1 if innen else 1
    a = (ax - ux * ext + s * nx * ab, ay - uy * ext + s * ny * ab)
    b = (bx + ux * ext + s * nx * ab, by + uy * ext + s * ny * ab)
    return Polygon([a, b, (b[0] + s * nx * w, b[1] + s * ny * w), (a[0] + s * nx * w, a[1] + s * ny * w)])


def fluegel(i, tiefe):
    return FELD.intersection(band(i, tiefe, innen=True, ext=40))


def strassen_b(seiten, fill=None):
    return geo(unary_union([band(i, w) for i, w in seiten]).intersection(box(-5, -5, 305, 305)), fill or C["wassergrau"])


def teilung(i, tiefe, ts, g):
    (ax, ay), (bx, by) = kante(i)
    nx, ny, _, _ = normale(i)
    o = ""
    for t in ts:
        x, y = ax + (bx - ax) * t, ay + (by - ay) * t
        seg = LineString([(x + nx, y + ny), (x - nx * (tiefe + 1), y - ny * (tiefe + 1))]).intersection(g)
        if not seg.is_empty and seg.geom_type == "LineString":
            o += linie(list(seg.coords), C["schwarz"], 0.8)
    return o


def b1():
    geb = unary_union([fluegel(0, 29), fluegel(1, 29)])
    o = strassen_b([(0, 34), (1, 24)])
    o += haus(geb) + teilung(0, 29, (0.27, 0.45, 0.62, 0.8), geb) + teilung(1, 29, (0.35, 0.6, 0.82), geb)
    o += baufeld(FELD) + nordpfeil()
    (ax, ay), (bx, by) = kante(0)
    o += text(70, 74, "Baulinie = Feldgrenze", 10, extra=f' transform="rotate({n(math.degrees(math.atan2(by - ay, bx - ax)))} 70 74)"')
    return o


def b2():
    nord, ost, west = fluegel(0, 34), fluegel(1, 24), fluegel(3, 24)
    geb = unary_union([nord, ost, west])
    o = strassen_b([(0, 34)])
    o += geo(FELD.difference(geb), C["rosasehrhell"]) + haus(geb)
    o += baufeld(FELD)
    for g, t in ((nord, "VI"), (ost, "IV"), (west, "IV")):
        c = g.difference(nord).centroid if t == "IV" else g.centroid
        o += text(c.x, c.y + 3.5, t, 10, anchor="middle")
    sx, sy = 150, 264
    o += kreis(sx, sy, 6, C["ocker"])
    for k in range(8):
        a = k * math.pi / 4
        o += linie([(sx + 9 * math.cos(a), sy + 9 * math.sin(a)), (sx + 14 * math.cos(a), sy + 14 * math.sin(a))], C["ocker"], 1.5, cap="round")
    return o + nordpfeil()


def tor_linien(g_tor, innen):
    o = ""
    for r in (FELD.exterior, innen.exterior):
        seg = r.intersection(g_tor)
        for s in getattr(seg, "geoms", [seg]):
            if s.geom_type == "LineString" and s.length > 2:
                o += linie(list(s.coords), C["schwarz"], 0.8, dash="3 2")
    return o


def b3():
    innen = FELD.buffer(-26, join_style=2)
    tore = box(0, 151, 300, 163)
    geb = FELD.difference(innen).difference(tore.intersection(unary_union([band(1, 30, innen=True), band(3, 30, innen=True)])))
    o = strassen_b([(1, 24), (3, 24)])
    o += geo(innen, C["rosasehrhell"]) + haus(geb) + baufeld(FELD)
    o += tor_linien(tore.intersection(unary_union([band(1, 30, innen=True), band(3, 30, innen=True)])).buffer(0.01), innen)
    o += pfeil([(14, 157), (288, 157)], 3)
    return o + nordpfeil()


def b4():
    s, gy, x0 = 3.0, 206, 15
    xs = [x0 + s * m for m in (0, 5, 31, 43, 65, 75, 85, 90)]   # Nachbar | Straße | hoch | Hof | niedrig | Weg | Nachbar
    o = linie([(6, gy), (294, gy)], C["schwarz"], 1.5)
    o += bestand(box(xs[0] - 10, gy - 26 * s, xs[1], gy)) + bestand(box(xs[6], gy - 10 * s, xs[7] + 10, gy))
    o += haus(box(xs[2], gy - 26 * s, xs[3], gy)) + haus(box(xs[4], gy - 10 * s, xs[5], gy))
    o += linie([(xs[1], gy), (xs[2], gy - 26 * s)], C["anthrazit"], 0.8) + linie([(xs[6], gy), (xs[5], gy - 10 * s)], C["anthrazit"], 0.8)
    o += text(xs[1] + 16, gy - 4, "45°", 10) + text(xs[6] - 16, gy - 4, "45°", 10, anchor="end")
    tx = (xs[3] + xs[4]) / 2
    o += linie([(tx, gy), (tx, gy - 22)], C["olivdunkel"], 0.8) + baum(tx, gy - 30, 11)
    for a, b, t in ((1, 2, "breite Straße"), (3, 4, "Hof"), (5, 6, "Weg")):
        o += text((xs[a] + xs[b]) / 2, gy + 17, t, 10, anchor="middle")
    o += text((xs[2] + xs[3]) / 2, gy - 26 * s - 7, "hoch", 10, anchor="middle") + text((xs[4] + xs[5]) / 2, gy - 10 * s - 7, "niedrig", 10, anchor="middle")
    return o


def b5():
    innen = FELD.buffer(-26, join_style=2)
    tor = box(0, 160, 300, 172).intersection(band(3, 30, innen=True))
    geb = FELD.difference(innen).difference(tor)
    privat = unary_union([innen.intersection(band(0, 7.2, innen=True, ab=26)), innen.intersection(band(1, 7.2, innen=True, ab=26))])
    o = strassen_b([(0, 34), (3, 16)], C["sand"])
    o += geo(innen, C["rosasehrhell"]) + geo(privat, C["salbeihell"])
    hl = innen.buffer(-7.2, join_style=2)
    hx0, hy0, hx1, hy1 = hl.bounds
    o += linie(hecke_pts(innen, 7.2), C["olivdunkel"], 1.2, dash="3 2")
    o += haus(geb) + tor_linien(tor.buffer(0.01), innen) + baufeld(FELD)
    o += text(150, 70, "öffentlich", 10, anchor="middle")
    c = innen.centroid
    o += text(c.x - 8, c.y + 12, "halböffentlich", 10, anchor="middle")
    o += text(hx1 - 12, hy0 + 18, "privat", 10, anchor="end")
    return o + nordpfeil()


def hecke_pts(innen, a):
    """Heckenlinie im Abstand a vor der Nord- und Ostfassade des Hofs (L von West nach Süd)."""
    hl = innen.buffer(-a, join_style=2)
    c = [p for p in list(innen.exterior.coords)[:-1]]
    h = [p for p in list(hl.exterior.coords)[:-1]]
    nw_i = min(range(len(c)), key=lambda k: c[k][0] + c[k][1])
    se_i = max(range(len(c)), key=lambda k: c[k][0] + c[k][1])
    ne_h = min(h, key=lambda p: -p[0] + p[1])
    nw_c, se_c = c[nw_i], c[se_i]
    # Startpunkt: an der Westfassade auf Höhe der Hecke, Endpunkt: an der Südfassade
    return [(nw_c[0], ne_h[1] + (nw_c[0] - ne_h[0]) * 0), (ne_h[0], ne_h[1]), (ne_h[0], se_c[1])]


def b6():
    nord, ost, west = fluegel(0, 30), fluegel(1, 26), fluegel(3, 26)
    geb = unary_union([nord, ost, west])
    gruen, strasse = band(2, 20), band(2, 22, ab=20)
    mulde = box(108, 146, 192, 168)
    o = strassen_b([(0, 30)]) + geo(strasse.intersection(box(-5, -5, 305, 305)), C["wassergrau"])
    o += geo(gruen.intersection(box(-5, -5, 305, 305)), C["salbei"])
    o += haus(geb) + baufeld(FELD)
    o += geo(mulde, C["aquahell"], C["petrol"], 0.8)
    for a, b in (((150, 104), (150, 142)), ((84, 150), (104, 156)), ((216, 150), (196, 156)), ((92, 110), (114, 142)), ((208, 108), (186, 142))):
        o += pfeil([a, b], 1.2, C["petrol"])
    o += pfeil([(150, 168), (150, 240)], 2, C["petrol"])
    return o + nordpfeil()


# ------------------------------------------------------------------ Serie D: Hoftypen und Grünräume (2,4 px/m)
def d1():
    o = linie([(-5, -5), (305, -5), (305, 30), (-5, 30)], None, None, close=True).replace('fill="none"', f'fill="{C["grau05"]}"')
    for y in (4, 9, 19, 24, 30):
        o += linie([(-5, y), (305, y)], C["grau40"], 0.6)
    o += geo(box(64, 30, 236, 236), C["sandhell"]) + geo(box(140, 236, 160, 305), C["wassergrau"])
    o += geo(box(177, 40, 182, 236), C["aqua"])
    halle = box(236, 52, 282, 250)
    o += haus(box(20, 52, 64, 250)) + haus(halle) + haus(box(20, 236, 140, 274)) + haus(box(160, 236, 282, 274))
    for y in range(68, 250, 16):
        o += linie([(236, y), (282, y)], C["schwarz"], 0.8)
    o += "".join(baum(86, y, 7.5) for y in range(70, 230, 26))
    o += "".join(kreis(x, y, 2.2, C["anthrazit"]) for x, y in ((122, 118), (136, 176), (206, 102)))
    return o + linse(150, 18, 118, 22, adern=6)


def d2():
    s, gy = 3.0, 200
    zahn = []
    for k in range(3):
        x = 116 + k * 23
        zahn += [(x, gy - 27), (x, gy - 36), (x + 23, gy - 27)]
    halle = Polygon([(30, gy), (30, gy - 27)] + zahn + [(270, gy - 27), (270, gy)])
    o = linie([(10, gy), (290, gy)], C["schwarz"], 1.5) + haus(halle)
    for x in range(54, 270, 24):
        o += linie([(x, gy - 27), (x, gy)], C["schwarz"], 0.8) if not 110 < x < 190 else ""
    o += geo(box(78, gy - 32, 112, gy - 27), C["salbei"]) + geo(box(188, gy - 32, 222, gy - 27), C["salbei"])
    for x in (88, 104, 198, 214):
        o += linie([(x, gy - 32), (x, gy - 40)], C["olivdunkel"], 0.8) + baum(x, gy - 45, 5.5)
    for x0 in (40, 222):
        hb = box(x0, gy - 27 - 45, x0 + 38, gy - 27)
        o += haus(hb) + "".join(linie([(x0, gy - 27 - 9 * k), (x0 + 38, gy - 27 - 9 * k)], C["schwarz"], 0.8) for k in range(1, 5))
    o += text(150, gy - 10, "Gewerbe", 10, anchor="middle") + text(95, gy - 56, "Gärten", 10, anchor="middle")
    o += text(59, gy - 27 - 45 - 7, "Wohnen", 10, anchor="middle") + text(241, gy - 27 - 45 - 7, "Wohnen", 10, anchor="middle")
    o += linie([(30, gy - 2), (270, gy - 2)], C["ocker"], 2.5)
    return o


def d3():
    villen = [box(40, 52, 76, 88), box(196, 44, 232, 80), box(120, 120, 156, 156), box(222, 150, 258, 186),
              box(44, 196, 80, 232), box(180, 232, 216, 268)]
    weg = chaikin([(150, 26), (150, 48), (108, 92), (100, 132), (110, 178), (160, 196), (150, 236), (128, 270), (130, 306)], 3)
    o = geo(box(-5, 26, 305, 305), C["salbeihell"]) + geo(box(-5, -5, 305, 26), C["wassergrau"])
    o += baeume(box(0, 30, 300, 300), 10, 22, 21, meide=unary_union(villen + [LineString(weg).buffer(4)]).buffer(2))
    for v in villen:
        x0, y0, x1, y1 = v.bounds
        o += haus(v) + linie([(x0, y0), (x1, y1)], C["schwarz"], 0.8) + linie([(x1, y0), (x0, y1)], C["schwarz"], 0.8)
    o += pfeil(weg, 3)
    return o


def d4():
    cx, cy, r = 150, 150, 48
    gruppen = []
    for wnk in (-90, 30, 150):
        a = math.radians(wnk)
        gx, gy = cx + 84 * math.cos(a), cy + 84 * math.sin(a)
        for dx, dy in ((-20, -6), (2, -12), (-6, 14)):
            gruppen.append(box(gx + dx - 8, gy + dy - 7, gx + dx + 8, gy + dy + 7))
    weg = chaikin([(150, 306), (156, 270), (144, 236), (150, cy + r - 2)], 3)
    o = geo(Point(cx, cy).buffer(r, 64), C["salbeihell"])
    o += linie(weg, C["sand"], 4, cap="round")
    meide = unary_union([Point(cx, cy).buffer(r + 6)] + [g.buffer(4) for g in gruppen] + [LineString(weg).buffer(4)])
    o += baeume(box(-10, -10, 310, 310), 8, 160, 41, meide=meide, dicht=0.85)
    o += "".join(haus(g) for g in gruppen)
    o += kreis(cx, cy, r + 5, stroke=C["altrosadunkel"], sw=1.2, dash="6 4")
    return o


def d5():
    l1 = unary_union([box(44, 40, 220, 72), box(44, 72, 76, 224)])
    l2 = unary_union([box(104, 228, 256, 260), box(224, 90, 256, 228)])
    hof = box(44, 40, 256, 260).difference(unary_union([l1, l2]))
    o = geo(hof, C["rosasehrhell"]) + haus(l1) + haus(l2)
    for cx in (98, 114, 130, 146):
        for y0 in (92, 146):
            o += geo(box(cx, y0, cx + 7, y0 + 44), C["sand"])
    for y0 in (96, 148):
        o += geo(box(170, y0, 200, y0 + 40), C["weiss"], C["schwarz"], 0.8, dash="3 2")
    for y0 in (204, 214):
        o += geo(box(98, y0, 196, y0 + 5), C["weiss"], C["anthrazit"], 0.8)
    o += baum(232, 64, 11) + baum(68, 244, 10)
    return o


def d6():
    o = haus(box(14, 22, 132, 60)) + haus(box(150, 22, 286, 60))
    o += geo(box(-5, 60, 305, 168), C["sandhell"])
    for y in range(116, 166, 10):
        o += linie([(-5, y), (305, y)], C["sand"], 4.5)
    o += geo(box(-5, 168, 305, 305), C["aqua"]) + linie([(-5, 168), (305, 168)], C["petrol"], 1.2)
    o += geo(box(192, 166, 200, 200), C["sand"])
    o += kreis(196, 230, 30, stroke=C["sand"], sw=8) + kreis(196, 230, 40, stroke=C["altrosadunkel"], sw=1.2, dash="6 4")
    o += "".join(kreis(x, y, 2.2, C["anthrazit"]) for x, y in ((62, 131), (84, 141), (232, 121)))
    return o


def main():
    pa = blatt("pikto_A_areal.svg", "Das Areal in sechs Bildern", "Konzept I „Grüne Adern“", [
        ("A1 Morph", "Von geschlossen zu offen: Werk, Park, Wald.", a1()),
        ("A2 Wald wandert", "Der Stadtwald zieht über die Komturstraße bis zum Ufer.", a2()),
        ("A3 Der Loop", "Ein Weg verbindet alle Orte, Brücken inklusive.", a3()),
        ("A4 Wasserader", "Das Dachwasser fließt sichtbar bis in den Kanal.", a4()),
        ("A5 Erschließung", "Autos am Rand, innen Wege, Höfe und Plätze.", a5()),
        ("A6 Kultur Ost, Ruhe West", "Osten durchlässig für Kultur, Westen wird ruhiger.", a6())])
    pb = blatt("pikto_B_regeln.svg", "Regelwerk Baufeld", "Sechs Regeln für jedes Feld", [
        ("B1 Baulinie", "Häuser stehen an der Feldgrenze und fassen die Straße.", b1()),
        ("B2 Süden offen", "Nordseite höher, Süden offen: Sonne im Hof.", b2()),
        ("B3 Durchwegung", "Tore im Erdgeschoss verbinden die Höfe.", b3()),
        ("B4 Höhe folgt Raumbreite", "An breiten Räumen hoch, an schmalen Wegen niedrig.", b4()),
        ("B5 Schwelle", "Öffentlich, halböffentlich, privat: Schwelle statt Zaun.", b5()),
        ("B6 Wasser im Hof", "Regen bleibt im Hof, der Überlauf fließt sichtbar ab.", b6())])
    pd = blatt("pikto_D_hoefe.svg", "Hoftypen und Grünräume", "Jedes Quartier hat seinen eigenen Freiraum", [
        ("D1 Ankunftshof", "Platz mit Halle, Bäumen und Regenrinne.", d1()),
        ("D2 Werkdach", "Gewerbe unten, Gärten auf dem Hallendach.", d2()),
        ("D3 Villengarten", "Häuser im Park, kein Zaun dazwischen.", d3()),
        ("D4 Waldlichtung", "Hausgruppen um eine Lichtung im Wald.", d4()),
        ("D5 Gartenhof", "Beete, Glashäuser und lange Tische.", d5()),
        ("D6 Uferterrasse", "Stufen und ein Ringsteg am Wasser.", d6())])
    for p in (pa, pb, pd):
        print(p)


if __name__ == "__main__":
    main()
