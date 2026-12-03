"""
Stand 7 – 3D-Szene + Rhino-Datei aus dem Plan „Grüne Adern“ 1:1000 (out7/plan7.json). Muster: stand6_modell.py.
  Höhen aus den römischen Ziffern: EG 4,2 m, OG 3,1 m; an der Gewerbeader (West, oberhalb y = 84) EG 5,0 m Gewerbe.
Ausgabe: out7/szene7.json, out7/konzept1_stand7.3dm. Danach:
  python3 ../konzept2/blender_hoefe.py --szene out7/szene7.json --ziel out7/konzept1_stand7 --mitte 40,40 --breite 700 --render
"""
import json, os, sys
from shapely.geometry import Polygon
from shapely.ops import unary_union

HIER = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HIER, "..", "konzept2"))
import modell_hoefe as MH                                                     # noqa: E402
from stand6_modell import kontext as _kontext                                 # noqa: E402

OUT = os.path.join(HIER, "out7")
D = json.load(open(os.path.join(OUT, "plan7.json")))
EG_GEWERBE, EG, OG, ACHSE_X, GEWERBE_Y = 5.0, 4.2, 3.1, 74, 84


def zone(g):
    x, y = g.centroid.x, g.centroid.y
    if y < -200:
        return "Stadtbad_Niere"
    if x > ACHSE_X:
        return "Gartenader" if y > -75 else "Waterfront_Eventhalle"
    return "Gewerbeader" if y > GEWERBE_Y else "Wasserader" if y < -45 else "Kapillaren_Mitte"


def hoehe(G, gewerbe):
    return (EG_GEWERBE if gewerbe else EG) + (G - 1) * OG


def koerper():
    global VORNE_IDS, SONDER
    from piktos7 import VORNE_IDS, SCHULE_IDS, HALLE_ID, BAD_IDS          # gleiche Regel wie im Nutzungs-Pikto
    SONDER = SCHULE_IDS | BAD_IDS | {HALLE_ID}
    out = []
    for h in D["haeuser"]:
        g = Polygon(h["ring"]).buffer(0)
        z, G = zone(g), h["G"]
        ring = list(g.exterior.coords)
        if (z == "Gewerbeader" or h["id"] in VORNE_IDS) and h["id"] not in SONDER:      # Gewerbe im EG: oben an der Gewerbeader + vorne an den Achsen
            out.append(dict(ring=ring, z0=0, z1=EG_GEWERBE, ebene="EG_Gewerbe", name="Gewerbe EG", typ=z, G=G, id=h["id"]))
            out.append(dict(ring=ring, z0=EG_GEWERBE, z1=hoehe(G, True), ebene="OG_" + z, name=f"{z} {G} G", typ=z, G=G, id=h["id"]))
        else:
            out.append(dict(ring=ring, z0=0, z1=hoehe(G, False), ebene="Bebauung_" + z, name=f"{z} {G} G", typ=z, G=G, id=h["id"]))
    return out


def kontext():
    neu = unary_union([Polygon(h["ring"]).buffer(0) for h in D["haeuser"]]).buffer(3)
    import stand6_modell as S6
    S6.D = dict(D, station=[])                                                # Bestand ohne die neuen Häuser
    return [k for k in _kontext() if not Polygon(k["ring"]).buffer(0).intersects(neu)]


def flaechen():
    out = []
    for rang, b in enumerate(sorted(D["boden"], key=lambda b: b["ordnung"])):
        for t in MH.TEILE(Polygon(b["ring"]).buffer(0)):
            if t.area > 2:
                v, f = MH.dreiecke(t)
                out.append(dict(v=v, f=f, z=0.01 + rang * 0.0008 + (0.02 if b["wasser"] else 0), farbe=[int(c * 255) for c in b["farbe"]],
                                ebene="Wasser" if b["wasser"] else "Boden"))
    return out


def main():
    ks, kon, fl = koerper(), kontext(), flaechen()
    assert all(k["z1"] > k["z0"] for k in ks)
    bgf = {}
    for k in ks:
        if k["ebene"] != "EG_Gewerbe":
            n = k["G"] - 1 if k["ebene"].startswith("OG_") else k["G"]
            bgf[k["typ"]] = bgf.get(k["typ"], 0) + round(Polygon(k["ring"]).area * n)
        else:
            bgf["Gewerbe_EG"] = bgf.get("Gewerbe_EG", 0) + round(Polygon(k["ring"]).area)
    print("Körper", len(ks), "Kontext", len(kon), "Flächen", len(fl), "Bäume", len(D["baeume"]), "BGF", bgf, "Summe", sum(bgf.values()))
    json.dump(dict(koerper=ks, kontext=kon, flaechen=fl, baeume=D["baeume"], bgf=bgf), open(os.path.join(OUT, "szene7.json"), "w"))
    MH.rhino(ks, kon, fl, baeume=D["baeume"], ziel=os.path.join(OUT, "konzept1_stand7.3dm"))


if __name__ == "__main__":
    main()
