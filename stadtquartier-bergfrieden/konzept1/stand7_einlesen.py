"""
Stand 7 – Plan „Grüne Adern“ 1:1000 (Vectorworks-PDF, Vektor) einlesen und einpassen. Muster: stand6_einlesen.py.
  Neubauten = weiße Flächen mit schwarzer Kontur 0,72 pt; Geschosse = römische Ziffern (Text) im Haus
  Boden     = alle übrigen Füllflächen mit Farbe, Bäume = helle Kronenkreise, Wasser = Aqua-Flächen, Beschriftungen = Text
Ausgabe: out7/plan7.json. Aufruf: python3 stand7_einlesen.py
"""
import json, os
import numpy as np, cv2
import pymupdf as fitz
from shapely.geometry import Polygon, Point, box, MultiPoint
from shapely.ops import voronoi_diagram
from shapely.ops import unary_union
from stand5_einlesen import einpassen_maske
from stand6_einlesen import flaeche, kurz, F, WEISS, BESTAND, KRONE

HIER = os.path.dirname(os.path.abspath(__file__))
PDF = os.path.join(HIER, "stand7", "pdf", "plan_1000_lang.pdf")
OUT = os.path.join(HIER, "out7")
WASSER = {(0.81, 0.9, 0.9), (0.77, 0.87, 0.88), (0.78, 0.9, 0.89), (0.67, 0.83, 0.88)}
GEBIET_PT = (40, 600, 1940, 3660)                        # Kartenrahmen auf der PDF-Seite (pt)
ROEM = {"III": 3, "IV": 4, "V": 5, "VI": 6, "VII": 7}


