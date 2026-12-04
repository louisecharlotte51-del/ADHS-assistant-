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
import piktos3 as P3
from piktos3 import C, geo, kreis, linie, text

P4.OUT_AI = os.path.join(P.HIER, "out7", "pikto_ai_axo")
FARBE = {"auto": C["anthrazit"], "rad": C["petrol"], "fuss": C["altrosa"], "platz": "#E7B98B"}   # Ocker hell aus der Palette


def strassen():
    """Autostraßen als Mittellinien nach dem Verkehrskonzept: Bewegungsader (2 Einbahnspuren), Außenachsen, Querstraßen."""
    ax = P.achse_x
    spuren = [[(ax(-215) + dx, -215), (ax(265) + dx, 265)] for dx in (-8.5, 8.8)]
    netz = [[(P.X_W, P.Y_W[0]), (P.X_W, P.Y_W[1])], [(P.X_O, P.Y_O[0]), (P.X_O, P.Y_O[1])]]
    netz += [[(P.X_W, y), (ax(y) - 8.5, y)] for y in (P.Y_W[0], P.Y_MITTE_W, P.Y_W[1])]
    netz += [[(ax(y) + 8.8, y), (P.X_O, y)] for y in P.Y_O]
    return spuren, netz


def linie_k(k, pts, farbe, w, dash=None):
    return linie([k.p(*q) for q in pts], farbe, w, dash=dash, cap="round", join="round")


def fusspfeil(k, pts, farbe, w=2.2):
    """Gestrichelter, geglätteter Pfeil (Fußwege durch die grünen Adern)."""
    q = P3.chaikin([k.p(*a) for a in pts], 2) if len(pts) > 2 else [k.p(*a) for a in pts]
    return linie(q[:-1], farbe, w, dash="5 3.5", cap="round", join="round") + P3.spitze(q[-2], q[-1], w, farbe)


def karte():
    """Nur Linien und Pfeile auf hellem Plan: Auto Anthrazit, Rad Petrol, Fuß Altrosa gestrichelt, Plätze als Punkte."""
    k = P.GANZ
    o = P.grund(k, blass=0.94, haeuser="grau")
    spuren, netz = strassen()
    for pts in netz:
        o += linie_k(k, pts, FARBE["auto"], 2.2)
    (a0, a1), (b0, b1) = spuren                                          # Einbahnspuren = durchgehende Pfeile: links nach Süden, rechts nach Norden
    o += k.pfeil([a1, a0], 2.4, FARBE["auto"], glatt=False) + k.pfeil([b0, b1], 2.4, FARBE["auto"], glatt=False)
    for x, (y0, y1) in ((P.X_W, P.Y_W), (P.X_O, P.Y_O)):                 # Außenachsen: Gegenverkehr
        ym = (y0 + y1) / 2
        o += k.pfeil([(x - 9, ym + 45), (x - 9, ym - 45)], 1.8, FARBE["auto"], glatt=False)
        o += k.pfeil([(x + 9, ym - 45), (x + 9, ym + 45)], 1.8, FARBE["auto"], glatt=False)
    rad = unary_union(P.RAD)
    assert not rad.is_empty, "Radwege fehlen im Plan"
    o += geo(k.g(rad.buffer(0.6)), FARBE["rad"])                         # Radwege sind schmal: als Band
    for pts in [P.AORTA] + list(P.ARME.values()):                        # Fußwege entlang der grünen Adern
        o += fusspfeil(k, pts, FARBE["fuss"])
    for g in P.PLAETZE:
        if g.area > 150:
            u, v = k.p(g.centroid.x, g.centroid.y)
            o += kreis(u, v, 3.2, FARBE["platz"], C["schwarz"], 0.4)
    leg = (("auto", "Autostraße", None), ("rad", "Radweg", None), ("fuss", "Fußweg", "5 3.5"))
    for j, (n_, t, dash) in enumerate(leg):
        y = 17 + j * 16
        o += linie([(208, y), (222, y)], FARBE[n_], 2.4, dash=dash) + text(227, y + 3.5, t, 9, C["schwarz"])
    return o + kreis(215, 17 + 3 * 16, 3.2, FARBE["platz"], C["schwarz"], 0.4) + text(227, 20.5 + 3 * 16, "Platz", 9, C["schwarz"])


def main():
    body = karte()
    P4.ai_kachel("V", 6, "V6 Wegenetz", "Autos außen und in der Bewegungsader, Rad in der Mitte, zu Fuß durch die grünen Adern.", body)
    kachel = os.path.join(P4.OUT_AI, "V", "V6_Wegenetz.svg")
    gross = os.path.join(P.HIER, "out7", "karte_wege.svg")
    s = open(kachel, encoding="utf-8").read()
    open(gross, "w", encoding="utf-8").write(re.sub(r'width="150mm" height="195mm"', 'width="300mm" height="390mm"', s, 1))
    subprocess.run(["node", os.path.join(P.HIER, "werkzeuge", "shot2.js"), "2400", gross.replace(".svg", ".png"), gross], check=True)
    print(kachel, gross)


if __name__ == "__main__":
    main()
