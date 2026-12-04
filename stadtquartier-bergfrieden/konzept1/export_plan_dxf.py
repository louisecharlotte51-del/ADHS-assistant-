"""
Stand 4 – Plan-DXF, die aussieht wie der Lageplan: Flächen als Schraffur (HATCH, Vollfüllung) in den Farben des Designsystems,
Häuser weiß gefüllt mit schwarzer Kontur, Bestand grau, Loop altrosa, Wasserader aqua, Bäume als Kreise.
Gleicher Nullpunkt wie konzept1_stand4_komplett.dxf (Weltkoordinaten minus 391250 / 5813550), Einheit Meter.
Aufruf: python3 export_plan_dxf.py -> out4/konzept1_stand4_plan.dxf
"""
import os, json
import ezdxf
from shapely.geometry import LineString, box
from shapely.ops import unary_union
import plaene3 as P

OX, OY = 391250.0, 5813550.0
HIER = os.path.dirname(os.path.abspath(__file__))
CLIP = box(390880, 5813120, 391660, 5814250)
F = P.F
hx = lambda h: tuple(int(h.lstrip("#")[i:i + 2], 16) for i in (0, 2, 4))

doc = ezdxf.new("R2013", setup=True)
doc.units = ezdxf.units.M
msp = doc.modelspace()
EBENEN = {}


def ebene(name, farbe):
    if name not in EBENEN:
        doc.layers.add(name, true_color=ezdxf.colors.rgb2int(hx(farbe)))
        EBENEN[name] = farbe
    return name


def lokal(coords):
    return [(x - OX, y - OY) for x, y in coords]


def flaeche(g, name, farbe, kontur=None):
    """Polygon(e) als Vollschraffur; Löcher bleiben frei. kontur = Linienfarbe für einen Umriss (optional)."""
    g = g.intersection(CLIP)
    for p in getattr(g, "geoms", [g]):
        if p.geom_type != "Polygon" or p.area < 0.5:
            continue
        h = msp.add_hatch(dxfattribs={"layer": ebene(name, farbe)})
        h.rgb = hx(farbe)
        h.paths.add_polyline_path(lokal(p.exterior.coords), is_closed=True, flags=ezdxf.const.BOUNDARY_PATH_EXTERNAL)
        for r in p.interiors:
            h.paths.add_polyline_path(lokal(r.coords), is_closed=True, flags=ezdxf.const.BOUNDARY_PATH_OUTERMOST)
        if kontur:
            linie(p.exterior, name + "_Kontur", kontur)


def linie(l, name, farbe, breite=0.0):
    l = l.intersection(CLIP) if hasattr(l, "intersection") else l
    for s in getattr(l, "geoms", [l]):
        if s.is_empty:
            continue
        cs = s.coords if s.geom_type in ("LineString", "LinearRing") else s.exterior.coords
        msp.add_lwpolyline(lokal(cs), dxfattribs={"layer": ebene(name, farbe), "const_width": breite})


PL, ST, F3, U = P.PL, P.ST, P.F3, P.U
strassen = unary_union([g.buffer(PL.BREITE(n) / 2, cap_style=2) for n, g in PL.STRASSEN.items()] +
                       [F3.WEST2.buffer(4, cap_style=2), PL.E.KOMTUR_ACHSE.buffer(11, cap_style=2).intersection(P.GEBIET.buffer(30))])
# Grund (wie plaene3.grund)
flaeche(PL.E.FELD, "Tempelhofer_Feld", F["salbeihell"])
flaeche(ST.EINSCHNITT.union(ST.A100_TROG), "Gleise_A100", F["grau05"], kontur=F["grau40"])
flaeche(PL.WASSER, "Wasser", F["aqua"])
flaeche(strassen.difference(F3.PLAETZE), "Strassen", F["wassergrau"])
flaeche(F3.PLAETZE.union(U.UFERWEG), "Plaetze", F["sandhell"])
flaeche(unary_union([g for n, g in P.PARKS]).union(PL.ACHSE_EW).difference(F3.WALD), "Parks", F["salbei"])
flaeche(F3.WALD, "Wald", F["oliv"])
# Felder: Freiraum in der Grünraum-Qualität des Quartiers, privat 3 m weiß
privat = unary_union([h["geo"].buffer(3, join_style=2) for h in P.HS if h["typ"] in ("villa", "waldhaus", "terrasse", "gartenzeile", "rand")])
privat = privat.intersection(P.FELD_U).difference(P.GEB)
for n, q, Pf in F3.FELDER:
    flaeche(Pf.difference(P.GEB).difference(privat).difference(F3.PLAETZE), f"Gruenraum_{P.GRUEN[q][1]}", P.GRUEN[q][0])
flaeche(privat, "Privat_3m", "#FFFFFF")
for n, q, Pf in F3.FELDER:
    for l, art in P.kanten_art(Pf):
        linie(l, "Baulinie" if art == "baulinie" else "Baugrenze", F["schwarz"])
    c = Pf.representative_point()
    msp.add_text(n, height=4, dxfattribs={"layer": ebene("Text", F["anthrazit"])}).set_placement((c.x - OX, c.y - OY))
# Bestand, Station, Neubau
for g, nm in PL.KONTEXT:
    flaeche(g, "Bestand", F["grau05"], kontur=F["grau40"])
flaeche(ST.STIEL, "Station", "#FFFFFF", kontur=F["schwarz"])
flaeche(ST.DACH, "Station", "#FFFFFF", kontur=F["schwarz"])
for a in ST.ADERN:
    linie(a.intersection(ST.DACH), "Station_Adern", F["schwarz"])
for h in P.HS:
    farbe = {"werkhalle": F["salbeihell"], "schulhalle": F["sandhell"]}.get(h["typ"], "#FFFFFF")
    flaeche(h["geo"], "Neubau", farbe, kontur=F["schwarz"])
    c = h["geo"].representative_point()
    msp.add_text(f'{h["g"]}', height=2.2, dxfattribs={"layer": ebene("Geschosse", F["grau60"])}).set_placement((c.x - OX, c.y - OY))
# Bewegung und Wasser
linie(F3.LOOP, "Loop", F["altrosa"], breite=3.0)
linie(F3.WASSERADER, "Wasserader", F["aqua"], breite=2.4)


class _Bl:                                                    # plaene3.baeume braucht nur bl.clip
    clip = CLIP


for p, r in P.baeume(_Bl, aus=P.GEB.buffer(2)):
    msp.add_circle((p.x - OX, p.y - OY), r, dxfattribs={"layer": ebene("Baeume", F["olivdunkel"])})

ziel = os.path.join(HIER, "out4", "konzept1_stand4_plan.dxf")
doc.saveas(ziel)
from collections import Counter
chk = ezdxf.readfile(ziel)
z = Counter(e.dxf.layer for e in chk.modelspace())
assert z["Neubau"] == len(P.HS) and z["Gruenraum_Garten"] > 0, z
print(ziel, dict(z))
