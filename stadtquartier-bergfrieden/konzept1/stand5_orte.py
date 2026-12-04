"""
Stand 5 (Konzept I, Vectorworks-Plan der Nutzerin) – Vorschläge für zwei Orte, gezeichnet auf ihre Screenshots:
  1 Bahnhofsplatz = Ankunftstrichter vom Lotus-Bahnhof zur Kreuzung Komturstraße. Ihr beiges A.1-Band wird Einkaufsgasse
    (Passage an der A100 mit Arkade), Torhaus markiert den Eingang der Komturstraße, A.2 wird Bahnhofsgarten und führt
    über eine zweite Querung in die grüne Mitte von Q1. Markthalle + Mobilitätshaus rahmt den Platz an der Straße.
  2 Feld 5.1 = Wassergarten mit Terrassenhäusern: drei Zeilen Nord–Süd (Kaltluft), zum Kanal abgetreppt 5 → 4 → 3 G;
    zwischen ihnen Wasserrinnen als Verlängerung der Becken-Arme; Uferplatz an der Straße, Läden zur Ader.
Ausgabe: out5/vorschlag_bahnhof.svg/.png, out5/vorschlag_51.svg/.png, out5/vorschlag_orte.json. Aufruf: python3 stand5_orte.py
"""
import base64, io, json, os, sys, textwrap
import numpy as np
from PIL import Image
from shapely.geometry import Polygon, LineString, Point, box, shape, mapping
from shapely.ops import unary_union

HIER = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HIER, "..", "konzept2"))
from vorschlag_orte import strip, quadrat, baumraster, haus_svg, marke, baum, C, FONT   # noqa: E402  (gleiche Zeichenhilfen wie Konzept II)

OUT = os.path.join(HIER, "out5")
FIT = json.load(open(os.path.join(OUT, "einpassung.json")))
FL = {(f["properties"]["art"], f["properties"]["id"]): shape(f["geometry"]).buffer(0)
      for f in json.load(open(os.path.join(OUT, "flaechen_nutzerin.geojson")))["features"]}

# ---------------------------------------------------------------- 1 Bahnhofsplatz
ROSA_N = unary_union([FL[("sonder", i)].buffer(1.5) for i in (3, 4, 5, 6, 7)]).buffer(-1.5)     # nördlich der Straße bis zu Gleisen/A100
ZONE = Polygon([(-50, 446), (-12, 487), (43, 459), (52, 471), (89, 453), (106, 463), (154, 435), (138, 408), (124, 385), (104, 353),
                (97, 315), (94, 310), (72, 322), (29, 373)])                               # rosa Fläche + ihr beiges A.1-Band dazwischen
A2 = FL[("sonder", 8)]
STIEL = Point(80, 458)                                                                         # Lotus-Stiel landet hier (Annahme)
KREUZUNG = Point(98, 296)                                                                      # Beginn Komturstraße / Ader (gemessen x ≈ 103)


def bahnhof():
    markthalle = strip(ZONE, (-50, 446), (29, 373), 18, 0.12, 0.48)           # an der Straße, rahmt den Platz im Südwesten
    hochpunkt = quadrat((-31, 455), 17, -43)
    passage = quadrat((116, 381), 1, 0)                                         # Platzhalter, unten als Riegel parallel zur A100
    passage = ZONE.intersection(__import__("shapely").affinity.rotate(box(116 - 42, 381 - 6.5, 116 + 42, 381 + 6.5), 64.8, origin=(116, 381)))
    passage = max(getattr(passage, "geoms", [passage]), key=lambda g: g.area)
    torhaus = quadrat((89, 336), 16, -25).intersection(ZONE.buffer(3))
    haeuser = [dict(name="Markthalle + Mobilitätshaus", g=markthalle.difference(hochpunkt.buffer(2)), G=4, eg="Markthalle, Nahversorger, Radstation"),
               dict(name="Hochpunkt", g=hochpunkt.intersection(ZONE), G=12, eg="Hotel/Büro, EG Café"),
               dict(name="Bahnhofspassage", g=passage.difference(torhaus.buffer(3)), G=4, eg="Läden unter Arkade: die Einkaufsgasse beginnt am Bahnhof"),
               dict(name="Torhaus", g=torhaus, G=10, eg="Eingang Komturstraße, EG Café/Drogerie")]
    assert all(not h["g"].is_empty and h["g"].area > 50 for h in haeuser), [(h["name"], round(h["g"].area)) for h in haeuser]
    bebaut = unary_union([h["g"] for h in haeuser])
    platz = ZONE.difference(bebaut.buffer(0.5))
    gasse = LineString([STIEL, (90, 380), (92, 318)]).buffer(8).intersection(ZONE).difference(bebaut.buffer(1))
    quer_se = Polygon([(76, 322), (96, 318), (112, 296), (104, 280), (82, 290)])           # Querung zur Komturstraße
    quer_sw = Polygon([(-14, 410), (2, 402), (4, 356), (-14, 360)])                        # Querung in den Bahnhofsgarten
    garten = A2
    wasser = A2.representative_point().buffer(6)
    weg_q1 = LineString([(-5, 358), (-18, 305), (-22, 262)]).buffer(3)                     # weiter in die grüne Mitte von Q1
    baeume = baumraster(platz.buffer(-6), 14, unary_union([bebaut, gasse.buffer(4), STIEL.buffer(14)])) + baumraster(garten.buffer(-4), 11, wasser.buffer(3))
    return dict(haeuser=haeuser, platz=platz, gasse=gasse, quer=[quer_se, quer_sw], garten=garten, wasser=wasser, weg=weg_q1, baeume=baeume)


