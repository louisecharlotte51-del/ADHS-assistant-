"""
Stand 4 – Piktos ohne Hof-Thema (Höfe kommen in Konzept II). Baut auf piktos3 auf (gleiche Kachel, gleiches Designsystem).
  A  Das Areal in sechs Bildern  (Schema neu: Hallen mit Gartendach, Gartenzeilen, Terrassen – keine Ringblöcke)
  B  Regelwerk in vier Maßstäben: Baufeld, Zwischenraum, Freiraum, Erschließung
  D  Fünf Grünräume + Platz: Platz, Dach, Park, Wald, Garten, Wasser
  F  Wie die Idee entstand: Kleingärten, zwei Pole, Adern, Baufelder, Grünraum je Quartier, Form folgt Grün
Ausgabe: out4/pikto/pikto_<Serie>.svg (Reihe) und out4/pikto_ai/<Serie>/<Kachel>.svg (je Kachel 150 × 195 mm,
benannte Gruppen Kachel/Grafik/Text für Illustrator, Schrift Helvetica Neue als Text, Farben als Hex).
Aufruf: python3 piktos4.py
"""
import os, re
from shapely.geometry import Polygon, LineString, Point, box
from shapely.ops import unary_union
import piktos3 as P3
from piktos3 import C, T, n, attr, linie, geo, kreis, text, haus, bestand, baum, baufeld, chaikin, pfeil, baeume, ort, nordpfeil, umbruch, FONT

HIER = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HIER, "out4", "pikto")
OUT_AI = os.path.join(HIER, "out4", "pikto_ai")
P3.OUT = OUT
C.setdefault("grau60", "#75797C")

# ---------------------------------------------------------------- Schema ohne Höfe (überschreibt piktos3)
P3.QA = [box(84, 44, 118, 86), unary_union([box(182, 44, 216, 54), box(204, 54, 216, 86)]), box(122, 80, 138, 88), box(162, 80, 178, 88)]
P3.Q1 = [box(86, 98, 110, 132), box(114, 98, 138, 132)]
P3.Q4 = [box(x, y, x + 5, y + h) for x in (164, 176, 200, 209) for y, h in ((100, 22), (128, 18), (152, 22))]
P3.Q4_HOF = box(183, 127, 197, 147)                         # A6: Gartenplatz mit Gartenhalle (Kultur), kein Hof
P3.Q5 = [box(x0, y, x1, y + h) for y, h in ((200, 6), (212, 5), (232, 5), (242, 4)) for x0, x1 in ((158, 176), (182, 200), (206, 216))
         if not (y >= 230 and x1 < 190)]
_gebaeude3 = P3.gebaeude


def gebaeude(stil=None, ohne=()):
    """Wie piktos3, aber Q1-Hallen mit Gartendach (Salbei) und Wohnriegeln obenauf."""
    o = _gebaeude3(stil, ohne=list(ohne) + P3.Q1)
    if (stil or {}).get("1") != "grau":
        for g in P3.Q1:
            if any(g.equals(x) for x in ohne):
                continue
            x0, y0, x1, y1 = g.bounds
            o += geo(g, C["salbeihell"], C["schwarz"], 1.5)
            for y in (y0 + 5, y0 + 19):
                o += haus(box(x0 + 3, y, x1 - 3, y + 6))
    return o


P3.gebaeude = gebaeude
FELD, PF = P3.FELD, P3.P


# ---------------------------------------------------------------- Serie B: Regelwerk in vier Maßstäben
def b1():
    """Baufeld: an Achse, Platz und Park stehen die Häuser auf der Feldgrenze – als freie Häuser mit Fugen, kein Blockrand."""
    import math
    o = P3.strassen_b([(0, 34), (1, 24)]) + geo(FELD, C["salbeihell"])
    (ax, ay), (bx, by) = P3.kante(0)
    nx, ny, ux, uy = P3.normale(0)
    for t0, t1 in ((0.04, 0.26), (0.38, 0.6), (0.72, 0.94)):
        p0 = (ax + (bx - ax) * t0, ay + (by - ay) * t0)
        p1 = (ax + (bx - ax) * t1, ay + (by - ay) * t1)
        o += haus(Polygon([p0, p1, (p1[0] - nx * 30, p1[1] - ny * 30), (p0[0] - nx * 30, p0[1] - ny * 30)]))
    o += linie([P3.kante(0)[0], P3.kante(0)[1]], C["schwarz"], 3.2)
    o += baufeld(FELD) + nordpfeil()
    o += text(70, 74, "Baulinie = Feldgrenze", 10, extra=f' transform="rotate({n(math.degrees(math.atan2(by - ay, bx - ax)))} 70 74)"')
    return o


