"""
Stand 3 – Blattlayouts im Querformat (Designsystem „Südring Tempelhof“), alle Pläne maßstäblich eingesetzt:
  out3/blatt1_quer_130x90.svg   Lageplan 1:2000 (nur Baufelder), Axonometrie, Erläuterung, Piktos A (Areal) + C (Typologien) + E (Dichte …)
  out3/blatt2_quer_130x70.svg   Regelplan 1:1000, Vertiefung Hauptplatz 1:1000, Piktos B (Regeln) + D (Höfe, Grünraum), Schnitte 1:500
Einheiten: mm. Bausteine werden als eingebettete Bilder gesetzt (keine ID-Konflikte zwischen den SVGs).
Aufruf: python3 layout3.py   (nach plaene3, piktos3, piktos3c, schnitte3, Blender-Render)
"""
import base64, json, os, re

HIER = os.path.dirname(os.path.abspath(__file__))
O3 = os.path.join(HIER, "out3")                          # Pläne und Schnitte
O4 = os.path.join(HIER, "out4")                          # Stand 4: Piktos und Blätter
FONT = '"Helvetica Neue", Helvetica, Arial, sans-serif'
C = dict(papier="#FEFEFD", anthrazit="#46494B", schwarz="#1E2022", grau40="#A3A8AB", altrosadunkel="#8F4F56", altrosa="#C4797F")
KW = json.load(open(os.path.join(HIER, "bebauung3.json")))["kennwerte"]
LOOP_M = json.load(open(os.path.join(HIER, "loop3.json")))["laenge"]


def uri(pfad):
    typ = "image/svg+xml" if pfad.endswith(".svg") else "image/png"
    return f"data:{typ};base64," + base64.b64encode(open(pfad, "rb").read()).decode()


def vb(pfad):
    s = open(pfad, encoding="utf-8").read(600)
    return [float(v) for v in re.search(r'viewBox="([\d.\s]+)"', s).group(1).split()]


def bild(pfad, x, y, w, h, crop=None):
    """Bild (SVG/PNG) in Rahmen x, y, w, h (mm); crop = Ausschnitt in Einheiten der Quelle (x0, y0, b, h)."""
    if pfad.endswith(".svg"):
        _, _, nw, nh = vb(pfad)
    else:
        from PIL import Image
        nw, nh = Image.open(pfad).size
    cx, cy, cw, ch = crop or (0, 0, nw, nh)
    return (f'<svg x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" viewBox="{cx} {cy} {cw} {ch}" preserveAspectRatio="xMidYMid meet">'
            f'<image width="{nw}" height="{nh}" href="{uri(pfad)}"/></svg>')


def text(x, y, s, size=4.2, fill=C["anthrazit"], weight=None, anchor=None, ls=None):
    a = (f' font-weight="{weight}"' if weight else "") + (f' text-anchor="{anchor}"' if anchor else "") + (f' letter-spacing="{ls}"' if ls else "")
    return f'<text x="{x:.1f}" y="{y:.1f}" font-size="{size}" fill="{fill}"{a}>{s}</text>'


def kopf(titel, unter, nr, W):
    return (text(20, 34, titel, 13, C["altrosadunkel"], weight=500) + text(20, 46, unter, 5.6, C["altrosadunkel"]) +
            text(W - 20, 34, nr, 6, C["altrosadunkel"], anchor="end", weight="bold", ls="0.06em") +
            f'<line x1="20" x2="{W - 20}" y1="53" y2="53" stroke="{C["grau40"]}" stroke-width="0.25"/>')


def rahmen_titel(x, y, s, mst=None):
    return text(x, y - 3, s.upper(), 4.0, C["schwarz"], weight="bold", ls="0.06em") + \
        (text(x + 4.0 * 0.62 * len(s) + 6, y - 3, mst, 4.0, C["altrosadunkel"]) if mst else "")


def massstab(x, y, mst, laenge_m, nord=True):
    """Maßstabsleiste (rechtsbündig bei x) und Nordpfeil; mst = 1000 für 1:1000."""
    l = laenge_m * 1000 / mst
    o = [f'<rect x="{x - l:.1f}" y="{y:.1f}" width="{l / 2:.1f}" height="1.4" fill="{C["schwarz"]}"/>',
         f'<rect x="{x - l / 2:.1f}" y="{y:.1f}" width="{l / 2:.1f}" height="1.4" fill="#fff" stroke="{C["schwarz"]}" stroke-width="0.2"/>',
         text(x - l, y - 2, "0", 3), text(x, y - 2, f"{laenge_m} m", 3, anchor="end"), text(x, y + 6, f"M 1:{mst}", 3.2, anchor="end")]
    if nord:
        o.append(f'<path d="M{x + 8:.1f},{y - 10:.1f} L{x + 11:.1f},{y + 2:.1f} L{x + 8:.1f},{y:.1f} L{x + 5:.1f},{y + 2:.1f}Z" fill="{C["schwarz"]}"/>'
                 + text(x + 8, y + 7, "N", 3, anchor="middle"))
    return "".join(o)