# ---------------------------------------------------------------- 2 Feld 5.1
F51 = Polygon([(129, -140), (196, -147), (196, -200), (185, -210), (124, -210), (107, -194)])   # Strichpunktlinie der Nutzerin


def feld51():
    haeuser = []
    for x0 in (120, 146.5, 173):
        for (y1, y0), G in zip(((-146, -166), (-166, -186), (-186, -199)), (5, 4, 3)):
            g = box(x0, y0, x0 + 11, y1).intersection(F51.buffer(-3, join_style=2))
            if g.area > 60:
                eg = "Läden, Café zur Ader" if x0 == 120 else ("Café zum Becken" if G == 3 else "Wohnen, Ateliers")
                haeuser.append(dict(name=f"Terrassenhaus {G} G", g=g, G=G, eg=eg))
    bebaut = unary_union([h["g"] for h in haeuser])
    rinnen = [LineString([(x, -142), (x, -212)]).buffer(2.2) for x in (139.5, 166)]
    garten = F51.difference(bebaut.buffer(1)).difference(box(100, -215, 200, -199))
    uferplatz = F51.intersection(box(100, -215, 200, -199)).difference(bebaut)
    quell = LineString([(100, -175), (118, -178), (139.5, -178)]).buffer(1.6)            # vom Teich der Nutzerin in die Rinnen
    unter = [LineString([(x, -212), (x, -236)]) for x in (139.5, 166)]                    # unter der Straße zu den Becken-Armen
    baeume = [(x, y) for x in (127, 152, 179) for y in (-143,)] + [(112, -200), (192, -205)]
    return dict(haeuser=haeuser, rinnen=rinnen, garten=garten, uferplatz=uferplatz, quell=quell, unter=unter, baeume=baeume)


# ---------------------------------------------------------------- Blatt auf einem Screenshot der Nutzerin
def blatt(datei, bildname, titel, rahmen, zeichne, liste):
    M = np.array(FIT[bildname]["M"])
    im = Image.open(os.path.join(HIER, "stand5", "screens", bildname)).convert("RGB")
    x0, y0, x1, y1 = rahmen
    e = np.array([[x0, y0, 1], [x1, y0, 1], [x0, y1, 1], [x1, y1, 1]]) @ M.T
    a, b = np.maximum(e[:, :2].min(0), 0).astype(int), e[:, :2].max(0).astype(int)
    im = im.crop((a[0], a[1], min(b[0], im.width), min(b[1], im.height)))
    W, H = im.size
    p = lambda x, y: tuple((M @ [x, y, 1])[:2] - a)
    d = lambda g: "".join("M" + " L".join("%.1f,%.1f" % p(x, y) for x, y in q.exterior.coords) + "Z" for q in getattr(g, "geoms", [g]) if not q.is_empty)
    buf = io.BytesIO(); im.save(buf, "JPEG", quality=88)
    LEG = 700
    o = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{W + LEG}" height="HOCH" viewBox="0 0 {W + LEG} HOCH" font-family=\'{FONT}\'>',
         f'<rect width="{W + LEG}" height="HOCH" fill="{C["papier"]}"/>',
         f'<g id="Plan_Nutzerin"><image width="{W}" height="{H}" href="data:image/jpeg;base64,{base64.b64encode(buf.getvalue()).decode()}"/>'
         f'<rect width="{W}" height="{H}" fill="{C["papier"]}" opacity="0.3"/></g><g id="Vorschlag">']
    o += zeichne(p, d)
    x, y = W + 30, 56
    o.append(f'</g><g id="Legende"><text x="{x}" y="{y}" font-size="28" font-weight="500" fill="{C["tit"]}">{titel}</text>')
    y += 26
    for nr, kopf, satz in liste:
        y += 34
        o.append(f'<circle cx="{x + 12}" cy="{y - 6}" r="13" fill="{C["tit"]}"/><text x="{x + 12}" y="{y}" font-size="15" font-weight="bold" '
                 f'fill="#fff" text-anchor="middle">{nr}</text><text x="{x + 34}" y="{y}" font-size="18" font-weight="bold" fill="{C["schwarz"]}">{kopf}</text>')
        for z in textwrap.wrap(satz, 66):
            y += 22
            o.append(f'<text x="{x + 34}" y="{y}" font-size="15" fill="{C["anthrazit"]}">{z}</text>')
    o.append("</g></svg>")
    svg = "".join(o).replace("HOCH", str(int(max(H, y + 40))))
    open(os.path.join(OUT, datei), "w", encoding="utf-8").write(svg)
    print(os.path.join(OUT, datei))


