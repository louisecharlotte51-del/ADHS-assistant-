"""
Stand 5 – Vorschlagsplan auf dem Plan der Nutzerin (IMG_7959): nur eine Ebene obendrauf, ihr Entwurf bleibt unverändert.
  1–5  Sonderflächen (rosa): Bahnhofsplatz-Rahmen, Wasserplatz, Werkhof + Quartiersgarage, Sportpark, Waldlichtung
  6    Quartiersplatz Q2: Sonnenkante, Regendach, Teich-Kaskade
  7–9  kleine Retentionsbecken: Hof-Regengärten Q1, Waldtümpel Q3, Gartenteiche Q4
  10   Fingerbecken 5.2 mit Stegen, 11 Idee Terrassenhäuser 5.1
  !    Prüfstellen Abstandsflächen (aus stand5_pruefung.py)
Ausgabe: out5/vorschlagsplan.svg (+ PNG über werkzeuge/shot2.js). Aufruf: python3 stand5_vorschlag.py
"""
import base64, io, json, os
import numpy as np
from PIL import Image
from shapely.geometry import shape, Point, Polygon, LineString, box
from shapely import affinity
from shapely.ops import unary_union
import felder3 as F
from piktos3 import C, FONT

HIER = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HIER, "out5")
BILD = os.path.join(HIER, "stand5", "screens", "IMG_7959.png")
M = np.array(json.load(open(os.path.join(OUT, "einpassung.json")))["IMG_7959.png"]["M"])
PX = float(np.hypot(*M[0, :2]))                                  # px je m
FL = {(f["properties"]["art"], f["properties"]["id"]): shape(f["geometry"])
      for f in json.load(open(os.path.join(OUT, "flaechen_nutzerin.geojson")))["features"]}
HS = [shape(f["geometry"]) for f in json.load(open(os.path.join(OUT, "haeuser_nutzerin.geojson")))["features"]]
HAEUSER = unary_union(HS)
PR = json.load(open(os.path.join(OUT, "pruefung.json")))
FELD = {n: affinity.translate(P, -391250, -5813550) for n, q, P in F.FELDER}
BW, BH = Image.open(BILD).size
RAND = 560                                                        # Legende rechts


def p(x, y):
    u = M @ [x, y, 1]
    return u[0], u[1]


def pts(g):
    return " ".join(f"{a:.1f},{b:.1f}" for a, b in (p(x, y) for x, y in g))


def poly(g, fill="none", stroke=None, sw=1.5, dash=None, op=None):
    o = ""
    for q in getattr(g, "geoms", [g]):
        d = "M" + pts(q.exterior.coords) + "Z" + "".join("M" + pts(i.coords) + "Z" for i in q.interiors)
        o += (f'<path d="{d}" fill="{fill}" fill-rule="evenodd"' + (f' stroke="{stroke}" stroke-width="{sw}"' if stroke else "")
              + (f' stroke-dasharray="{dash}"' if dash else "") + (f' opacity="{op}"' if op else "") + "/>")
    return o


def lin(coords, stroke, sw=2, dash=None, pfeil=False):
    return (f'<polyline points="{pts(coords)}" fill="none" stroke="{stroke}" stroke-width="{sw}" stroke-linecap="round" stroke-linejoin="round"'
            + (f' stroke-dasharray="{dash}"' if dash else "") + (' marker-end="url(#pf)"' if pfeil else "") + "/>")


def txt(x, y, s, size=13, fill=C["schwarz"], weight=None, anchor=None, halo=True):
    a = (f' font-weight="{weight}"' if weight else "") + (f' text-anchor="{anchor}"' if anchor else "")
    h = f' stroke="{C["papier"]}" stroke-width="3.5" paint-order="stroke"' if halo else ""
    return f'<text x="{x:.1f}" y="{y:.1f}" font-size="{size}" fill="{fill}"{a}{h}>{s}</text>'


def marke(x, y, nr, farbe=C["altrosadunkel"]):
    u, v = p(x, y)
    return (f'<circle cx="{u:.1f}" cy="{v:.1f}" r="11" fill="{farbe}" stroke="{C["papier"]}" stroke-width="2"/>'
            + txt(u, v + 4.5, str(nr), 12, C["weiss"], "bold", "middle", halo=False))


def frei(g, abstand=3):
    """Vorschlagsfläche ohne Überschneidung mit den Häusern der Nutzerin."""
    return g.difference(HAEUSER.buffer(abstand))


