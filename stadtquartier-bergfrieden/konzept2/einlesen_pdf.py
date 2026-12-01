"""
Konzept II „Höfe“ – Lageplan der Nutzerin (ArchiCAD-PDF, Vektor) einlesen und auf die lokalen Koordinaten von Konzept I einpassen.
  Neubauten   = Flächen, die von schwarzen Linien umschlossen und weiß gefüllt sind
  Höfe        = farbige Flächen; Typ über die Beschriftungen im Plan (Gewerbehof gelb, Naturhof grün, Nachbarschaftshof blau …)
  EG-Aktivität = rote Zickzacklinien an den Fassaden, Quartiersgaragen = braune Flächen (Verkehrsplan)
  Bäume       = kleine runde Flächen, Boden = alle übrigen Flächen mit ihrer Farbe
Einpassung: Bestand (weiß, graue Kontur) gegen den Bestand aus konzept1/out4/konzept1_stand4_plan.dxf (Template + ECC).
Ausgabe: out/hoefe.json. Aufruf: python3 einlesen_pdf.py
"""
import json, math, os, sys
import numpy as np, cv2
import pymupdf as fitz
from shapely.geometry import Polygon, Point, LineString, mapping
from shapely.ops import polygonize, unary_union

HIER = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HIER, "..", "konzept1"))
from stand5_einlesen import einpassen_maske                       # noqa: E402  (gleiche Einpassung wie Stand 5)

PDF_HOEFE = os.path.join(HIER, "pdf", "Suedring1_hoefe.pdf")
PDF_VERKEHR = os.path.join(HIER, "pdf", "Suedring2_verkehr.pdf")
F = lambda c: tuple(round(x, 2) for x in (c or ()))
WEISS, SCHWARZ, ROT, BRAUN = (1.0, 1.0, 1.0), (0.0, 0.0, 0.0), (0.94, 0.55, 0.47), (0.7, 0.57, 0.53)
HOFTYP = {(1.0, 0.93, 0.76): "Gewerbehof", (0.8, 0.85, 0.67): "Naturhof", (0.84, 0.91, 0.94): "Nachbarschaftshof",
          (0.94, 0.96, 0.76): "Gartenhof", (0.85, 0.92, 0.77): "Gartenhof", (1.0, 0.87, 0.75): "Werkhof",
          (0.99, 0.93, 0.91): "Tempelhof", (0.98, 0.86, 0.82): "Platz", (0.96, 0.66, 0.6): "Sport", (0.97, 0.77, 0.73): "Platz",
          (0.84, 0.75, 0.72): "Platz"}


def punkte(d):
    out = []
    for it in d["items"]:
        if it[0] == "l":
            out += [(it[1].x, it[1].y), (it[2].x, it[2].y)]
        elif it[0] == "re":
            r = it[1]; out += [(r.x0, r.y0), (r.x1, r.y0), (r.x1, r.y1), (r.x0, r.y1)]
        elif it[0] == "c":
            out += [(it[1].x, it[1].y), (it[4].x, it[4].y)]
    return out


def flaeche(d):
    p = punkte(d)
    if len(p) < 3:
        return None
    g = Polygon(p).buffer(0)
    return max(getattr(g, "geoms", [g]), key=lambda x: x.area) if not g.is_empty else None


def lesen(pfad):
    return fitz.open(pfad)[0].get_drawings()


def neubauten(dr):
    """Polygone aus schwarzen Linien, die oben weiß gefüllt sind (Hofflächen zwischen den Linien fallen heraus)."""
    linien = []
    for d in dr:
        if d["type"] == "s" and F(d.get("color")) == SCHWARZ:
            p = punkte(d)
            linien += [LineString([a, b]) for a, b in zip(p, p[1:]) if a != b]
    flaechen = [(F(d["fill"]), flaeche(d)) for d in dr if d["type"] == "f" and d["fill"]]
    kandidaten = []
    for g in polygonize(unary_union(linien)):
        if g.area < 15:
            continue
        q = g.representative_point()
        oben = [c for c, f in flaechen if f is not None and f.contains(q)]
        if oben and oben[-1] == WEISS:
            kandidaten.append(g)
    # Grundriss = weiße Füllfläche (die schwarzen Umrisse überlappen sich teils und ergäben schiefe Teilflächen);
    # Überlappungen in Zeichenreihenfolge abziehen, damit jedes Stück nur einmal zählt und keine Ringe mit Hof entstehen
    neu = unary_union(kandidaten).buffer(1)
    out, schon = [], Polygon()
    for c, f in flaechen:
        if c != WEISS or f is None or f.area < 15 or f.intersection(neu).area < 0.5 * f.area:
            continue
        for q in getattr(f.difference(schon), "geoms", [f.difference(schon)]):
            if q.geom_type == "Polygon" and q.area > 15 and q.area / q.minimum_rotated_rectangle.area > 0.2:
                out.append(Polygon(q.exterior))
        schon = schon.union(f)
    return out


