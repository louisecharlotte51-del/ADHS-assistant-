"""
Stand 5 – Piktos zum Plan der Nutzerin (Blöcke in Q1, Gartenstadt Q4, Ader in der Komturstraße, Fingerbecken am Kanal).
Gleiche Kachel und gleiches Designsystem wie piktos3/piktos4.
  K  Herzkreislauf: Herz, Lunge, Arterien, Kapillaren, Venen + Niere, Organe
  W  Wasser: trocken, nach Starkregen, Kaskade (Schnitt), Retentionsweg (Schnitt), Hof-Regengarten, Fingerbecken
  S  Sonderflächen: Bahnhofsplatz, Wasserplatz, Werkhof + Garage, Sport- und Regenpark, Waldlichtung, Quartiersplatz
Ausgabe: out5/pikto/pikto_<Serie>.svg und out5/pikto_ai/<Serie>/<Kachel>.svg (150 × 195 mm, Gruppen für Illustrator).
Aufruf: python3 piktos5.py
"""
import os
from shapely.geometry import Polygon, LineString, Point, box
from shapely.ops import unary_union
from shapely import affinity
import piktos3 as P3
import piktos4 as P4
from piktos3 import C, n, linie, geo, kreis, text, haus, baum, baeume, chaikin, pfeil, ort

HIER = os.path.dirname(os.path.abspath(__file__))
P3.OUT = P4.OUT = os.path.join(HIER, "out5", "pikto")
P4.OUT_AI = os.path.join(HIER, "out5", "pikto_ai")
XM, XW, XE = P3.XM, P3.XW, P3.XE
AX = XM + 6                                                     # Ader läuft östlich neben der Komturstraße
U = P3.ufer_n

# ---------------------------------------------------------------- Schema Stand 5 (Kachelkoordinaten, Norden oben)
def block(x0, y0, x1, y1, t=6, luecke=5):
    """Offener Block: Ring mit Lücken an zwei Ecken (Feuerwehr, Durchwegung)."""
    r = P3.ring(x0, y0, x1, y1, t)
    return r.difference(box(x0 - 1, y0 + t, x0 + t + 1, y0 + t + luecke)).difference(box(x1 - t - luecke, y1 - t - 1, x1 - t, y1 + 1))


Q1 = [block(86, 96, 110, 115), block(114, 96, 138, 115), block(86, 119, 110, 136), block(114, 119, 138, 136)]
Q1_HOF = [Point(98, 105.5), Point(126, 105.5), Point(98, 127.5), Point(126, 127.5)]
Q2 = [box(118, 140, 126, 147), box(132, 140, 140, 147), box(86, 141, 94, 149), box(86, 160, 94, 168), box(98, 141, 106, 148)]
PLATZ2 = box(112, 150, 145, 166)
TEICH2 = [P3.Point(104, 160).buffer(4.5), Point(100, 151).buffer(2)]
Q4 = [box(x, y, x + 5, y + h) for x in (164, 176, 200, 209) for y, h in ((100, 22), (128, 18), (152, 22))]
TEICH4 = affinity.scale(Point(189, 140).buffer(5), 1.3, 0.8)
Q3 = P3.Q3
STADTWALD = P3.WALD
ACHSE = P3.ACHSE
F51 = box(166, 200, 214, 226)
BECKEN = unary_union([box(176, 232, 184, 262), box(166, 242, 194, 250), box(171, 255, 189, 260)]).intersection(
    Polygon([(150, 200), (230, 200), (230, U(230) - 1), (150, U(150) - 1)]))
WASSERPLATZ = box(126, 88, 138, 95)
SPORT = box(222, 128, 236, 162)


def basis():
    return P3.kontext() + P3.bahn() + P3.strassen() + P3.kanal()


def ader(w=3, farbe=C["aqua"]):
    return pfeil([(AX, 88), (AX, 196), (AX, 222), (176, 236)], w, farbe)


def gebaeude(grau=False):
    o = ""
    for g in Q1 + Q2 + Q4 + Q3:
        o += geo(g, C["grau05"], C["grau40"], 0.6) if grau else haus(g)
    return o


def wald(seed=3):
    return geo(STADTWALD, C["oliv"], op=0.5) + baeume(STADTWALD.buffer(-2), 3.2, 26, seed)


def wasser(g, voll=False):
    return geo(g, C["aqua"] if voll else C["aquahell"], C["petrol"], 1)


