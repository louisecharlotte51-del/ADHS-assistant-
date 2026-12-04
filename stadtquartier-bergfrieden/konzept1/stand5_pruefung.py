"""
Stand 5 – Prüfung des Plans der Nutzerin + Überschlag Regenwasser.
Liest out5/haeuser_nutzerin.geojson und out5/flaechen_nutzerin.geojson (aus stand5_einlesen.py).
Prüft: Abstandsflächen 0,4 H (BauO Bln §6, mind. 3 m), Lücken < 3,5 m, Dichte je Quartier, Kaltluftschneise Komturstraße,
Ost-West-Riegel. Dann Regenwasser: Bedarf je Quartier vs. Speicher der Teiche.
Annahmen stehen oben (G = Geschosse, REGEN, PSI ...). Ausgabe: out5/pruefung.json
Aufruf: python3 stand5_pruefung.py
"""
import json, math, itertools, os
from shapely.geometry import shape, LineString, Point
from shapely import affinity
import felder3 as F

HIER = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HIER, "out5")
T = lambda g: affinity.translate(g, -391250, -5813550)
FELDER = {n: T(P) for n, q, P in F.FELDER}
# Geschosse: rote Zahlen der Nutzerin + Regeln (stand5/geschosse.json)
GS = json.load(open(os.path.join(HIER, "stand5", "geschosse.json")))
RUECKSPRUNG = GS["regeln"]["Q1 Obergeschosse schmaler um m"]
hoehe = lambda g: 4.2 + (g - 1) * 3.1                    # EG 4,2 m, OG 3,1 m


def geschosse(H):
    """Setzt h['G'] und h['quelle']: zuerst rote Zahl (nächstes Haus), sonst Regel, sonst Standard des Quartiers."""
    for h in H:
        h["G"], h["quelle"] = GS["standard"][h["q"]], "Standard"
        if h["q"] == "3" and h["g"].area > 300:
            h["G"], h["quelle"] = GS["regeln"]["Q3 große Häuser (> 300 m²)"], "Regel"
        if h["q"] == "4" and h["g"].area < 100:
            h["G"], h["quelle"] = GS["regeln"]["Q4 Anbauten (< 100 m²)"], "Regel"
    for x, y, g in GS["rot"]:
        p = Point(x, y)
        h = min(H, key=lambda h: h["g"].distance(p))
        assert h["g"].distance(p) < 12, f"rote Zahl {g} bei {x},{y} trifft kein Haus"
        h["G"], h["quelle"] = g, "rot"
    for h in H:
        h["H"] = hoehe(h["G"])


def tiefe_von(g):
    """Tiefe eines Flügels: Rechteck mit gleicher Fläche und gleichem Umfang (L + T = U/2, L · T = A)."""
    hu = g.length / 2
    return (hu - math.sqrt(max(hu * hu - 4 * g.area, 0))) / 2


assert abs(tiefe_von(__import__("shapely").geometry.box(0, 0, 40, 17)) - 17) < 1e-6


def bgf(h):
    """Q1 Gewerbehof: EG volle Tiefe (16–18 m), Obergeschosse um RUECKSPRUNG schmaler."""
    a = h["g"].area
    if h["q"] != "1" or h["G"] == 1:
        return a * h["G"]
    tiefe = tiefe_von(h["g"])
    return a + (h["G"] - 1) * a * max(0.6, (tiefe - RUECKSPRUNG) / tiefe)
REGEN = 0.030                                            # m, Starkregen ~1 h (Annahme; Überflutungsnachweis mit KOSTRA-DWD rechnen)
PSI_DACH, PSI_WEG = 0.5, 0.6                             # Abflussbeiwerte im Starkregen: Gründach, teildurchlässige Wege
WEGE = {"1": 0.50, "2": 0.30, "3": 0.15, "4": 0.30}      # Anteil befestigter Freifläche im Feld (Annahme)
EINSTAU = 0.5                                            # m über Dauerwasserstand der Teiche
QN = {"1": "Q1 Werk/Blöcke", "2": "Q2 Park/Quartiersplatz", "3": "Q3 Stadtwald", "4": "Q4 Gartenstadt"}


def kurz_lang_winkel(p):
    c = list(p.minimum_rotated_rectangle.exterior.coords)
    a, b = LineString(c[:2]), LineString(c[1:3])
    l = a if a.length >= b.length else b
    (x0, y0), (x1, y1) = l.coords
    return min(a.length, b.length), l.length, abs(math.degrees(math.atan2(y1 - y0, x1 - x0))) % 180


def feld_von(g):
    n = min(FELDER, key=lambda n: FELDER[n].distance(g.centroid))
    return n if FELDER[n].distance(g.centroid) <= 25 else None


