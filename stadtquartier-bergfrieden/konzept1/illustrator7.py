"""
Stand 7 – alle SVGs (Schnitte, Einzelpiktos, Reihen als Vorschau) als Illustrator-taugliche Kopie nach out7/illustrator/ + ZIP.
Was Illustrator anders liest als der Browser und hier umgebaut wird:
  - Maße in pt statt mm (Illustrator rechnet intern in pt; so stimmt der Maßstab 1:500 sicher), Skalierung je oberster Gruppe,
    damit die obersten Gruppen in Illustrator eigene Ebenen bleiben
  - weiße Schrift-Freistellung (paint-order) → zwei Textobjekte: weiße Kontur darunter, Schrift darüber
  - letter-spacing in em → absoluter Wert
  - verschachtelte <svg> (Gesamtblatt) → Gruppen mit translate/scale
Aufruf: python3 illustrator7.py   (nach schnitte7.py, piktos7.py)
"""
import glob, os, re, shutil, xml.etree.ElementTree as ET

HIER = os.path.dirname(os.path.abspath(__file__))
O7 = os.path.join(HIER, "out7")
ZIEL = os.path.join(O7, "illustrator")
NS = "http://www.w3.org/2000/svg"
ET.register_namespace("", NS)
PT_JE_MM = 72 / 25.4
QUELLEN = [("Schnitte", "schnitt_*_500*.svg"), ("Schnitte", "schnittfuehrung_M2000.svg"), ("Uebersicht", "uebersicht_hoefe.svg"), ("Piktos_Reihen_Vorschau", "pikto_axo/pikto_*.svg"),
           *[(f"Piktos_einzeln/{s}", f"pikto_ai_axo/{s}/*.svg") for s in "KVRTUOWN"]]


def tag(e):
    return e.tag.split("}")[-1]


def zahl(s):
    return float(re.match(r"[-\d.]+", s).group())


def schrift(e, eltern):
    while e is not None:
        if e.get("font-size"):
            return zahl(e.get("font-size"))
        e = eltern.get(e)
    return None


def umbauen(pfad):
    baum = ET.parse(pfad)
    root = baum.getroot()
    eltern = {k: p for p in root.iter() for k in p}
    # verschachtelte <svg> → <g transform>
    for e in list(root.iter()):
        if e is not root and tag(e) == "svg":
            vb = [float(v) for v in e.get("viewBox").split()]
            f = float(e.get("width")) / vb[2]
            x, y = float(e.get("x", 0)), float(e.get("y", 0))
            for a in ("x", "y", "width", "height", "viewBox"):
                e.attrib.pop(a, None)
            e.tag = f"{{{NS}}}g"
            e.set("transform", f"translate({x:.3f},{y:.3f}) scale({f:.5f}) translate({-vb[0]:.3f},{-vb[1]:.3f})")
    # Freistellung: Textkopie mit weißer Kontur darunter, Original ohne Kontur darüber
    halo = 0
    for e in list(root.iter()):
        if tag(e) == "text" and e.get("paint-order") == "stroke":
            p = eltern[e]
            kopie = ET.fromstring(ET.tostring(e))
            kopie.attrib.pop("paint-order")
            kopie.tail = None
            for a in ("paint-order", "stroke", "stroke-width", "stroke-linejoin"):
                e.attrib.pop(a, None)
            p.insert(list(p).index(e), kopie)
            halo += 1
    # letter-spacing in em → absolut
    for e in root.iter():
        ls = e.get("letter-spacing", "")
        if ls.endswith("em"):
            fs = schrift(e, eltern)
            if fs:
                e.set("letter-spacing", f"{float(ls[:-2]) * fs:.3f}")
            else:
                e.attrib.pop("letter-spacing")
    # mm → pt: Zeichenfläche in pt, jede oberste Gruppe skaliert (bleibt so eine Ebene in Illustrator)
    vb = [float(v) for v in root.get("viewBox").split()]
    breite_mm, hoehe_mm = zahl(root.get("width")), zahl(root.get("height"))
    assert root.get("width").endswith("mm"), pfad
    f = breite_mm / vb[2] * PT_JE_MM
    root.set("width", f"{breite_mm * PT_JE_MM:.3f}pt")
    root.set("height", f"{hoehe_mm * PT_JE_MM:.3f}pt")
    root.set("viewBox", f"0 0 {breite_mm * PT_JE_MM:.3f} {hoehe_mm * PT_JE_MM:.3f}")
    skal = f"scale({f:.6f}) translate({-vb[0]:.3f},{-vb[1]:.3f})"
    for i, e in enumerate(list(root)):
        if tag(e) == "defs":
            continue
        if tag(e) == "g":
            e.set("transform", skal + (" " + e.get("transform") if e.get("transform") else ""))
        else:                                          # lose Elemente oben (z. B. Titel) in eine skalierte Gruppe
            g = ET.Element(f"{{{NS}}}g", {"transform": skal})
            root.remove(e)
            root.insert(i, g)
            g.append(e)
    return baum, halo


def main():
    if os.path.isdir(ZIEL):
        shutil.rmtree(ZIEL)
    n = 0
    for ordner, muster in QUELLEN:
        os.makedirs(os.path.join(ZIEL, ordner), exist_ok=True)
        for q in sorted(glob.glob(os.path.join(O7, muster))):
            baum, halo = umbauen(q)
            ziel = os.path.join(ZIEL, ordner, os.path.basename(q))
            baum.write(ziel, encoding="utf-8", xml_declaration=True)
            ET.parse(ziel)                                 # Selbstprüfung: gültiges XML
            assert "paint-order" not in open(ziel, encoding="utf-8").read(), ziel
            n += 1
    shutil.make_archive(os.path.join(O7, "illustrator_stand7"), "zip", ZIEL)
    print(n, "SVGs →", ZIEL, "+ illustrator_stand7.zip")


if __name__ == "__main__":
    main()