def schrift(x, y, s, size=10, farbe=C["schwarz"], fett=True, anker="middle"):
    return text(x, y, s, size, farbe, weight="bold" if fett else None, anchor=anker,
                extra=f' stroke="{C["weiss"]}" stroke-width="3" paint-order="stroke"')


# ---------------------------------------------------------------- Serie K: Herzkreislauf
HERZ = (128, 158)


def k1():
    """Herz: der Quartiersplatz. Alle Wege laufen hier zusammen und wieder hinaus."""
    o = basis() + gebaeude(grau=True) + wald()
    for ziel in ((XM, 62), (98, 105), (126, 127), (189, 140), (112, 215), (190, 245)):
        o += linie([HERZ, ziel], C["altrosa"], 1.6, dash="4 3")
    for r, op in ((22, 0.18), (15, 0.3), (9, 0.6)):
        o += kreis(*HERZ, r, C["altrosa"], op=op)
    o += kreis(*HERZ, 5, C["altrosadunkel"]) + schrift(HERZ[0], HERZ[1] + 33, "Herz")
    return o


def k2():
    """Lunge: Vom Feld kommen Frischluft und Menschen über den Bahnhof ins Quartier."""
    o = basis() + gebaeude(grau=True)
    o += geo(box(-5, -5, 305, 10), C["salbei"])
    for x in (95, 150, 205):
        o += pfeil([(x, 2), (x, 60 if x != 150 else 80)], 3, C["salbei"] if x != 150 else C["altrosa"])
    o += pfeil([(AX + 14, 92), (AX + 14, 190), (AX + 14, 225)], 3, C["salbei"])
    o += schrift(XM, 52, "Lunge", 12) + schrift(56, 30, "Feld", 10, C["olivdunkel"])
    return o


def k3():
    """Arterien: Wege bringen Menschen vom Bahnhof zum Platz und in jedes Quartier."""
    o = basis() + gebaeude(grau=True) + wald()
    o += pfeil(chaikin([(XM, 60), (XM, 90), (140, 100), (112, 118), (112, 140), HERZ], 2), 6, C["altrosa"])
    for ziel in ((98, 128), (189, 128), (112, 205), (186, 236), (205, 108)):
        o += pfeil(chaikin([HERZ, ((HERZ[0] + ziel[0]) / 2, (HERZ[1] + ziel[1]) / 2 + 6), ziel], 2), 3, C["altrosa"])
    return o + kreis(*HERZ, 5, C["altrosadunkel"])


def kapillaren(feld, n_=4, senkrecht=True, seed=0):
    x0, y0, x1, y1 = feld
    o = ""
    for i in range(n_):
        if senkrecht:
            x = x0 + (x1 - x0) * (i + 0.5) / n_
            o += linie(chaikin([(x, y0), (x + (2 if i % 2 else -2), (y0 + y1) / 2), (x, y1)], 2), C["aqua"], 1.4)
        else:
            y = y0 + (y1 - y0) * (i + 0.5) / n_
            o += linie(chaikin([(x0, y), ((x0 + x1) / 2, y + (2 if i % 2 else -2)), (x1, y)], 2), C["aqua"], 1.4)
    return o


def k4():
    """Kapillaren: Retentionswege verästeln sich in jedem Feld und nehmen Regen auf."""
    o = basis() + gebaeude(grau=True)
    o += kapillaren((86, 116, 138, 118), 1, False) + kapillaren((112, 96, 112, 136), 1)
    o += kapillaren((84, 172, 146, 178), 1, False) + kapillaren((162, 124, 216, 126), 1, False) + kapillaren((162, 148, 216, 150), 1, False)
    o += kapillaren((88, 198, 140, 230), 3) + kapillaren((166, 196, 214, 226), 3)
    o += linie([(XW, 186), (XE, 186)], C["aqua"], 2) + linie([(AX, 88), (AX, 222)], C["aqua"], 2.5)
    return o


def k5():
    """Venen und Niere: Teiche reinigen, die Ader bringt das Wasser zum Becken am Kanal."""
    o = basis() + gebaeude(grau=True) + wald()
    for g in [Point(112, 117).buffer(4)] + TEICH2 + [TEICH4, WASSERPLATZ]:
        o += wasser(g, True)
    o += wasser(BECKEN, True)
    o += pfeil([(112, 122), (112, 145), (104, 155)], 2, C["petrol"]) + pfeil([(108, 166), (130, 186), (AX - 1, 188)], 2, C["petrol"])
    o += pfeil([(189, 146), (189, 180), (AX + 2, 186)], 2, C["petrol"]) + ader(4, C["petrol"])
    o += schrift(200, 270, "Niere", 10) + schrift(66, 166, "Venen", 10, anker="middle")
    return o