def pruefen():
    H = []
    for f in json.load(open(os.path.join(OUT, "haeuser_nutzerin.geojson")))["features"]:
        g = shape(f["geometry"]); n = feld_von(g)
        if n is None:
            continue
        k, l, w = kurz_lang_winkel(g)
        H.append(dict(id=f["properties"]["id"], g=g, feld=n, q=n[0], lang=l, winkel=w))
    geschosse(H)
    af = lambda h: max(3.0, 0.4 * h["H"])
    abst = []
    for a, b in itertools.combinations(H, 2):
        d = a["g"].distance(b["g"])
        if 0.5 < d < af(a) + af(b):
            abst.append(dict(d=round(d, 1), soll=round(af(a) + af(b), 1), felder=[a["feld"], b["feld"]], ids=[a["id"], b["id"]],
                             ort=[round(v) for v in a["g"].union(b["g"]).centroid.coords[0]]))
    abst.sort(key=lambda x: x["d"] - x["soll"])
    luecken = [x for x in abst if x["d"] < 3.5]
    dichte = {}
    for q in "1234":
        hs = [h for h in H if h["q"] == q]
        fl = sum(P.area for n, P in FELDER.items() if n[0] == q)
        gr = sum(h["g"].area for h in hs); b = sum(bgf(h) for h in hs)
        dichte[q] = dict(name=QN[q], haeuser=len(hs), feld=round(fl), gr=round(gr), grz=round(gr / fl, 2), bgf=round(b),
                         gfz=round(b / fl, 2), gewerbe_eg=round(gr) if q == "1" else 0,
                         we=round((b - (gr if q == "1" else 0)) / 88), geschosse=sorted({h["G"] for h in hs}))   # Q1: EG ist Gewerbe
    # Kaltluftschneise Komturstraße: lichte Weite zwischen den Hausfronten westlich/östlich der Ader (Ader bei x ≈ 57)
    ax = 66
    weiten = []
    for y in range(-150, 260, 5):
        L = LineString([(-300, y), (400, y)])
        xw = [h["g"].intersection(L).bounds[2] for h in H if h["g"].centroid.x < ax and h["g"].intersects(L)]
        xo = [h["g"].intersection(L).bounds[0] for h in H if h["g"].centroid.x > ax and h["g"].intersects(L)]
        if xw and xo and max(xw) > ax - 60 and min(xo) < ax + 60:
            weiten.append(round(min(xo) - max(xw)))
    quer = [dict(feld=h["feld"], lang=round(h["lang"])) for h in H if h["lang"] > 30 and (h["winkel"] < 30 or h["winkel"] > 150)]
    return H, dict(abstand=abst, luecken=luecken, dichte=dichte, schneise_min=min(weiten) if weiten else None,
                   schneise_median=sorted(weiten)[len(weiten) // 2] if weiten else None, querriegel=quer)


def regenwasser(H):
    fl = [(f["properties"], shape(f["geometry"])) for f in json.load(open(os.path.join(OUT, "flaechen_nutzerin.geojson")))["features"]]
    teiche = [(p, g) for p, g in fl if p["art"] == "teich"]
    zeilen = {}
    for q in "1234":
        hs = [h for h in H if h["q"] == q]
        feld = sum(P.area for n, P in FELDER.items() if n[0] == q)
        dach = sum(h["g"].area for h in hs)
        weg = (feld - dach) * WEGE[q]
        bedarf = REGEN * (PSI_DACH * dach + PSI_WEG * weg)
        tf = sum(g.area for p, g in teiche if (feld_von(g) or "x")[0] == q)
        zeilen[q] = dict(name=QN[q], dach=round(dach), befestigt=round(weg), bedarf_m3=round(bedarf), teich_m2=round(tf),
                         speicher_m3=round(tf * EINSTAU), saldo_m3=round(tf * EINSTAU - bedarf),
                         regengarten_m2=[round(0.05 * (dach * PSI_DACH + weg)), round(0.07 * (dach * PSI_DACH + weg))])
    # A Bahnhof und Q5 Wasser: Felder aus Stand 4, A zu 80 % befestigt, Becken 5.2 aus dem Plan
    a = sum(P.area for n, P in FELDER.items() if n[0] == "A")
    zeilen["A"] = dict(name="A Bahnhofsplatz", dach=None, befestigt=round(0.8 * a), bedarf_m3=round(REGEN * 0.9 * 0.8 * a),
                       teich_m2=0, speicher_m3=0, saldo_m3=-round(REGEN * 0.9 * 0.8 * a))
    becken = sum(g.area for p, g in teiche if g.centroid.y < -230)
    zeilen["5"] = dict(name="Q5 Becken am Kanal", teich_m2=round(becken), speicher_m3=round(becken * EINSTAU))
    return zeilen


if __name__ == "__main__":
    H, P = pruefen()
    R = regenwasser(H)
    print(f"{len(H)} Häuser geprüft")
    print("Abstandsflächen unterschritten:", len(P["abstand"]), " davon Lücken < 3,5 m:", len(P["luecken"]))
    for x in P["abstand"][:12]:
        print("   ", x)
    for q, d in P["dichte"].items():
        print("  ", d)
    print("Kaltluftschneise Komturstraße: lichte Weite min", P["schneise_min"], "m, typisch", P["schneise_median"], "m")
    print("Ost-West-Riegel > 30 m:", len(P["querriegel"]), P["querriegel"])
    for q, r in R.items():
        print("  Regen", r)
    t1 = sorted(round(tiefe_von(h["g"]), 1) for h in H if h["q"] == "1")
    print("Q1 Tiefe der Flügel:", t1)
    P["q1_tiefen"] = t1
    P["haeuser"] = [dict(id=h["id"], feld=h["feld"], G=h["G"], quelle=h["quelle"], m2=round(h["g"].area)) for h in H]
    json.dump(dict(pruefung=P, regen=R, annahmen=dict(G=GS, regen_mm=REGEN * 1000, psi_dach=PSI_DACH, psi_weg=PSI_WEG, wege=WEGE, einstau=EINSTAU)),
              open(os.path.join(OUT, "pruefung.json"), "w"), indent=1, ensure_ascii=False)
