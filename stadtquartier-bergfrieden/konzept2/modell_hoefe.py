"""
Konzept II „Höfe“ – 3D-Szene nach dem Regelwerk der Nutzerin (Suedring3_regeln.pdf) und 3DM-Export.
Regeln (Annahmen in REGEL, hier ändern):
  - an der Straßenseite feste Bebauung (so gezeichnet), je nach Hoftyp offener oder geschlossener (so gezeichnet)
  - je nach Hoftyp EG-Tiefe und -Höhe: Gewerbehof/Werkhof EG 5,0 m, darüber 3 m Rücksprung zum Hof („tiefere EG-Geschosse“)
  - Geschosse je Hoftyp: Gewerbehof 6, Naturhof 5, Werkhof 5, Tempelhof 5, Nachbarschaftshof 4, Gartenhof 4, sonst 5
  - EG-Aktivität (rote Zickzacklinien) → EG als eigener Körper (Ebene EG_Aktivitaet)
  - Quartiersgaragen in Neubaublöcken: Parkdeck 2 G im Hof mit Gründach; auf Bestandsflächen nur als Fläche
Ausgabe: out/szene_hoefe.json (für blender_hoefe.py), out/konzept2_hoefe.3dm (Ebenen je Hoftyp, Volumen geschlossen).
Lokale Koordinaten in m um (391250, 5813550) wie Konzept I. Aufruf: python3 modell_hoefe.py   (nach einlesen_pdf.py)
"""
import json, os
import rhino3dm as r3
from shapely import constrained_delaunay_triangles
from shapely.geometry import Polygon, Point
from shapely.ops import unary_union

HIER = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HIER, "out")
D = json.load(open(os.path.join(OUT, "hoefe.json")))
REGEL = {"Gewerbehof": (6, 5.0, 3.0), "Werkhof": (5, 5.0, 3.0), "Naturhof": (5, 4.2, 0), "Tempelhof": (5, 4.2, 0),
         "Nachbarschaftshof": (4, 4.2, 0), "Gartenhof": (4, 4.2, 0), "Platz": (5, 4.2, 0), "Sport": (5, 4.2, 0), "ohne Hof": (5, 4.2, 0)}
OG = 3.1
HOF_FARBE = {"Gewerbehof": (255, 237, 194), "Werkhof": (255, 222, 191), "Naturhof": (204, 217, 171), "Nachbarschaftshof": (214, 232, 240),
             "Gartenhof": (230, 240, 200), "Tempelhof": (252, 237, 232), "Platz": (250, 219, 209), "Sport": (245, 168, 153)}

P = lambda ring: Polygon(ring).buffer(0)
TEILE = lambda g: [q for q in getattr(g, "geoms", [g]) if q.geom_type == "Polygon" and q.area > 4]
NEU = unary_union([P(h["ring"]) for h in D["haeuser"]])
HOEFE = [(h["typ"], P(h["ring"]).difference(NEU)) for h in D["hoefe"]]   # Hofflächen reichen im PDF teils unter die Häuser
HOEFE = [(t, g) for t, g in HOEFE if not g.is_empty]
HOF_TYPEN = [(t, g) for t, g in HOEFE if t not in ("Platz", "Sport")]


def hoftyp(g):
    """Typ des Hofs, an dem das Haus steht (nächster Hof bis 20 m; Höfe vor Plätzen)."""
    for kandidaten in (HOF_TYPEN, HOEFE):
        t, h = min(kandidaten, key=lambda th: th[1].distance(g))
        if h.distance(g) < 20:
            return t, h
    return "ohne Hof", None


def koerper():
    out = []
    for h in D["haeuser"]:
        g = P(h["ring"])
        if g.centroid.y > 440:                                       # Bahnhof über den Gleisen (Halle)
            out.append(dict(ring=list(g.exterior.coords), z0=0, z1=8.0, ebene="Station", name="Bahnhof"))
            continue
        typ, hof = hoftyp(g)
        G, eg, ruecksprung = REGEL[typ]
        top = eg + (G - 1) * OG
        ebene_eg = "EG_Aktivitaet" if h["eg_aktiv"] else "EG_" + typ
        out.append(dict(ring=list(g.exterior.coords), z0=0, z1=eg, ebene=ebene_eg, name=f"{typ} EG", typ=typ, G=G))
        oben = g.difference(hof.buffer(ruecksprung, join_style=2)) if (ruecksprung and hof is not None) else g
        for q in [q for q in TEILE(oben) if not q.buffer(-2.5).is_empty]:      # Reste schmaler als 5 m entfallen
            out.append(dict(ring=list(q.exterior.coords), z0=eg, z1=top, ebene="OG_" + typ, name=f"{typ} {G} G", typ=typ, G=G))
    neu = unary_union([P(h["ring"]) for h in D["haeuser"]])
    for gr in D["garagen"]:
        g = P(gr)
        if g.intersection(neu).area > 0.05 * g.area:                 # Neubaublock: Parkdeck im Hof
            for q in [q for q in TEILE(g.difference(neu.buffer(1.0))) if q.area > 150]:   # Splitter zwischen Häusern weg
                out.append(dict(ring=list(q.exterior.coords), z0=0, z1=6.0, ebene="Quartiersgarage", name="Quartiersgarage 2 G, Gründach"))
    return out


def kontext():
    """Bestand mit Höhen aus Konzept I (ohne Flächen, auf denen jetzt Neubau steht)."""
    S = json.load(open(os.path.join(HIER, "..", "konzept1", "3d", "szene_k3.json")))
    neu = unary_union([P(h["ring"]) for h in D["haeuser"]]).buffer(2)
    return [k for k in S["kontext"] if not P(k["ring"]).intersects(neu)]