def k6():
    """Organe: Jedes Quartier hat eine Aufgabe – vom Ankommen bis zum Baden."""
    o = basis()
    flaechen = {"Ankommen": (box(84, 44, 216, 86), C["sandhell"]), "Arbeiten": (box(84, 94, 146, 137), C["grau05"]),
                "Treffen": (box(84, 139, 146, 178), C["salbeihell"]), "Ernten": (box(160, 96, 216, 178), C["salbei"]),
                "Atmen": (box(84, 194, 146, U(146) - 2).intersection(P3.AREAL), C["oliv"]),
                "Baden": (box(160, 194, 216, U(216) - 2).intersection(P3.AREAL), C["aquahell"])}
    for s, (g, f) in flaechen.items():
        o += geo(g, f, C["schwarz"], 0.8, dash="5 4")
        c = g.centroid
        o += schrift(c.x, c.y + 4, s, 11)
    return o + kreis(*HERZ, 5, C["altrosadunkel"])


# ---------------------------------------------------------------- Serie W: Wasser
def plan_wasser(voll):
    o = basis() + gebaeude() + wald()
    mulden = [box(84, 116, 140, 118.5), box(84, 175, 146, 178), box(162, 124, 216, 126.5), box(XW, 184, XE, 188)]
    for g in mulden:
        o += geo(g, C["aqua"] if voll else C["salbei"])
    for h in Q1_HOF:
        o += wasser(h.buffer(4.5 if voll else 3), voll)
    for g in TEICH2 + [TEICH4]:
        o += wasser(g.buffer(2.5) if voll else g, voll)
    o += geo(WASSERPLATZ, C["aqua"] if voll else C["sand"], C["petrol"], 1) + geo(SPORT, C["aqua"] if voll else C["salbei"], C["petrol"], 1, dash="4 3")
    o += wasser(BECKEN.buffer(1.5) if voll else BECKEN, voll) + linie([(AX, 88), (AX, 222), (176, 236)], C["petrol"] if voll else C["aqua"], 3.5 if voll else 2)
    return o


def w1():
    return plan_wasser(False)


def w2():
    o = plan_wasser(True)
    for x in range(20, 300, 26):
        o += linie([(x, 0), (x - 6, 14)], C["petrol"], 1)
    return o


def w3():
    """Kaskade im Schnitt: Dach – Rinne – Mulde – Teich – Ader – Becken – Kanal."""
    o = linie([(0, 120), (40, 120), (70, 150), (110, 160), (150, 190), (195, 205), (240, 230), (300, 238)], C["olivdunkel"], 1.5)
    o += geo(box(8, 70, 40, 120), C["weiss"], C["schwarz"], 1.5) + geo(box(8, 64, 40, 70), C["salbei"], C["olivdunkel"], 0.8)
    stufen = [((24, 60), "Dach"), ((62, 128), "Rinne"), ((92, 148), "Mulde"), ((132, 172), "Teich"), ((176, 192), "Ader"), ((219, 210), "Becken"),
              ((275, 226), "Kanal")]
    for (x, y), s in stufen:
        o += schrift(x, y, s, 11)
    for g in (Polygon([(80, 158), (104, 158), (98, 164), (86, 164)]), Polygon([(115, 176), (150, 188), (140, 192), (120, 188)]),
              Polygon([(160, 196), (192, 204), (186, 208), (166, 204)]), Polygon([(200, 214), (238, 228), (230, 232), (204, 224)]),
              box(250, 234, 300, 250)):
        o += geo(g, C["aqua"], C["petrol"], 0.8)
    o += pfeil([(40, 92), (52, 92), (52, 140), (78, 152)], 2.2, C["petrol"]) + pfeil([(104, 162), (118, 178)], 2.2, C["petrol"])
    o += pfeil([(146, 188), (164, 198)], 2.2, C["petrol"]) + pfeil([(190, 206), (206, 216)], 2.2, C["petrol"]) + pfeil([(236, 230), (252, 238)], 2.2, C["petrol"])
    o += text(150, 40, "vom Feld bergab zum Kanal", 12, C["anthrazit"], anchor="middle")
    return o