def b2():
    """Baufeld: der Freiraum im Feld ist Grünraum in der Qualität des Quartiers – öffentlich zugänglich, kein Hof."""
    haeuser = [box(78, 104, 112, 138), box(170, 100, 204, 134), box(96, 170, 130, 204), box(186, 176, 220, 210)]
    o = P3.strassen_b([(0, 30), (1, 22)]) + geo(FELD, C["salbeihell"])
    o += baeume(FELD.buffer(-6), 7, 14, 4, meide=unary_union(haeuser).buffer(4))
    o += "".join(haus(h) for h in haeuser) + baufeld(FELD) + nordpfeil()
    o += text(150, 252, "Grünraum, öffentlich zugänglich", 11, C["olivdunkel"], weight="bold", anchor="middle")
    return o


def b3():
    """Zwischenraum: offene Fuge zwischen den Häusern, mindestens 0,4 H je Seite, Blick ins Grün."""
    o = geo(box(-5, -5, 305, 72), C["salbeihell"]) + baeume(box(0, 8, 300, 66), 7, 16, 9)
    o += geo(box(-5, 232, 305, 262), C["wassergrau"])
    o += haus(box(30, 96, 128, 196)) + haus(box(172, 96, 270, 196))
    o += linie([(128, 214), (172, 214)], C["schwarz"], 0.8) + linie([(128, 208), (128, 220)], C["schwarz"], 0.8) + linie([(172, 208), (172, 220)], C["schwarz"], 0.8)
    o += text(150, 230, "≥ 0,8 H", 11, weight="bold", anchor="middle")
    o += pfeil([(150, 250), (150, 48)], 3, C["altrosa"])
    o += text(79, 150, "H", 14, C["grau40"], anchor="middle") + text(221, 150, "H", 14, C["grau40"], anchor="middle")
    return o


def b4():
    """Freiraum: jeder Grünraum grenzt an den Loop; zwischen privat und öffentlich nur eine Schwelle (Hecke), kein Zaun."""
    links = Polygon([(18, 40), (128, 34), (136, 150), (122, 270), (20, 262)])
    rechts = Polygon([(176, 30), (284, 44), (282, 262), (170, 268), (160, 150)])
    o = geo(links, C["salbeihell"]) + geo(rechts, "#C9D0A0")
    for h in (box(40, 60, 76, 92), box(46, 186, 82, 218), box(214, 64, 250, 96), box(206, 196, 242, 228)):
        o += geo(h.buffer(7, join_style=2), C["weiss"]) + geo(h.buffer(7, join_style=2), stroke=C["olivdunkel"], sw=0.8, dash="3 3") + haus(h)
    weg = chaikin([(150, -5), (150, 60), (138, 110), (150, 150), (162, 190), (150, 240), (150, 305)], 3)
    o += linie(weg, C["altrosa"], 8, cap="round", join="round") + ort(150, 150, 9)
    return o


def b5():
    """Freiraum: Regen fließt sichtbar über Rinnen zur Wasserader und in den Kanal."""
    o = geo(box(-5, 250, 305, 305), C["aqua"]) + linie([(-5, 250), (305, 250)], C["petrol"], 1.2)
    o += geo(box(-5, 100, 305, 250), C["salbeihell"])
    hs = [box(30, 40, 90, 92), box(120, 40, 180, 92), box(210, 40, 270, 92)]
    o += "".join(haus(h) for h in hs)
    ader = chaikin([(60, 112), (150, 122), (240, 112)], 2)
    o += linie([(20, 118), (280, 118)], C["aqua"], 6, cap="round")
    for x in (60, 150, 240):
        o += pfeil([(x, 94), (x, 112)], 1.4, C["petrol"])
    o += pfeil(chaikin([(150, 122), (150, 170), (170, 210), (162, 250)], 3), 4, C["aqua"])
    for cx, cy in ((92, 186), (214, 176)):
        o += kreis(cx, cy, 16, C["aquahell"], C["petrol"], 0.8)
    return o


