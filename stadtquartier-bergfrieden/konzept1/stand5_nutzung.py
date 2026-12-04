"""
Stand 5 – Nutzungsvorschlag für die Häuser am Quartiersplatz (2.1 und 2.2), gezeichnet auf dem Detailbild der Nutzerin (IMG_7958).
Jedes Haus bekommt eine Treffpunkt-Nutzung im EG (und teils 1. OG), darüber Wohnen. Zuordnung über einen Punkt je Haus.
Ausgabe: out5/nutzung_q2.svg (+ PNG über werkzeuge/shot2.js), out5/nutzung_q2.json. Aufruf: python3 stand5_nutzung.py
"""
import base64, io, json, os, textwrap
import numpy as np
from PIL import Image
from shapely.geometry import shape, Point
from piktos3 import C, FONT

HIER = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HIER, "out5")
NAME = "IMG_7958.png"
M = np.array(json.load(open(os.path.join(OUT, "einpassung.json")))[NAME]["M"])
HS = [shape(f["geometry"]) for f in json.load(open(os.path.join(OUT, "haeuser_nutzerin.geojson")))["features"]]
BOX = (-200, -62, 72, 92)                                   # Weltausschnitt (lokal, m)

# Nr, Punkt im Haus, Name, Farbe, EG, darüber
NUTZUNG = [
    ("N1", (48, 22), "Markthaus", C["ocker"], "EG Markthalle, Bäckerei, Café mit Terrasse in der Sonne",
     "1.–2. OG Gesundheit (Ärzte, Apotheke, Physio), darüber Wohnen. Ecke an der Komturstraße: Bus und Lieferung von außen."),
    ("N2", (6, 34), "Quartiershaus", C["rosahell"], "EG Nachbarschaftscafé, Saal für Feste, Mietküche",
     "1. OG Repair-Café und Werkstätten, Coworking; darüber Wohnen. Träger z. B. Genossenschaft oder Nachbarschaftsverein."),
    ("N3", (-109, 59), "Lernhaus", C["salbei"], "EG + 1. OG Stadtteilbibliothek, Musikschule, Lernräume",
     "Darüber Wohnen für Azubis und Studierende. Liegt am Weg von Q1 zum Platz."),
    ("N4", (-139, -4), "Kita im Park", C["salbeihell"], "Zwei Häuser: Kita (je 80–100 Plätze) + Familienzentrum",
     "Gärten im geschützten Feld, Ausgang direkt in den Park. Darüber Wohnen."),
    ("N5", (-173, 17), "Generationenhaus", C["sandhell"], "EG Pflege-WG und Tagespflege, Gemeinschaftsraum",
     "Darüber Wohnen für Ältere und Familien, ruhige Seite zur Westachse."),
    ("N6", (-85, 8), "Kiosk am Teich", C["rosasehrhell"], "Dein braunes Objekt: Kiosk mit Terrasse und öffentlichem WC",
     "Klein, eingeschossig, offen zum Teich."),
]
ZU_HAUS = {"N4": [(-139, 9), (-140, -18)]}                  # Kita: zwei Häuser


def bild_ausschnitt():
    im = Image.open(os.path.join(HIER, "stand5", "screens", NAME)).convert("RGB")
    ecken = np.array([[BOX[0], BOX[1], 1], [BOX[2], BOX[1], 1], [BOX[0], BOX[3], 1], [BOX[2], BOX[3], 1]]) @ M.T
    x0, y0 = ecken[:, :2].min(0).astype(int); x1, y1 = ecken[:, :2].max(0).astype(int)
    x0, y0 = max(x0, 0), max(y0, 0); x1, y1 = min(x1, im.width), min(y1, im.height)
    return im.crop((x0, y0, x1, y1)), x0, y0