def w4():
    """Retentionsweg im Schnitt: Weg, Mulde 30 cm, Baumreihe."""
    o = linie([(0, 200), (70, 200), (70, 200), (150, 200), (165, 218), (205, 218), (220, 200), (300, 200)], C["olivdunkel"], 1.5)
    o += geo(box(0, 200, 300, 260).difference(Polygon([(150, 200), (165, 218), (205, 218), (220, 200)])), C["sand"])
    o += geo(Polygon([(158, 208), (212, 208), (205, 218), (165, 218)]), C["aqua"], C["petrol"], 0.8)
    o += geo(box(10, 90, 60, 200), C["weiss"], C["schwarz"], 1.5)
    o += linie([(250, 200), (250, 150)], C["olivdunkel"], 2.5) + kreis(250, 128, 26, C["salbei"], C["olivdunkel"], 0.8)
    o += linie([(150, 196), (220, 196)], C["petrol"], 1, dash="4 3")
    for x0, x1, s in ((70, 150, "Weg 3 m"), (150, 220, "Mulde 2–3 m"), (228, 272, "Baum")):
        o += linie([(x0, 236), (x1, 236)], C["anthrazit"], 0.8) + text((x0 + x1) / 2, 252, s, 11, C["schwarz"], anchor="middle")
    o += text(185, 186, "30 cm", 10, C["petrol"], weight="bold", anchor="middle") + text(150, 40, "Wasser sichtbar neben dem Weg", 12, C["anthrazit"], anchor="middle")
    return o


def w5():
    """Hof-Regengarten: Dachwasser läuft über Rinnen in die Hofmitte."""
    b = block(40, 40, 260, 260, 46, 40)
    o = geo(box(0, 0, 300, 300), C["grau05"]) + geo(box(40, 40, 260, 260), C["weiss"]) + haus(b)
    rg = affinity.scale(Point(150, 150).buffer(34), 1.25, 0.9)
    o += geo(rg.buffer(10), C["salbeihell"]) + wasser(rg, True)
    for a, z in (((150, 86), (150, 112)), ((214, 150), (192, 150)), ((150, 214), (150, 186)), ((86, 150), (108, 150))):
        o += pfeil([a, z], 2.5, C["petrol"])
    o += text(150, 155, "5–7 %", 13, C["schwarz"], weight="bold", anchor="middle")
    return o


def w6():
    """Fingerbecken: vier Arme, ringsum ein Steg, zum Kanal nur ein Überlauf."""
    k = geo(box(-5, 250, 305, 305), C["aqua"]) + linie([(-5, 250), (305, 250)], C["petrol"], 0.8)
    kreuz = unary_union([box(130, 40, 170, 230), box(60, 110, 240, 150), box(95, 190, 205, 220)])
    o = k + geo(kreuz.buffer(10, join_style=2), C["sand"], C["anthrazit"], 0.8) + wasser(kreuz, True)
    o += geo(box(144, 230, 156, 250), C["weiss"], C["schwarz"], 1.2) + text(150, 270, "Wehr · Überlauf", 11, C["schwarz"], weight="bold", anchor="middle")
    for (x, y), s in (((204, 70), "Klären"), ((40, 134), "Sitzen"), ((262, 134), "Baden"), ((150, 214), "Boote")):
        o += schrift(x, y, s, 12, C["petrol"])
    o += pfeil([(150, 0), (150, 36)], 3, C["petrol"])
    return o


# ---------------------------------------------------------------- Serie S: Sonderflächen
def s1():
    """Bahnhofsplatz: Rahmen aus Mobilitätshaus mit Hochpunkt und Kopfbau, die Mitte bleibt frei."""
    o = geo(box(-5, -5, 305, 90), C["grau05"]) + linie([(-5, 90), (305, 90)], C["grau40"], 0.8)
    o += geo(box(40, 96, 260, 210), C["sandhell"])
    o += P3.linse(150, 56, 110, 26, adern=5) + geo(box(144, 82, 156, 118), C["weiss"], C["schwarz"], 1.2)
    o += haus(box(40, 120, 100, 150)) + geo(box(40, 96, 66, 122), C["rosahell"], C["schwarz"], 1.5) + haus(box(200, 100, 244, 124))
    o += geo(box(-5, 214, 305, 232), C["wassergrau"]) + "".join(baum(x, 238, 5) for x in range(20, 300, 24))
    o += schrift(150, 175, "Platz frei", 13) + schrift(53, 112, "XII", 10) + text(70, 168, "Mobilitätshaus", 10, C["schwarz"], anchor="middle")
    o += text(222, 140, "Kopfbau", 10, C["schwarz"], anchor="middle")
    return o