def rechteck(cx, cy, laenge, tiefe, winkel):
    return affinity.rotate(box(cx - laenge / 2, cy - tiefe / 2, cx + laenge / 2, cy + tiefe / 2), winkel, origin=(cx, cy))


def passend(zone, laenge, tiefe, winkel, bbox, wert):
    """Rechteck, das ganz in zone liegt; unter allen Lagen im Rahmen bbox das mit dem kleinsten wert(g)."""
    x0, y0, x1, y1 = bbox
    lagen = [rechteck(x, y, laenge, tiefe, winkel) for x in range(int(x0), int(x1), 2) for y in range(int(y0), int(y1), 2)]
    lagen = [g for g in lagen if zone.contains(g)]
    assert lagen, "kein Platz für das Rechteck"
    return min(lagen, key=wert)


def kopf(g, l, winkel):
    """Mittelpunkt eines Quadrats (Seite l) am westlichen Ende des Rechtecks g mit Längsrichtung winkel."""
    import math
    a = math.radians(winkel)
    c = g.centroid
    laenge = max(LineString(list(g.exterior.coords)[i:i + 2]).length for i in range(2))
    d = laenge / 2 - l / 2
    return c.x - d * math.cos(a), c.y - d * math.sin(a)


def ellipse(cx, cy, rx, ry, rot=0):
    return affinity.rotate(affinity.scale(Point(cx, cy).buffer(1, 32), rx, ry), rot)


WASSER, WASSERRAND = C["aquahell"], C["petrol"]
VOR = C["altrosadunkel"]


