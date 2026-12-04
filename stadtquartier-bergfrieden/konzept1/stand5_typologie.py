"""
Stand 5 – Typologien für die Felder am Quartiersplatz (2.1 groß links, 2.2 klein oben), entlang des Morphs
„vom großen Gewerbe zum kleinteiligen Wald“: Q1 Gewerbehof → 2.2 Sockel + Köpfe → 2.1 Werkstatt-Kamm → Q3 Waldhäuser.
Alternativen für 2.1: Hofgruppen, Tischhäuser (auf Stützen, Park fließt darunter).
Feldgrenzen = Strichpunktlinien der Nutzerin (aus IMG_7958 abgelesen, lokale Koordinaten).
Ausgabe: out5/typologie_q2.svg/.json (Plan auf ihrem Detailbild), out5/pikto/pikto_M_morph.svg + out5/pikto_ai/M/.
Aufruf: python3 stand5_typologie.py
"""
import base64, io, itertools, json, os
import numpy as np
from PIL import Image
from shapely.geometry import Polygon, box, shape, Point
from shapely.ops import unary_union
from piktos3 import C, FONT, T, text
import piktos3c as P3c
import piktos4 as P4

HIER = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HIER, "out5")
import piktos3 as P3
P3.OUT = P4.OUT = os.path.join(OUT, "pikto")
P4.OUT_AI = os.path.join(OUT, "pikto_ai")
hoehe = lambda g: 4.2 + (g - 1) * 3.1

F21 = Polygon([(-153, 80), (-80, 65), (-64, 50), (-66, 17), (-136, -40), (-163, -42), (-190, -27), (-178, 55)])
F22 = Polygon([(-15, 50), (59, 53), (59, 7), (-16, 20)])          # Ostkante auf 59: Kaltluftschneise an der Ader bleibt frei
IN21, IN22 = F21.buffer(-3, join_style=2), F22.buffer(-2, join_style=2)


def teil(g, feld):
    g = g.intersection(feld)
    return max(getattr(g, "geoms", [g]), key=lambda x: x.area)


def haus(g, G, nutzung="Wohnen", eg="Wohnen", stuetzen=False):
    return dict(g=g, G=G, nutzung=nutzung, eg=eg, stuetzen=stuetzen)


# ---------------------------------------------------------------- Variante A
def platzkante():
    """2.2 Sockel + Köpfe: Markthallen-Sockel über das ganze Feld, Dachgarten nach Süden, drei Köpfe zur Komturstraße hin höher."""
    sockel = haus(IN22, 1, "Markthalle, Saal", "Markthalle, Saal")
    koepfe = [haus(teil(box(x0, 25, x0 + 13, 49), IN22), G, "Wohnen über Sockel", "Sockel") for x0, G in ((-12, 4), (16, 5), (44, 6))]
    return [sockel] + koepfe


def kamm():
    """2.1 Werkstatt-Kamm: drei T-Häuser. Kopf im Norden 6 G (Q1-Maß), Stiel nach Süden 5 → 4 G mit Werkstatt im EG,
    am Ende ein Punkthaus 3 G (Wald-Maß). Zwischen den Stielen 25 m Gartengasse. Im dritten Stiel die Kita (EG) zum Teich;
    das braune Objekt der Nutzerin (Kiosk) bleibt frei."""
    hs = []
    for xm, kopf_g, punkt_y in ((-164, 6, -26), (-126, 6, -20)):
        hs.append(haus(teil(box(xm - 11, 46, xm + 11, 74), IN21), kopf_g, "Wohnen", "Werkstätten"))
        for y1, y0, G in ((46, 26, 5), (26, 4, 4)):
            hs.append(haus(teil(box(xm - 6.5, y0, xm + 6.5, y1), IN21), G, "Maisonetten", "Werkstatt / Atelier"))
        punkt = box(xm - 6, punkt_y, xm + 6, punkt_y + 12)
        if IN21.contains(punkt):
            hs.append(haus(punkt, 3, "Wohnen", "Wohnen"))
    # dritter Zinken kürzer, weil das Feld nach Südosten schmaler wird
    hs.append(haus(teil(box(-100, 46, -80, 72), IN21), 5, "Wohnen", "Werkstätten"))
    hs.append(haus(teil(box(-96.5, 24, -83.5, 46), IN21), 4, "Wohnen", "Kita + Familienzentrum"))
    return hs