def s2():
    """Wasserplatz: trocken Spielfeld, bei Starkregen Becken – hier beginnt die Ader."""
    o = geo(box(0, 0, 300, 300), C["sandhell"])
    for i, (x0, voll) in enumerate(((20, False), (160, True))):
        o += geo(box(x0, 60, x0 + 120, 180), C["sand"], C["anthrazit"], 0.8)
        for k in range(3):
            o += geo(box(x0 + 8 * k, 60 + 8 * k, x0 + 120 - 8 * k, 180 - 8 * k), stroke=C["anthrazit"], sw=0.6)
        o += geo(box(x0 + 24, 84, x0 + 96, 156), C["aqua"] if voll else C["salbei"], C["petrol"] if voll else C["olivdunkel"], 0.8)
        if not voll:
            o += linie([(x0 + 60, 84), (x0 + 60, 156)], C["weiss"], 1.5) + kreis(x0 + 60, 120, 10, stroke=C["weiss"], sw=1.5)
        o += text(x0 + 60, 205, "trocken" if not voll else "nach Regen", 12, C["schwarz"], weight="bold", anchor="middle")
    o += pfeil([(220, 180), (220, 240), (270, 286)], 3, C["petrol"]) + text(272, 262, "Ader", 11, C["petrol"], weight="bold", anchor="end")
    return o


def s3():
    """Werkhof und Quartiersgarage schirmen die A100 ab; Autos bleiben am Rand."""
    o = geo(Polygon([(230, -5), (305, -5), (305, 305), (180, 305)]), C["wassergrau"]) + linie([(230, -5), (180, 305)], C["grau40"], 0.8)
    o += geo(Polygon([(70, 60), (200, 60), (175, 240), (70, 240)]), C["weiss"], C["schwarz"], 1.5)
    for y in range(76, 230, 14):
        o += linie([(84, y), (min(188, 200 - (y - 60) * 25 / 180) - 8, y)], C["petrol"], 3)
    o += geo(box(0, 60, 60, 240), C["salbeihell"])
    for y in (100, 150, 200):
        o += pfeil([(290, y), (212, y)], 2.5, C["altrosa"])
    o += schrift(130, 270, "Garage + Werkhof, PV-Dach", 11) + schrift(268, 40, "A100", 11, C["anthrazit"])
    return o


def s4():
    """Sport- und Regenpark: das Spielfeld liegt 0,8 m tiefer und flutet nur bei Jahrhundertregen."""
    o = linie([(0, 150), (60, 150), (80, 190), (220, 190), (240, 150), (300, 150)], C["olivdunkel"], 1.5)
    o += geo(Polygon([(0, 150), (60, 150), (80, 190), (220, 190), (240, 150), (300, 150), (300, 230), (0, 230)]), C["sand"])
    o += geo(box(80, 186, 220, 190), C["salbei"]) + geo(Polygon([(70, 170), (230, 170), (220, 186), (80, 186)]), C["aqua"], op=0.6)
    o += linie([(66, 170), (234, 170)], C["petrol"], 1.2, dash="5 3") + text(150, 162, "100-jährlicher Regen", 11, C["petrol"], weight="bold", anchor="middle")
    o += linie([(250, 150), (250, 190)], C["anthrazit"], 0.8) + text(256, 175, "0,8 m", 11, C["schwarz"])
    for x in (110, 150, 190):
        o += kreis(x, 178, 3, C["weiss"], C["schwarz"], 0.8)
    o += text(150, 60, "sonst: Fußball, Schulsport, Feste", 12, C["anthrazit"], anchor="middle")
    return o


def s5():
    """Waldlichtung: ein Regendach als Gastgeber, Waldkita und ein Tümpel am Tiefpunkt."""
    lichtung = Point(150, 150).buffer(70)
    o = geo(box(0, 0, 300, 300), C["oliv"], op=0.45) + baeume(box(0, 0, 300, 300), 13, 70, 5, meide=lichtung, dicht=0.9)
    o += geo(lichtung, C["salbeihell"])
    o += kreis(150, 135, 30, C["rosahell"], C["altrosadunkel"], 1.5) + kreis(150, 135, 2, C["altrosadunkel"])
    for a in range(0, 360, 45):
        import math
        o += linie([(150, 135), (150 + 30 * math.cos(math.radians(a)), 135 + 30 * math.sin(math.radians(a)))], C["altrosadunkel"], 0.8)
    o += wasser(affinity.scale(Point(188, 196).buffer(14), 1.4, 0.8), True) + haus(box(96, 178, 126, 196))
    o += schrift(150, 178, "Regendach", 11) + schrift(111, 214, "Waldkita", 10) + schrift(196, 226, "Tümpel", 10, C["petrol"])
    return o


