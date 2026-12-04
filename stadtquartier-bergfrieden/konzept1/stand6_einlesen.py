"""
Stand 6 – überarbeiteter Plan der Nutzerin (Vectorworks-PDF „Grüne Adern CAD“, Vektor) einlesen und einpassen.
  Bestand   = beige Flächen mit Kontur (0.94, 0.91, 0.80) → Einpassung gegen den Bestand aus out4/konzept1_stand4_plan.dxf
  Neubauten = weiße Flächen im Gebiet, die keine anderen weißen Flächen enthalten (große weiße Flächen = Felder/Gärten),
              Doppelkonturen (Q1) werden vereinigt; Station (Kreisel + Bahnsteig) getrennt
  Boden     = alle übrigen Füllflächen mit Farbe (für Plan und 3D), Bäume = helle Kronenkreise, Wasser = Aqua-Flächen
Ausgabe: out6/plan6.json. Aufruf: python3 stand6_einlesen.py
"""
import json, os
import numpy as np, cv2
import pymupdf as fitz
from shapely.geometry import Polygon, Point, box, LineString
from shapely.ops import unary_union
from stand5_einlesen import einpassen_maske

HIER = os.path.dirname(os.path.abspath(__file__))
PDF = os.path.join(HIER, "stand6", "pdf", "Gruene_Adern_CAD.pdf")
OUT = os.path.join(HIER, "out6")
F = lambda c: tuple(round(x, 2) for x in (c or ()))
WEISS, BESTAND, KRONE = (1.0, 1.0, 1.0), (0.94, 0.91, 0.8), (0.76, 0.8, 0.58)
WASSER = {(0.81, 0.9, 0.9), (0.77, 0.87, 0.88)}
GEBIET_PT = (1120, 1792, 2016, 3108)                     # Ausschnitt des Quartiers auf der PDF-Seite (pt)
STATION_PT = box(1540, 1840, 1745, 2080)                  # Kreisel + Bahnsteig über den Gleisen (Mittelpunkte)


def punkte(d):
    o = []
    for it in d["items"]:
        if it[0] == "l":
            o += [(it[1].x, it[1].y), (it[2].x, it[2].y)]
        elif it[0] == "c":
            o += [(it[1].x, it[1].y), (it[4].x, it[4].y)]
        elif it[0] == "re":
            r = it[1]; o += [(r.x0, r.y0), (r.x1, r.y0), (r.x1, r.y1), (r.x0, r.y1)]
    return o


def flaeche(d):
    p = punkte(d)
    if len(p) < 3:
        return None
    g = Polygon(p).buffer(0)
    if g.is_empty:
        return None
    return max(getattr(g, "geoms", [g]), key=lambda q: q.area)


def kurz(g):
    c = list(g.minimum_rotated_rectangle.exterior.coords)
    return min(LineString(c[:2]).length, LineString(c[1:3]).length)


def main():
    os.makedirs(OUT, exist_ok=True)
    dr = fitz.open(PDF)[0].get_drawings()
    x0, y0, x1, y1 = GEBIET_PT
    gebiet = box(x0, y0, x1, y1)
    fills = []
    for i, d in enumerate(dr):
        if d.get("fill") and d["type"] in ("f", "fs"):
            g = flaeche(d)
            if g is not None and g.area > 0.5 and g.intersects(gebiet):
                fills.append(dict(i=i, farbe=F(d["fill"]), kontur=d["type"] == "fs", g=g))
    # ---- Einpassung über den Bestand (Raster 2 px/pt im Ausschnitt)
    k = 2.0
    maske = np.zeros((int((y1 - y0) * k), int((x1 - x0) * k)), np.uint8)
    for f in fills:
        if f["farbe"] == BESTAND and f["kontur"]:
            cv2.fillPoly(maske, [np.array([((x - x0) * k, (y - y0) * k) for x, y in f["g"].exterior.coords]).round().astype(np.int32)], 1)
    M_px, cc = einpassen_maske(maske, drehung=0.0, massstaebe=np.arange(1.6, 3.6, 0.03))
    A = np.array([[1 / k, 0, x0], [0, 1 / k, y0], [0, 0, 1]])                  # Raster-Pixel -> PDF-pt
    M = A @ M_px                                                              # Welt -> PDF-pt
    Mi = np.linalg.inv(M)
    welt = lambda g: Polygon([tuple((Mi @ [x, y, 1])[:2]) for x, y in g.exterior.coords]).buffer(0)
    s = float(np.hypot(*M[0, :2]))
    print(f"Einpassung: {s:.3f} pt/m (≈ 1:{1000 / (s * 0.3528):.0f}), ECC {cc:.3f}")
    # ---- Neubauten und Station
    weiss = [f for f in fills if f["farbe"] == WEISS and f["g"].area > 15]
    station = [f["g"] for f in weiss if STATION_PT.contains(f["g"].centroid)]
    kandidaten = [f["g"] for f in weiss if not STATION_PT.contains(f["g"].centroid)]
    felder = [g for g in kandidaten if g.area > 4000 and any(h is not g and g.contains(h.representative_point()) for h in kandidaten)]   # Q1-Doppelkonturen sind kleiner
    haeuser_pt = unary_union([g for g in kandidaten if not any(g is f for f in felder)])
    haeuser = []
    for g in getattr(haeuser_pt, "geoms", [haeuser_pt]):
        w = welt(Polygon(g.exterior))
        if w.area >= 40 and kurz(w) >= 5:
            haeuser.append(w)
    # ---- Boden, Wasser, Bäume
    boden, baeume = [], []
    for f in fills:
        if f["farbe"] in (WEISS, BESTAND) or (f["farbe"] == BESTAND and not f["kontur"]):
            continue
        w = welt(f["g"])
        if f["farbe"] == KRONE and f["g"].area < 400 and w.area < 200:
            baeume.append([round(w.centroid.x, 2), round(w.centroid.y, 2), round((w.area / 3.1416) ** 0.5, 2)])
        elif f["farbe"] != (0.56, 0.62, 0.33) or f["g"].area > 400:             # dunkle Kreise = Baumschatten, weglassen
            boden.append(dict(farbe=f["farbe"], ring=[[round(x, 2), round(y, 2)] for x, y in w.exterior.coords], ordnung=f["i"],
                              wasser=f["farbe"] in WASSER))
    ring = lambda g: [[round(x, 2), round(y, 2)] for x, y in g.exterior.coords]
    json.dump(dict(einpassung=dict(M=M.tolist(), pt_je_m=s, ecc=float(cc)), haeuser=[dict(id=i, ring=ring(h), m2=round(h.area)) for i, h in enumerate(
        sorted(haeuser, key=lambda h: (-round(h.centroid.y, -1), h.centroid.x)))], station=[ring(welt(g)) for g in station],
        felder=[ring(welt(g)) for g in felder], boden=boden, baeume=baeume), open(os.path.join(OUT, "plan6.json"), "w"))
    print(f"Neubauten {len(haeuser)} ({sum(h.area for h in haeuser):,.0f} m²), Station {len(station)} Teile, Felder {len(felder)}, "
          f"Boden {len(boden)} (Wasser {sum(b['wasser'] for b in boden)}), Bäume {len(baeume)}")


if __name__ == "__main__":
    main()