def b6():
    """Erschließung: Autos bleiben am Rand in der Quartiersgarage; innen Fuß, Rad, Lieferung."""
    o = P3.strassen_b([(0, 30), (1, 24)]) + geo(FELD, C["salbeihell"])
    o += "".join(haus(h) for h in (box(80, 120, 116, 156), box(150, 160, 186, 196), box(92, 182, 128, 214)))
    gar = box(196, 92, 238, 130)
    o += geo(gar, C["anthrazit"]) + text(217, 117, "P", 18, C["weiss"], weight="bold", anchor="middle")
    o += pfeil([(290, 70), (226, 76), (222, 90)], 2.5, C["grau60"])
    for w in ([(196, 112), (140, 112), (98, 118)], [(196, 112), (168, 158)], [(140, 112), (110, 180)]):
        o += linie(w, C["sand"], 3.5, cap="round")
    o += pfeil([(60, 240), (100, 214)], 2.5, C["altrosa"]) + baufeld(FELD) + nordpfeil()
    return o


# ---------------------------------------------------------------- Serie D: Fünf Grünräume + Platz
def d5():
    """Garten (Q4): freistehende Zeilen, dazwischen Parzellen mit Glashäusern und Obstbäumen – Erinnerung an die Kleingärten."""
    zeilen = [box(30, 30, 62, 270), box(150, 30, 182, 140), box(150, 160, 182, 270), box(270, 30, 302, 270)]
    o = geo(box(-5, -5, 305, 305), C["salbeihell"])
    for x0, x1 in ((68, 144), (188, 264)):
        for y in range(30, 271, 30):
            o += linie([(x0, y), (x1, y)], C["olivdunkel"], 0.6)
        o += linie([((x0 + x1) / 2, 30), ((x0 + x1) / 2, 270)], C["sand"], 3)
        for y in range(36, 260, 60):
            o += geo(box(x0 + 6, y, x0 + 20, y + 12), C["weiss"], C["grau60"], 0.6)
            o += baum(x1 - 12, y + 16, 7)
    o += "".join(haus(z) for z in zeilen)
    return o


# ---------------------------------------------------------------- Serie F: Wie die Idee entstand
FELDER_S = {"A": box(84, 44, 216, 88), "1": box(84, 96, 140, 134), "2": box(84, 138, 140, 178), "3": box(84, 196, 140, 262),
            "4": box(160, 96, 216, 178), "5": box(156, 196, 216, 250)}
FARBE_Q = {"A": C["sandhell"], "1": C["grau05"], "2": C["salbeihell"], "3": C["oliv"], "4": C["salbei"], "5": C["aquahell"]}


def feld_oben():
    return linie([(-5, -5), (305, -5), (305, 10), (-5, 10)], None, None, close=True).replace('fill="none"', f'fill="{C["salbeihell"]}"')


def f1():
    """Bestand: Kleingartenkolonie zwischen Feld, Bahn und Kanal."""
    o = P3.kontext() + P3.bahn() + P3.strassen() + P3.kanal()
    flaeche = P3.AREAL.difference(box(P3.XM - 6, 0, P3.XM + 6, 305))
    o += geo(flaeche, C["salbeihell"])
    lin = [LineString([(x, 40), (x, 300)]) for x in range(84, 220, 11)] + [LineString([(80, y), (220, y)]) for y in range(44, 300, 15)]
    o += geo(unary_union(lin).intersection(flaeche.buffer(-2)).buffer(0.3), C["olivdunkel"])
    for x in range(87, 216, 22):
        for y in range(48, 270, 30):
            if Point(x, y).within(flaeche.buffer(-3)):
                o += geo(box(x, y, x + 4, y + 4), C["weiss"], C["grau60"], 0.6)
    return o


def f2():
    """Zwei Pole: Tempelhofer Feld im Norden, Teltowkanal im Süden – dazwischen kein Weg."""
    o = P3.kontext() + P3.bahn() + P3.strassen() + P3.kanal()
    o += geo(P3.AREAL, C["weiss"], C["grau40"], 0.8, dash="4 3")
    o += kreis(150, 16, 14, C["salbei"], C["olivdunkel"], 1) + kreis(150, 272, 14, C["aqua"], C["petrol"], 1)
    o += text(150, 160, "?", 48, C["altrosadunkel"], weight="bold", anchor="middle")
    return o


def adern():
    o = geo(P3.ACHSE, C["salbei"]) + geo(P3.WALD, C["oliv"])
    o += P3.pfeil(chaikin([(P3.XM, 33), (P3.XM, 62), (142, 82), (142, 128), (126, 146), P3.P_HAUPT, (126, 172), (140, 186),
                           (142, 214), (146, 238), (162, 242), (176, P3.ufer_n(176) + 6)], 3), 4, C["aqua"])
    return o


def f3():
    """Grüne Adern verbinden Feld und Kanal: Wasserader, Wald, Erholungsachse."""
    return P3.kontext() + P3.bahn() + P3.strassen() + P3.kanal() + adern()


