"""
Stand 6 – 3D-Szene + Rhino-Datei aus dem überarbeiteten Plan der Nutzerin (out6/plan6.json, out6/pruefung6.json).
  Q1 Höfe: EG 5,0 m Gewerbe auf voller Tiefe, Obergeschosse 3 m vom Hof zurück (Regel T1); sonst EG 4,2 m, OG 3,1 m.
  Station: Kreisel-Deck über den Gleisen (Ring, 6,5–7,5 m) + Bahnsteigdach (4,0–4,6 m).
  Boden/Wasser/Bäume aus ihren Planflächen, Bestand mit Höhen aus Konzept I.
Bausteine aus konzept2/modell_hoefe.py (Dreiecke, 3DM-Export) und konzept2/blender_hoefe.py (Blender, gleicher Stil).
Ausgabe: out6/szene6.json, out6/konzept1_stand6.3dm. Danach:
  python3 ../konzept2/blender_hoefe.py --szene out6/szene6.json --ziel out6/konzept1_stand6 --mitte 40,150 --breite 1000 --render
Aufruf: python3 stand6_modell.py   (nach stand6_einlesen.py und stand6_pruefung.py)
"""
import json, os, sys
import numpy as np
from shapely.geometry import Polygon, Point, box
from shapely.ops import unary_union

HIER = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HIER, "..", "konzept2"))
import modell_hoefe as MH                                                     # noqa: E402

OUT = os.path.join(HIER, "out6")
D = json.load(open(os.path.join(OUT, "plan6.json")))
PR = json.load(open(os.path.join(OUT, "pruefung6.json")))
GQ = {h["id"]: (h["q"], h["G"]) for h in PR["haeuser"]}
EG_GEWERBE, EG, OG, RUECKSPRUNG = 5.0, 4.2, 3.1, 3.0
QNAME = {"A": "Bahnhof", "N": "Nordost", "1": "Q1_Hoefe", "2": "Q2_Park", "3": "Q3_Wald", "4": "Q4_Gartenstadt", "5": "Q5_Wassergarten"}


def welt(x, y):
    Mi = np.linalg.inv(np.array(D["einpassung"]["M"]))
    return tuple((Mi @ [x, y, 1])[:2])


def koerper():
    hs = {h["id"]: Polygon(h["ring"]).buffer(0) for h in D["haeuser"] if h["id"] in GQ}
    q1 = [g for i, g in hs.items() if GQ[i][0] == "1"]
    bloecke = unary_union([g.buffer(12) for g in q1])                         # ein Block = Häuser, die bis 24 m zusammenstehen
    hof = []
    for b in getattr(bloecke, "geoms", [bloecke]):
        teil = [g for g in q1 if b.contains(g.representative_point())]
        hof.append(unary_union(teil).convex_hull.difference(unary_union(teil).buffer(0.5)))
    hof = unary_union(hof)
    out = []
    for i, g in hs.items():
        q, G = GQ[i]
        ring = list(g.exterior.coords)
        if q == "1":
            out.append(dict(ring=ring, z0=0, z1=EG_GEWERBE, ebene="EG_Gewerbe", name=f"Q1 Gewerbe EG", typ=q, G=G))
            oben = [t for t in MH.TEILE(g.difference(hof.buffer(RUECKSPRUNG, join_style=2))) if not t.buffer(-2.5).is_empty]
            for t in oben:
                out.append(dict(ring=list(t.exterior.coords), z0=EG_GEWERBE, z1=EG_GEWERBE + (G - 1) * OG, ebene="OG_" + QNAME[q], name=f"Q1 {G} G", typ=q, G=G))
        else:
            out.append(dict(ring=ring, z0=0, z1=EG + (G - 1) * OG, ebene="Bebauung_" + QNAME[q], name=f"{QNAME[q]} {G} G", typ=q, G=G))
    # Station: Kreisel als Ring-Deck über den Gleisen, Bahnsteigdach
    st = sorted((Polygon(r).buffer(0) for r in D["station"]), key=lambda g: -g.minimum_rotated_rectangle.area / max(g.area, 1))
    kreisel = max(st, key=lambda g: g.length / max(g.area, 1) ** 0.5)
    for g in st:
        if g is kreisel:
            mitte = welt(1637, 1990)                                          # Mitte des Kreisels im PDF (pt), Loch ca. 50 m
            deck = g.difference(Point(mitte).buffer(25))
            halb = [deck.intersection(box(mitte[0] - 500, mitte[1] - 500, mitte[0], mitte[1] + 500)),
                    deck.intersection(box(mitte[0], mitte[1] - 500, mitte[0] + 500, mitte[1] + 500))]   # Ring in zwei Hälften: Prisma kennt keine Löcher
            for t in [t for h in halb for t in MH.TEILE(h)]:
                out.append(dict(ring=list(t.exterior.coords), z0=6.5, z1=7.5, ebene="Station", name="Kreisel-Deck"))
        else:
            out.append(dict(ring=list(g.exterior.coords), z0=4.0, z1=4.6, ebene="Station", name="Bahnsteigdach"))
    return out


def kontext():
    S = json.load(open(os.path.join(HIER, "3d", "szene_k3.json")))
    neu = unary_union([Polygon(h["ring"]).buffer(0) for h in D["haeuser"]] + [Polygon(r).buffer(0) for r in D["station"]]).buffer(2)
    return [k for k in S["kontext"] if not Polygon(k["ring"]).buffer(0).intersects(neu)]


def flaechen():
    out = []
    for rang, b in enumerate(sorted(D["boden"], key=lambda b: b["ordnung"])):
        g = Polygon(b["ring"]).buffer(0)
        for t in MH.TEILE(g):
            if t.area > 2:
                v, f = MH.dreiecke(t)
                out.append(dict(v=v, f=f, z=0.01 + rang * 0.0008 + (0.02 if b["wasser"] else 0), farbe=[int(c * 255) for c in b["farbe"]],
                                ebene="Wasser" if b["wasser"] else "Boden"))
    return out


def main():
    ks, kon, fl = koerper(), kontext(), flaechen()
    assert all(k["z1"] > k["z0"] for k in ks)
    bgf = {}
    for k in ks:
        if k.get("typ"):
            n = 1 if k["ebene"] == "EG_Gewerbe" else k["G"] - 1 if k["ebene"].startswith("OG_") else k["G"]
            bgf[QNAME[k["typ"]]] = bgf.get(QNAME[k["typ"]], 0) + round(Polygon(k["ring"]).area * n)
    print("Körper", len(ks), "Kontext", len(kon), "Flächen", len(fl), "Bäume", len(D["baeume"]), "BGF", bgf, "Summe", sum(bgf.values()))
    json.dump(dict(koerper=ks, kontext=kon, flaechen=fl, baeume=D["baeume"], bgf=bgf), open(os.path.join(OUT, "szene6.json"), "w"))
    MH.rhino(ks, kon, fl, baeume=D["baeume"], ziel=os.path.join(OUT, "konzept1_stand6.3dm"))


if __name__ == "__main__":
    main()