def vorschlaege():
    o, liste = [], []
    # 1 Bahnhofsplatz-Rahmen: West Mobilitätshaus + Hochpunkt, Mitte Platz offen, Ost Riegel als Lärmschutz
    zone = unary_union([FL[("sonder", i)].buffer(1.5) for i in (3, 4, 5, 6)]).buffer(-3.5)     # Teilflächen sind durch Linien getrennt
    west = passend(zone, 50, 18, -32.3, (-60, 380, 60, 470), lambda g: g.centroid.y + 0.3 * g.centroid.x)   # an die Straße, weg von den Gleisen
    turm = rechteck(*kopf(west, 20, -32.3), 20, 20, -32.3)
    ost = passend(zone, 28, 12, -32.3, (60, 400, 160, 475), lambda g: -g.centroid.x)
    platz = unary_union([FL[("sonder", i)] for i in (4, 5, 6)]).intersection(box(-10, 370, 160, 462)).difference(ost.buffer(2))
    o += [poly(platz, C["sandhell"], VOR, 1.2, "6 4", 0.85), poly(west, C["weiss"], VOR, 2.2), poly(turm, C["rosahell"], VOR, 2.2),
          poly(ost, C["weiss"], VOR, 2.2), marke(-15, 400, 1)]
    u, v = p(42, 426)
    o.append(txt(u, v, "Bahnhofsplatz offen", 12, VOR, "bold", "middle"))
    liste.append(("1", "Bahnhofsplatz bekommt einen Rahmen", "West: Mobilitätshaus 5 G (Radstation, Läden, Paketstation) mit Hochpunkt 12 G als Adresse. "
                  "Ost: Kopfbau 4 G unter dem Blattdach (Café, Bahnhofsdienste). Mitte bleibt offen: dort landet der Stiel der Station."))
    # 2 Wasserplatz auf A.2 (Benthemplein-Prinzip): hier beginnt die Ader
    wp = affinity.rotate(box(-2, 300, 30, 322), -35, origin=(14, 311))
    o += [poly(wp, WASSER, WASSERRAND, 2), lin([(14, 300), (40, 285), (60, 262)], WASSERRAND, 2.5, "7 4", True), marke(-18, 330, 2)]
    liste.append(("2", "Wasserplatz am Bahnhof (A.2)", "Abgesenkter Platz ca. 600 m²: trocken Sport und Spiel, bei Starkregen 0,5 m Wasser (≈ 300 m³). "
                  "Hier beginnt die Wasserader."))
    # 3 Werkhof + Quartiersgarage Nordost
    wh = FL[("sonder", 10)].buffer(-6, join_style=2)
    o += [poly(wh, C["weiss"], VOR, 2.2), poly(FL[("sonder", 9)].buffer(-4, join_style=2), C["salbeihell"], VOR, 1.2, "5 3"), marke(262, 165, 3)]
    liste.append(("3", "Werkhof + Quartiersgarage (Nordost)", "Garage 4 G (ca. 450 Stellplätze, PV + Gründach), Werkhof/Recycling im EG. "
                  "Steht als Lärmschutz zur A100; Autos bleiben am Rand."))
    # 4 Sportpark Ost: Großspielfeld 0,8 m abgesenkt = Notflutfläche
    s11 = FL[("sonder", 11)]
    c = s11.minimum_rotated_rectangle.centroid
    feld = rechteck(c.x, c.y, 103, 66, 76.4)
    o += [poly(feld, C["salbei"], WASSERRAND, 2, "8 4"), marke(c.x + 30, c.y + 52, 4)]
    liste.append(("4", "Sport- und Regenpark (Ost)", "Großspielfeld 68 × 105 m, 0,8 m tiefer gelegt: bei Jahrhundertregen Notflutfläche (≈ 2.000 m³). "
                  "Die Fläche reicht genau für das Feld; Halle und Kita besser ins EG von Q4 (4.1)."))
    # 5 Waldlichtung mit Regendach
    lichtung = ellipse(-110, -238, 20, 13, 8)
    o += [poly(lichtung, C["salbeihell"], VOR, 1.5, "5 3"), poly(Point(-110, -238).buffer(7), C["rosahell"], VOR, 2),
          poly(ellipse(-62, -236, 10, 6, 8), WASSER, WASSERRAND, 1.5), marke(-140, -232, 5)]
    liste.append(("5", "Waldlichtung im Stadtwald", "Regendach-Pavillon als Gastgeber (Kiosk, WC, Werkzeug), Waldkita, Tümpel am Tiefpunkt. "
                  "Der Wald bleibt Wald."))
    # 6 Quartiersplatz Q2: Platz in der Sonne, Gastro-Kante an 2.2, Regendach, Teich-Kaskade
    platz2 = frei(Polygon([(-30, 2), (55, -3), (55, -50), (-28, -46)]))
    o += [poly(platz2, C["sandhell"], VOR, 1.5, "6 4", 0.9)]
    o.append(lin([(-5, 13), (16, 14)], C["ocker"], 5) + lin([(38, 3), (59, 3)], C["ocker"], 5))
    o += [poly(Point(18, -26).buffer(8), C["rosahell"], VOR, 2)]
    o.append(lin([(-44, 10), (-47, -2), (-50, -14)], WASSERRAND, 2.5, None, True))
    o.append(lin([(-40, -44), (-20, -70), (20, -86), (56, -92)], WASSERRAND, 2.5, "7 4", True))
    o += [poly(ellipse(-52, -48, 16, 3, -5), C["grau40"], None, op=0.9), marke(-2, -36, 6)]
    liste.append(("6", "Quartiersplatz Q2: Platz in der Sonne", "Harter Platz (ca. 80 × 45 m) südlich von 2.2: EG-Gastro an der Südkante (ocker), "
                  "Regendach-Pavillon in der Mitte. Kleiner Teich = Quelle, großer Teich = Rückhalt mit Sitzstufen; Überlauf über die Erholungsachse in die Ader."))
    # 7 Hof-Regengärten in Q1 (5–7 % der befestigten Fläche ≈ 1.000–1.300 m²)
    hoefe = [(-118, 258), (28, 236), (-118, 150), (10, 122)]
    for x, y in hoefe:
        g = frei(ellipse(x, y, 13, 8, 15), 4)
        o.append(poly(g, WASSER, WASSERRAND, 1.8))
    o.append(lin([(-36, 172), (-42, 110), (-44, 40), (-44, 18)], WASSERRAND, 2.5, "7 4", True))
    o += [marke(-150, 210, 7)]
    liste.append(("7", "Hof-Regengärten in Q1", "In jedem Block ein Regengarten (je ca. 250–330 m², 30 cm Mulde). "
                  "Q1 fehlen sonst ca. 190 m³. Überlauf des Q1-Teichs als Rinne nach Süden in den Quartiersplatz."))
    # 8 Waldtümpel Q3
    o += [poly(frei(ellipse(-52, -128, 11, 8, 20)), WASSER, WASSERRAND, 1.8), marke(-30, -128, 8)]
    liste.append(("8", "Waldtümpel in Q3", "Ein Tümpel ca. 200 m² in deiner Lichtung (3.2): fängt die ca. 100 m³, die Q3 fehlen. Rand flach, Totholz, Amphibien."))
    # 9 Gartenteich größer + 2 Regengärten Q4
    o += [poly(frei(ellipse(182, 16, 14, 9, 10)), WASSER, WASSERRAND, 1.8),
          poly(frei(ellipse(150, -62, 9, 6, 0)), WASSER, WASSERRAND, 1.5), poly(frei(ellipse(200, 58, 8, 5, -15)), WASSER, WASSERRAND, 1.5),
          marke(205, 22, 9)]
    liste.append(("9", "Gartenteich + Regengärten Q4", "Gartenteich auf ca. 300 m² vergrößern, zwei Regengärten in den Gemeinschaftsgärten. "
                  "Das Wasser gießt die Gärten (Zisterne an der Gartenküche)."))
    # 10 Fingerbecken 5.2 mit Ringsteg
    b = FL[("teich", 5)]
    o += [poly(b.buffer(5, join_style=2).difference(b.buffer(1.5, join_style=2)), C["sand"], C["anthrazit"], 0.8), marke(236, -312, 10)]
    for (x, y), s in (((184, -255), "Klären (Schilf)"), ((143, -296), "Sitzstufen"), ((222, -282), "Baden"), ((186, -352), "Boote · Überlauf")):
        u, v = p(x, y)
        o.append(txt(u, v, s, 11, WASSERRAND, "bold", "middle"))
    liste.append(("10", "Fingerbecken am Kanal (5.2)", "Dein Becken mit vier Armen, ringsum ein Steg: Klärarm mit Schilf (Ader kommt hier an), Badearm (gefiltert), "
                  "Sitzstufen, Bootsanleger. Zum Kanal nur ein Überlauf mit Wehr – der Kanal ist Bundeswasserstraße."))
    # 11 Idee 5.1: Terrassenhäuser Nord-Süd (Kaltluft frei), zum Wasser 6 -> 4 G
    f51 = FL.get(("x", 0)) or FELD["5.1"]
    for x0 in (128, 150, 172):
        g = box(x0, -200, x0 + 12, -150).intersection(f51.buffer(-6))
        o.append(poly(g, "none", VOR, 1.8, "6 4"))
    o += [marke(118, -205, 11)]
    liste.append(("11", "Idee für 5.1: Terrassenhäuser", "Drei schmale Häuser Nord–Süd (Kaltluft strömt durch), zum Wasser von 6 auf 4 G gestaffelt, "
                  "EG Café/Bootswerkstatt. Nur Idee – du entscheidest."))
    # Ader in der Komturstraße bis zum Becken
    o.append(lin([(58, -95), (57, -200), (100, -262), (150, -280)], WASSERRAND, 2.5, "7 4", True))
    return "".join(o), liste