def f4():
    """Gebaut wird zwischen den Adern: Baufelder."""
    o = P3.kontext() + P3.bahn() + P3.strassen() + P3.kanal() + adern()
    o += "".join(baufeld(g) for g in FELDER_S.values())
    return o


def f5():
    """Jedes Quartier bekommt eine eigene Grünraum-Qualität."""
    o = P3.kontext() + P3.bahn() + P3.strassen() + P3.kanal() + adern()
    for q, g in FELDER_S.items():
        o += geo(g, FARBE_Q[q], C["schwarz"], 0.8, dash="5 4")
        c = g.centroid
        o += text(c.x, c.y + 5, {"A": "Platz", "1": "Dach", "2": "Park", "3": "Wald", "4": "Garten", "5": "Wasser"}[q], 11,
                  C["weiss"] if q == "3" else C["schwarz"], weight="bold", anchor="middle")
    return o


def f6():
    """Form folgt dem Grünraum: Halle mit Gartendach, Villen im Park, Häuser im Wald, Zeilen im Garten, Terrassen am Wasser."""
    o = P3.kontext() + P3.bahn() + P3.strassen() + P3.kanal() + adern()
    for q, g in FELDER_S.items():
        if q != "1":
            o += geo(g, FARBE_Q[q], op=0.6)
    o += gebaeude()
    o += P3.linse(P3.XM, 23, 40, 10, adern=3)
    return o


# ---------------------------------------------------------------- Ausgabe: Reihe + Illustrator-Kacheln
def ai_kachel(serie, nr, titel, satz, body):
    """Eine Kachel als eigenes SVG (150 × 195 mm) mit benannten Gruppen für Illustrator."""
    zeilen = umbruch(satz)
    t = "".join(text(0, 328 + 17 * j, z, 13) for j, z in enumerate(zeilen))
    svg = (f'<svg xmlns="http://www.w3.org/2000/svg" width="150mm" height="195mm" viewBox="0 0 300 390" font-family=\'{FONT}\'>'
           f'<defs><clipPath id="k{serie}{nr}"><rect width="{T}" height="{T}"/></clipPath></defs>'
           f'<g id="Kachel" data-name="Kachel"><rect width="{T}" height="{T}" fill="{C["weiss"]}"/></g>'
           f'<g id="Grafik" data-name="Grafik" clip-path="url(#k{serie}{nr})">{body}</g>'
           f'<g id="Rahmen" data-name="Rahmen"><rect width="{T}" height="{T}"{attr(stroke=C["grau40"], sw=0.6)}/></g>'
           f'<g id="Text" data-name="Text">{text(0, 308, titel.upper(), 14, weight="bold", ls="0.06em")}{t}</g></svg>')
    d = os.path.join(OUT_AI, serie)
    os.makedirs(d, exist_ok=True)
    name = re.sub(r"[^A-Za-z0-9ÄÖÜäöüß]+", "_", titel).strip("_")
    open(os.path.join(d, f"{name}.svg"), "w", encoding="utf-8").write(svg)


def serie(datei, titel, unter, kacheln, kurz):
    os.makedirs(OUT, exist_ok=True)
    p = P3.blatt(datei, titel, unter, kacheln)
    for i, (kt, satz, body) in enumerate(kacheln, 1):
        ai_kachel(kurz, i, kt, satz, body)
    return p


