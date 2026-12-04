"""
Konzept II – Vorschläge für zwei Orte, gezeichnet auf den Lageplan der Nutzerin (Suedring1_hoefe.pdf):
  1 Bahnhofsplatz als Ankunftstrichter: von den Brücken öffnet sich der Platz zur Südspitze, über eine Teppich-Querung
    direkt in die grüne Achse und die Einkaufsstraße (Komturstraße). Rahmen: Markthalle (W), Bahnhofshaus (N), Torhaus (S).
  2 Uferpark auf dem Event-Grundstück: Hauskante zur Hauptstraße (Lärmschutz, EG Gastro/Kultur), dahinter Eventplatz,
    Wiese (flutbar), Uferterrassen, Bootshaus am Steg; ihr Diagonalweg bleibt die Verlängerung der grünen Achse.
Ausgabe: out/vorschlag_bahnhofsplatz.svg/.png, out/vorschlag_uferpark.svg/.png, out/vorschlag_orte.json (Geometrie für 3D).
Aufruf: python3 vorschlag_orte.py   (nach einlesen_pdf.py)
"""
import base64, json, math, os, textwrap
import numpy as np
import pymupdf as fitz
from shapely.geometry import Polygon, LineString, Point, box, mapping
from shapely import affinity
from shapely.ops import unary_union

HIER = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HIER, "out")
D = json.load(open(os.path.join(OUT, "hoefe.json")))
M = np.array(D["einpassung"]["M"])
C = dict(papier="#FEFEFD", schwarz="#1E2022", anthrazit="#46494B", tit="#8F4F56", altrosa="#C4797F", rosahell="#F1BABC",
         sand="#F2ECD6", salbei="#CDD5A5", salbeihell="#E3E8CB", aqua="#8FBFC2", aquahell="#CFE5E6", petrol="#5E8898", ocker="#D19E63")
FONT = '"Helvetica Neue", Helvetica, Arial, sans-serif'


def strip(feld, a, b, tiefe, t0=0.0, t1=1.0):
    """Streifen der Tiefe `tiefe` entlang der Feldkante a→b (Anteil t0..t1), nach innen."""
    (ax, ay), (bx, by) = a, b
    p0 = (ax + (bx - ax) * t0, ay + (by - ay) * t0)
    p1 = (ax + (bx - ax) * t1, ay + (by - ay) * t1)
    g = feld.intersection(LineString([p0, p1]).buffer(tiefe, cap_style=2, join_style=2))
    return max(getattr(g, "geoms", [g]), key=lambda q: q.area)


def quadrat(c, seite, winkel):
    return affinity.rotate(box(c[0] - seite / 2, c[1] - seite / 2, c[0] + seite / 2, c[1] + seite / 2), winkel, origin=c)


def baumraster(region, abstand, meide):
    x0, y0, x1, y1 = region.bounds
    return [(x, y) for x in np.arange(x0, x1, abstand) for y in np.arange(y0, y1, abstand)
            if region.contains(Point(x, y)) and meide.distance(Point(x, y)) > 4]


# ---------------------------------------------------------------- 1 Bahnhofsplatz
NORD = Polygon([(-60, 442), (-23, 492), (57, 451), (75, 439), (22, 370)])
BRUECKEN = unary_union([Point(-3, 484).buffer(9), Point(62, 452).buffer(9)])          # Treppen/Brücken der Nutzerin landen hier
GARTEN_N = Polygon([(43, 450), (65, 436), (23, 379), (3, 396)])                      # ihr Grünstreifen bleibt: Bahnhofsgarten


def bahnhofsplatz():
    markthalle = unary_union([strip(NORD, (-60, 442), (-23, 492), 18, 0.0, 0.78), strip(NORD, (-60, 442), (22, 370), 16, 0.0, 0.32)])
    markthalle = markthalle.difference(BRUECKEN.buffer(3))
    bahnhofshaus = strip(NORD, (-23, 492), (57, 451), 11, 0.36, 0.80).difference(BRUECKEN.buffer(3))
    sw = (22 - 0.751 * 30, 370 + 0.660 * 30)                                          # 30 m von der Südspitze auf der Straßenkante
    torhaus = quadrat((sw[0] + 0.660 * 10, sw[1] + 0.751 * 10), 17, -41.3)
    kiosk = quadrat((40, 420), 8, -41.3)
    haeuser = [dict(name="Markthalle + Mobilitätshaus", g=markthalle, G=4, eg="Markthalle, Nahversorger, Radstation"),
               dict(name="Bahnhofshaus", g=bahnhofshaus, G=3, eg="Bäcker, Café, Tickets, Paketstation (Arkade)"),
               dict(name="Torhaus", g=torhaus, G=9, eg="Café mit Terrasse in der Südwestsonne"),
               dict(name="Kiosk", g=kiosk, G=1, eg="Kiosk, WC")]
    bebaut = unary_union([h["g"] for h in haeuser])
    platz = NORD.difference(bebaut).difference(GARTEN_N)
    teppich = Polygon([(2, 378), (34, 366), (75, 330), (62, 312), (20, 322), (-14, 340), (-22, 352)])   # Querung zur Achse und zur Komturstraße
    wasser = Point(14, 412).buffer(5)
    baeume = baumraster(platz.buffer(-5), 9, unary_union([bebaut, wasser, BRUECKEN, Point(22, 372).buffer(14)]))
    return dict(haeuser=haeuser, platz=platz, teppich=teppich, garten=GARTEN_N, wasser=wasser, baeume=baeume)