def pruefstellen():
    """Je Feld eine Marke: Anzahl der Stellen, an denen 0,4 H (Annahme Geschosse) unterschritten ist."""
    from collections import defaultdict
    g = defaultdict(list)
    for x in PR["pruefung"]["abstand"]:
        g[x["felder"][0]].append(x)
    o = ""
    for feld, xs in g.items():
        w = min(xs, key=lambda x: x["d"] - x["soll"])
        u, v = p(*w["ort"])
        o += (f'<circle cx="{u:.1f}" cy="{v:.1f}" r="9" fill="{C["ocker"]}" stroke="{C["schwarz"]}" stroke-width="1"/>'
              + txt(u, v + 4, "!", 12, C["schwarz"], "bold", "middle", halo=False) + txt(u + 12, v - 8, f"{feld}: {len(xs)}×", 11, C["schwarz"], "bold"))
    return o


def legende(liste):
    x0, y = BW + 24, 40
    o = [f'<rect x="{BW}" y="0" width="{RAND}" height="{BH}" fill="{C["papier"]}"/>',
         txt(x0, y, "Stand 5 · Vorschläge auf deinem Plan", 22, C["altrosadunkel"], "500", halo=False),
         txt(x0, y + 24, "Dein Entwurf bleibt unverändert – alles hier ist eine Ebene obendrauf.", 13, C["anthrazit"], halo=False)]
    y += 62
    import textwrap
    for nr, titel, satz in liste:
        o.append(f'<circle cx="{x0 + 10}" cy="{y - 5}" r="10" fill="{C["altrosadunkel"]}"/>' + txt(x0 + 10, y - 1, nr, 11, C["weiss"], "bold", "middle", halo=False))
        o.append(txt(x0 + 28, y, titel, 14, C["schwarz"], "bold", halo=False))
        for z in textwrap.wrap(satz, 74):
            y += 16
            o.append(txt(x0 + 28, y, z, 12, C["anthrazit"], halo=False))
        y += 26
    y += 4
    o.append(f'<circle cx="{x0 + 10}" cy="{y - 5}" r="9" fill="{C["ocker"]}" stroke="{C["schwarz"]}"/>' + txt(x0 + 10, y - 1, "!", 11, C["schwarz"], "bold", "middle", halo=False))
    o.append(txt(x0 + 28, y, "Abstand prüfen", 14, C["schwarz"], "bold", halo=False))
    for z in ("Häuser näher als 0,4 H + 0,4 H (BauO Bln §6). Geschosse: deine roten",
              "Zahlen, sonst Q1 6 G, Q2 5 G, Q3 3 G (große Häuser 4), Q4 4 G.",
              "Block-Ecken: schließen oder weiter öffnen. Wald: Häuser koppeln."):
        y += 16
        o.append(txt(x0 + 28, y, z, 12, C["anthrazit"], halo=False))
    y += 30
    for farbe, rand, s in ((C["aquahell"], C["petrol"], "neues Wasser: Regengarten, Tümpel, Wasserplatz"), (C["weiss"], C["altrosadunkel"], "Vorschlag Gebäude (Sonderflächen)"),
                           (C["sandhell"], C["altrosadunkel"], "Platz, offen"), (C["rosahell"], C["altrosadunkel"], "Hochpunkt / Regendach-Pavillon")):
        o.append(f'<rect x="{x0}" y="{y - 11}" width="22" height="14" fill="{farbe}" stroke="{rand}" stroke-width="1.5"/>' + txt(x0 + 30, y, s, 12, C["anthrazit"], halo=False))
        y += 22
    o.append(f'<line x1="{x0}" y1="{y - 4}" x2="{x0 + 22}" y2="{y - 4}" stroke="{C["petrol"]}" stroke-width="2.5" stroke-dasharray="7 4"/>'
             + txt(x0 + 30, y, "Wasserweg: Q1 → Platz → Ader → Becken → Kanal", 12, C["anthrazit"], halo=False))
    y += 22
    o.append(f'<line x1="{x0}" y1="{y - 4}" x2="{x0 + 22}" y2="{y - 4}" stroke="{C["ocker"]}" stroke-width="5"/>' + txt(x0 + 30, y, "Gastro-Kante in der Sonne", 12, C["anthrazit"], halo=False))
    # Maßstab
    y += 34
    u0 = x0; u1 = x0 + 50 * PX
    o.append(f'<line x1="{u0}" y1="{y}" x2="{u1:.1f}" y2="{y}" stroke="{C["schwarz"]}" stroke-width="2"/>' + txt(u0, y + 16, "0", 11, halo=False)
             + txt(u1, y + 16, "50 m", 11, anchor="middle", halo=False))
    return "".join(o)


