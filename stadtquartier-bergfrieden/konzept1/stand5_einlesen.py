"""
Stand 5 – Plan der Nutzerin (Vectorworks-Screenshots) einlesen.
Ihr Plan basiert auf out4/konzept1_stand4_plan.dxf (gleiche Farben, gleiche Feldnummern). Deshalb:
  1. Jeden Screenshot auf die lokalen Koordinaten einpassen (Bestand = beige, Template-Matching + ECC affin).
  2. Neubauten lesen: Füllung reinweiß (255); Felder sind 254, Hintergrund 250.
  3. Sonderflächen (rosa) und Teiche (hellblau) aus dem Gesamtbild lesen.
Ausgabe: out5/einpassung.json, out5/haeuser_nutzerin.geojson, out5/flaechen_nutzerin.geojson
Aufruf: python3 stand5_einlesen.py
Shortcut: Screenshot-Auflösung 0,3–0,7 m/px, Höhen fehlen -> Geschosse sind Annahmen (stand5_pruefung.py). Besser: DXF-Export aus Vectorworks.
"""
import json, os
import numpy as np, cv2, ezdxf
from PIL import Image
from shapely.geometry import Polygon, mapping, LineString
from shapely.ops import unary_union

HIER = os.path.dirname(os.path.abspath(__file__))
SCR = os.path.join(HIER, "stand5", "screens")
OUT = os.path.join(HIER, "out5")
GESAMT = "IMG_7959.png"
DETAIL = ("IMG_7965.png", "IMG_7958.png", "IMG_7962.png")         # Q1, Q2/Q4, Q3/Q5
BEIGE, ROSA, TEICH = (238, 232, 208), (240, 214, 215), ((211, 228, 229), (190, 220, 226))

_d = ezdxf.readfile(os.path.join(HIER, "out4", "konzept1_stand4_plan.dxf"))
BESTAND = [np.array([(v[0], v[1]) for v in p.vertices]) for h in _d.modelspace().query('HATCH[layer=="Bestand"]')
           for p in h.paths if hasattr(p, "vertices")]


def bild(name):
    return np.array(Image.open(os.path.join(SCR, name)).convert("RGB")).astype(int)


def einpassen(im):
    """Matrix Welt (lokal, m) -> Bildpixel (Bestand = beige)."""
    return einpassen_maske((np.abs(im - BEIGE).sum(2) < 12).astype(np.uint8))


def einpassen_maske(mask, drehung=1.25, massstaebe=np.arange(1.3, 4.6, 0.04)):
    """Matrix Welt (lokal, m) -> Pixel einer Bestandsmaske (1 = Bestandsgebäude). drehung: grobe Startdrehung in Grad."""
    H, W = mask.shape
    allp = np.vstack(BESTAND); x0, y0 = allp.min(0) - 400; x1, y1 = allp.max(0) + 400     # Rand: Bild zeigt mehr als den Bestand
    rot = np.deg2rad(drehung)                                         # Vectorworks-Ansicht der Nutzerin: 1,25°
    R = np.array([[np.cos(rot), -np.sin(rot)], [np.sin(rot), np.cos(rot)]])

    def canvas(s):
        A = np.array([[s, 0], [0, -s]]) @ R
        c = np.array([[x0, y0], [x1, y0], [x0, y1], [x1, y1]]) @ A.T
        off = -c.min(0); size = (c.max(0) - c.min(0)).astype(int) + 2
        can = np.zeros((size[1], size[0]), np.uint8)
        for P in BESTAND:
            cv2.fillPoly(can, [(P @ A.T + off).round().astype(np.int32)], 1)
        return can, A, off
    k = 0.5
    tm = cv2.resize(mask.astype(np.float32), None, fx=k, fy=k)
    best = None
    for s in massstaebe:
        can, A, off = canvas(s * k)
        if can.shape[0] < tm.shape[0] or can.shape[1] < tm.shape[1]:
            continue
        _, v, _, loc = cv2.minMaxLoc(cv2.matchTemplate(can.astype(np.float32), tm, cv2.TM_CCORR_NORMED))
        if best is None or v > best[0]:
            best = (v, s, loc)
    _, s, loc = best
    _, A, off = canvas(s)
    M0 = np.vstack([np.c_[A, off - np.array(loc) / k], [0, 0, 1]])
    can = np.zeros((H, W), np.uint8)
    for P in BESTAND:
        cv2.fillPoly(can, [(np.c_[P, np.ones(len(P))] @ M0[:2].T).round().astype(np.int32)], 1)
    a = cv2.GaussianBlur(mask.astype(np.float32), (0, 0), 2); b = cv2.GaussianBlur(can.astype(np.float32), (0, 0), 2)
    cc, warp = cv2.findTransformECC(a, b, np.eye(2, 3, dtype=np.float32), cv2.MOTION_AFFINE,
                                    (cv2.TERM_CRITERIA_EPS | cv2.TERM_CRITERIA_COUNT, 300, 1e-6), None, 5)
    return np.linalg.inv(np.vstack([warp, [0, 0, 1]])) @ M0, cc


