"""
S-Bahn-Station Komturstraße + Brücken + Plätze (Konzept I, angenommene Maße).
Lokales System: u entlang der Gleise (Richtung OSO, -26°), v quer (Richtung Tempelhofer Feld). Ursprung = Stationsmitte.
Befund (ALKIS/FNP): Ringbahn v -24..+24, A100 im Trog v -70..-38, Baufeld A.1 ab v -97.
Idee: A100-Deckel trägt den Bahnhofsplatz -> Brücken spannen nur über den Ring (ca. 48 m, nicht zu lang).
  Stationsbrücke     32 x 76 m, Halle unter Holz-Diagrid-Dach 52 x 86 m, First 18 m: Landmarke, Laterne bei Nacht
  Bahnsteig          Mittelbahnsteig 152 x 10 m (S-Bahn-Vollzug), Treppen, Rolltreppen, 2 Aufzüge
  Landschaftsbrücke  West 32 m breit (Grünachse -> Feld), Ost 26 m (Rad/Fuß -> Feld); Kioske nur an den Brückenköpfen
  Feldbalkon         Terrasse 14 m tief entlang der Feldkante, Blick über die Gleise
  Regendach          Dachwasser fällt als Kaskade auf den Bahnhofsplatz: Quelle der Wasserkette zum Kanal
  Radstation         1.200 Plätze im Hang zwischen Deckel und Ring, Eingang vom Bahnhofsplatz
"""
import math, os, sys
import numpy as np
_GQ = os.path.join(os.path.dirname(os.path.abspath(__file__)), "../gartenquartier")
if _GQ not in sys.path:
    sys.path.insert(0, _GQ)
if not os.path.exists("daten"):
    os.chdir(_GQ)
import entwurf as E
from shapely.geometry import Polygon, Point, LineString, box
from shapely.ops import unary_union
from shapely import affinity

C = (391345.0, 5814061.0)
T = math.radians(-26)
U = (math.cos(T), math.sin(T))
V = (-math.sin(T), math.cos(T))


def w(u, v):
    return (C[0] + U[0] * u + V[0] * v, C[1] + U[1] * u + V[1] * v)


def loc(x, y):
    dx, dy = x - C[0], y - C[1]
    return dx * U[0] + dy * U[1], dx * V[0] + dy * V[1]


def R(u0, v0, u1, v1):
    return Polygon([w(u0, v0), w(u1, v0), w(u1, v1), w(u0, v1)])


EINSCHNITT = R(-420, -24, 420, 24)
A100_TROG = R(-420, -70, 420, -38)
DECKEL = R(-125, -72, 65, -36)                          # A100-Deckel = Bahnhofsplatz (190 x 36 m)
HANG = R(-125, -36, 65, -24)
BAHNSTEIG = R(-76, -5, 76, 5)
GLEISE = [LineString([w(-420, v), w(420, v)]) for v in (-15, -9, 9, 15)]
HALLE = R(-14, -40, 14, 36)                             # Querbrücke (Zugänge), liegt unter dem Dach
# Dach um 90° gedreht: langes Blatt ENTLANG der Gleise (190 x 60 m), Holz-Gitterschale mit drei Wellen, First 26 m.
# Es überdeckt Bahnsteig und Einschnitt und kragt als Regendach über den Bahnhofsplatz aus.
DACH_A, DACH_B, DACH_VC = 95.0, 30.0, -4.0


def _blatt(a=DACH_A, b=DACH_B, vc=DACH_VC, n=72):
    """Blattform (Vesica): halbe Breite b(u) = b * (1 - (u/a)^2) ** 0.75."""
    oben = [w(u, vc + b * (1 - (u / a) ** 2) ** 0.75) for u in np.linspace(-a, a, n)]
    unten = [w(u, vc - b * (1 - (u / a) ** 2) ** 0.75) for u in np.linspace(a, -a, n)]
    return Polygon(oben + unten)