def main():
    buf = io.BytesIO()
    Image.open(BILD).convert("RGB").save(buf, "JPEG", quality=88)
    hint = base64.b64encode(buf.getvalue()).decode()
    body, liste = vorschlaege()
    svg = (f'<svg xmlns="http://www.w3.org/2000/svg" width="{BW + RAND}" height="{BH}" viewBox="0 0 {BW + RAND} {BH}" font-family=\'{FONT}\'>'
           f'<defs><marker id="pf" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="5" markerHeight="5" orient="auto-start-reverse">'
           f'<path d="M0,0L10,5L0,10z" fill="{C["petrol"]}"/></marker></defs>'
           f'<g id="Plan_Nutzerin"><image width="{BW}" height="{BH}" href="data:image/jpeg;base64,{hint}"/>'
           f'<rect width="{BW}" height="{BH}" fill="{C["papier"]}" opacity="0.28"/></g>'
           f'<g id="Pruefung">{pruefstellen()}</g><g id="Vorschlaege">{body}</g><g id="Legende">{legende(liste)}</g></svg>')
    ziel = os.path.join(OUT, "vorschlagsplan.svg")
    open(ziel, "w", encoding="utf-8").write(svg)
    json.dump([dict(nr=a, titel=b, text=c) for a, b, c in liste], open(os.path.join(OUT, "vorschlaege.json"), "w"), ensure_ascii=False, indent=1)
    print(ziel)


if __name__ == "__main__":
    main()