def s6():
    """Quartiersplatz in der Sonne: Gastro an der Südseite der Häuser, Regendach, zwei Teiche als Kaskade."""
    o = geo(box(0, 0, 300, 300), C["salbeihell"])
    for x0 in (30, 120, 210):
        o += haus(box(x0, 20, x0 + 70, 70))
    o += linie([(30, 76), (280, 76)], C["ocker"], 6)
    o += geo(box(110, 82, 290, 200), C["sandhell"], C["altrosadunkel"], 1, dash="6 4")
    o += kreis(200, 140, 22, C["rosahell"], C["altrosadunkel"], 1.5)
    o += wasser(Point(60, 110).buffer(14), True) + wasser(affinity.scale(Point(70, 210).buffer(34), 1.2, 0.8), True)
    o += pfeil([(62, 126), (66, 176)], 2.5, C["petrol"]) + pfeil([(110, 228), (200, 258), (300, 262)], 2.5, C["petrol"])
    o += geo(affinity.scale(Point(70, 240).buffer(30), 1.25, 0.25), C["grau40"])
    o += pfeil([(150, 296), (150, 250)], 3, C["ocker"]) + text(160, 288, "Sonne", 11, C["ocker"], weight="bold")
    o += schrift(200, 145, "Regendach", 10) + text(155, 95, "Gastro-Kante", 11, C["schwarz"], weight="bold", anchor="middle")
    o += schrift(70, 214, "Rückhalt", 10, C["petrol"]) + schrift(60, 103, "Quelle", 10, C["petrol"])
    return o


# ---------------------------------------------------------------- Serie N: Treffpunkt am Quartiersplatz (Ansichten)
BODEN, EG_PX, OG_PX = 246, 34, 25                              # Bodenlinie, Geschosshöhen in px (≈ 8 px/m)


def mensch(x, gross=True):
    h = 17 if gross else 11
    return kreis(x, BODEN - h - 3, 3 if gross else 2.2, C["anthrazit"]) + linie([(x, BODEN), (x, BODEN - h)], C["anthrazit"], 2.2 if gross else 1.6, cap="round")


def ansicht(farben, beschriftung, x0=22, breite=150, extra=""):
    """Haus in Ansicht: farben = Füllung je Geschoss von unten (None = Wohnen weiß); beschriftung = [(Geschoss, Text)] rechts."""
    o = linie([(0, BODEN), (300, BODEN)], C["olivdunkel"], 1.5) + geo(box(0, BODEN, 300, 300), C["salbeihell"])
    y = BODEN
    for i, f in enumerate(farben):
        h = EG_PX if i == 0 else OG_PX
        o += geo(box(x0, y - h, x0 + breite, y), f or C["weiss"], C["schwarz"], 1.3)
        if i == 0:
            for k in range(4):
                xx = x0 + 8 + k * (breite - 16) / 4
                o += geo(box(xx + 2, y - h + 5, xx + (breite - 16) / 4 - 2, y), C["weiss"], C["schwarz"], 0.8)
        else:
            for k in range(6):
                xx = x0 + 10 + k * (breite - 20) / 6
                o += geo(box(xx + 4, y - h + 5, xx + (breite - 20) / 6 - 4, y - 4), C["weiss"], C["grau60"], 0.7)
        y -= h
    o += geo(box(x0 - 4, y - 4, x0 + breite + 4, y), C["salbei"], C["olivdunkel"], 0.8)        # Gründach
    for g, t in beschriftung:
        yy = BODEN - (EG_PX / 2 if g == 0 else EG_PX + (g - 0.5) * OG_PX) + 4
        o += linie([(x0 + breite + 3, yy - 4), (x0 + breite + 12, yy - 4)], C["anthrazit"], 0.8) + text(x0 + breite + 15, yy, t, 10.5, C["schwarz"])
    o += mensch(x0 + breite * 0.3) + mensch(x0 + breite * 0.42, False) + mensch(10, False)
    return o + extra


W5 = [None] * 4


def n1():
    return ansicht([C["ocker"], C["aquahell"], C["aquahell"]] + [None] * 2, [(0, "Markthalle, Café"), (1, "Ärzte, Apotheke"), (2, "Physio"), (4, "Wohnen")],
                   extra=geo(Polygon([(22, BODEN - 34), (172, BODEN - 34), (178, BODEN - 24), (16, BODEN - 24)]), C["ocker"], C["schwarz"], 0.8))


