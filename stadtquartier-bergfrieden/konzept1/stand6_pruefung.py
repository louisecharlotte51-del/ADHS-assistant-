"""
Stand 6 – Prüfung + Kennwerte für den überarbeiteten Plan der Nutzerin (out6/plan6.json aus stand6_einlesen.py).
Quartiere über die Lage zur Ader (x ≈ 71,6 + 0,121·y, aus dem Plan gemessen). Geschosse aus Stand 5 (ihre Zahlen + Regeln):
  A Bahnhof 5 G (kleine < 300 m²: 3), Nordost 5 G (kleine: 2), Q1 Höfe 6 G (EG Gewerbe, OG 3 m schmaler), Q2 5 G,
  Q3 Wald 3 G (große > 300 m²: 4), Q4 Gartenstadt 4 G (Anbauten < 100 m²: 2), Q5 (5.1) 4 G.
Bauland je Quartier = Hülle der Häuser + 15 m (shortcut: echte Feldgrenzen fehlen im PDF; mit DXF der Nutzerin ersetzen).
Ausgabe: out6/pruefung6.json. Aufruf: python3 stand6_pruefung.py
"""
import itertools, json, os
from shapely.geometry import shape, Polygon, Point, LineString
from shapely.ops import unary_union
from stand5_pruefung import hoehe, bgf, kurz_lang_winkel, REGEN, PSI_DACH, PSI_WEG, EINSTAU

HIER = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HIER, "out6")
D = json.load(open(os.path.join(OUT, "plan6.json")))
ader_x = lambda y: 71.6 + 0.121 * y
QN = {"A": "A Bahnhof", "N": "Nordost an der A100", "1": "Q1 Höfe (Gewerbe)", "2": "Q2 Park", "3": "Q3 Stadtwald", "4": "Q4 Gartenstadt",
      "5": "Q5 Wassergarten 5.1"}
WEGE = {"A": 0.8, "N": 0.6, "1": 0.5, "2": 0.3, "3": 0.15, "4": 0.3, "5": 0.4}


def quartier(c):
    if c.y > 380:
        return "A"
    if c.x > 230 and c.y > 140:
        return "N"
    if c.x > 255 and -70 < c.y < 0:
        return None                                              # Spielfelder im Sportpark, keine Häuser
    if c.x < ader_x(c.y):
        return "1" if c.y >= 75 else "2" if c.y > -50 else "3"
    return "4" if c.y > -130 else "5"


def geschosse(q, a):
    return {"A": 3 if a < 300 else 5, "N": 2 if a < 300 else 5, "1": 6, "2": 5, "3": 4 if a > 300 else 3, "4": 2 if a < 100 else 4, "5": 4}[q]


def main():
    H = []
    for h in D["haeuser"]:
        g = Polygon(h["ring"]).buffer(0)
        q = quartier(g.centroid)
        if q:
            G = geschosse(q, g.area)
            k, l, w = kurz_lang_winkel(g)
            H.append(dict(id=h["id"], g=g, q=q, G=G, H=hoehe(G), lang=l, winkel=w))
    af = lambda h: max(3.0, 0.4 * h["H"])
    abst = []
    for a, b in itertools.combinations(H, 2):
        d = a["g"].distance(b["g"])
        if 0.5 < d < af(a) + af(b):
            abst.append(dict(d=round(d, 1), soll=round(af(a) + af(b), 1), q=[a["q"], b["q"]], ids=[a["id"], b["id"]],
                             ort=[round(v) for v in a["g"].union(b["g"]).centroid.coords[0]]))
    abst.sort(key=lambda x: x["d"] - x["soll"])
    wasser = [Polygon(b["ring"]).buffer(0) for b in D["boden"] if b["wasser"]]
    dichte, regen = {}, {}
    for q in QN:
        hs = [h for h in H if h["q"] == q]
        if not hs:
            continue
        land = unary_union([h["g"] for h in hs]).convex_hull.buffer(15)
        gr = sum(h["g"].area for h in hs); b = sum(bgf(h) for h in hs)
        gew = gr if q == "1" else 0
        dichte[q] = dict(name=QN[q], haeuser=len(hs), land=round(land.area), gr=round(gr), grz=round(gr / land.area, 2), bgf=round(b),
                         gfz=round(b / land.area, 2), gewerbe_eg=round(gew), we=round((b - gew) / 88), geschosse=sorted({h["G"] for h in hs}))
        teich = sum(w.area for w in wasser if land.contains(w.representative_point()) and w.area < 3000)
        bedarf = REGEN * (PSI_DACH * gr + PSI_WEG * WEGE[q] * (land.area - gr))
        regen[q] = dict(name=QN[q], bedarf_m3=round(bedarf), teich_m2=round(teich), speicher_m3=round(teich * EINSTAU),
                        saldo_m3=round(teich * EINSTAU - bedarf))
    weiten = []
    for y in range(-150, 260, 5):
        L = LineString([(-300, y), (400, y)]); ax = ader_x(y)
        xw = [h["g"].intersection(L).bounds[2] for h in H if h["g"].centroid.x < ax and h["g"].intersects(L)]
        xo = [h["g"].intersection(L).bounds[0] for h in H if h["g"].centroid.x > ax and h["g"].intersects(L)]
        if xw and xo and max(xw) > ax - 60 and min(xo) < ax + 60:
            weiten.append(round(min(xo) - max(xw)))
    becken = [w for w in wasser if w.centroid.y < -200]
    P = dict(dichte=dichte, regen=regen, abstand=abst, schneise_min=min(weiten), schneise_median=sorted(weiten)[len(weiten) // 2],
             becken_m2=round(sum(w.area for w in becken)), haeuser=[dict(id=h["id"], q=h["q"], G=h["G"], m2=round(h["g"].area)) for h in H])
    json.dump(P, open(os.path.join(OUT, "pruefung6.json"), "w"), indent=1, ensure_ascii=False)
    print(f"{len(H)} Häuser; Abstände knapp: {len(abst)}; Kaltluft min {P['schneise_min']} m, typisch {P['schneise_median']} m; Becken {P['becken_m2']} m²")
    for x in abst[:10]:
        print("  ", x)
    tot = 0
    for q, x in dichte.items():
        tot += x["we"]
        print(f"  {x['name']:24s} {x['haeuser']:2d} Häuser {'/'.join(map(str, x['geschosse']))} G  GRZ {x['grz']:.2f} GFZ {x['gfz']:.2f}  BGF {x['bgf']:6d}  WE {x['we']}")
    print("  Summe WE", tot, "Gewerbe EG", dichte.get("1", {}).get("gewerbe_eg"))
    for q, r in regen.items():
        print("  Regen", r)


if __name__ == "__main__":
    main()