# ---------------------------------------------------------------- Alternativen für 2.1
def hofgruppen():
    """Hofgruppen: je vier Häuser um einen Gemeinschaftsgarten, Ecken offen – der Q1-Hof in klein."""
    hs = []
    for cx, cy, G in ((-162, 46, 4), (-110, 44, 4), (-162, -8, 4), (-108, -12, 3)):
        for dx, dy in ((-13, 13), (13, 13), (-13, -13), (13, -13)):
            g = box(cx + dx - 7, cy + dy - 7, cx + dx + 7, cy + dy + 7)
            if IN21.contains(g):
                hs.append(haus(g, G))
    return hs


def tischhaeuser():
    """Tischhäuser: Punkthäuser auf Stützen, EG offen – Park, Wege und Regenmulden laufen unter den Häusern durch."""
    hs = []
    for cx, cy, G in ((-166, 56, 6), (-128, 56, 6), (-90, 46, 5), (-168, 18, 5), (-130, 18, 5), (-150, -18, 4), (-110, 2, 4)):
        g = box(cx - 10, cy - 10, cx + 10, cy + 10)
        if IN21.contains(g):
            hs.append(haus(g, G, "Wohnen", "offen", stuetzen=True))
    return hs


# ---------------------------------------------------------------- Kennwerte und Abstände
def kennwerte(hs):
    bgf = sum(h["g"].area * (h["G"] - (1 if h["stuetzen"] else 0)) for h in hs)
    nicht_wohnen = sum(h["g"].area for h in hs if h["eg"] not in ("Wohnen", "offen", "Sockel"))
    nicht_wohnen += sum(h["g"].area * (h["G"] - 1) for h in hs if h["nutzung"].startswith("Kita"))
    knapp = []
    for a, b in itertools.combinations(hs, 2):
        d = a["g"].distance(b["g"])
        soll = max(3, 0.4 * hoehe(a["G"])) + max(3, 0.4 * hoehe(b["G"]))
        if 0.5 < d < soll:
            knapp.append((round(d, 1), round(soll, 1)))
    return dict(haeuser=len(hs), bgf=round(bgf), nicht_wohnen=round(nicht_wohnen), we=round((bgf - nicht_wohnen) / 88), knapp=knapp)


assert len(kennwerte([haus(box(0, 0, 10, 10), 4), haus(box(20, 0, 30, 10), 4)])["knapp"]) == 1   # 4 G: 10 m < 2 × 5,4 m
VAR = {"A": platzkante() + kamm(), "B": platzkante() + hofgruppen(), "C": platzkante() + tischhaeuser()}


