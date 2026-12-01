"""
Stand 6 – zwei Architekturschnitte M 1:500 durch den überarbeiteten Plan der Nutzerin (Designsystem, echte Geometrie):
  A–A  Ost–West durch zwei Q1-Höfe, Wasserkette und Ader (Blick nach Norden)
  B–B  Nord–Süd von der Gartenstadt über Erholungsachse und Wassergarten bis Fingerbecken und Kanal (Blick nach Westen)
Darstellung: geschnittene Bauteile schwarz (Decken, Wände, Gründach), dahinter Ansichten, die mit der Tiefe heller werden,
gezeichnete Laubbäume (Stamm, Astwerk, lockere Krone), Menschen als Silhouetten, Erdreich schraffiert, Wasser mit Spiegel,
Maßketten, Höhenkoten, Lageskizze mit Schnittlinie.
Quellen: out6/szene6.json (Körper mit Höhen), out6/plan6.json (Boden, Wasser, Bäume).
Ausgabe: out6/schnitt_AA_500.svg/.pdf/.png, out6/schnitt_BB_500.svg/.pdf/.png. Aufruf: python3 schnitte6.py
"""
import json, math, os, random, subprocess
from shapely.geometry import Polygon, LineString, Point, box
from shapely.ops import unary_union
from piktos3 import C, FONT

HIER = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HIER, "out6")
S = json.load(open(os.path.join(OUT, "szene6.json")))
D = json.load(open(os.path.join(HIER, "out6", "plan6.json")))
K = 2.0                                     # mm je m (1:500)
TIEFE = 150                                 # m: so weit reicht die Ansicht hinter der Schnittebene
WASSERFARBEN = {(0.81, 0.9, 0.9), (0.77, 0.87, 0.88), (0.49, 0.7, 0.71)}
NAME_Q = {"1": "Q1 Gewerbehof", "2": "Q2 Park", "3": "Q3 Waldhäuser", "4": "Q4 Gartenstadt", "5": "Q5 Wassergarten", "A": "Bahnhof", "N": "Nordost"}

SCHNITTE = {
    "AA": dict(titel="Schnitt A–A", unter="Hof · Wasserkette · Hof · Ader in der Komturstraße — Blick nach Norden",
               p0=(-200, 135), u=(1, 0), v=(0, 1), laenge=335,
               extra=[(88, "Komturstraße + Ader"), (-37, "Wasserkette")], kanal=None),
    "BB": dict(titel="Schnitt B–B", unter="Fingerbecken · Wassergarten · Erholungsachse · Gartenstadt — Blick nach Westen",
               p0=(185, -405), u=(0, 1), v=(-1, 0), laenge=505,
               extra=[(-117, "Erholungsachse"), (-300, "Fingerbecken"), (-372, "Teltowkanal"), (-342, "Uferweg")], kanal=(-396, -348)),
}


def mix(a, b, t):
    a, b = [int(a[i:i + 2], 16) for i in (1, 3, 5)], [int(b[i:i + 2], 16) for i in (1, 3, 5)]
    return "#%02x%02x%02x" % tuple(round(x + (y - x) * t) for x, y in zip(a, b))


def ton(d, nah=C["anthrazit"], fern="#D4D8DA"):
    return mix(nah, fern, min(1.0, max(0.0, d / TIEFE)) ** 0.8)