# ---------------------------------------------------------------- 2 Uferpark
SUED = Polygon([(112, -245), (238, -216), (264, -322), (137, -352)])
GEHOELZ = Polygon([(204, -230), (236, -223), (253, -309), (222, -315)])               # ihr Grünstreifen mit Bäumen bleibt
WEG = LineString([(118, -238), (191, -285), (210, -340)])                              # ihr Diagonalweg = Verlängerung der grünen Achse


def uferpark():
    a, b = (112, -245), (238, -216)
    kante = [strip(SUED, a, b, 14, 0.26, 0.50), strip(SUED, a, b, 17, 0.59, 0.72).difference(GEHOELZ.buffer(2))]   # vor dem Gehölz
    bootshaus = strip(SUED, (137, -352), (112, -245), 20, 0.18, 0.46)
    haeuser = [dict(name="Uferhaus West", g=kante[0], G=5, eg="Restaurant, Bootsverleih"),
               dict(name="Uferhaus Ost", g=kante[1], G=6, eg="Club, Probenräume, Atelier"),
               dict(name="Bootshaus / Kulturhalle", g=bootshaus, G=2, eg="Halle für Events bei Regen, Dachterrasse zum Wasser")]
    bebaut = unary_union([h["g"] for h in haeuser])
    weg = WEG.buffer(3.5)
    eventplatz = SUED.intersection(Polygon([(112, -245), (238, -216), (233, -262), (114, -262)])).difference(bebaut).difference(GEHOELZ)
    terrassen = strip(SUED, (137, -352), (264, -322), 12, 0.08, 0.66).difference(weg)
    wiese = SUED.difference(unary_union([bebaut, eventplatz, terrassen, GEHOELZ, weg])).buffer(-3)
    baeume = baumraster(GEHOELZ.buffer(-3), 8, Point(0, 0).buffer(0.1)) + [(x, -258) for x in range(130, 205, 12)]
    return dict(haeuser=haeuser, platz=eventplatz, terrassen=terrassen, wiese=wiese, weg=weg, gehoelz=GEHOELZ, baeume=baeume)


# ---------------------------------------------------------------- Blatt auf dem PDF-Ausschnitt
def blatt(datei, titel, rahmen, zeichne, liste, zoom=3.2):
    pg = fitz.open(os.path.join(HIER, "pdf", "Suedring1_hoefe.pdf"))[0]
    x0, y0, x1, y1 = rahmen
    e = np.array([[x0, y0, 1], [x1, y0, 1], [x0, y1, 1], [x1, y1, 1]]) @ M.T
    clip = fitz.Rect(*e[:, :2].min(0), *e[:, :2].max(0))
    png = pg.get_pixmap(clip=clip, matrix=fitz.Matrix(zoom, zoom)).tobytes("png")
    W, H = int(clip.width * zoom), int(clip.height * zoom)
    p = lambda x, y: tuple(((M @ [x, y, 1])[:2] - [clip.x0, clip.y0]) * zoom)
    d = lambda g: "".join("M" + " L".join("%.1f,%.1f" % p(x, y) for x, y in q.exterior.coords) + "Z" for q in getattr(g, "geoms", [g]) if not q.is_empty)
    LEG = 700
    o = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{W + LEG}" height="{max(H, 900)}" viewBox="0 0 {W + LEG} {max(H, 900)}" font-family=\'{FONT}\'>',
         f'<rect width="{W + LEG}" height="{max(H, 900)}" fill="{C["papier"]}"/>',
         f'<g id="Plan_Nutzerin"><image width="{W}" height="{H}" href="data:image/png;base64,{base64.b64encode(png).decode()}"/>'
         f'<rect width="{W}" height="{H}" fill="{C["papier"]}" opacity="0.35"/></g><g id="Vorschlag">']
    o += zeichne(p, d)
    o.append("</g>")
    x, y = W + 30, 56
    o.append(f'<g id="Legende"><text x="{x}" y="{y}" font-size="28" font-weight="500" fill="{C["tit"]}">{titel}</text>')
    y += 26
    for nr, kopf, satz in liste:
        y += 34
        o.append(f'<circle cx="{x + 12}" cy="{y - 6}" r="13" fill="{C["tit"]}"/><text x="{x + 12}" y="{y}" font-size="15" font-weight="bold" '
                 f'fill="#fff" text-anchor="middle">{nr}</text><text x="{x + 34}" y="{y}" font-size="18" font-weight="bold" fill="{C["schwarz"]}">{kopf}</text>')
        for z in textwrap.wrap(satz, 62):
            y += 22
            o.append(f'<text x="{x + 34}" y="{y}" font-size="15" fill="{C["anthrazit"]}">{z}</text>')
    o.append("</g></svg>")
    hoch = max(H, y + 40)
    o[0] = o[0].replace(f'height="{max(H, 900)}" viewBox="0 0 {W + LEG} {max(H, 900)}"', f'height="{hoch}" viewBox="0 0 {W + LEG} {hoch}"')
    o[1] = o[1].replace(f'height="{max(H, 900)}"', f'height="{hoch}"')
    open(os.path.join(OUT, datei), "w", encoding="utf-8").write("".join(o))
    print(os.path.join(OUT, datei))


