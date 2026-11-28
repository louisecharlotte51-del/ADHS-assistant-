"""
Stand 4 – 3D-Modell als Rhino-Datei (.3dm) aus 3d/szene_k3.json: Häuser und Bestand als geschlossene Extrusionen (Volumen),
Freiraum als Netze je Flächenart, Station mit Blattdach-Netz und Stiel, Loop und Wasserader als Kurven, Bäume als Stamm + Kronenkreis.
Lokale Koordinaten in Metern um (391250, 5813550), z nach oben. In Rhino: Speichern unter -> DWG, falls DWG gebraucht wird.
Aufruf: python3 export_3dm.py -> out4/konzept1_stand4.3dm
"""
import json, os
import rhino3dm as r3

HIER = os.path.dirname(os.path.abspath(__file__))
S = json.load(open(os.path.join(HIER, "3d", "szene_k3.json")))
OX, OY = 391250.0, 5813550.0
FARBE = {"Bebauung": (255, 255, 255), "Kontext": (209, 213, 215), "Station": (200, 155, 100), "Loop": (196, 121, 127),
         "Wasserader": (143, 191, 194), "Baeume": (161, 172, 103), "Menschen": (70, 73, 75)}
FL_FARBE = {"umgebung": (254, 254, 253), "feld": (227, 232, 203), "asphalt": (209, 213, 215), "garten": (247, 245, 238),
            "platz": (242, 236, 214), "wiese": (205, 213, 165), "wald": (161, 172, 103), "wasser": (143, 191, 194),
            "loop": (196, 121, 127), "bruecke": (230, 218, 203)}

m = r3.File3dm()
m.Settings.ModelUnitSystem = r3.UnitSystem.Meters


def ebene(name, rgb):
    l = r3.Layer()
    l.Name = name
    l.Color = (*rgb, 255)
    return m.Layers.Add(l)


def attr(idx, name=None):
    a = r3.ObjectAttributes()
    a.LayerIndex = idx
    if name:
        a.Name = name
    return a


def volumen(ring, z0, z1):
    """Geschlossene Extrusion aus einem Grundriss-Ring (Polylinie auf z0, Höhe z1 - z0)."""
    from shapely.geometry import Polygon as _P
    g = _P(ring).buffer(0).simplify(0.05)                  # doppelte/kollineare Punkte und Selbstschnitte entfernen
    g = max(getattr(g, "geoms", [g]), key=lambda q: q.area)
    ring = list(g.exterior.coords)[:-1]
    pts = [r3.Point3d(x, y, z0) for x, y in ring] + [r3.Point3d(ring[0][0], ring[0][1], z0)]
    kurve = r3.PolylineCurve(pts)
    if kurve.ClosedCurveOrientation(r3.Plane.WorldXY()) == r3.CurveOrientation.Clockwise:
        kurve.Reverse()
    return r3.Extrusion.Create(kurve, z1 - z0, True)


L = {n: ebene(n, c) for n, c in FARBE.items()}
for art, c in FL_FARBE.items():
    L["Freiraum_" + art] = ebene("Freiraum_" + art, c)

n_vol = 0
for h in S["haeuser"]:
    e = volumen(h["ring"], h.get("z0", 0.0), h["h"])
    if e:
        m.Objects.AddExtrusion(e, attr(L["Bebauung"], f'{h["typ"]} {h["g"]}G Q{h["q"]}'))
        n_vol += 1
for h in S["kontext"]:
    e = volumen(h["ring"], 0.0, h["h"])
    if e:
        m.Objects.AddExtrusion(e, attr(L["Kontext"]))

for fl in S["flaechen"]:                                    # Freiraum: Dreiecksnetze je Flächenart
    me = r3.Mesh()
    v = fl["v"]
    for k in range(0, len(v), 2):
        me.Vertices.Add(v[k], v[k + 1], fl["z"])
    f = fl["f"]
    for k in range(0, len(f), 3):
        me.Faces.AddFace(f[k], f[k + 1], f[k + 2])
    me.Normals.ComputeNormals()
    m.Objects.AddMesh(me, attr(L["Freiraum_" + fl["art"]]))

st = S["station"]
if st.get("dach_grid"):                                     # Blattdach als Netz (Gitterschale)
    me = r3.Mesh()
    g = st["dach_grid"]
    for row in g:
        for x, y, z in row:
            me.Vertices.Add(x, y, z)
    nv = len(g[0])
    for i in range(len(g) - 1):
        for j in range(nv - 1):
            me.Faces.AddFace(i * nv + j, (i + 1) * nv + j, (i + 1) * nv + j + 1, i * nv + j + 1)
    me.Normals.ComputeNormals()
    m.Objects.AddMesh(me, attr(L["Station"], "Blattdach"))
for name, ring, z0, z1 in [("Halle", st["halle"], -1.6, 6.4), ("Stiel", st.get("stiel"), 5.6, 6.1), ("Radstation", st["radstation"], -7.5, 0.3)] + \
        [("Kiosk", k, 0.3, 3.6) for k in st["kioske"]]:
    if ring:
        e = volumen(ring, z0, z1)
        if e:
            m.Objects.AddExtrusion(e, attr(L["Station"], name))

for x, y, hh in S["baeume"]:                                # Bäume leicht: Stamm als Linie, Krone als Kreis
    r = max(2.2, hh * 0.28) * 0.8
    m.Objects.AddLine(r3.Point3d(x, y, 0), r3.Point3d(x, y, hh - r), attr(L["Baeume"]))
    m.Objects.AddCircle(r3.Circle(r3.Point3d(x, y, hh - r * 0.75), r), attr(L["Baeume"]))
for x, y, hh in S.get("menschen", []):
    m.Objects.AddLine(r3.Point3d(x, y, 0), r3.Point3d(x, y, hh), attr(L["Menschen"]))

loop = json.load(open(os.path.join(HIER, "loop3.json")))["loop"]
m.Objects.AddCurve(r3.PolylineCurve([r3.Point3d(x - OX, y - OY, 0.2) for x, y in loop]), attr(L["Loop"], "Loop"))

os.makedirs(os.path.join(HIER, "out4"), exist_ok=True)
ziel = os.path.join(HIER, "out4", "konzept1_stand4.3dm")
assert m.Write(ziel, 7), "3dm konnte nicht geschrieben werden"
chk = r3.File3dm.Read(ziel)
print(ziel, "Objekte", len(chk.Objects), "Ebenen", len(chk.Layers), "Volumen Bebauung", n_vol)