# ---------------------------------------------------------------- Plan auf dem Detailbild der Nutzerin
def plan(hs, datei, titel, zeilen):
    M = np.array(json.load(open(os.path.join(OUT, "einpassung.json")))["IMG_7958.png"]["M"])
    im = Image.open(os.path.join(HIER, "stand5", "screens", "IMG_7958.png")).convert("RGB")
    e = np.array([[-205, -60, 1], [70, -60, 1], [-205, 95, 1], [70, 95, 1]]) @ M.T
    x0, y0 = np.maximum(e[:, :2].min(0), 0).astype(int); x1, y1 = e[:, :2].max(0).astype(int)
    im = im.crop((x0, y0, min(x1, im.width), min(y1, im.height)))
    W, H = im.size
    LEG = 600
    p = lambda x, y: tuple((M @ [x, y, 1])[:2] - [x0, y0])
    d = lambda g: "M" + " L".join(f"{u:.1f},{v:.1f}" for u, v in (p(x, y) for x, y in g.exterior.coords)) + "Z"
    buf = io.BytesIO(); im.save(buf, "JPEG", quality=88)
    o = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{W + LEG}" height="{max(H, 640)}" viewBox="0 0 {W + LEG} {max(H, 640)}" font-family=\'{FONT}\'>',
         f'<rect width="{W + LEG}" height="{max(H, 640)}" fill="{C["papier"]}"/>',
         f'<g id="Plan_Nutzerin"><image width="{W}" height="{H}" href="data:image/jpeg;base64,{base64.b64encode(buf.getvalue()).decode()}"/>',
         f'<path d="{d(F21)}{d(F22)}" fill="{C["papier"]}" fill-opacity="0.8"/></g><g id="Typologien">']
    farbe = {1: C["sandhell"], 2: C["salbeihell"], 3: C["salbei"], 4: C["rosasehrhell"], 5: C["rosahell"], 6: C["altrosa"]}
    for h in sorted(hs, key=lambda h: h["G"]):
        dash = ' stroke-dasharray="6 4"' if h["stuetzen"] else ""
        o.append(f'<path d="{d(h["g"])}" fill="{farbe[h["G"]]}" stroke="{C["schwarz"]}" stroke-width="2"{dash}/>')
        c = h["g"].representative_point()
        u, v = p(c.x, c.y)
        o.append(f'<text x="{u:.1f}" y="{v + 7:.1f}" font-size="19" font-weight="bold" text-anchor="middle" fill="{C["schwarz"]}">{h["G"]}</text>')
    o.append(f'<path d="{d(F21)}{d(F22)}" fill="none" stroke="{C["altrosadunkel"]}" stroke-width="2" stroke-dasharray="10 5"/></g>')
    x, y = W + 28, 50
    o.append(f'<g id="Legende"><text x="{x}" y="{y}" font-size="25" font-weight="500" fill="{C["altrosadunkel"]}">{titel}</text>')
    for z in zeilen:
        y += 26 if not z.startswith("·") else 22
        o.append(f'<text x="{x}" y="{y}" font-size="{15 if not z.startswith("·") else 14}" fill="{C["anthrazit"]}">{z}</text>')
    y += 34
    for G in (1, 2, 3, 4, 5, 6):
        o.append(f'<rect x="{x + (G - 1) * 52}" y="{y - 18}" width="44" height="26" fill="{farbe[G]}" stroke="{C["schwarz"]}"/>'
                 f'<text x="{x + (G - 1) * 52 + 22}" y="{y}" font-size="15" font-weight="bold" text-anchor="middle">{G}</text>')
    o.append(f'<text x="{x}" y="{y + 30}" font-size="13" fill="{C["anthrazit"]}">Geschosse · gestrichelt = auf Stützen, EG offen · Sockel = 1</text></g></svg>')
    open(os.path.join(OUT, datei), "w", encoding="utf-8").write("".join(o))


# ---------------------------------------------------------------- Axonometrien (Reihe M: vom Gewerbe zum Wald)
def axo(hs, feld, baeume=0, boden=C["salbeihell"], seed=1):
    ax = P3c.Axo(feld.centroid, -28)
    umfeld = feld.buffer(10, join_style=2)
    ax.einpassen([(x, y, 0) for x, y in umfeld.exterior.coords] + [(x, y, hoehe(h["G"])) for h in hs for x, y in h["g"].exterior.coords])
    o = [ax.flaeche(umfeld, fill=C["papier"]), ax.flaeche(feld, fill=boden), ax.flaeche(feld, stroke=C["schwarz"], sw=0.8, dash="5 4")]
    geb = unary_union([h["g"] for h in hs])
    o.append(ax.flaeche(unary_union([P3c.schatten(h["g"], hoehe(h["G"])) for h in hs]).intersection(umfeld).difference(geb), fill=C["anthrazit"], op=0.2))
    obj = []
    for h in hs:
        z0 = 4.2 if h["stuetzen"] else 0.0
        c = h["g"].centroid
        s = ""
        if h["stuetzen"]:
            for x, y in list(h["g"].buffer(-1.5, join_style=2).exterior.coords)[:-1]:
                s += P3.linie([ax.p(x, y, 0), ax.p(x, y, 4.2)], C["schwarz"], 1)
        dach = C["salbeihell"] if h["G"] == 1 else C["weiss"]
        obj.append((-ax.tiefe(c.x, c.y), s + P3c.koerper(ax, h["g"], z0, hoehe(h["G"]), dach)))
    if baeume:
        for q in P3c.baeume_in(feld.buffer(-2), baeume, seed, geb.buffer(3)):
            obj.append((-ax.tiefe(q.x, q.y) + 0.01, P3c.baum_axo(ax, q.x, q.y, 2.6)))
    for _, s in sorted(obj, key=lambda t: t[0]):
        o.append(s)
    return "".join(o)