def pfeil(p, a, z):
    u0, v0 = p(*a); u1, v1 = p(*z)
    return f'<line x1="{u0:.1f}" y1="{v0:.1f}" x2="{u1:.1f}" y2="{v1:.1f}" stroke="{C["altrosa"]}" stroke-width="7" stroke-linecap="round" marker-end="url(#pf)"/>'


PF = f'<defs><marker id="pf" viewBox="0 0 10 10" refX="7" refY="5" markerWidth="4" markerHeight="4" orient="auto"><path d="M0,0L10,5L0,10z" fill="{C["altrosa"]}"/></marker></defs>'


def main():
    B, F = bahnhof(), feld51()

    def zeichne_b(p, d):
        o = [PF, f'<path d="{d(B["platz"])}" fill="{C["sand"]}" stroke="{C["tit"]}" stroke-width="2.5"/>',
             f'<path d="{d(B["gasse"])}" fill="#EFE3CF" stroke="{C["tit"]}" stroke-width="2" stroke-dasharray="10 6"/>',
             f'<path d="{d(B["garten"])}" fill="{C["salbeihell"]}" stroke="#6A7340" stroke-width="2.5"/>',
             f'<path d="{d(B["weg"])}" fill="#FBEDE8" stroke="{C["altrosa"]}" stroke-width="2"/>',
             f'<path d="{d(B["wasser"])}" fill="{C["aquahell"]}" stroke="{C["petrol"]}" stroke-width="2"/>']
        o += [f'<path d="{d(q)}" fill="{C["sand"]}" stroke="{C["tit"]}" stroke-width="2.5" stroke-dasharray="10 6"/>' for q in B["quer"]]
        o += [baum(p, x, y, 3.0) for x, y in B["baeume"]]
        o += [haus_svg(p, d, h) for h in B["haeuser"]]
        o += [pfeil(p, (82, 450), (96, 300)), pfeil(p, (10, 425), (-4, 368)), pfeil(p, (-8, 345), (-20, 280))]
        o += [marke(p, -26, 408, 1), marke(p, -46, 470, 2), marke(p, 148, 400, 3), marke(p, 118, 330, 4), marke(p, 45, 440, 5),
              marke(p, 118, 288, 6), marke(p, -50, 330, 7)]
        return o

    blatt("vorschlag_bahnhof.svg", "IMG_7960.png", "Bahnhofsplatz: vom Lotus in die Stadt", (-125, 270, 175, 545), zeichne_b, [
        ("1", "Markthalle + Mobilitätshaus (4 G)", "An der Straße: EG Markthalle und Nahversorger, Radstation; darüber Wohnen. Rahmt den Platz im Südwesten."),
        ("2", "Hochpunkt (12 G)", "An der Westspitze: Hotel/Büro, Adresse am Bahnhof, EG Café."),
        ("3", "Bahnhofspassage (4 G) an der A100", "Arkade nach Westen: dein beiges A.1-Band wird zur Einkaufsgasse vom Bahnhof bis zur Komturstraße. Schützt den Platz vor Lärm."),
        ("4", "Torhaus (10 G)", "Markiert den Eingang der Komturstraße – hier beginnt die Einkaufsstraße an der Ader."),
        ("5", "Platz mit Baumdach", "Von deinem Lotus-Stiel öffnet sich der Platz wie ein Trichter; lockeres Baumdach (14-m-Raster), Sitzkanten, Fahrräder an der Markthalle."),
        ("6", "Querung Komturstraße", "Erhöhte Querung (Tempo 20) im Platzbelag: ohne Bruch in die Einkaufsstraße."),
        ("7", "Bahnhofsgarten A.2", "Deine grüne Fläche bleibt Garten, mit Wasserspiel; zweite Querung von Platz zu Garten, Weg weiter in die grüne Mitte von Q1.")])

    def zeichne_f(p, d):
        o = [PF, f'<path d="{d(F["garten"])}" fill="{C["salbeihell"]}" stroke="#6A7340" stroke-width="2.5"/>',
             f'<path d="{d(F["uferplatz"])}" fill="{C["sand"]}" stroke="{C["tit"]}" stroke-width="2.5"/>']
        o += [f'<path d="{d(r)}" fill="{C["aqua"]}" stroke="{C["petrol"]}" stroke-width="2"/>' for r in F["rinnen"]]
        o.append(f'<path d="{d(F["quell"])}" fill="{C["aqua"]}" stroke="{C["petrol"]}" stroke-width="2"/>')
        for l in F["unter"]:
            (ax, ay), (bx, by) = l.coords
            u0, v0 = p(ax, ay); u1, v1 = p(bx, by)
            o.append(f'<line x1="{u0:.1f}" y1="{v0:.1f}" x2="{u1:.1f}" y2="{v1:.1f}" stroke="{C["petrol"]}" stroke-width="4" stroke-dasharray="8 6"/>')
        o += [baum(p, x, y, 3.4) for x, y in F["baeume"]]
        o += [haus_svg(p, d, h) for h in F["haeuser"]]
        o += [pfeil(p, (160, -120), (160, -140))]
        o += [marke(p, 112, -160, 1), marke(p, 139.5, -138, 2), marke(p, 150, -204, 3), marke(p, 98, -178, 4), marke(p, 175, -226, 5), marke(p, 175, -128, 6)]
        return o

    blatt("vorschlag_51.svg", "IMG_7962.png", "Feld 5.1: Wassergarten mit Terrassenhäusern", (60, -250, 215, -100), zeichne_f, [
        ("1", "Drei Terrassenhäuser Nord–Süd", "Zum Kanal abgetreppt: 5 → 4 → 3 G, Dachterrassen mit Blick aufs Wasser. Nord–Süd, damit die Kaltluft zum Kanal frei strömt."),
        ("2", "Wasserrinnen = Arme des Beckens", "Zwei offene Rinnen zwischen den Häusern sammeln Regen von Dächern und Erholungsachse. Sie sind die Verlängerung der Arme deines Fingerbeckens."),
        ("3", "Uferplatz an der Straße", "Kleiner Platz vor den niedrigen Köpfen: Café-Terrassen zum Becken, Querung zum Steg."),
        ("4", "Dein Teich als Quelle", "Eine Rinne verbindet deinen Teich an der Ader mit den Wassergärten."),
        ("5", "Unter der Straße zum Becken", "Durchlass unter der Straße: das Wasser fließt sichtbar bis in die Arme von 5.2."),
        ("6", "Garten zur Erholungsachse", "Nordseite bleibt grün: Gemeinschaftsgärten und Spiel, Übergang zur Erholungsachse."),
        ("–", "Läden zur Ader", "Das westliche Haus hat Läden und Café im EG: die Komturstraße endet am Wasser.")])

    ser = lambda hs: [dict(name=h["name"], G=h["G"], eg=h["eg"], geo=mapping(h["g"])) for h in hs]
    json.dump(dict(bahnhof=dict(haeuser=ser(B["haeuser"]), platz=mapping(B["platz"])), feld51=dict(haeuser=ser(F["haeuser"]))),
              open(os.path.join(OUT, "vorschlag_orte.json"), "w"))
    for k, v in (("Bahnhof", B), ("5.1", F)):
        bgf = sum(h["g"].area * h["G"] for h in v["haeuser"])
        print(k, len(v["haeuser"]), "Körper, BGF", round(bgf), "m²")


if __name__ == "__main__":
    main()