def main():
    os.makedirs(OUT, exist_ok=True)
    seite = fitz.open(PDF)[0]
    dr = seite.get_drawings()
    x0, y0, x1, y1 = GEBIET_PT
    gebiet = box(x0, y0, x1, y1)
    fills = []
    for i, d in enumerate(dr):
        if d.get("fill") and d["type"] in ("f", "fs"):
            g = flaeche(d)
            if g is not None and g.area > 0.5 and g.intersects(gebiet):
                fills.append(dict(i=i, farbe=F(d["fill"]), kontur=d["type"] == "fs", g=g, strich=F(d.get("color"))))
    k = 1.0
    maske = np.zeros((int((y1 - y0) * k), int((x1 - x0) * k)), np.uint8)
    for f in fills:
        if f["farbe"] == BESTAND and f["kontur"]:
            cv2.fillPoly(maske, [np.array([((x - x0) * k, (y - y0) * k) for x, y in f["g"].exterior.coords]).round().astype(np.int32)], 1)
    M_px, cc = einpassen_maske(maske, drehung=0.0, massstaebe=np.arange(2.5, 3.2, 0.02))
    M = np.array([[1 / k, 0, x0], [0, 1 / k, y0], [0, 0, 1]]) @ M_px          # Welt -> PDF-pt
    Mi = np.linalg.inv(M)
    wp = lambda x, y: tuple((Mi @ [x, y, 1])[:2])
    welt = lambda g: Polygon([wp(x, y) for x, y in g.exterior.coords]).buffer(0)
    s = float(np.hypot(*M[0, :2]))
    print(f"Einpassung: {s:.3f} pt/m (≈ 1:{1000 / (s * 0.3528):.0f}), ECC {cc:.3f}")
    # ---- Neubauten + Geschosse aus den römischen Ziffern
    woerter = seite.get_text("words")
    ziffern = [(Point(wp((w[0] + w[2]) / 2, (w[1] + w[3]) / 2)), ROEM[w[4]]) for w in woerter if w[4] in ROEM]
    zpt = [Point((w[0] + w[2]) / 2, (w[1] + w[3]) / 2) for w in woerter if w[4] in ROEM]
    for f in fills:                                       # Haus = weiße Fläche mit Ziffer oder dunkelgrauer Kontur
        f["haus"] = f["farbe"] == WEISS and 200 < f["g"].area < 30000 and (f["strich"] == (0.21, 0.22, 0.23) or any(f["g"].contains(p) for p in zpt))
    hu = unary_union([f["g"] for f in fills if f["haus"]])
    haeuser = []
    for g in getattr(hu, "geoms", [hu]):
        w = welt(Polygon(g.exterior))
        if w.area < 40 or kurz(w) < 5:
            continue
        drin = [(p, G) for p, G in ziffern if w.buffer(1).contains(p)]
        if len(drin) <= 1:
            haeuser.append((w, drin[0][1] if drin else min(ziffern, key=lambda z: z[0].distance(w))[1], len(drin)))
            continue
        # mehrere Ziffern = Haus mit Höhenstufen: Teil je Ziffer (nächste Ziffer, Voronoi)
        zellen = voronoi_diagram(MultiPoint([p for p, _ in drin]), envelope=w.buffer(50))
        for z in zellen.geoms:
            G = next(G for p, G in drin if z.contains(p))
            for t in getattr(w.intersection(z), "geoms", [w.intersection(z)]):
                if t.geom_type == "Polygon" and t.area > 20:
                    haeuser.append((t, G, 1))
    frei = [G for p, G in ziffern if not any(h.buffer(1).contains(p) for h, _, _ in haeuser)]
    labels = []
    for b in seite.get_text("blocks"):
        t = " ".join(b[4].split())
        if len(t) > 3 and not set(t) <= set("IVX ") and "VECTORWORKS" not in t and gebiet.contains(Point(b[0], b[1])):
            labels.append(dict(text=t, xy=[round(c, 1) for c in wp((b[0] + b[2]) / 2, (b[1] + b[3]) / 2)]))
    # ---- Boden, Wasser, Bäume
    ring = lambda g: [[round(x, 2), round(y, 2)] for x, y in g.exterior.coords]
    boden, baeume = [], []
    for f in fills:
        if f["farbe"] == BESTAND or f["haus"] or f["farbe"] == WEISS and f["g"].area < 20:
            continue
        w = welt(f["g"])
        if f["farbe"] == WEISS and w.area > 20000:                             # weiße Grundfläche unter dem ganzen Quartier
            continue
        if f["farbe"] == KRONE and f["g"].area < 800 and w.area < 200:
            baeume.append([round(w.centroid.x, 2), round(w.centroid.y, 2), round((w.area / 3.1416) ** 0.5, 2)])
        elif f["farbe"] != (0.56, 0.62, 0.33) or f["g"].area > 800:            # dunkle Kreise = Baumschatten
            boden.append(dict(farbe=f["farbe"], ring=[[round(x, 2), round(y, 2)] for x, y in w.exterior.coords], ordnung=f["i"],
                              wasser=f["farbe"] in WASSER))
    ring = lambda g: [[round(x, 2), round(y, 2)] for x, y in g.exterior.coords]
    hs = sorted(haeuser, key=lambda h: (-round(h[0].centroid.y, -1), h[0].centroid.x))
    json.dump(dict(einpassung=dict(M=M.tolist(), pt_je_m=s, ecc=float(cc)),
                   haeuser=[dict(id=i, ring=ring(h), m2=round(h.area), G=G, ziffern=n) for i, (h, G, n) in enumerate(hs)],
                   labels=labels, boden=boden, baeume=baeume), open(os.path.join(OUT, "plan7.json"), "w"), ensure_ascii=False)
    from collections import Counter
    print(f"Neubauten {len(hs)} ({sum(h.area for h, _, _ in hs):,.0f} m²), Geschosse {Counter(G for _, G, _ in hs)}, "
          f"ohne Ziffer im Haus {sum(1 for h in hs if h[2] == 0)}, Ziffern ohne Haus {frei}, Häuser mit 2+ Ziffern {sum(1 for h in hs if h[2] > 1)}")
    print(f"Boden {len(boden)} (Wasser {sum(b['wasser'] for b in boden)}), Bäume {len(baeume)}, Labels {[l['text'] for l in labels]}")


if __name__ == "__main__":
    main()