def nutzerin(feldname, quelle_G):
    """Häuser der Nutzerin in einem Feld mit ihren Geschossen (aus out5/pruefung.json)."""
    P = json.load(open(os.path.join(OUT, "pruefung.json")))["pruefung"]["haeuser"]
    G = {h["id"]: h["G"] for h in P}
    return [haus(shape(f["geometry"]), G.get(f["properties"]["id"], quelle_G)) for f in json.load(open(os.path.join(OUT, "haeuser_nutzerin.geojson")))["features"]
            if f["properties"]["id"] in {h["id"] for h in P if h["feld"] == feldname}]


def main():
    K = {k: kennwerte(v) for k, v in VAR.items()}
    ist = json.load(open(os.path.join(OUT, "pruefung.json")))["pruefung"]["dichte"]["2"]
    print("heute Q2:", ist["haeuser"], "Häuser, BGF", ist["bgf"], "WE", ist["we"])
    for k, v in K.items():
        print(k, v)
    json.dump(dict(felder=dict(F21=round(F21.area), F22=round(F22.area)), heute=dict(bgf=ist["bgf"], we=ist["we"]), varianten=K),
              open(os.path.join(OUT, "typologie_q2.json"), "w"), indent=1, ensure_ascii=False)
    a = K["A"]
    plan(VAR["A"], "typologie_q2.svg", "Vom Gewerbe zum Wald: 2.2 und 2.1", [
        "2.2 Sockel + Köpfe: Markthallen-Sockel, Dachgarten nach Süden,",
        "drei Köpfe zur Komturstraße hin höher (4 · 5 · 6 G).",
        "2.1 Werkstatt-Kamm: T-Häuser. Kopf im Norden 6 G wie Q1,",
        "Stiel nach Süden 5 → 4 G mit Werkstatt im EG, am Ende ein Punkthaus 3 G.",
        "Gassen 25 m = öffentliche Gärten zum Park. Kita im Ost-Stiel, Kiosk bleibt.",
        f"· Variante A: {a['haeuser']} Baukörper, BGF ca. {a['bgf']:,} m², ca. {a['we']} WE".replace(",", "."),
        f"· davon ca. {a['nicht_wohnen']:,} m² Werkstatt, Markt, Kita".replace(",", "."),
        f"· heute in Q2: BGF ca. {ist['bgf']:,} m², ca. {ist['we']} WE".replace(",", "."),
        "· Stiele Nord–Süd: Kaltluft frei, Gärten mit Ost-/Westsonne"])
    q1 = [h for h in nutzerin("1.4", 6)]
    f14 = unary_union([h["g"] for h in q1]).convex_hull.buffer(4)
    q3 = nutzerin("3.2", 3)
    f32 = unary_union([h["g"] for h in q3]).convex_hull.buffer(6)
    print(P4.serie("pikto_M_morph.svg", "Vom Gewerbe zum Wald", "Die Körnung wird von Feld zu Feld feiner – Typologien für den Quartiersplatz", [
        ("M1 Gewerbehof Q1", "Große Höfe, 16–18 m tief, 6 Geschosse.", axo(q1, f14, boden=C["grau05"])),
        ("M2 Sockel + Köpfe 2.2", "Markthalle als Sockel, drei Köpfe darauf.", axo(platzkante(), F22.buffer(4, join_style=2), boden=C["sandhell"])),
        ("M3 Werkstatt-Kamm 2.1", "T-Häuser treppen nach Süden ab: 6 → 3 G.", axo(kamm(), F21, 13, seed=3)),
        ("M4 Waldhäuser Q3", "Kleine Häuser zwischen Bäumen, 3–4 G.", axo(q3, f32, 7.5, seed=5)),
        ("M5 Alternative: Hofgruppen", "Vier kleine Häuser um einen Garten.", axo(hofgruppen(), F21, 15, seed=7)),
        ("M6 Alternative: Tischhäuser", "Häuser auf Stützen, der Park läuft darunter.", axo(tischhaeuser(), F21, 12, seed=9))], "M"))


if __name__ == "__main__":
    main()