DACH = _blatt()
BRUECKE_W = R(-152, -36, -120, 30)                      # Grünachse -> Tempelhofer Feld
BRUECKE_O = R(112, -36, 138, 30)                        # Rad/Fuß -> Feld
FELDBALKON = R(-175, 24, 150, 38)
RADSTATION = R(-90, -36, -45, -26)
KIOSKE = [R(u, v, u + 9, v + 6) for u, v in [(-151, -46), (-134, -46), (113, -46), (128, -46), (-145, 31), (120, 31)]]
KASKADE = LineString([w(-30, -33), w(-34, -55), w(-38, -84), w(-40, -104)])
SEITE_WEST = LineString([(391086, 5813881), (391079, 5813466)])
NAMEN = {}


def zeichne(bl):
    a = bl.path
    a(A100_TROG, fill="#d9d5cc")
    for l in GLEISE:
        a(l, fill="none", stroke="#8d897f", stroke_width=".9")
    a(BAHNSTEIG, fill="#e9e5dc", stroke="#6e6a62", stroke_width=".5", stroke_dasharray="3 2")
    a(DECKEL, fill="#f1ede4", stroke="#b8b2a5", stroke_width=".5")
    a(HANG, fill="#dfe8cd")
    a(RADSTATION, fill="#ffffff", stroke="#1d1d1b", stroke_width=".6")
    a(FELDBALKON, fill="#efe9dc", stroke="#b8b2a5", stroke_width=".5")
    for b in (BRUECKE_W, BRUECKE_O):
        a(b, fill="#d6e3bf", stroke="#6f7f5a", stroke_width=".8")
        a(b.buffer(-4, join_style=2), fill="none", stroke="#9cb07c", stroke_width=".5", stroke_dasharray="2 2")
    a(HALLE, fill="#ffffff", stroke="#1d1d1b", stroke_width=".9")
    for k in KIOSKE:
        a(k, fill="#ffffff", stroke="#1d1d1b", stroke_width=".6")
    a(KASKADE.buffer(1.4), fill="#c7dde7", stroke="#8fb5c8", stroke_width=".4")


def zeichne_daecher(bl):
    a = bl.path
    a(DACH, fill="#000", fill_opacity=".12")
    a(DACH, fill="none", stroke="#1d1d1b", stroke_width="1.1")
    # Diagrid des Holzdachs
    linien = []
    for s in range(-200, 201, 10):
        linien += [LineString([w(s - 60, -60), w(s + 60, 60)]), LineString([w(s + 60, -60), w(s - 60, 60)])]
    a(unary_union(linien).intersection(DACH), fill="none", stroke="#1d1d1b", stroke_width=".35")
    t = bl.text
    p = w(0, 50)
    t(*p, "S Komturstraße", 9, "#1d1d1b", weight=800)
    for s, (u, v), r in [("Landschaftsbrücke West", (-136, 0), -26 + 90), ("Landschaftsbrücke Ost", (125, 0), 64),
                         ("Bahnhofsplatz auf dem A100-Deckel", (-60, -55), -26), ("Feldbalkon", (-40, 31), -26),
                         ("Radstation 1.200", (-67, -31), -26), ("Ringbahn", (200, 0), -26), ("A100 im Trog", (200, -54), -26)]:
        bl.text(*w(u, v), s, 6.5, "#4a4740", rot=-r if r != -26 else 26, italic=True)


if __name__ == "__main__":
    print("Spannweite Ring", 48, "m · Deckel", round(DECKEL.area), "m² · Dach", round(DACH.area), "m²")


# ---------------- Stand 4: Lotusblatt – Adern strahlen aus der Mitte (Querbrücke), Stiel führt zum Bahnhofsplatz ----------------
from shapely.geometry import LineString as _LS


def _adern(jede=6, kruemmung=0.05):
    """Radiale Adern vom Blattmittelpunkt zum Rand, leicht gebogen (Regen läuft zur Mitte und durch den Stiel ab)."""
    cx, cy = w(0, DACH_VC)
    out = []
    for x, y in list(DACH.exterior.coords)[:-1][::jede]:
        dx, dy = x - cx, y - cy
        mx, my = cx + dx * 0.5 - dy * kruemmung, cy + dy * 0.5 + dx * kruemmung
        out.append(_LS([(cx, cy), (mx, my), (x, y)]))
    return out


ADERN = _adern()
STIEL = _LS([w(0, -34), w(6, -62), w(20, -98)]).buffer(5, cap_style=2)    # überdachter Weg 10 m, Rinne zur Wasserader