def zu_welt(M, c):
    return (np.c_[c, np.ones(len(c))] @ np.linalg.inv(M).T)[:, :2]


def flaechen(M, maske, min_m2, max_m2=1e9, rand=None):
    s = np.hypot(*M[0, :2]); H, W = maske.shape; out = []
    n, lab, st, _ = cv2.connectedComponentsWithStats(maske.astype(np.uint8), 4)
    for i in range(1, n):
        x, y, w, h, a = st[i]
        if not (min_m2 <= a / s**2 <= max_m2):
            continue
        if rand and (x <= 2 or y <= 2 or x + w >= W - 2 or y + h >= H - 2):
            continue
        cs, _ = cv2.findContours((lab[y:y + h, x:x + w] == i).astype(np.uint8), cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
        c = max(cs, key=cv2.contourArea)[:, 0, :].astype(float) + [x, y]
        if len(c) < 3:
            continue
        P = Polygon(zu_welt(M, c)).buffer(0.5).simplify(0.4)
        out.append(max(getattr(P, "geoms", [P]), key=lambda g: g.area))
    return out


def kurz_lang(p):
    c = list(p.minimum_rotated_rectangle.exterior.coords)
    a, b = LineString(c[:2]).length, LineString(c[1:3]).length
    return min(a, b), max(a, b)


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    fit = {}
    for name in (GESAMT,) + DETAIL:
        M, cc = einpassen(bild(name))
        fit[name] = dict(M=M.tolist(), ecc=round(float(cc), 3), px_m=round(float(np.hypot(*M[0, :2])), 3))
        print("Einpassung", name, fit[name]["px_m"], "px/m  ECC", fit[name]["ecc"])
    json.dump(fit, open(os.path.join(OUT, "einpassung.json"), "w"), indent=1)
    # Häuser aus den Detailbildern
    roh = []
    for name in DETAIL:
        M = np.array(fit[name]["M"]); im = bild(name)
        m = cv2.morphologyEx((im.min(2) == 255).astype(np.uint8), cv2.MORPH_OPEN, np.ones((3, 3), np.uint8))
        roh += flaechen(M, m, 25, 6000, rand=True)
    u = unary_union([p.buffer(0.3) for p in roh]).buffer(-0.3)
    haeuser = []
    for p in getattr(u, "geoms", [u]):
        k, l = kurz_lang(p)
        voll = p.area / p.minimum_rotated_rectangle.area
        if p.area >= 45 and k >= 7 and l / k <= 7 and voll >= 0.35 and (p.area >= 150 or voll >= 0.85):   # ohne Wegestreifen, Kreise (π/4 < 0,85)
            haeuser.append(p)
    # Waldhäuser in Q3: nur Umriss, Füllung wie das Feld (254) – kompakte 254-Zellen in den Q3-Feldern
    import felder3
    from shapely import affinity
    q3 = affinity.translate(unary_union([P for n, q, P in felder3.FELDER if q == "3"]), -391250, -5813550).buffer(5)
    M = np.array(fit["IMG_7962.png"]["M"]); im = bild("IMG_7962.png")
    for p in flaechen(M, im.min(2) == 254, 40, 400, rand=True):
        if q3.contains(p.centroid) and p.area / p.minimum_rotated_rectangle.area >= 0.75 and not any(p.intersects(h) for h in haeuser):
            haeuser.append(p)
    haeuser.sort(key=lambda p: (-round(p.centroid.y, -1), p.centroid.x))
    json.dump(dict(type="FeatureCollection", features=[dict(type="Feature", properties=dict(id=i, m2=round(p.area)), geometry=mapping(p))
                                                       for i, p in enumerate(haeuser)]), open(os.path.join(OUT, "haeuser_nutzerin.geojson"), "w"))
    print("Häuser", len(haeuser), round(sum(p.area for p in haeuser)), "m²")
    # Sonderflächen und Teiche aus dem Gesamtbild
    M = np.array(fit[GESAMT]["M"]); im = bild(GESAMT)
    rosa = flaechen(M, np.abs(im - ROSA).sum(2) <= 10, 300)
    teich = flaechen(M, (np.abs(im - TEICH[0]).sum(2) <= 14) | (np.abs(im - TEICH[1]).sum(2) <= 14), 40)
    teich = [t for t in teich if t.centroid.y > -360]                # Kanal ausschließen
    feats = [dict(type="Feature", properties=dict(art="sonder", id=i, m2=round(p.area)), geometry=mapping(p)) for i, p in enumerate(rosa)]
    feats += [dict(type="Feature", properties=dict(art="teich", id=i, m2=round(p.area)), geometry=mapping(p)) for i, p in enumerate(teich)]
    json.dump(dict(type="FeatureCollection", features=feats), open(os.path.join(OUT, "flaechen_nutzerin.geojson"), "w"))
    print("Sonderflächen", len(rosa), round(sum(p.area for p in rosa)), "m²  Teiche", len(teich), round(sum(p.area for p in teich)), "m²")