def main():
    out = [serie("pikto_A_areal.svg", "Das Areal in sechs Bildern", "Konzept I „Grüne Adern“", [
        ("A1 Morph", "Von geschlossen zu offen: Werk, Park, Wald.", P3.a1()),
        ("A2 Wald wandert", "Der Stadtwald zieht über die Komturstraße bis zum Ufer.", P3.a2()),
        ("A3 Der Loop", "Ein Weg verbindet alle Orte, Brücken inklusive.", P3.a3()),
        ("A4 Wasserader", "Das Dachwasser fließt sichtbar bis in den Kanal.", P3.a4()),
        ("A5 Erschließung", "Autos am Rand, innen Wege, Gärten und Plätze.", P3.a5()),
        ("A6 Kultur Ost, Ruhe West", "Osten durchlässig für Kultur, Westen wird ruhiger.", P3.a6())], "A"),
        serie("pikto_B_regelwerk.svg", "Regelwerk in vier Maßstäben", "Baufeld · Zwischenraum · Freiraum · Erschließung", [
            ("B1 Baufeld: Baulinie", "An Achse, Platz und Park steht das Haus auf der Feldgrenze.", b1()),
            ("B2 Baufeld: Grünraum", "Der Freiraum im Feld ist öffentlich und grün, kein Hof.", b2()),
            ("Z1 Zwischenraum: Fuge", "Zwischen den Häusern bleibt eine offene Fuge mit Blick ins Grün.", b3()),
            ("F1 Freiraum: Loop", "Jeder Grünraum liegt am Loop. Schwelle statt Zaun.", b4()),
            ("F2 Freiraum: Wasser", "Regen fließt sichtbar über Rinnen bis in den Kanal.", b5()),
            ("E1 Erschließung: Rand", "Autos parken am Rand, innen Fuß, Rad und Lieferung.", b6())], "B"),
        serie("pikto_D_gruenraeume.svg", "Fünf Grünräume und ein Platz", "Jedes Quartier hat seine eigene Grünraum-Qualität", [
            ("D1 Platz · Ankunft", "Platz mit Halle, Bäumen und Regenrinne.", P3.d1()),
            ("D2 Dach · Q1 Werk", "Gewerbe unten, Gärten auf dem Hallendach.", P3.d2()),
            ("D3 Park · Q2", "Häuser im Park, kein Zaun dazwischen.", P3.d3()),
            ("D4 Wald · Q3", "Hausgruppen um eine Lichtung im Wald.", P3.d4()),
            ("D5 Garten · Q4", "Zeilen im Garten, Parzellen wie in der Kolonie.", d5()),
            ("D6 Wasser · Q5", "Stufen und ein Ringsteg am Wasser.", P3.d6())], "D"),
        serie("pikto_F_entstehung.svg", "Wie die Idee entstand", "Von der Kleingartenkolonie zu den Grünen Adern", [
            ("F1 Kleingärten", "Heute: Parzellen zwischen Feld, Bahn und Kanal.", f1()),
            ("F2 Zwei Pole", "Feld und Kanal liegen nah, aber ohne Verbindung.", f2()),
            ("F3 Grüne Adern", "Wasser, Wald und Achse verbinden die Pole.", f3()),
            ("F4 Baufelder", "Gebaut wird zwischen den Adern.", f4()),
            ("F5 Grünraum je Quartier", "Platz, Dach, Park, Wald, Garten und Wasser.", f5()),
            ("F6 Form folgt Grün", "Die Häuser folgen ihrem Grünraum.", f6())], "F")]
    import piktos3c as P3c
    q = {"A": "A.1", "1": "1.2", "2": "2.5", "3": "3.1", "4": "4.3", "5": "5.2"}
    out.append(serie("pikto_C_typologien.svg", "Sechs Quartiere, sechs Typologien", "Jede Form folgt ihrem Grünraum – keine Höfe", [
        ("A Platzrahmen", "Häuser rahmen den Bahnhofsplatz, der Turm markiert die Ankunft.", P3c.typ_kachel(q["A"], "A", 62)),
        ("Q1 Werkhallen + Dachriegel", "Hallen füllen das Feld, Wohnriegel stehen auf dem Gartendach.", P3c.typ_kachel(q["1"], "1")),
        ("Q2 Villen im Park", "Einzelhäuser am Feldrand, die Mitte bleibt Park.", P3c.typ_kachel(q["2"], "2")),
        ("Q3 Waldhäuser", "Kleine Hausgruppen stehen zwischen den Bäumen.", P3c.typ_kachel(q["3"], "3")),
        ("Q4 Gartenzeilen", "Freie Zeilen, dazwischen Gärten wie in der Kolonie.", P3c.typ_kachel(q["4"], "4")),
        ("Q5 Terrassen", "Zeilen parallel zum Kanal, Gassen führen zum Wasser.", P3c.typ_kachel(q["5"], "5"))], "C"))
    out.append(serie("pikto_E_dichte.svg", "Dichte, Höhe, Material", "Geschossigkeit und Gestaltung auf einen Blick", [
        ("E1 Dichte", "Am Bahnhof am dichtesten, zum Wald hin lockerer.", P3c.e1()),
        ("E2 Geschossigkeit", "Sieben Geschosse am Werk, drei bis vier im Wald.", P3c.e2()),
        ("E3 Höhe", "Ein Hochpunkt am Bahnhof, zum Wasser hin niedrig.", P3c.e3()),
        ("E4 Material", "Jedes Quartier hat sein Material, Holz zum Wald.", P3c.e4()),
        ("E5 Gestaltung", "Hohes Erdgeschoss, wechselnde Fassaden, grünes Dach.", P3c.e5()),
        ("E6 Mobilität", "Wenige Autos am Rand, viele Räder direkt am Haus.", P3c.e6())], "E"))
    print(*out, sep="\n")


if __name__ == "__main__":
    main()