def main():
    dr = lesen(PDF_HOEFE)
    haeuser = neubauten(dr)
    neu = unary_union(haeuser)
    fills = [(F(d["fill"]), flaeche(d)) for d in dr if d["type"] == "f" and d["fill"]]
    fills = [(c, g) for c, g in fills if g is not None and g.area > 1]
    # Bestandsmaske (weiße Flächen, die keine Neubauten sind) im PDF-Raster 1 px = 1 pt
    pg = fitz.open(PDF_HOEFE)[0]
    W, H = int(pg.rect.width), int(pg.rect.height)
    maske = np.zeros((H, W), np.uint8)
    for c, g in fills:
        if c == WEISS and g.area < 20000 and g.intersection(neu).area < 0.2 * g.area:
            cv2.fillPoly(maske, [np.array(g.exterior.coords).round().astype(np.int32)], 1)
    M, cc = einpassen_maske(maske, drehung=0.0, massstaebe=np.arange(1.0, 2.4, 0.02))
    s = float(np.hypot(*M[0, :2]))
    print(f"Einpassung: {s:.3f} pt/m (≈ 1:{1000 / (s * 0.3528):.0f}), ECC {cc:.3f}")
    Mi = np.linalg.inv(M)
    welt = lambda g: Polygon([tuple((Mi @ [x, y, 1])[:2]) for x, y in g.exterior.coords]).buffer(0)
    gebiet = neu.buffer(60)
    # Höfe, Boden, Bäume
    hoefe, boden, baeume = [], [], []
    for i, (c, g) in enumerate(fills):
        if c in (WEISS, (0.17, 0.21, 0.48)):                       # Häuser / Schriftzug
            continue
        rund = g.area / max(g.minimum_rotated_rectangle.area, 1e-6) > 0.7 and g.area < 300 and \
            abs(g.bounds[2] - g.bounds[0] - (g.bounds[3] - g.bounds[1])) < 3
        w = welt(g)
        if rund and w.area < 120:
            baeume.append([round(w.centroid.x, 2), round(w.centroid.y, 2), round(math.sqrt(w.area / math.pi), 2)])
        elif c in HOFTYP and g.intersects(gebiet):
            hoefe.append(dict(typ=HOFTYP[c], farbe=c, ring=[[round(x, 2), round(y, 2)] for x, y in w.exterior.coords], ordnung=i))
        else:
            boden.append(dict(farbe=c, ring=[[round(x, 2), round(y, 2)] for x, y in w.exterior.coords], ordnung=i))
    # EG-Aktivität (rote Zickzacklinien) und Quartiersgaragen (Verkehrsplan)
    rot = unary_union([LineString(punkte(d)) for d in dr if d["type"] == "s" and F(d.get("color")) == ROT and len(punkte(d)) > 1])
    rot_w = unary_union([LineString([tuple((Mi @ [x, y, 1])[:2]) for x, y in l.coords]) for l in getattr(rot, "geoms", [rot])])
    garagen = []
    for d in lesen(PDF_VERKEHR):
        if d["type"] == "f" and F(d["fill"]) == BRAUN:
            g = flaeche(d)
            if g is not None and g.area > 100:
                garagen.append([[round(x, 2), round(y, 2)] for x, y in welt(g).exterior.coords])
    hs = []
    for g in haeuser:
        w = welt(g)
        hs.append(dict(ring=[[round(x, 2), round(y, 2)] for x, y in w.exterior.coords], m2=round(w.area),
                       eg_aktiv=bool(w.buffer(2.5).intersects(rot_w))))
    json.dump(dict(einpassung=dict(M=M.tolist(), pt_je_m=s, ecc=float(cc)), haeuser=hs, hoefe=hoefe, boden=boden, baeume=baeume, garagen=garagen),
              open(os.path.join(HIER, "out", "hoefe.json"), "w"))
    print(f"Neubauten {len(hs)} ({sum(h['m2'] for h in hs):,} m²), davon EG-Aktivität {sum(h['eg_aktiv'] for h in hs)}; "
          f"Höfe {len(hoefe)}; Bodenflächen {len(boden)}; Bäume {len(baeume)}; Quartiersgaragen {len(garagen)}")


if __name__ == "__main__":
    main()
