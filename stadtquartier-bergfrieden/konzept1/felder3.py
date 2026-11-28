"""
Stand 3 – Gerüst: Baufelder (inkl. neue Felder 1.6, 2.5, 2.1 bis zur Westachse), Bahnhofsplatz umrahmt im Osten von A.1,
Eingangsplatz an der Komturstraße (A.2 Ost), Westachse bis zur Germaniastraße, Wald wandert (Q3 + Waldbrücke),
Wasserader als Bach, Loop als verbindender Weg (Altrosa).
"""
import json, math
import numpy as np
from shapely.geometry import shape, Polygon, LineString, Point, box
from shapely.geometry.polygon import orient
from shapely.ops import unary_union
import bebauung as B
import plaene as PL
import station as ST
import ufer as U

FE = B.FE
_orig = {f["properties"].get("name"): orient(shape(f["geometry"]), 1) for f in FE if f["properties"]["art"] == "baufeld"}
E = B.E
W = lambda u, v: Point(*ST.w(u, v))


def lokal(pts):
    return Polygon([ST.w(u, v) for u, v in pts])


# --- Westachse: bis zur Germaniastraße, zwischen den zwei Bestandsbauten hindurch ---
WEST2 = LineString([(391100, 5813998), (391090, 5813905), (391086, 5813881), (391079, 5813466)])

# --- neue Felder aus den Restflächen (Kleingarten-Reste zwischen den Feldern) ---
_kep = unary_union([shape(f["geometry"]) for f in json.load(open(B.E.DAT + "kep.json"))["features"]])
_belegt = unary_union([P for P in _orig.values()] + [g for n, g in PL.PARKS] + [B.ACHSE_EW, B.STATION])
_strassen = unary_union([E.KOMTUR_ACHSE.buffer(12, cap_style=2), WEST2.buffer(7, cap_style=2), PL.GA.buffer(7)] +
                        [g.buffer(PL.BREITE(n) / 2 + 1) for n, g in PL.STRASSEN.items()])
_rest = _kep.intersection(box(390990, 5813200, 391520, 5813960)).difference(_belegt.buffer(5)).difference(_strassen).buffer(-3).buffer(3)
_teile = [p for p in getattr(_rest, "geoms", [_rest]) if p.area > 900]
_trifft = lambda x, y: next((p for p in _teile if p.contains(Point(x, y)) or p.distance(Point(x, y)) < 1), None)
NEU = {}
_p = _trifft(391150, 5813552)                                     # freie Mitte von Q2 -> neues Feld 2.5
if _p is not None:
    NEU["2.5"] = orient(_p.buffer(-1, join_style=2).simplify(1.5), 1)
# 1.5 nach Westen bis an die Achse verlängern (Dreieck zwischen Feldspitze und Westachse), Wege zu 1.3/2.1 bleiben frei
_p = _kep.intersection(box(391093, 5813632, 391135, 5813722)).difference(_orig["1.5"].buffer(0.5))
_lim = _kep.difference(WEST2.buffer(7, cap_style=2)).difference(unary_union([_orig[n] for n in ("1.3", "2.1", "1.4")]).buffer(6))
_f15 = _orig["1.5"]
if _p is not None:
    _west = _p.intersection(box(390900, 5813655, 391150, 5813740))
    _f15 = _orig["1.5"].union(_west.buffer(5)).buffer(-2, join_style=2).buffer(2, join_style=2).intersection(_lim)
    _f15 = max(getattr(_f15, "geoms", [_f15]), key=lambda g: g.area)
WALD_REST = unary_union([p for p in _teile if p.distance(Point(391187, 5813371)) < 25 or p.distance(Point(391057, 5813436)) < 25
                         or p.distance(Point(391237, 5813459)) < 10])

# --- Felder Stand 3 (A ungeteilt, Plätze werden innerhalb gesetzt) ---
QUARTIER = {n: f["properties"]["quartier"] for f in FE for n in [f["properties"].get("name")] if f["properties"]["art"] == "baufeld"}
FELDER = []
for n, P in _orig.items():
    if n == "1.5":
        P = orient(_f15, 1)
    FELDER.append((n, QUARTIER[n], P))
FELDER += [("2.5", "2", NEU["2.5"])] if "2.5" in NEU else []