def haus_svg(p, d, h, nr=None):
    c = h["g"].representative_point()
    u, v = p(c.x, c.y)
    s = f'<path d="{d(h["g"])}" fill="#fff" stroke="{C["schwarz"]}" stroke-width="3"/>'
    s += f'<text x="{u:.1f}" y="{v + 9:.1f}" font-size="26" font-weight="bold" text-anchor="middle" fill="{C["schwarz"]}">{h["G"]}</text>'
    return s


def marke(p, x, y, nr):
    u, v = p(x, y)
    return (f'<circle cx="{u:.1f}" cy="{v:.1f}" r="17" fill="{C["tit"]}" stroke="#fff" stroke-width="3"/>'
            f'<text x="{u:.1f}" y="{v + 6:.1f}" font-size="18" font-weight="bold" fill="#fff" text-anchor="middle">{nr}</text>')


def baum(p, x, y, r=3.2):
    u, v = p(x, y); ru = abs(p(x + r, y)[0] - u) + 2
    return f'<circle cx="{u:.1f}" cy="{v:.1f}" r="{ru:.1f}" fill="{C["salbei"]}" stroke="#6A7340" stroke-width="1.5" opacity="0.95"/>'


def main():
    B, U = bahnhofsplatz(), uferpark()

    def zeichne_b(p, d):
        o = [f'<path d="{d(B["teppich"])}" fill="{C["sand"]}" stroke="{C["tit"]}" stroke-width="2.5" stroke-dasharray="10 6"/>',
             f'<path d="{d(B["platz"])}" fill="{C["sand"]}" stroke="{C["tit"]}" stroke-width="2.5"/>',
             f'<path d="{d(B["garten"])}" fill="{C["salbeihell"]}" stroke="#6A7340" stroke-width="2"/>',
             f'<path d="{d(B["wasser"])}" fill="{C["aquahell"]}" stroke="{C["petrol"]}" stroke-width="2"/>']
        o += [baum(p, x, y) for x, y in B["baeume"]]
        o += [haus_svg(p, d, h) for h in B["haeuser"]]
        for a, z in (((10, 440), (14, 380)), ((14, 372), (-8, 338)), ((26, 370), (58, 322))):
            u0, v0 = p(*a); u1, v1 = p(*z)
            o.append(f'<line x1="{u0:.1f}" y1="{v0:.1f}" x2="{u1:.1f}" y2="{v1:.1f}" stroke="{C["altrosa"]}" stroke-width="7" stroke-linecap="round" marker-end="url(#pf)"/>')
        o.insert(0, f'<defs><marker id="pf" viewBox="0 0 10 10" refX="7" refY="5" markerWidth="4" markerHeight="4" orient="auto"><path d="M0,0L10,5L0,10z" fill="{C["altrosa"]}"/></marker></defs>')
        o += [marke(p, -40, 462, 1), marke(p, 22, 476, 2), marke(p, -12, 394, 3), marke(p, 30, 398, 4), marke(p, 52, 420, 5), marke(p, 8, 345, 6)]
        return o

    blatt("vorschlag_bahnhofsplatz.svg", "Bahnhofsplatz: Ankunftstrichter", (-95, 300, 120, 525), zeichne_b, [
        ("1", "Markthalle + Mobilitätshaus (4 G)", "EG Markthalle und Nahversorger, Radstation am Bahnhof; darüber Wohnen. Rahmt den Platz im Westen."),
        ("2", "Bahnhofshaus (3 G)", "Zwischen den Brücken an den Gleisen: Bäcker, Café, Tickets, Paketstation unter einer Arkade."),
        ("3", "Torhaus (9 G)", "Hochpunkt an der Spitze: Adresse des Quartiers, sichtbar aus Einkaufsstraße und Achse; EG Café in der Südwestsonne."),
        ("4", "Platz mit Baumdach und Wasserspiel", "Ein Belag von den Brücken bis zur Straße; Bäume im 9-m-Raster für Schatten, Bodenfontänen zum Spielen."),
        ("5", "Bahnhofsgarten + Kiosk", "Dein Grünstreifen bleibt: Sitzen im Schatten, Kiosk mit WC."),
        ("6", "Teppich-Querung", "Erhöhte Querung (Tempo 20) mit gleichem Belag: links in die grüne Achse, rechts in die Einkaufsstraße."),
        ("–", "Dein mittleres Haus entfällt", "So bleibt der Blick von den Brücken frei bis in die Achse – der Trichter funktioniert nur offen.")])

    def zeichne_u(p, d):
        o = [f'<path d="{d(U["platz"])}" fill="{C["sand"]}" stroke="{C["tit"]}" stroke-width="2.5"/>',
             f'<path d="{d(U["wiese"])}" fill="{C["salbeihell"]}" stroke="#6A7340" stroke-width="2" stroke-dasharray="10 6"/>',
             f'<path d="{d(U["terrassen"])}" fill="{C["sand"]}" stroke="{C["anthrazit"]}" stroke-width="2"/>',
             f'<path d="{d(U["gehoelz"])}" fill="{C["salbei"]}" stroke="#6A7340" stroke-width="2"/>',
             f'<path d="{d(U["weg"])}" fill="#FBEDE8" stroke="{C["altrosa"]}" stroke-width="2"/>']
        for k in range(1, 4):                                              # Stufen der Uferterrassen
            g = U["terrassen"].buffer(-k * 3)
            if not g.is_empty:
                o.append(f'<path d="{d(g)}" fill="none" stroke="{C["anthrazit"]}" stroke-width="1.5"/>')
        o += [baum(p, x, y, 3.6) for x, y in U["baeume"]]
        o += [haus_svg(p, d, h) for h in U["haeuser"]]
        o += [marke(p, 135, -232, 1), marke(p, 128, -300, 2), marke(p, 175, -255, 3), marke(p, 175, -300, 4), marke(p, 200, -335, 5), marke(p, 245, -262, 6)]
        return o

    blatt("vorschlag_uferpark.svg", "Uferpark: Kante zur Straße, offen zum Wasser", (90, -380, 280, -200), zeichne_u, [
        ("1", "Uferhäuser (5 + 6 G) als Kante", "Zwei Häuser an der Hauptstraße schirmen Lärm ab. EG Restaurant, Bootsverleih, Club, Ateliers; darüber Wohnen. Die Fuge dazwischen zeigt aufs Wasser."),
        ("2", "Bootshaus / Kulturhalle (2 G)", "Am Steg: Halle für Events bei Regen, Bootslager, Dachterrasse zum Wasser."),
        ("3", "Eventplatz", "Harter Platz hinter der Kante mit Baumreihe: Markt, Feste, Freiluftkino."),
        ("4", "Wiese, flutbar", "Liegewiese und Eventfläche, 0,5 m tiefer gelegt: nimmt bei Starkregen Wasser auf."),
        ("5", "Uferterrassen", "Sitzstufen bis zur Promenade, Blick auf den Kanal und den Steg."),
        ("6", "Ufergehölz", "Dein Grünstreifen mit Bäumen bleibt und wird dichter – Schatten und Ruhe."),
        ("–", "Dein Diagonalweg bleibt", "Er verlängert die grüne Achse bis ans Wasser.")])

    ser = lambda g: mapping(g)
    json.dump(dict(bahnhofsplatz=dict(haeuser=[dict(name=h["name"], G=h["G"], eg=h["eg"], geo=ser(h["g"])) for h in B["haeuser"]],
                                      platz=ser(B["platz"]), teppich=ser(B["teppich"]), garten=ser(B["garten"]), wasser=ser(B["wasser"]), baeume=B["baeume"]),
                   uferpark=dict(haeuser=[dict(name=h["name"], G=h["G"], eg=h["eg"], geo=ser(h["g"])) for h in U["haeuser"]],
                                 platz=ser(U["platz"]), wiese=ser(U["wiese"]), terrassen=ser(U["terrassen"]), weg=ser(U["weg"]), baeume=U["baeume"])),
              open(os.path.join(OUT, "vorschlag_orte.json"), "w"))
    for k, v in (("Bahnhofsplatz", B), ("Uferpark", U)):
        print(k, {h["name"]: (round(h["g"].area), h["G"]) for h in v["haeuser"]}, "Platz", round(v["platz"].area), "m²")


if __name__ == "__main__":
    main()