def main():
    im, ox, oy = bild_ausschnitt()
    W, H = im.size
    LEG = 620
    p = lambda x, y: tuple((M @ [x, y, 1])[:2] - [ox, oy])
    buf = io.BytesIO(); im.save(buf, "JPEG", quality=88)
    o = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{W + LEG}" height="{H}" viewBox="0 0 {W + LEG} {H}" font-family=\'{FONT}\'>',
         f'<g id="Plan_Nutzerin"><image width="{W}" height="{H}" href="data:image/jpeg;base64,{base64.b64encode(buf.getvalue()).decode()}"/>'
         f'<rect width="{W}" height="{H}" fill="{C["papier"]}" opacity="0.25"/></g><g id="Nutzungen">']
    daten = []
    for nr, pt, name, farbe, eg, oben in NUTZUNG:
        punkte = ZU_HAUS.get(nr, [pt])
        for q in punkte:
            h = [g for g in HS if g.distance(Point(q)) < 3]
            if h:
                d = "M" + " L".join(f"{u:.1f},{v:.1f}" for u, v in (p(x, y) for x, y in h[0].exterior.coords)) + "Z"
                o.append(f'<path d="{d}" fill="{farbe}" fill-opacity="0.85" stroke="{C["schwarz"]}" stroke-width="2"/>')
            else:                                            # kein Haus (Kiosk): Kreis
                u, v = p(*q)
                o.append(f'<circle cx="{u:.1f}" cy="{v:.1f}" r="34" fill="{farbe}" fill-opacity="0.85" stroke="{C["altrosadunkel"]}" stroke-width="2" stroke-dasharray="6 4"/>')
        u, v = p(*pt)
        o.append(f'<circle cx="{u:.1f}" cy="{v:.1f}" r="19" fill="{C["altrosadunkel"]}" stroke="{C["papier"]}" stroke-width="2.5"/>'
                 f'<text x="{u:.1f}" y="{v + 6:.1f}" font-size="16" font-weight="bold" fill="{C["weiss"]}" text-anchor="middle">{nr}</text>')
        daten.append(dict(nr=nr, name=name, eg=eg, oben=oben))
    o.append("</g>")
    # Legende
    x0, y = W + 28, 52
    o.append(f'<g id="Legende"><rect x="{W}" y="0" width="{LEG}" height="{H}" fill="{C["papier"]}"/>'
             f'<text x="{x0}" y="{y}" font-size="26" font-weight="500" fill="{C["altrosadunkel"]}">Treffpunkt am Quartiersplatz</text>'
             f'<text x="{x0}" y="{y + 28}" font-size="15" fill="{C["anthrazit"]}">Vorschlag für 2.1 und 2.2: unten öffentlich, oben Wohnen.</text>')
    y += 72
    for nr, pt, name, farbe, eg, oben in NUTZUNG:
        o.append(f'<rect x="{x0}" y="{y - 16}" width="30" height="20" fill="{farbe}" stroke="{C["schwarz"]}" stroke-width="1"/>'
                 f'<text x="{x0 + 42}" y="{y}" font-size="17" font-weight="bold" fill="{C["schwarz"]}">{nr} {name}</text>')
        for z in textwrap.wrap(eg + ". " + oben, 62):
            y += 20
            o.append(f'<text x="{x0 + 42}" y="{y}" font-size="14" fill="{C["anthrazit"]}">{z}</text>')
        y += 34
    o.append("</g></svg>")
    HG = max(H, y)                                             # Legende darf länger sein als der Planausschnitt
    o[0] = o[0].replace(f'height="{H}" viewBox="0 0 {W + LEG} {H}"', f'height="{HG}" viewBox="0 0 {W + LEG} {HG}"')
    o = [x.replace(f'<rect x="{W}" y="0" width="{LEG}" height="{H}"', f'<rect x="0" y="0" width="{W + LEG}" height="{HG}" fill="{C["papier"]}"/><rect x="{W}" y="0" width="{LEG}" height="{HG}"') if "Legende" in x else x for x in o]
    open(os.path.join(OUT, "nutzung_q2.svg"), "w", encoding="utf-8").write("".join(o))
    json.dump(daten, open(os.path.join(OUT, "nutzung_q2.json"), "w"), ensure_ascii=False, indent=1)
    print(os.path.join(OUT, "nutzung_q2.svg"), W + LEG, H, "Legende bis y", y)


if __name__ == "__main__":
    main()