def dreiecke(g):
    v, f = [], []
    for t in constrained_delaunay_triangles(g).geoms:
        k = len(v)
        v += list(t.exterior.coords)[:3]
        f += [k, k + 1, k + 2]
    return v, f


def flaechen():
    out = []
    for rang, b in enumerate(sorted(D["boden"], key=lambda b: b["ordnung"])):
        g = P(b["ring"])
        if g.area > 2:
            v, f = dreiecke(g)
            out.append(dict(v=v, f=f, z=0.01 + rang * 0.0008, farbe=[int(c * 255) for c in b["farbe"]], ebene="Boden"))
    for t, hof in HOEFE:
        for g in TEILE(hof):
            v, f = dreiecke(g)
            out.append(dict(v=v, f=f, z=0.25, farbe=list(HOF_FARBE[t]), ebene="Hof_" + t))
    for gr in D["garagen"]:
        v, f = dreiecke(P(gr))
        out.append(dict(v=v, f=f, z=0.27, farbe=[178, 145, 135], ebene="Quartiersgarage_Flaeche"))
    return out


def kennwerte(ks):
    bgf = {}
    for k in ks:
        if k.get("typ"):
            g = P(k["ring"])
            n = round((k["z1"] - k["z0"]) / (OG if k["z0"] > 0 else k["z1"]))
            bgf[k["typ"]] = bgf.get(k["typ"], 0) + g.area * max(n, 1)
    return {t: round(v) for t, v in bgf.items()}


def rhino(ks, kon, fl, baeume=None, ziel=None):
    m = r3.File3dm()
    m.Settings.ModelUnitSystem = r3.UnitSystem.Meters
    ebenen = {}

    def ebene(name, rgb):
        if name not in ebenen:
            l = r3.Layer(); l.Name = name; l.Color = (*rgb, 255)
            ebenen[name] = m.Layers.Add(l)
        return ebenen[name]

    def attr(name, rgb, objname=None):
        a = r3.ObjectAttributes(); a.LayerIndex = ebene(name, rgb)
        if objname:
            a.Name = objname
        return a

    def volumen(ring, z0, z1):
        g = P(ring).simplify(0.05)
        g = max(TEILE(g) or [g], key=lambda q: q.area)
        rr = list(g.exterior.coords)[:-1]
        kurve = r3.PolylineCurve([r3.Point3d(x, y, z0) for x, y in rr] + [r3.Point3d(rr[0][0], rr[0][1], z0)])
        if kurve.ClosedCurveOrientation(r3.Plane.WorldXY()) == r3.CurveOrientation.Clockwise:
            kurve.Reverse()
        return r3.Extrusion.Create(kurve, z1 - z0, True)

    farbe = lambda e: (240, 150, 160) if e in ("EG_Aktivitaet", "EG_Gewerbe") else (178, 145, 135) if e.startswith("Quartiers") else (200, 155, 100) if e == "Station" \
        else HOF_FARBE.get(e.split("_", 1)[-1], (255, 255, 255))
    n = 0
    for k in ks:
        e = volumen(k["ring"], k["z0"], k["z1"])
        if e:
            m.Objects.AddExtrusion(e, attr(k["ebene"], farbe(k["ebene"]), k["name"])); n += 1
    for k in kon:
        e = volumen(k["ring"], 0.0, k["h"])
        if e:
            m.Objects.AddExtrusion(e, attr("Kontext_Bestand", (209, 213, 215)))
    for f in fl:
        me = r3.Mesh()
        for x, y in f["v"]:
            me.Vertices.Add(x, y, f["z"])
        for i in range(0, len(f["f"]), 3):
            me.Faces.AddFace(f["f"][i], f["f"][i + 1], f["f"][i + 2])
        me.Normals.ComputeNormals()
        name = f["ebene"] if f["ebene"] != "Boden" else "Boden_{:02x}{:02x}{:02x}".format(*f["farbe"])
        m.Objects.AddMesh(me, attr(name, tuple(f["farbe"])))
    for x, y, r in (D["baeume"] if baeume is None else baeume):
        hh = max(6.0, r * 2.2)
        m.Objects.AddLine(r3.Point3d(x, y, 0), r3.Point3d(x, y, hh - r), attr("Baeume", (161, 172, 103)))
        m.Objects.AddCircle(r3.Circle(r3.Point3d(x, y, hh - r * 0.6), r), attr("Baeume", (161, 172, 103)))
    ziel = ziel or os.path.join(OUT, "konzept2_hoefe.3dm")
    assert m.Write(ziel, 7), "3dm konnte nicht geschrieben werden"
    chk = r3.File3dm.Read(ziel)
    print(ziel, "Objekte", len(chk.Objects), "Ebenen", len(chk.Layers), "Volumen Neubau", n)


def main():
    ks, kon, fl = koerper(), kontext(), flaechen()
    assert all(k["z1"] > k["z0"] for k in ks)
    bgf = kennwerte(ks)
    print("Körper", len(ks), "Kontext", len(kon), "Flächen", len(fl), "BGF je Hoftyp", bgf, "Summe", sum(bgf.values()))
    json.dump(dict(koerper=ks, kontext=kon, flaechen=fl, baeume=D["baeume"], bgf=bgf), open(os.path.join(OUT, "szene_hoefe.json"), "w"))
    rhino(ks, kon, fl)


if __name__ == "__main__":
    main()
