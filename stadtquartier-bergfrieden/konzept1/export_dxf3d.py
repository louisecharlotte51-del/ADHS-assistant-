"""
Stand 4 – eine DXF mit allem: die 2D-Planebenen aus konzept1_stand4.dxf (Baufelder, Wege, Loop, Wasserader ...)
plus das 3D-Modell aus 3d/szene_k3.json als MESH-Körper auf eigenen Ebenen:
  3D_Bebauung, 3D_Kontext, 3D_Freiraum_<Art>, 3D_Station, 3D_Baeume.
Hinweis: die 2D-Ebenen liegen in Weltkoordinaten minus (391250, 5813550) wie das 3D-Modell, beides passt übereinander.
Aufruf: python3 export_dxf3d.py -> out4/konzept1_stand4_komplett.dxf
"""
import json, os
import ezdxf
import shapely
from shapely.geometry import Polygon

HIER = os.path.dirname(os.path.abspath(__file__))
S = json.load(open(os.path.join(HIER, "3d", "szene_k3.json")))
doc = ezdxf.readfile(os.path.join(HIER, "out4", "konzept1_stand4.dxf"))
msp = doc.modelspace()
# keine weißen Ebenen: auf weißem Hintergrund wären sie unsichtbar
FARBE = {"3D_Bebauung": (100, 104, 108), "3D_Kontext": (175, 178, 180), "3D_Station": (200, 155, 100), "3D_Baeume": (106, 115, 64)}
FL = {"umgebung": (228, 228, 224), "feld": (227, 232, 203), "asphalt": (209, 213, 215), "garten": (232, 236, 214), "platz": (230, 218, 203),
      "wiese": (205, 213, 165), "wald": (161, 172, 103), "wasser": (143, 191, 194), "loop": (196, 121, 127), "bruecke": (230, 218, 203)}
for n, c in list(FARBE.items()) + [("3D_Freiraum_" + a, c) for a, c in FL.items()]:
    if n not in doc.layers:
        doc.layers.add(n, true_color=ezdxf.colors.rgb2int(c))


def mesh(ebene, verts, faces):
    m = msp.add_mesh(dxfattribs={"layer": ebene})
    with m.edit_data() as d:
        d.vertices = verts
        d.faces = faces
    return m


def koerper(ebene, ring, z0, z1):
    """Geschlossenes Prisma: Wände als Vierecke, Boden und Dach als Dreiecke (constrained Delaunay, auch für L-Formen)."""
    g = Polygon(ring).buffer(0).simplify(0.05)
    g = max(getattr(g, "geoms", [g]), key=lambda q: q.area)
    r = list(g.exterior.coords)[:-1]
    n = len(r)
    verts = [(x, y, z0) for x, y in r] + [(x, y, z1) for x, y in r]
    faces = [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)]
    idx = {(round(x, 3), round(y, 3)): i for i, (x, y) in enumerate(r)}
    for t in shapely.constrained_delaunay_triangles(g).geoms:
        ids = [idx.get((round(x, 3), round(y, 3))) for x, y in list(t.exterior.coords)[:3]]
        if None not in ids:
            faces += [tuple(ids[::-1]), tuple(i + n for i in ids)]
    mesh(ebene, verts, faces)


for h in S["haeuser"]:
    koerper("3D_Bebauung", h["ring"], h.get("z0", 0.0), h["h"])
for h in S["kontext"]:
    koerper("3D_Kontext", h["ring"], 0.0, h["h"])
for fl in S["flaechen"]:
    v = fl["v"]
    mesh("3D_Freiraum_" + fl["art"], [(v[k], v[k + 1], fl["z"]) for k in range(0, len(v), 2)],
         [tuple(fl["f"][k:k + 3]) for k in range(0, len(fl["f"]), 3)])
st = S["station"]
g = st["dach_grid"]
nv = len(g[0])
mesh("3D_Station", [tuple(p) for row in g for p in row],
     [(i * nv + j, (i + 1) * nv + j, (i + 1) * nv + j + 1, i * nv + j + 1) for i in range(len(g) - 1) for j in range(nv - 1)])
for ring, z0, z1 in [(st["halle"], -1.6, 6.4), (st["radstation"], -7.5, 0.3)] + ([(st["stiel"], 5.6, 6.1)] if st.get("stiel") else []) + \
        [(k, 0.3, 3.6) for k in st["kioske"]]:
    koerper("3D_Station", ring, z0, z1)
for x, y, hh in S["baeume"]:                                # Bäume leicht: Stamm als Linie, Krone als Kreis
    r = max(2.2, hh * 0.28) * 0.8
    msp.add_line((x, y, 0), (x, y, hh - r), dxfattribs={"layer": "3D_Baeume"})
    msp.add_circle((x, y, hh - r * 0.75), r, dxfattribs={"layer": "3D_Baeume"})

ziel = os.path.join(HIER, "out4", "konzept1_stand4_komplett.dxf")
doc.saveas(ziel)
chk = ezdxf.readfile(ziel)
from collections import Counter
print(ziel, dict(Counter(e.dxf.layer.split("_")[0] if e.dxf.layer.startswith("3D") else "2D" for e in chk.modelspace())))
assert sum(1 for e in chk.modelspace() if e.dxf.layer == "3D_Bebauung") == len(S["haeuser"])