class Schnitt:
    def __init__(self, key):
        c = SCHNITTE[key]
        self.c, self.key = c, key
        (px, py), (ux, uy), (vx, vy) = c["p0"], c["u"], c["v"]
        self.L = c["laenge"]
        self.linie = LineString([(px, py), (px + ux * self.L, py + uy * self.L)])
        self.s = lambda x, y: (x - px) * ux + (y - py) * uy
        self.d = lambda x, y: (x - px) * vx + (y - py) * vy
        self.welt_s = lambda s_: (px + ux * s_, py + uy * s_)
        self.RL, self.OBEN = 28.0, 34.0                                  # mm: Rand links, Platz über dem Gelände
        self.W = self.RL * 2 + self.L * K
        self.Y0 = self.OBEN + 60.0                                       # Geländelinie ±0,00 im Blatt
        self.H = self.Y0 + 95.0
        self.o = []

    X = lambda self, s_: self.RL + s_ * K
    Y = lambda self, z: self.Y0 - z * K

    def rect(self, s0, s1, z0, z1, **a):
        at = "".join(f' {k.replace("_", "-")}="{v}"' for k, v in a.items())
        return f'<rect x="{self.X(s0):.2f}" y="{self.Y(z1):.2f}" width="{(s1 - s0) * K:.2f}" height="{(z1 - z0) * K:.2f}"{at}/>'

    def poly(self, pts, **a):
        at = "".join(f' {k.replace("_", "-")}="{v}"' for k, v in a.items())
        return f'<path d="M{" L".join(f"{self.X(s_):.2f},{self.Y(z):.2f}" for s_, z in pts)}Z"{at}/>'

    def text(self, x, y, s_, size=2.6, farbe=C["anthrazit"], weight=None, anchor=None):
        a = (f' font-weight="{weight}"' if weight else "") + (f' text-anchor="{anchor}"' if anchor else "")
        return f'<text x="{x:.2f}" y="{y:.2f}" font-size="{size}" fill="{farbe}"{a}>{s_}</text>'

    # ------------------------------------------------------------ Geometrie entlang der Linie
    def intervalle(self, g):
        out = []
        x = g.intersection(self.linie)
        for seg in getattr(x, "geoms", [x]):
            if seg.geom_type == "LineString" and seg.length > 0.3:
                a, b = [self.s(*p) for p in (seg.coords[0], seg.coords[-1])]
                out.append((min(a, b), max(a, b)))
        return out

    def projektion(self, ring):
        ss = [self.s(x, y) for x, y in ring]; dd = [self.d(x, y) for x, y in ring]
        return min(ss), max(ss), min(dd)

    def wasser(self):
        """Wasserflächen auf der Linie: (s0, s1, Spiegel, Sohle, Name)."""
        w = []
        for b in D["boden"]:
            if tuple(b["farbe"]) in WASSERFARBEN:
                g = Polygon(b["ring"]).buffer(0)
                for s0, s1 in self.intervalle(g):
                    ader = tuple(b["farbe"]) == (0.49, 0.7, 0.71)
                    becken = g.area > 1500 and g.centroid.y < -200
                    w.append((s0, s1, -0.8 if becken else -0.3, -2.2 if becken else (-1.1 if ader else -1.0),
                              "Fingerbecken" if becken else "Ader" if ader else "Teich"))
        if self.c["kanal"]:
            y_s, y_n = self.c["kanal"]
            a, b = sorted((self.s(*self.welt_s(0)[:1], y_s) if False else self.s(self.c["p0"][0], y_s), self.s(self.c["p0"][0], y_n)))
            w.append((a, b, -2.4, -5.5, "Teltowkanal"))
        w.sort()
        rein = []                                                          # überlappende Stücke vereinigen
        for x in w:
            if rein and x[0] <= rein[-1][1] + 0.5 and x[4] == rein[-1][4]:
                rein[-1] = (rein[-1][0], max(rein[-1][1], x[1]), *rein[-1][2:])
            else:
                rein.append(x)
        return [x for x in rein if x[1] - x[0] > 1.0]

    # ------------------------------------------------------------ Zeichnen
    def baum(self, s_, rc, d, seed, nah=True):
        rnd = random.Random(seed)
        st = rnd.uniform(2.8, 3.8)
        hx, hy = rnd.uniform(0.92, 1.12), rnd.uniform(0.85, 1.05)
        cx, cz = s_, st + rc * hy * 0.92
        farbe = ton(d, "#5B6338", "#D7DCCB")
        fuell = mix("#E3E8CB", C["papier"], min(1, d / TIEFE) * 0.8)
        o = []
        # Krone: lockere Bogenkontur
        n = rnd.randint(15, 21)
        pts = []
        for i in range(n):
            a = 2 * math.pi * i / n + rnd.uniform(-0.08, 0.08)
            r = rc * rnd.uniform(0.88, 1.04)
            pts.append((cx + math.cos(a) * r * hx, max(st + 0.6, cz + math.sin(a) * r * hy)))
        dd = f"M{self.X(pts[0][0]):.2f},{self.Y(pts[0][1]):.2f}"
        for i in range(n):
            (x0, z0), (x1, z1) = pts[i], pts[(i + 1) % n]
            am = 2 * math.pi * (i + 0.5) / n
            r = rc * rnd.uniform(1.05, 1.18)
            qx, qz = cx + math.cos(am) * r * hx, max(st + 0.4, cz + math.sin(am) * r * hy)
            dd += f" Q{self.X(qx):.2f},{self.Y(qz):.2f} {self.X(x1):.2f},{self.Y(z1):.2f}"
        o.append(f'<path d="{dd}Z" fill="{fuell}" fill-opacity="{0.75 if nah else 0.9}" stroke="none"/>')
        # Stamm + Astwerk
        sw0 = 0.42 if nah else 0.25
        o.append(self.poly([(s_ - 0.22, 0), (s_ + 0.22, 0), (s_ + 0.12, st), (s_ - 0.12, st)], fill=farbe))

        def ast(x, z, winkel, laenge, tief, breite):
            x1, z1 = x + math.cos(winkel) * laenge, z + math.sin(winkel) * laenge
            if ((x1 - cx) / (rc * hx)) ** 2 + ((z1 - cz) / (rc * hy)) ** 2 > 0.82:
                laenge *= 0.6
                x1, z1 = x + math.cos(winkel) * laenge, z + math.sin(winkel) * laenge
            o.append(f'<line x1="{self.X(x):.2f}" y1="{self.Y(z):.2f}" x2="{self.X(x1):.2f}" y2="{self.Y(z1):.2f}" stroke="{farbe}" '
                     f'stroke-width="{breite:.2f}" stroke-linecap="round"/>')
            if tief > 0:
                for k in range(rnd.choice((2, 2, 3))):
                    ast(x1, z1, winkel + rnd.uniform(-0.75, 0.75), laenge * rnd.uniform(0.6, 0.78), tief - 1, breite * 0.62)
        ast(s_, st, math.pi / 2, rc * 0.55, 4 if nah else 3, sw0)
        # Kronenkontur in kurzen Bögen (gezeichnet, nicht geschlossen)
        o.append(f'<path d="{dd}Z" fill="none" stroke="{farbe}" stroke-width="{0.16 if nah else 0.11}" stroke-dasharray="{"2.2 0.5" if nah else "1.6 0.7"}"/>')
        if nah:
            for k in range(5):
                a = rnd.uniform(0, 2 * math.pi); r = rc * rnd.uniform(0.3, 0.7)
                x0, z0 = cx + math.cos(a) * r, cz + math.sin(a) * r * 0.9
                o.append(f'<path d="M{self.X(x0 - 0.9):.2f},{self.Y(z0):.2f} q{0.9 * K:.2f},{-0.8 * K:.2f} {1.8 * K:.2f},0" fill="none" '
                         f'stroke="{farbe}" stroke-width="0.1"/>')
        return "".join(o)

    def mensch(self, s_, art, farbe, spiegel=False, gross=1.0):
        m = -1 if spiegel else 1
        P = lambda pts: self.poly([(s_ + m * x * gross, z * gross) for x, z in pts], fill=farbe)
        kopf = lambda x, z, r: f'<circle cx="{self.X(s_ + m * x * gross):.2f}" cy="{self.Y(z * gross):.2f}" r="{r * gross * K:.2f}" fill="{farbe}"/>'
        if art == "gehen":
            return (kopf(0.03, 1.63, 0.11) + P([(-0.13, 1.5), (0.13, 1.5), (0.16, 0.92), (-0.11, 0.92)])
                    + P([(-0.02, 0.95), (0.1, 0.95), (0.3, 0.02), (0.19, 0.0)]) + P([(-0.1, 0.95), (0.03, 0.95), (-0.2, 0.02), (-0.31, 0.0)])
                    + P([(0.1, 1.46), (0.17, 1.42), (0.3, 1.02), (0.24, 1.0)]))
        if art == "stehen":
            return (kopf(0.0, 1.62, 0.11) + P([(-0.15, 1.49), (0.15, 1.49), (0.14, 0.9), (-0.14, 0.9)])
                    + P([(-0.13, 0.92), (-0.01, 0.92), (-0.04, 0.0), (-0.13, 0.0)]) + P([(0.01, 0.92), (0.13, 0.92), (0.13, 0.0), (0.04, 0.0)])
                    + P([(0.14, 1.45), (0.2, 1.4), (0.36, 1.1), (0.3, 1.06)]))
        if art == "kind":
            return self.mensch(s_, "gehen", farbe, spiegel, gross * 0.62)
        if art == "rad":
            r = 0.34 * gross
            rad = lambda x: f'<circle cx="{self.X(s_ + m * x * gross):.2f}" cy="{self.Y(r):.2f}" r="{r * K:.2f}" fill="none" stroke="{farbe}" stroke-width="0.18"/>'
            return (rad(-0.52) + rad(0.52) + P([(-0.52, 0.34), (-0.05, 0.36), (0.52, 0.34), (0.3, 0.7), (-0.1, 0.72)])
                    + kopf(0.12, 1.66, 0.11) + P([(-0.08, 1.52), (0.16, 1.5), (0.06, 0.86), (-0.16, 0.9)]))
        return ""

    def zeichnen(self):
        o = self.o
        o.append(f'<rect width="{self.W:.1f}" height="{self.H:.1f}" fill="{C["papier"]}"/>')
        o.append('<defs><pattern id="erde" width="1.6" height="1.6" patternUnits="userSpaceOnUse" patternTransform="rotate(45)">'
                 f'<line x1="0" y1="0" x2="0" y2="1.6" stroke="{C["grau40"]}" stroke-width="0.14"/></pattern>'
                 f'<clipPath id="blatt"><rect x="{self.RL - 1}" y="0" width="{self.L * K + 2}" height="{self.H}"/></clipPath></defs>')
        o.append('<g clip-path="url(#blatt)">')
        # --- Hintergrund: Ansichten nach Tiefe (fern zuerst)
        bg = []
        for k in S["koerper"]:
            g = Polygon(k["ring"]).buffer(0)
            if g.intersects(self.linie):
                continue
            s0, s1, d = self.projektion(k["ring"])
            if 0 < d < TIEFE and s1 > 0 and s0 < self.L:
                bg.append((d, "haus", (s0, s1, k["z0"], k["z1"], k.get("ebene", ""))))
        for k in S["kontext"]:
            g = Polygon(k["ring"]).buffer(0)
            if g.intersects(self.linie):
                continue
            s0, s1, d = self.projektion(k["ring"])
            if 0 < d < TIEFE and s1 > 0 and s0 < self.L:
                bg.append((d + 5, "bestand", (s0, s1, 0, k["h"], "")))
        for i, (x, y, r) in enumerate(D["baeume"]):
            d = self.d(x, y)
            s_ = self.s(x, y)
            if r + 6 < d < TIEFE * 0.8 and -5 < s_ < self.L + 5:
                bg.append((d, "baum", (s_, r, i)))
        for d, art, a in sorted(bg, key=lambda t: -t[0]):
            if art == "baum":
                o.append(self.baum(a[0], min(8.0, max(4.2, a[1] * 2.1)), d, a[2], nah=d < 25))
                continue
            s0, s1, z0, z1, eb = a
            st = ton(d, C["anthrazit"] if art == "haus" else "#A3A8AB")
            o.append(self.rect(s0, s1, z0, z1, fill=C["papier"] if art == "haus" else mix(C["grau05"], C["papier"], min(1, d / TIEFE)),
                               stroke=st, stroke_width=0.22 if d < 40 and art == "haus" else 0.14))   # Bestand grau, Neubau weiß
            if art == "haus" and d < 90:                                   # Fassade: Geschosse + Fensterreihe
                z = z0 + (5.0 if eb == "EG_Gewerbe" or z0 == 0 and z1 - z0 > 4.5 and (z1 - z0) % 3.1 > 1.5 else 4.2) if z0 == 0 else z0
                fz = []
                zz = z0
                while zz < z1 - 1.0:
                    fz.append(zz); zz += (4.2 if zz == 0 else 3.1)
                for zb in fz:
                    x = s0 + 1.2
                    while x < s1 - 2.0:
                        o.append(self.rect(x, x + 1.3, zb + 0.9, zb + 2.5, fill="none", stroke=mix(st, C["papier"], 0.45), stroke_width=0.08))
                        x += 3.0
        # --- Gelände, Wasser, Erdreich
        W = self.wasser()
        prof = [(-10, 0.0)]
        for s0, s1, spiegel, sohle, name in W:
            br = min(2.5, (s1 - s0) / 3) if name != "Teltowkanal" else 6.0
            prof += [(s0, 0.0), (s0 + br, sohle), (s1 - br, sohle), (s1, 0.0)]
        prof.append((self.L + 10, 0.0))
        erde = prof + [(self.L + 10, -7.0), (-10, -7.0)]
        o.append(self.poly(erde, fill="url(#erde)"))
        o.append(self.poly(erde, fill="none", stroke="none"))
        for s0, s1, spiegel, sohle, name in W:
            br = min(2.5, (s1 - s0) / 3) if name != "Teltowkanal" else 6.0
            t = (spiegel - 0) / (sohle - 0) if sohle else 0
            o.append(self.poly([(s0 + br * t, spiegel), (s1 - br * t, spiegel), (s1 - br, sohle), (s0 + br, sohle)], fill=C["aquahell"]))
            o.append(f'<line x1="{self.X(s0 + br * t):.2f}" y1="{self.Y(spiegel):.2f}" x2="{self.X(s1 - br * t):.2f}" y2="{self.Y(spiegel):.2f}" stroke="{C["petrol"]}" stroke-width="0.25"/>')
            for k in range(1, 3):
                o.append(f'<line x1="{self.X(s0 + br + k * 1.5):.2f}" y1="{self.Y(spiegel - 0.25 * k):.2f}" x2="{self.X(s1 - br - k * 1.5):.2f}" y2="{self.Y(spiegel - 0.25 * k):.2f}" stroke="{C["aqua"]}" stroke-width="0.1"/>')
        o.append(f'<path d="M{" L".join(f"{self.X(s_):.2f},{self.Y(z):.2f}" for s_, z in prof)}" fill="none" stroke="{C["schwarz"]}" stroke-width="0.6" stroke-linejoin="round"/>')
        # --- geschnittene Gebäude
        oben = {}
        for k in S["koerper"] + [dict(k, z0=0, z1=k["h"], ebene="Bestand") for k in S["kontext"]]:
            g = Polygon(k["ring"]).buffer(0)
            for s0, s1 in self.intervalle(g):
                z0, z1, eb = k["z0"], k["z1"], k["ebene"]
                if eb == "Bestand":
                    o.append(self.rect(s0, s1, z0, z1, fill=C["grau05"], stroke=C["schwarz"], stroke_width=0.45))
                    continue
                o.append(self.rect(s0, s1, z0, z1, fill=C["rosasehrhell"] if eb == "EG_Gewerbe" else C["weiss"]))
                zz = z0
                ebenen = []
                while zz < z1 - 0.5:
                    ebenen.append(zz); zz += 5.0 if eb == "EG_Gewerbe" else (4.2 if zz == 0 else 3.1)
                for zb in ebenen + [z1 - 0.35]:
                    o.append(self.rect(s0, s1, zb, zb + 0.35, fill=C["schwarz"]))
                o.append(self.rect(s0, s0 + 0.35, z0, z1, fill=C["schwarz"]) + self.rect(s1 - 0.35, s1, z0, z1, fill=C["schwarz"]))
                if eb.startswith("OG") or eb.startswith("Bebauung") or eb == "EG_Gewerbe" and z1 >= max(oben.get((round(s0), round(s1)), 0), z1):
                    o.append(self.rect(s0 + 0.35, s1 - 0.35, z1, z1 + 0.45, fill=C["salbei"], stroke=C["olivdunkel"], stroke_width=0.1))
                key = (round(s0), round(s1))
                oben[key] = max(oben.get(key, 0), z1)
        self.oben = oben
        # --- Bäume in der Schnittzone
        for i, (x, y, r) in enumerate(D["baeume"]):
            d = self.d(x, y); s_ = self.s(x, y)
            if -r - 6 <= d <= r + 6 and 0 < s_ < self.L:
                o.append(self.baum(s_, min(8.0, max(4.4, r * 2.2)), 0, 1000 + i, nah=True))
        # --- Menschen auf Wegen und Plätzen
        rnd = random.Random(len(self.key))
        besetzt = [(s0 - 1, s1 + 1) for (s0, s1) in oben] + [(w[0] - 1, w[1] + 1) for w in W]
        s_ = 6.0
        while s_ < self.L - 4:
            if not any(a <= s_ <= b for a, b in besetzt):
                art = rnd.choice(("gehen", "stehen", "gehen", "kind", "rad"))
                o.append(self.mensch(s_, art, C["anthrazit"], rnd.random() < 0.5))
                if rnd.random() < 0.4:
                    o.append(self.mensch(s_ + 1.1, "stehen", C["anthrazit"], True))
            s_ += rnd.uniform(14, 30)
        o.append("</g>")
        self.beschriften(W)
        return self

    def beschriften(self, W):
        o, c = self.o, self.c
        # Höhenkoten an den geschnittenen Dächern
        gesehen = set()
        for (s0, s1), z in sorted(self.oben.items()):
            if round(z, 1) in gesehen and s0 > 0:
                pass
            x, y = self.X(s1) - 1.2, self.Y(z + 0.45)
            o.append(f'<path d="M{x - 1:.2f},{y - 1.6:.2f} L{x + 1:.2f},{y - 1.6:.2f} L{x:.2f},{y:.2f}Z" fill="none" stroke="{C["schwarz"]}" stroke-width="0.15"/>'
                     + self.text(x + 1.4, y - 0.4, f"+{z:.2f}".replace(".", ","), 1.9, C["schwarz"]))
        for s0, s1, spiegel, sohle, name in W:
            x, y = self.X((s0 + s1) / 2), self.Y(spiegel)
            o.append(self.text(x, y + 3.2, f"{spiegel:+.2f}".replace(".", ","), 1.8, C["petrol"], anchor="middle"))
        o.append(self.text(self.RL - 2, self.Y(0) + 0.8, "±0,00", 1.9, C["schwarz"], anchor="end"))
        # Höhenmaßstab links
        for z in range(0, 31, 5):
            o.append(f'<line x1="{self.RL - 6:.2f}" y1="{self.Y(z):.2f}" x2="{self.RL - 4:.2f}" y2="{self.Y(z):.2f}" stroke="{C["anthrazit"]}" stroke-width="0.15"/>'
                     + self.text(self.RL - 7, self.Y(z) + 0.7, f"{z}", 1.8, C["anthrazit"], anchor="end"))
        o.append(f'<line x1="{self.RL - 4:.2f}" y1="{self.Y(0):.2f}" x2="{self.RL - 4:.2f}" y2="{self.Y(30):.2f}" stroke="{C["anthrazit"]}" stroke-width="0.15"/>')
        # Maßkette unter dem Gelände
        punkte = [0.0, self.L] + [v for k in self.oben for v in k] + [v for w in W for v in w[:2]]
        punkte = sorted(punkte)
        kette = [punkte[0]]
        for p in punkte[1:]:
            if p - kette[-1] >= 4:
                kette.append(p)
        yk, yt = self.Y(-7) + 6, self.Y(-7) + 13
        o.append(f'<line x1="{self.X(0):.2f}" y1="{yk:.2f}" x2="{self.X(self.L):.2f}" y2="{yk:.2f}" stroke="{C["anthrazit"]}" stroke-width="0.15"/>')
        for a, b in zip(kette, kette[1:]):
            if b - a >= 7:
                o.append(self.text((self.X(a) + self.X(b)) / 2, yk - 1.0, f"{b - a:.0f}", 1.8, C["anthrazit"], anchor="middle"))
        for p in kette:
            o.append(f'<line x1="{self.X(p) - 0.8:.2f}" y1="{yk + 0.8:.2f}" x2="{self.X(p) + 0.8:.2f}" y2="{yk - 0.8:.2f}" stroke="{C["schwarz"]}" stroke-width="0.25"/>')
        o.append(f'<line x1="{self.X(0):.2f}" y1="{yt:.2f}" x2="{self.X(self.L):.2f}" y2="{yt:.2f}" stroke="{C["anthrazit"]}" stroke-width="0.15"/>'
                 + self.text(self.X(self.L / 2), yt - 1.0, f"{self.L:.0f} m", 1.9, C["anthrazit"], anchor="middle"))
        for p in (0, self.L):
            o.append(f'<line x1="{self.X(p) - 0.8:.2f}" y1="{yt + 0.8:.2f}" x2="{self.X(p) + 0.8:.2f}" y2="{yt - 0.8:.2f}" stroke="{C["schwarz"]}" stroke-width="0.25"/>')
        # Beschriftung der Abschnitte
        etik = []
        for (s0, s1), z in self.oben.items():
            x, y = self.welt_s((s0 + s1) / 2)
            q = min(((k.get("typ"), Polygon(k["ring"]).distance(Point(x, y))) for k in S["koerper"] if k.get("typ")), key=lambda t: t[1])
            if q[1] < 2:
                etik.append(((s0 + s1) / 2, NAME_Q.get(q[0], "")))
        for s0, s1, spiegel, sohle, name in W:
            if name == "Teich":
                etik.append(((s0 + s1) / 2, "Teich"))
        for pos, name in c["extra"]:
            etik.append((self.s(*((pos, c["p0"][1]) if c["u"][0] else (c["p0"][0], pos))), name))
        verwendet = []
        for s_, name in sorted(etik):
            if not name or any(abs(s_ - a) < 26 and name == b for a, b in verwendet) or any(abs(s_ - a) < 14 for a, _ in verwendet):
                continue
            verwendet.append((s_, name))
            ylab = self.OBEN - 6 - (len(verwendet) % 2) * 4.5
            o.append(f'<line x1="{self.X(s_):.2f}" y1="{ylab + 1:.2f}" x2="{self.X(s_):.2f}" y2="{self.Y(26):.2f}" stroke="{C["altrosa"]}" stroke-width="0.12" stroke-dasharray="0.8 0.6"/>'
                     + self.text(self.X(s_), ylab, name.upper(), 2.3, C["altrosadunkel"], "bold", "middle"))
        # Titel, Maßstab, Lageskizze
        ty = self.Y(-7) + 26
        o.append(self.text(self.RL, ty, c["titel"], 7.5, C["altrosadunkel"], "500") + self.text(self.RL, ty + 6.5, c["unter"], 3.4, C["altrosadunkel"]))
        o.append(self.text(self.RL, ty + 12, "M 1:500 · Höhen in m über Gelände · geschnittene Bauteile schwarz, dahinter Ansichten nach Tiefe aufgehellt", 2.4, C["anthrazit"]))
        xm = self.RL + 150
        for i, m in enumerate((0, 10, 20, 50)):
            o.append(self.text(xm + m * K, ty - 4, f"{m}", 1.9, C["anthrazit"], anchor="middle"))
        o.append(self.rect((xm - self.RL) / K, (xm - self.RL) / K + 50, 0, 0, fill="none") .replace("", "")
                 + f'<rect x="{xm:.2f}" y="{ty - 2.5:.2f}" width="{20 * K:.2f}" height="1.2" fill="{C["schwarz"]}"/>'
                 + f'<rect x="{xm + 20 * K:.2f}" y="{ty - 2.5:.2f}" width="{30 * K:.2f}" height="1.2" fill="none" stroke="{C["schwarz"]}" stroke-width="0.15"/>'
                 + self.text(xm + 50 * K + 2, ty - 1.4, "m", 1.9, C["anthrazit"]))
        self.lageskizze(self.W - self.RL - 34, self.Y(-7) + 4, 34)

    def lageskizze(self, x0, y0, b):
        o = self.o
        xa, ya, xb, yb = -230, -420, 340, 600
        k = b / (xb - xa)
        P = lambda x, y: (x0 + (x - xa) * k, y0 + (yb - y) * k)
        d = lambda g: "M" + " L".join("%.2f,%.2f" % P(x, y) for x, y in g.exterior.coords) + "Z"
        hoch = (yb - ya) * k
        o.append(f'<rect x="{x0:.2f}" y="{y0:.2f}" width="{b:.2f}" height="{hoch:.2f}" fill="{C["papier"]}" stroke="{C["grau40"]}" stroke-width="0.15"/>')
        for bo in D["boden"]:
            if tuple(bo["farbe"]) in WASSERFARBEN:
                o.append(f'<path d="{d(Polygon(bo["ring"]).buffer(0))}" fill="{C["aqua"]}"/>')
        for k_ in S["koerper"]:
            o.append(f'<path d="{d(Polygon(k_["ring"]).buffer(0))}" fill="{C["anthrazit"]}"/>')
        (ax, ay), (bx, by) = self.linie.coords
        (u0, v0), (u1, v1) = P(ax, ay), P(bx, by)
        o.append(f'<line x1="{u0:.2f}" y1="{v0:.2f}" x2="{u1:.2f}" y2="{v1:.2f}" stroke="{C["altrosa"]}" stroke-width="0.6"/>')
        vx, vy = self.c["v"]
        for (u, v) in ((u0, v0), (u1, v1)):
            o.append(f'<path d="M{u:.2f},{v:.2f} l{vx * 3:.2f},{-vy * 3:.2f}" stroke="{C["altrosa"]}" stroke-width="0.6"/>')
        lab = self.c["titel"].split()[-1].split("–")[0]
        o.append(self.text(u0 - 1, v0 + 3, lab, 2.4, C["altrosadunkel"], "bold", "end") + self.text(u1 + 1, v1 - 1, lab, 2.4, C["altrosadunkel"], "bold"))
        o.append(self.text(x0 + b - 1, y0 + 3, "N ↑", 2.2, C["anthrazit"], "bold", "end"))
        self.H = max(self.H, y0 + hoch + 6)

    def svg(self):
        return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{self.W:.1f}mm" height="{self.H:.1f}mm" viewBox="0 0 {self.W:.1f} {self.H:.1f}" '
                f'font-family=\'{FONT}\'>' + "".join(self.o).replace(f'height="{95.0 + self.Y0:.1f}"', f'height="{self.H:.1f}"') + "</svg>")


def main():
    for key in SCHNITTE:
        sch = Schnitt(key).zeichnen()
        svg = sch.svg()
        svg = svg.replace(f'<rect width="{sch.W:.1f}" height="{sch.Y0 + 95.0:.1f}"', f'<rect width="{sch.W:.1f}" height="{sch.H:.1f}"', 1)
        pfad = os.path.join(OUT, f"schnitt_{key}_500.svg")
        open(pfad, "w", encoding="utf-8").write(svg)
        print(pfad, f"{sch.W:.0f} × {sch.H:.0f} mm")
        subprocess.run(["node", os.path.join(HIER, "werkzeuge", "svg_pdf.js"), OUT, pfad], check=True)
        subprocess.run(["node", os.path.join(HIER, "werkzeuge", "shot2.js"), "3600", pfad.replace(".svg", ".png"), pfad], check=True)


if __name__ == "__main__":
    main()