def n2():
    return ansicht([C["rosahell"], C["rosasehrhell"]] + [None] * 3, [(0, "Café, Saal, Küche"), (1, "Repair-Café"), (3, "Wohnen")])


def n3():
    return ansicht([C["salbei"], C["salbei"]] + [None] * 3, [(0, "Bibliothek"), (1, "Musikschule"), (3, "Wohnen Azubis")])


def n4():
    zaun = "".join(linie([(x, BODEN), (x, BODEN - 9)], C["olivdunkel"], 1) for x in range(190, 262, 6)) + linie([(190, BODEN - 6), (260, BODEN - 6)], C["olivdunkel"], 1)
    return ansicht([C["salbeihell"]] + W5, [(0, "Kita"), (3, "Wohnen")], breite=140,
                   extra=zaun + text(225, BODEN + 22, "Kita-Garten", 10.5, C["schwarz"], anchor="middle") + mensch(205, False) + mensch(218, False))


def n5():
    return ansicht([C["sandhell"]] + W5, [(0, "Pflege-WG"), (2, "Wohnen alt + jung")])


def n6():
    o = linie([(0, BODEN), (300, BODEN)], C["olivdunkel"], 1.5) + geo(box(0, BODEN, 300, 300), C["salbeihell"])
    o += geo(box(60, BODEN - 30, 150, BODEN), C["rosasehrhell"], C["schwarz"], 1.3)
    o += geo(Polygon([(40, BODEN - 30), (170, BODEN - 30), (160, BODEN - 38), (50, BODEN - 38)]), C["weiss"], C["schwarz"], 1.3)
    o += geo(box(150, BODEN - 3, 230, BODEN), C["sand"], C["anthrazit"], 0.8)
    for x in (168, 200):
        o += geo(box(x - 9, BODEN - 13, x + 9, BODEN - 11), C["weiss"], C["anthrazit"], 0.8) + linie([(x, BODEN - 11), (x, BODEN - 3)], C["anthrazit"], 1)
    o += geo(Polygon([(230, BODEN), (300, BODEN), (300, BODEN + 16), (240, BODEN + 16)]), C["aqua"], C["petrol"], 0.8)
    o += mensch(176) + mensch(192, False) + mensch(110)
    o += text(105, BODEN - 50, "Kiosk + WC", 11, C["schwarz"], weight="bold", anchor="middle") + text(265, BODEN + 32, "Teich", 10.5, C["petrol"], anchor="middle")
    return o


def t1():
    """Gewerbehof Q1 im Schnitt: EG 18 m Gewerbe, darüber Wohnen 3 m schmaler, Terrasse zum Hof."""
    s = 7                                                      # px je m
    x0, b = 70, 18 * s
    o = geo(box(0, BODEN, 300, 300), C["sand"]) + linie([(0, BODEN), (300, BODEN)], C["olivdunkel"], 1.5)
    o += geo(box(x0, BODEN - 4.2 * s, x0 + b, BODEN), C["grau05"], C["schwarz"], 1.5)
    y = BODEN - 4.2 * s
    for i in range(5):
        o += geo(box(x0, y - 3.1 * s, x0 + b - 3 * s, y), C["weiss"], C["schwarz"], 1.2)
        y -= 3.1 * s
    o += geo(box(x0 - 3, y - 4, x0 + b - 3 * s + 3, y), C["salbei"], C["olivdunkel"], 0.8)
    o += geo(box(x0 + b - 3 * s, BODEN - 4.2 * s - 3, x0 + b, BODEN - 4.2 * s), C["salbei"], C["olivdunkel"], 0.8)
    o += text(x0 + b / 2, BODEN - 12, "Gewerbe", 11, C["schwarz"], weight="bold", anchor="middle")
    o += text(x0 + (b - 3 * s) / 2, BODEN - 4.2 * s - 30, "Wohnen", 11, C["schwarz"], weight="bold", anchor="middle")
    for (a, z, yy, t) in ((x0, x0 + b, BODEN + 16, "18 m"), (x0, x0 + b - 3 * s, y - 14, "15 m"), (x0 + b - 3 * s, x0 + b, BODEN - 4.2 * s - 12, "3 m")):
        o += linie([(a, yy), (z, yy)], C["anthrazit"], 0.8) + linie([(a, yy - 4), (a, yy + 4)], C["anthrazit"], 0.8) + linie([(z, yy - 4), (z, yy + 4)], C["anthrazit"], 0.8)
        o += text((a + z) / 2, yy - 4, t, 10.5, C["schwarz"], anchor="middle")
    o += text(30, BODEN + 34, "Straße", 10.5, C["anthrazit"], anchor="middle") + text(250, BODEN + 34, "Hof", 10.5, C["anthrazit"], anchor="middle")
    o += baum(28, BODEN - 40, 16) + linie([(28, BODEN), (28, BODEN - 26)], C["olivdunkel"], 2)
    o += geo(affinity.scale(Point(255, BODEN + 4).buffer(16), 1.4, 0.35), C["aqua"], C["petrol"], 0.8) + mensch(225) + mensch(48, False)
    return o