def pikto_reihe(datei, x, y, breite):
    """Sechs Kacheln einer Pikto-Serie ohne Serientitel (Ausschnitt ab Kachelkante)."""
    p = os.path.join(O4, "pikto", datei)
    h = breite * 390 / 2024
    return bild(p, x, y, breite, h, crop=(0, 110, 2024, 390)), h


def pikto_raster(datei, x, y, kachel, spalten=3, gap=6):
    """Sechs Kacheln als Raster spalten × (6/spalten), Kachel + Text."""
    p = os.path.join(O4, "pikto", datei)
    o, hz = [], kachel * 390 / 300
    for i in range(6):
        sx, sy = i % spalten, i // spalten
        o.append(bild(p, x + sx * (kachel + gap), y + sy * (hz + gap), kachel, hz, crop=(32 + i * 332, 110, 300, 390)))
    return "".join(o), (6 // spalten) * (hz + gap) - gap


def svg(W, H, inhalt):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}mm" height="{H}mm" viewBox="0 0 {W} {H}" font-family=\'{FONT}\'>'
            f'<rect width="{W}" height="{H}" fill="{C["papier"]}"/>' + "".join(inhalt) + "</svg>")


ERKLAERUNG = [
    ("Grüne Adern", "Vier Adern verbinden Tempelhofer Feld und Teltowkanal: Wasserader, Wald, Erholungsachse und der Loop."),
    ("Morph", "Vom geschlossenen Werk (Q1) über den Park (Q2) zum Wald (Q3): je weiter vom Bahnhof, desto grüner und offener."),
    ("Ankunft", "Der Bahnhofsplatz liegt im Osten von A.1, gerahmt von Markthalle, Arkade und Turm. Ein Tor führt über den Teppich zum Eingangsplatz."),
    ("Loop", f"Ein {LOOP_M / 1000:.1f} km langer Weg verbindet alle Orte – mit Waldbrücke über die Komturstraße und Ringsteg an der Badebucht.".replace(".", ",", 1)),
    ("Erschließung", "Autos bleiben an Komtur-, Germania- und Westachse, Quartiersgaragen am Rand. Innen: Wege, Gärten, Plätze."),
    ("Grünraum je Quartier", "Platz, Dach, Park, Wald, Garten, Wasser: der Freiraum im Feld ist öffentlich und grün – kein Hof."),
]


def absatz(x, y, breite, titel, satz, size=3.9):
    """Titel in Versalien + Satz mit einfachem Umbruch (Zeichen je Zeile aus Breite)."""
    o = [text(x, y, titel.upper(), size, C["schwarz"], weight="bold", ls="0.06em")]
    proz = int(breite / (size * 0.5))
    zeile, zeilen = "", []
    for w in satz.split():
        if len(zeile) + len(w) + 1 > proz:
            zeilen.append(zeile)
            zeile = w
        else:
            zeile = (zeile + " " + w).strip()
    zeilen.append(zeile)
    for i, z in enumerate(zeilen):
        o.append(text(x, y + 6 + i * 5.2, z, size))
    return "".join(o), 6 + len(zeilen) * 5.2