# --- Ankunft: Bahnhofsplatz im Osten von A.1, umrahmt; Eingangsplatz an der Komturstraße (A.2 Ost) ---
_A1, _A2 = _orig["A.1"], _orig["A.2"]
v_g = lambda u: -175 - 0.2595 * (u - 77)                    # Germaniastraßen-Kante von A.1 (lokal)
BAHNHOFSPLATZ = lokal([(-8, -96), (49, -96), (57, -112), (63, -135), (64, v_g(64) + 13), (-8, v_g(-8) + 13)]).intersection(_A1)
EINGANGSPLATZ = _A2.intersection(lokal([(6, -150), (80, -150), (80, -260), (6, -260)]))
v_a2 = lambda u: -182 - 0.2947 * (u + 49)                 # Germaniastraßen-Kante von A.2 (lokal)
TEPPICH = lokal([(6, v_g(6) + 1), (48, v_g(48) + 1), (48, v_a2(48) - 1), (6, v_a2(6) - 1)])   # Platzteppich über die Germaniastraße
PLAETZE = unary_union([BAHNHOFSPLATZ, EINGANGSPLATZ, TEPPICH, ST.DECKEL.difference(ST.HANG)])

# --- Wald wandert: Stadtwald + Restflächen in Q3 + Waldbrücke über die Komturstraße + Uferpark ---
_g5 = sorted([shape(f["geometry"]) for f in FE if f["properties"].get("name") == "Grün 5"], key=lambda g: g.centroid.y)
STADTWALD = unary_union([shape(f["geometry"]) for f in FE if f["properties"]["art"] == "stadtwald"])
WALDBRUECKE = LineString([(391262, 5813330), (391350, 5813300)]).buffer(14, cap_style=2)
WALD = unary_union([STADTWALD, WALD_REST, WALDBRUECKE, _g5[0]])


def glatt(pts, n=3):
    """Chaikin-Glättung für Loop und Bach."""
    for _ in range(n):
        neu = [pts[0]]
        for a, b in zip(pts, pts[1:]):
            neu += [(0.75 * a[0] + 0.25 * b[0], 0.75 * a[1] + 0.25 * b[1]), (0.25 * a[0] + 0.75 * b[0], 0.25 * a[1] + 0.75 * b[1])]
        pts = neu + [pts[-1]]
    return pts


# --- Wasserader als Bach: Bahnhofsdach -> Bahnhofsplatz -> Eingangsplatz -> Schulpark -> Hauptplatz -> Uferpark -> Bucht ---
_bp, _ep = BAHNHOFSPLATZ.centroid, EINGANGSPLATZ.centroid
WASSERADER = LineString(glatt([ST.w(0, -34), ST.w(6, -62), ST.w(20, -98), (_bp.x, _bp.y), (_ep.x, _ep.y), ST.w(-10, -250), (391228, 5813805), (391227, 5813712),
                               (391224, 5813620), (391262, 5813545), (391320, 5813470), (391343, 5813407), (391345, 5813330),
                               (391352, 5813290), (U.BUCHT.centroid.x, U.BUCHT.centroid.y + 8)], 3))

# --- Loop: ein Weg verbindet alle Orte (Bahnhof, Westachse, Schulpark, Hauptplatz, Wald, Waldbrücke, Bucht, Ufer, Gartenplatz) ---
_n = {n: g for n, g in PL.PARKS}
_park1 = max([g for n, g in PL.PARKS if n == "Grün 1"], key=lambda g: g.area).centroid
_haupt = [g for n, g in PL.PARKS if n == "Grün 2"][0].representative_point()
_garten = [g for n, g in PL.PARKS if n == "Grün 4"][0].representative_point()
LOOP = LineString(glatt([(_bp.x, _bp.y), ST.w(-70, -92), (391104, 5813950), (391096, 5813860), (391098, 5813770), (_park1.x, _park1.y),
                         (391205, 5813650), (_haupt.x, _haupt.y), (391175, 5813470), (391150, 5813395), (391215, 5813330),
                         (391305, 5813318), (391350, 5813300), (U.BUCHT.centroid.x, U.BUCHT.centroid.y + 4), (391520, 5813232),
                         (391500, 5813330), (391492, 5813470), (_garten.x, _garten.y), (391345, 5813612), (391352, 5813740), (391368, 5813838), (_ep.x, _ep.y), (_bp.x, _bp.y)], 3))
ORTE = {"Bahnhofsplatz": _bp, "Schulpark": _park1, "Hauptplatz": _haupt, "Gartenplatz": _garten,
        "Waldbrücke": WALDBRUECKE.centroid, "Badebucht": U.BUCHT.centroid}

if __name__ == "__main__":
    for n, q, P in FELDER:
        if n in ("1.5", "2.5", "2.1", "A.1", "A.2"):
            print(n, q, round(P.area))
    print("Bahnhofsplatz", round(BAHNHOFSPLATZ.area), "Eingangsplatz", round(EINGANGSPLATZ.area), "Teppich", round(TEPPICH.area))
    print("Wald gesamt", round(WALD.area), "Loop m", round(LOOP.length), "Wasserader m", round(WASSERADER.length))
