"""
Stand 6 – alle Konzept-Piktos (K, W, S, M; ohne P) auf einem Blatt 130 × 90 cm quer, Designsystem wie die Blätter.
Die Einzelkacheln aus out6/pikto_ai/<Serie>/ werden als Vektoren eingebettet (Gruppen je Kachel, für Illustrator).
Ausgabe: out6/blatt_piktos_130x90.svg/.pdf/.png und dasselbe skaliert auf A3 quer: out6/blatt_piktos_A3.svg/.pdf/.png. Aufruf: python3 blatt_piktos6.py   (nach piktos6.py)
"""
import os, re, subprocess
from piktos3 import C, FONT

HIER = os.path.dirname(os.path.abspath(__file__))
AI = os.path.join(HIER, "out6", "pikto_ai")
ZIEL = os.path.join(HIER, "out6", "blatt_piktos_130x90.svg")
W, H, RAND = 1300, 900, 40                                 # mm
SPALTE, KB, KH, LUECKE = 210, 150, 178, 14                 # Titelspalte, Kachel 150 mm breit, unten bis unter den Text (356 von 390)
REIHEN = [("K", "Herzkreislauf", "Das Quartier funktioniert wie ein Körper"),
          ("W", "Wasser", "Trocken und nach Starkregen"),
          ("S", "Besondere Orte", "Wo das Quartier sich trifft"),
          ("M", "Vom Gewerbe zum Wald", "Die Körnung wird nach Süden feiner")]
UNTER = "Stand 6 · auf dem überarbeiteten Plan · Herzkreislauf, Wasser, Besondere Orte, Vom Gewerbe zum Wald"


def kachel(serie, datei, x, y):
    s = open(os.path.join(AI, serie, datei), encoding="utf-8").read()
    s = re.sub(r'^<svg [^>]*>', f'<svg x="{x}" y="{y}" width="{KB}" height="{KH}" viewBox="0 0 300 356">', s)
    name = datei[:-4]
    return f'<g id="{name}">' + re.sub(r'id="(Kachel|Grafik|Rahmen|Text)"', lambda m: f'id="{name}_{m.group(1)}"', s) + "</g>"


def text(x, y, s, size, farbe=C["altrosadunkel"], weight=None):
    return f'<text x="{x}" y="{y}" font-size="{size}" fill="{farbe}"' + (f' font-weight="{weight}"' if weight else "") + f">{s}</text>"


def main():
    o = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}mm" height="{H}mm" viewBox="0 0 {W} {H}" font-family=\'{FONT}\'>',
         f'<rect width="{W}" height="{H}" fill="{C["papier"]}"/>',
         text(RAND, RAND + 22, "Piktogramme Konzept I „Grüne Adern“", 26, weight="500"),
         text(RAND, RAND + 40, UNTER, 11)]
    y0 = RAND + 58
    hoehe = (H - y0 - RAND) / len(REIHEN)
    assert KH <= hoehe, "Kacheln passen nicht in die Blatthöhe"
    for r, (serie, titel, unter) in enumerate(REIHEN):
        y = y0 + r * hoehe
        o.append(f'<g id="Reihe_{serie}">' + text(RAND, y + 14, serie, 30, weight="bold") + text(RAND, y + 32, titel, 15, weight="500")
                 + text(RAND, y + 46, unter, 9.5, C["anthrazit"]))
        dateien = sorted(f for f in os.listdir(os.path.join(AI, serie)) if f.endswith(".svg"))
        assert len(dateien) == 6, (serie, dateien)
        for i, f in enumerate(dateien):
            o.append(kachel(serie, f, RAND + SPALTE + i * (KB + LUECKE), y))
        o.append("</g>")
    assert RAND + SPALTE + 6 * KB + 5 * LUECKE <= W - RAND + 1, "Kacheln passen nicht in die Blattbreite"
    o.append("</svg>")
    svg = "".join(o)
    hoch = W * 297 / 420                                  # A3 quer: gleiches Blatt, nur skaliert (Seitenverhältnis fast gleich)
    a3 = (svg.replace(o[0], f'<svg xmlns="http://www.w3.org/2000/svg" width="420mm" height="297mm" viewBox="0 0 {W} {hoch:.2f}" '
                            f'font-family=\'{FONT}\'><rect width="{W}" height="{hoch:.2f}" fill="{C["papier"]}"/>'
                            f'<g transform="translate(0,{(hoch - H) / 2:.2f})">', 1)[:-len("</svg>")] + "</g></svg>")
    for ziel, inhalt in ((ZIEL, svg), (ZIEL.replace("130x90", "A3"), a3)):
        open(ziel, "w", encoding="utf-8").write(inhalt)
        print(ziel)
        subprocess.run(["node", os.path.join(HIER, "werkzeuge", "svg_pdf.js"), os.path.dirname(ziel), ziel], check=True)
        subprocess.run(["node", os.path.join(HIER, "werkzeuge", "shot2.js"), "3000", ziel.replace(".svg", ".png"), ziel], check=True)


if __name__ == "__main__":
    main()
