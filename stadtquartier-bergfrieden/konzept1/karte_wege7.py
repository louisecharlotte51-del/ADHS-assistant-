"""
Stand 7 – flache Wegekarte im alten Pikto-Stil (Designsystem „Südring“): Autostraßen Anthrazit, Radwege Petrol, Fußwege Altrosa,
Plätze Ocker hell, Fahrtrichtungen (Bewegungsader Einbahn, Außenachsen Gegenverkehr). Flächen direkt aus dem Plan (plan7.json).
Ausgabe: Einzelkachel out7/pikto_ai_axo/V/V6_Wegenetz.svg (kommt so ins Illustrator-ZIP) + out7/karte_wege.svg/.png in groß.
Aufruf: python3 karte_wege7.py   (danach python3 illustrator7.py)
"""
import os, re, subprocess
from shapely.geometry import box
from shapely.ops import unary_union
import piktos4 as P4
import piktos7 as P
from piktos3 import C, geo, text

P4.OUT_AI = os.path.join(P.HIER, "out7", "pikto_ai_axo")
FARBE = {"auto": C["anthrazit"], "rad": C["petrol"], "fuss": C["altrosa"], "platz": "#E7B98B"}   # Ocker hell aus der Palette


def strassen():
    """Autostraßen nach dem Verkehrskonzept (im Plan sind Fahrbahn und Gehweg beide hellgrau): Bewegungsader als zwei
    Einbahnspuren neben dem Radweg, Außenachsen mit Gegenverkehr, Querstraßen zur Bewegungsader. Breiten leicht überzeichnet."""
    from shapely.geometry import LineString
    ax, L = P.achse_x, []
    for dx in (-8.5, 8.8):                                               # Spuren etwas weiter außen, damit der Radweg frei bleibt
        L.append((LineString([(ax(-215) + dx, -215), (ax(265) + dx, 265)]), 4.5))
    L += [(LineString([(P.X_W, P.Y_W[0]), (P.X_W, P.Y_W[1])]), 4.5), (LineString([(P.X_O, P.Y_O[0]), (P.X_O, P.Y_O[1])]), 4.5)]
    L += [(LineString([(P.X_W, y), (ax(y) - 8.5, y)]), 3.5) for y in (P.Y_W[0], P.Y_MITTE_W, P.Y_W[1])]
    L += [(LineString([(ax(y) + 8.8, y), (P.X_O, y)]), 3.5) for y in P.Y_O]
    return unary_union([l.buffer(r, cap_style=2) for l, r in L])


def flaechen(farbe):
    return unary_union([g for f, g, w in P.BODEN if f == farbe and g.intersects(P.QUARTIER.buffer(80))])


def karte():
    k = P.GANZ
    o = P.grund(k, blass=0.92, haeuser="weiss")
    auto = strassen().difference(P.GEB.buffer(0.5))
    rad = unary_union(P.RAD)
    fuss = flaechen((0.93, 0.93, 0.94)).difference(P.GEB.buffer(0.5)).difference(auto)
    platz = unary_union([flaechen((0.88, 0.67, 0.47)), flaechen((0.95, 0.93, 0.84))])
    assert not auto.is_empty and not rad.is_empty and not fuss.is_empty, "Wegeflächen fehlen im Plan"
    o += geo(k.g(platz), FARBE["platz"]) + geo(k.g(fuss), FARBE["fuss"]) + geo(k.g(auto), FARBE["auto"]) + geo(k.g(rad), FARBE["rad"])
    for g in P.HAUS.values():                                            # Häuser obenauf, damit kein Weg sie überdeckt
        o += geo(k.g(g), C["weiss"], C["schwarz"], 0.5)
    for a, b in ((250, 120), (60, -70)):                                 # Fahrtrichtung als weiße Markierung auf den Spuren
        o += k.pfeil([(P.achse_x(a) - 8.5, a), (P.achse_x(b) - 8.5, b)], 1.8, C["weiss"], glatt=False)
        o += k.pfeil([(P.achse_x(b - 30) + 8.8, b - 30), (P.achse_x(a - 30) + 8.8, a - 30)], 1.8, C["weiss"], glatt=False)
    for x, (y0, y1) in ((P.X_W, P.Y_W), (P.X_O, P.Y_O)):                 # Außenachsen: Gegenverkehr daneben
        ym = (y0 + y1) / 2
        o += k.pfeil([(x - 12, ym + 55), (x - 12, ym - 55)], 2.2, C["anthrazit"], glatt=False)
        o += k.pfeil([(x + 12, ym - 55), (x + 12, ym + 55)], 2.2, C["anthrazit"], glatt=False)
    for j, (n_, t) in enumerate((("auto", "Autostraße"), ("rad", "Radweg"), ("fuss", "Fußweg"), ("platz", "Platz"))):
        o += geo(box(208, 12 + j * 16, 220, 22 + j * 16), FARBE[n_], C["schwarz"], 0.3) + text(225, 21 + j * 16, t, 9, C["schwarz"])
    return o


def main():
    body = karte()
    P4.ai_kachel("V", 6, "V6 Wegenetz", "Autos außen und in der Bewegungsader, Rad in der Mitte und durch den Park, Fußwege überall.", body)
    kachel = os.path.join(P4.OUT_AI, "V", "V6_Wegenetz.svg")
    gross = os.path.join(P.HIER, "out7", "karte_wege.svg")
    s = open(kachel, encoding="utf-8").read()
    open(gross, "w", encoding="utf-8").write(re.sub(r'width="150mm" height="195mm"', 'width="300mm" height="390mm"', s, 1))
    subprocess.run(["node", os.path.join(P.HIER, "werkzeuge", "shot2.js"), "2400", gross.replace(".svg", ".png"), gross], check=True)
    print(kachel, gross)


if __name__ == "__main__":
    main()