def blatt1():
    W, H = 1300, 900
    o = [kopf("Gartenquartier Bergfrieden", "Konzept I „Grüne Adern“ · Südring – Quartiere am Tempelhofer Feld · Aufgabe 2", "BLATT 1 / 2", W)]
    # Lageplan 1:2000 maßstäblich (390 × 565 mm)
    o.append(rahmen_titel(20, 68, "Lageplan Baufelder", "M 1:2000"))
    o.append(bild(os.path.join(O3, "lageplan_baufelder_2000.svg"), 20, 68, 390, 539, crop=(0, 104, 1560, 2156)))  # Plan-Titelband oben abgeschnitten
    # Axonometrie (Stand 4 skizzenhaft, sonst Stand 3)
    luft = next(p for p in (os.path.join(HIER, "3d", f) for f in ("k4_luft.png", "k3_luft.png", "k3_luft_klein.png")) if os.path.exists(p))
    o.append(rahmen_titel(430, 68, "Das Quartier von Süden", "Axonometrie"))
    o.append(bild(luft, 430, 68, 470, 294))
    y = 74
    o.append(rahmen_titel(925, 68, "Konzept in sechs Sätzen"))
    for t, s_ in ERKLAERUNG:
        a, h = absatz(925, y, 355, t, s_)
        o.append(a)
        y += h + 5
    zahlen = [(f'{KW["gfz"]:.2f}'.replace(".", ","), "GFZ netto"), (f'{KW["we"]:,}'.replace(",", "."), "Wohnungen"),
              (f'{KW["ew"]:,}'.replace(",", "."), "Einwohner*innen"), (f'{KW["nicht_wohnen"]} %', "Arbeiten, Kultur, Soziales")]
    for i, (z, s_) in enumerate(zahlen):
        o.append(text(925 + i * 90, y + 16, z, 10, C["altrosadunkel"], weight=500) + text(925 + i * 90, y + 23, s_, 3.4))
    for k, (datei, titel) in enumerate((("pikto_F_entstehung.svg", "Wie die Idee entstand"), ("pikto_A_areal.svg", "Das Areal in sechs Bildern"),
                                        ("pikto_C_typologien.svg", "Sechs Quartiere, sechs Typologien"))):
        yy = 382 + k * 168
        o.append(rahmen_titel(430, yy, titel))
        r, _ = pikto_reihe(datei, 430, yy, 800)
        o.append(r)
    # Pflicht-Piktos E unter dem Lageplan
    o.append(rahmen_titel(20, 656, "Dichte, Höhe, Material, Gestaltung"))
    r, _ = pikto_raster("pikto_E_dichte.svg", 20, 656, 82, spalten=3, gap=7.5)
    o.append(r)
    return svg(W, H, o)


def blatt2():
    W, H = 1300, 700
    o = [kopf("Gartenquartier Bergfrieden", "Konzept I „Grüne Adern“ · Vertiefung, Regelwerk und Schnitte", "BLATT 2 / 2", W)]
    rp, hp = os.path.join(O3, "regelplan_ankunft_1000.svg"), os.path.join(O3, "hauptplatz_1000.svg")
    o.append(rahmen_titel(20, 66, "Regelplan Ankunft und Werk", "M 1:1000"))
    o.append(bild(rp, 20, 66, 510, 384, crop=(0, 108, 1530, 1152)))          # Titelband oben und 50 m rechts abgeschnitten (3 px/mm)
    o.append(f'<rect x="440" y="430" width="90" height="20" fill="{C["papier"]}"/>' + massstab(518, 440, 1000, 50))
    o.append(rahmen_titel(542, 66, "Hauptplatz, Park und Gärten", "M 1:1000"))
    o.append(bild(hp, 542, 66, 490, 324, crop=(0, 108, 1470, 972)))
    o.append(f'<rect x="942" y="370" width="90" height="20" fill="{C["papier"]}"/>' + massstab(1020, 380, 1000, 50))
    o.append(text(542, 400, "Grünraum je Quartier · privat 3 m · Regelmarken = Piktos B · P Quartiersgarage", 3.6, C["altrosadunkel"]))
    o.append(rahmen_titel(1046, 66, "Regelwerk in vier Maßstäben"))
    r, h = pikto_raster("pikto_B_regelwerk.svg", 1046, 66, 74, spalten=3, gap=6)
    o.append(r)
    o.append(rahmen_titel(1046, 66 + h + 18, "Fünf Grünräume und ein Platz"))
    r, _ = pikto_raster("pikto_D_gruenraeume.svg", 1046, 66 + h + 18, 74, spalten=3, gap=6)
    o.append(r)
    from re import search
    for datei, x in (("schnitt_AA_500.svg", 20), ("schnitt_BB_500.svg", 506)):
        w_, h_ = (float(v) for v in search(r'width="([\d.]+)mm" height="([\d.]+)mm"', open(os.path.join(O3, datei)).read(300)).groups())
        o.append(bild(os.path.join(O3, datei), x, 512, w_, h_))
    return svg(W, H, o)


if __name__ == "__main__":
    os.makedirs(O4, exist_ok=True)
    for name, s in (("blatt1_quer_130x90.svg", blatt1()), ("blatt2_quer_130x70.svg", blatt2())):
        p = os.path.join(O4, name)
        open(p, "w", encoding="utf-8").write(s)
        print(p, round(os.path.getsize(p) / 1e6, 1), "MB")