def main():
    P4.ai_kachel("T", 1, "T1 Gewerbehof Q1", "EG 16–18 m Gewerbe, oben 3 m schmaler: Terrasse zum Hof.", t1())
    out = [P4.serie("pikto_N_treffpunkt.svg", "Treffpunkt am Quartiersplatz", "Unten öffentlich, oben Wohnen – Vorschlag für 2.1 und 2.2", [
        ("N1 Markthaus", "Markthalle und Café unten, Ärzte darüber.", n1()),
        ("N2 Quartiershaus", "Saal, Café und Werkstatt für die Nachbarschaft.", n2()),
        ("N3 Lernhaus", "Bibliothek und Musikschule am Weg zum Platz.", n3()),
        ("N4 Kita im Park", "Garten im Feld, Ausgang direkt in den Park.", n4()),
        ("N5 Generationenhaus", "Pflege-WG unten, Familien und Ältere darüber.", n5()),
        ("N6 Kiosk am Teich", "Klein und offen: Kiosk, WC, Terrasse.", n6())], "N")]
    out += [P4.serie("pikto_K_kreislauf.svg", "Herzkreislauf", "Das Quartier funktioniert wie ein Körper", [
        ("K1 Herz", "Der Quartiersplatz: alle Wege laufen hier zusammen.", k1()),
        ("K2 Lunge", "Vom Feld kommen Frischluft und Menschen.", k2()),
        ("K3 Arterien", "Wege bringen Menschen in jedes Quartier.", k3()),
        ("K4 Kapillaren", "Retentionswege nehmen den Regen im Feld auf.", k4()),
        ("K5 Venen und Niere", "Teiche reinigen, die Ader bringt das Wasser zum Kanal.", k5()),
        ("K6 Organe", "Jedes Quartier hat eine Aufgabe.", k6())], "K"),
        P4.serie("pikto_W_wasser.svg", "Wasser: trocken und nach Starkregen", "Regen bleibt im Quartier, sichtbar und nutzbar", [
            ("W1 Trocken", "Mulden grün, Teiche klein, der Wasserplatz ist Spielfeld.", w1()),
            ("W2 Nach Starkregen", "Mulden voll, Teiche steigen, Plätze nehmen Wasser auf.", w2()),
            ("W3 Kaskade", "Vom Dach bis in den Kanal, Stufe für Stufe bergab.", w3()),
            ("W4 Retentionsweg", "Neben jedem Weg eine Mulde mit Bäumen.", w4()),
            ("W5 Hof-Regengarten", "In jedem Block fließt das Dachwasser zur Hofmitte.", w5()),
            ("W6 Fingerbecken", "Vier Arme am Kanal: klären, sitzen, baden, Boote.", w6())], "W"),
        P4.serie("pikto_S_sonderflaechen.svg", "Sonderflächen", "Was auf die rosa Flächen kommt", [
            ("S1 Bahnhofsplatz", "Mobilitätshaus mit Hochpunkt und Kopfbau, die Mitte bleibt frei.", s1()),
            ("S2 Wasserplatz", "Trocken Spielfeld, nach Regen Becken. Hier beginnt die Ader.", s2()),
            ("S3 Werkhof + Garage", "Schirmt die A100 ab, Autos bleiben am Rand.", s3()),
            ("S4 Sport- und Regenpark", "Das Spielfeld liegt tiefer und flutet bei Jahrhundertregen.", s4()),
            ("S5 Waldlichtung", "Regendach als Gastgeber, Waldkita und Tümpel.", s5()),
            ("S6 Quartiersplatz", "Gastro in der Sonne, Regendach, zwei Teiche.", s6())], "S")]
    print(*out, sep="\n")


if __name__ == "__main__":
    main()
