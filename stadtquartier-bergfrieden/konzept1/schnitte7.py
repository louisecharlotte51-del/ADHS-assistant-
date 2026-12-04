"""
Stand 7 – zwei Schnitte M 1:500 genau in die Rahmen der Layoutvorlage (A–A' 274 × 100 mm, B–B' 423 × 100 mm):
  A–A'  kurz, West–Ost durch Kapillaren-Block, Bewegungsader (Einbahn ↓ · Rad · Einbahn ↑) und Gartenader-Block
        mit Gemeinschaftsgarten (Blick nach Norden)  → Erschließung
  B–B'  lang, Süd–Nord durch Wasserader-Block, Retentionshof, Park, Quartiersherz mit Sitzstufen und Dach (Blick nach Westen)
        → Freiraum
Unter der Geländelinie: Belag als Farbband (Fahrbahn, Rad, Fuß, Grün, Platz, Hof, Garten) + Maßkette + Beschriftung.
Über den Häusern: Geschosse als römische Ziffer + Höhenkote. Bäume, Menschen, Räder, Autos.
Zeichenbausteine aus schnitte6.py (Bäume, Menschen, Wasser, Ansichten nach Tiefe).
Ausgabe: out7/schnitt_AA_500.svg/.pdf/.png, out7/schnitt_BB_500.svg/.pdf/.png. Aufruf: python3 schnitte7.py
"""
import json, os, random, subprocess
import numpy as np
import shapely
from shapely.geometry import Polygon, LineString, Point
import schnitte6 as S6
from piktos3 import C, FONT

HIER = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HIER, "out7")
S6.S = S = json.load(open(os.path.join(OUT, "szene7.json")))
S6.D = D = json.load(open(os.path.join(OUT, "plan7.json")))
S6.WASSERFARBEN = {(0.77, 0.87, 0.88), (0.81, 0.9, 0.9), (0.78, 0.9, 0.89), (0.67, 0.83, 0.87), (0.3, 0.46, 0.53)}
K, Y0, HOCH = 2.0, 60.0, 100.0                               # mm je m, Geländelinie und Rahmenhöhe im Blatt (mm)
HIMMEL, ERDE = "#A8EBFF", "#C9CCCE"                          # wie Layoutvorlage
ROEM = {3: "III", 4: "IV", 5: "V", 6: "VI"}
ACHSE_X, HERZ = 74.0, (-10.0, -40.0)                         # Mitte Radweg der Bewegungsader, Mitte Quartiersherz

SCHNITTE = {
    "AA": dict(titel="A–A'", blick="Blick nach Norden", breite=274, p0=(34.0, 75.0), u=(1, 0), v=(0, 1),
               zonen=[(36, 64, "Kapillaren-Block"), (64, 93, "Bewegungsader"), (93, 171, "Gartenader-Block")]),
    "BB": dict(titel="B–B'", blick="Blick nach Westen", breite=423, p0=(-12.0, -210.0), u=(0, 1), v=(-1, 0),
               zonen=[(-205, -96, "Wasserader-Block"), (-96, -82, "Park"), (-82, -4, "Quartiersherz"), (-4, 1.5, "Park")]),
}
# Belag: Planfarbe -> (Klasse, Farbe im Band)
BELAG = {(1.0, 1.0, 1.0): "Fahrbahn", (0.93, 0.93, 0.94): "Fußweg", (0.78, 0.8, 0.81): "Fußweg", (0.49, 0.7, 0.71): "Radweg",
         (0.88, 0.67, 0.47): "Platz", (0.77, 0.55, 0.32): "Sitzstufen", (0.74, 0.67, 0.54): "Platz",
         (0.87, 0.82, 0.75): "Hof", (0.88, 0.82, 0.75): "Hof", (0.95, 0.93, 0.84): "Herzplatz", (0.56, 0.62, 0.33): "Garten"}
BAND = {"Fahrbahn": "#6E7173", "Fußweg": "#B9BEC2", "Radweg": "#5E9EA4", "Grün": "#A9B96A", "Platz": "#E9B949", "Sitzstufen": "#B9834D",
        "Hof": "#E6DCC8", "Herzplatz": "#EFE6CF", "Garten": "#7D8C45", "Wasser": C["aqua"]}
TEXT = {"Fahrbahn": "Fahrbahn", "Fußweg": "Fußweg", "Radweg": "Rad ⇅", "Grün": "Grün", "Platz": "Platz", "Sitzstufen": "Sitzstufen",
        "Hof": "Hof · offen", "Herzplatz": "Herzplatz", "Garten": "Gemeinschaftsgarten", "Wasser": "Retention"}


def klasse(farbe):
    if farbe in S6.WASSERFARBEN:
        return "Wasser"
    return BELAG.get(farbe, "Grün")


class Schnitt7(S6.Schnitt):
    def __init__(self, key):
        c = dict(SCHNITTE[key], kanal=None)
        self.c, self.key = c, key
        (px, py), (ux, uy), (vx, vy) = c["p0"], c["u"], c["v"]
        self.L = c["breite"] / K
        self.linie = LineString([(px, py), (px + ux * self.L, py + uy * self.L)])
        self.s = lambda x, y: (x - px) * ux + (y - py) * uy
        self.d = lambda x, y: (x - px) * vx + (y - py) * vy
        self.welt_s = lambda s_: (px + ux * s_, py + uy * s_)
        self.RL, self.OBEN, self.Y0 = 0.0, 16.0, Y0
        self.W, self.H = c["breite"], HOCH
        self.o = []

    def entlang(self, s_):
        """Weltkoordinate entlang der Linie (x oder y), für die Zonen."""
        x, y = self.welt_s(s_)
        return x if self.c["u"][0] else y

    def belag(self, schritt=0.25):
        ss = np.arange(0, self.L, schritt)
        xy = np.array([self.welt_s(s_) for s_ in ss])
        oben = np.full(len(ss), -1); kl = np.array(["Fahrbahn"] * len(ss), dtype=object)   # Papierweiß im Plan = Straße
        for b in D["boden"]:
            g = Polygon(b["ring"]).buffer(0)
            if tuple(b["farbe"]) == (1.0, 1.0, 1.0) and g.area < 1000:      # weiße Ellipsen im Herz = Dach, nicht Boden
                continue
            drin = shapely.contains_xy(g, xy[:, 0], xy[:, 1]) & (b["ordnung"] > oben)
            oben[drin] = b["ordnung"]; kl[drin] = klasse(tuple(b["farbe"]))
        for b in D["boden"]:                                               # Gemeinschaftsgärten liegen im Plan unter einer Lasur
            g = Polygon(b["ring"]).buffer(0)
            if tuple(b["farbe"]) == (0.56, 0.62, 0.33) and g.area > 300:
                kl[shapely.contains_xy(g, xy[:, 0], xy[:, 1])] = "Garten"
        strasse = (np.abs(xy[:, 0] - 79) < 16) | (xy[:, 1] < -195) | (xy[:, 1] > 200) | (xy[:, 0] < -185) | (xy[:, 0] > 240)
        kl[(kl == "Fahrbahn") & ~strasse] = "Hof"                                 # Papierweiß im Block = Hof/Durchgang
        for h in D["haeuser"]:
            drin = shapely.contains_xy(Polygon(h["ring"]).buffer(0), xy[:, 0], xy[:, 1])
            kl[drin] = "Haus"
        runs = []
        for s_, k in zip(ss, kl):
            if runs and runs[-1][2] == k:
                runs[-1][1] = s_ + schritt
            else:
                runs.append([s_, s_ + schritt, k])
        # Splitter unter 0,75 m dem Nachbarn zuschlagen
        rein = []
        for r in runs:
            if rein and (r[1] - r[0] < 0.75 or rein[-1][2] == r[2]):
                rein[-1][1] = r[1]
            else:
                rein.append(r)
        return [r for r in rein if r[2] != "Haus"]

    def auto(self, s_, farbe, gegen=False):
        m = -1 if gegen else 1
        P = lambda pts: self.poly([(s_ + m * x, z) for x, z in pts], fill=farbe)
        rad = lambda x: f'<circle cx="{self.X(s_ + m * x):.2f}" cy="{self.Y(0.33):.2f}" r="{0.33 * K:.2f}" fill="{farbe}"/>'
        return P([(-2.1, 0.3), (2.1, 0.3), (2.15, 0.85), (1.2, 0.95), (0.6, 1.45), (-1.2, 1.45), (-1.7, 0.95), (-2.15, 0.85)]) + rad(-1.35) + rad(1.35)

    def ebene(self, name, clip=True):
        """Oberste Gruppe je Thema = eigene Ebene in Illustrator; schließt die vorige."""
        if getattr(self, "_offen", False):
            self.o.append("</g>")
        self._offen = bool(name)
        if name:
            self.o.append(f'<g id="{name}"' + (f' clip-path="url(#blatt{self.key})"' if clip else "") + ">")

    def zeichnen(self):
        o, c = self.o, self.c
        o.append(f'<defs><linearGradient id="himmel{self.key}" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{HIMMEL}"/>'
                 f'<stop offset="1" stop-color="#E4F8FF"/></linearGradient><clipPath id="blatt{self.key}"><rect width="{self.W}" height="{self.H}"/></clipPath></defs>'
                 "")
        self.ebene("Himmel")
        o.append(f'<rect width="{self.W}" height="{self.Y0:.2f}" fill="url(#himmel{self.key})"/>')
        # --- Hintergrund nach Tiefe
        bg = []
        for k in S["koerper"]:
            if Polygon(k["ring"]).buffer(0).intersects(self.linie):
                continue
            s0, s1, d = self.projektion(k["ring"])
            if 0 < d < S6.TIEFE and s1 > 0 and s0 < self.L:
                bg.append((d, "haus", (s0, s1, k["z0"], k["z1"], k.get("ebene", ""))))
        for k in S["kontext"]:
            if Polygon(k["ring"]).buffer(0).intersects(self.linie):
                continue
            s0, s1, d = self.projektion(k["ring"])
            if 0 < d < S6.TIEFE and s1 > 0 and s0 < self.L:
                bg.append((d + 5, "bestand", (s0, s1, 0, k["h"], "")))
        for i, (x, y, r) in enumerate(D["baeume"]):
            d, s_ = self.d(x, y), self.s(x, y)
            if r + 6 < d < S6.TIEFE * 0.8 and -5 < s_ < self.L + 5:
                bg.append((d, "baum", (s_, r, i)))
        self.ebene("Hintergrund")
        for d, art, a in sorted(bg, key=lambda t: -t[0]):
            if art == "baum":
                o.append(self.baum(a[0], min(7.0, max(4.0, a[1] * 2.0)), d, a[2], nah=d < 25))
                continue
            s0, s1, z0, z1, eb = a
            st = S6.ton(d, C["anthrazit"] if art == "haus" else "#8E979C")
            fill = (C["rosasehrhell"] if eb == "EG_Gewerbe" else C["weiss"]) if art == "haus" else S6.mix("#DDE3E6", "#EEF6F9", min(1, d / S6.TIEFE))
            o.append(self.rect(s0, s1, z0, z1, fill=fill, stroke=st, stroke_width=0.2 if d < 40 and art == "haus" else 0.12))
            if art == "haus" and d < 90:
                zz = z0
                while zz < z1 - 1.0:
                    x = s0 + 1.2
                    while x < s1 - 2.0:
                        o.append(self.rect(x, x + 1.3, zz + 0.9, zz + 2.5, fill="none", stroke=S6.mix(st, C["papier"], 0.45), stroke_width=0.07))
                        x += 3.0
                    zz += 5.0 if eb == "EG_Gewerbe" else 4.2 if zz == 0 else 3.1
        # --- Erdreich, Belagband, Wasser, Geländelinie
        W = self.wasser()
        prof = [(-10, 0.0)]
        for s0, s1, spiegel, sohle, name in W:
            br = min(2.0, (s1 - s0) / 3)
            prof += [(s0, 0.0), (s0 + br, sohle), (s1 - br, sohle), (s1, 0.0)]
        prof.append((self.L + 10, 0.0))
        self.ebene("Gelaende_Belag_Wasser")
        o.append(self.poly(prof + [(self.L + 10, -20.0), (-10, -20.0)], fill=ERDE))
        self.runs = self.belag()
        for s0, s1, k in self.runs:
            if k != "Wasser":
                o.append(self.rect(s0, s1, -0.7, 0, fill=BAND[k]))
        for s0, s1, spiegel, sohle, name in W:
            br = min(2.0, (s1 - s0) / 3)
            t = spiegel / sohle if sohle else 0
            o.append(self.poly([(s0 + br * t, spiegel), (s1 - br * t, spiegel), (s1 - br, sohle), (s0 + br, sohle)], fill=C["aquahell"]))
            o.append(f'<line x1="{self.X(s0 + br * t):.2f}" y1="{self.Y(spiegel):.2f}" x2="{self.X(s1 - br * t):.2f}" y2="{self.Y(spiegel):.2f}" stroke="{C["petrol"]}" stroke-width="0.25"/>')
        o.append(f'<path d="M{" L".join(f"{self.X(s_):.2f},{self.Y(z):.2f}" for s_, z in prof)}" fill="none" stroke="{C["schwarz"]}" stroke-width="0.5" stroke-linejoin="round"/>')
        # --- Quartiersherz: Sitzstufen + Membrandach (schematisch, im Plan als Bild)
        if self.key == "BB":
            self.ebene("Herz_Sitzstufen_Dach")
            sm = self.s(*HERZ)
            for i, r in enumerate((13.0, 10.5, 8.0)):
                for sg in (-1, 1):
                    o.append(self.rect(min(sm + sg * r, sm + sg * (r - 2.5)), max(sm + sg * r, sm + sg * (r - 2.5)), 0, 0.45 * (i + 1),
                                       fill=BAND["Sitzstufen"], stroke=C["schwarz"], stroke_width=0.15))
            for sg in (-1, 1):
                o.append(self.rect(sm + sg * 12 - 0.15, sm + sg * 12 + 0.15, 0, 6.2, fill=C["schwarz"]))
            o.append(f'<path d="M{self.X(sm - 16):.2f},{self.Y(6.0):.2f} Q{self.X(sm):.2f},{self.Y(9.5):.2f} {self.X(sm + 16):.2f},{self.Y(6.0):.2f}" '
                     f'fill="none" stroke="{C["schwarz"]}" stroke-width="0.55"/>')
            self.dach = (sm, 8.3)
        # --- geschnittene Häuser
        self.ebene("Gebaeude_geschnitten")
        oben = {}
        for k in S["koerper"] + [dict(k, z0=0, z1=k["h"], ebene="Bestand") for k in S["kontext"]]:
            g = Polygon(k["ring"]).buffer(0)
            for s0, s1 in self.intervalle(g):
                z0, z1, eb = k["z0"], k["z1"], k["ebene"]
                if eb == "Bestand":
                    o.append(self.rect(s0, s1, z0, z1, fill=C["grau05"], stroke=C["schwarz"], stroke_width=0.4))
                    continue
                o.append(self.rect(s0, s1, z0, z1, fill=C["rosasehrhell"] if eb == "EG_Gewerbe" else C["weiss"]))
                zz, ebenen = z0, []
                while zz < z1 - 0.5:
                    ebenen.append(zz); zz += 5.0 if eb == "EG_Gewerbe" else (4.2 if zz == 0 else 3.1)
                for zb in ebenen + [z1 - 0.35]:
                    o.append(self.rect(s0, s1, zb, zb + 0.35, fill=C["schwarz"]))
                o.append(self.rect(s0, s0 + 0.35, z0, z1, fill=C["schwarz"]) + self.rect(s1 - 0.35, s1, z0, z1, fill=C["schwarz"]))
                if not eb == "EG_Gewerbe":
                    o.append(self.rect(s0 + 0.35, s1 - 0.35, z1, z1 + 0.45, fill=C["salbei"], stroke=C["olivdunkel"], stroke_width=0.1))
                    oben[(round(s0, 1), round(s1, 1))] = (z1, k.get("G"))
        self.oben = oben
        # --- Bäume in der Schnittzone
        self.ebene("Baeume")
        for i, (x, y, r) in enumerate(D["baeume"]):
            d, s_ = self.d(x, y), self.s(x, y)
            if -r - 6 <= d <= r + 6 and 0 < s_ < self.L and not any(a - 1 < s_ < b + 1 for a, b in oben):
                o.append(self.baum(s_, min(7.0, max(4.0, r * 2.1)), 0, 1000 + i, nah=True))
        # --- Parkbäume: im Plan als Bildtextur, daher schematisch in Grünflächen ab 6 m ergänzt
        baum_s = [self.s(x, y) for x, y, r in D["baeume"] if abs(self.d(x, y)) <= r + 6]
        rb = random.Random(3)
        for s0, s1, k in self.runs:
            if k in ("Grün", "Garten") and s1 - s0 > 6:
                s_ = s0 + rb.uniform(2.5, 5)
                while s_ < s1 - 2.5:
                    if not any(abs(s_ - b) < 6 for b in baum_s) and not (self.key == "BB" and abs(s_ - self.s(*HERZ)) < 17):
                        o.append(self.baum(s_, rb.uniform(4.2, 6.5), 0, int(s_ * 10) + 7, nah=True))
                        baum_s.append(s_)
                    s_ += rb.uniform(9, 14)
        # --- Menschen, Räder, Autos nach Belag
        self.ebene("Menschen_Raeder_Autos")
        rnd = random.Random(len(self.key) + 7)
        for s0, s1, k in self.runs:
            b = s1 - s0
            if k == "Fahrbahn" and b > 2.5:
                gegen = self.entlang((s0 + s1) / 2) > ACHSE_X if self.key == "AA" else rnd.random() < 0.5
                o.append(self.auto((s0 + s1) / 2, C["anthrazit"], gegen))
            elif k == "Radweg" and b > 2:
                o.append(self.mensch(s0 + b * 0.3, "rad", C["anthrazit"]) + self.mensch(s0 + b * 0.75, "rad", C["anthrazit"], True))
            elif k in ("Fußweg", "Platz", "Hof", "Herzplatz", "Garten", "Grün") and b > 3:
                n = max(1, int(b / 14))
                for j in range(n):
                    s_ = s0 + b * (j + rnd.uniform(0.3, 0.7)) / n
                    z = 0.0
                    o.append(self.mensch(s_, rnd.choice(("gehen", "stehen", "gehen", "kind")), C["anthrazit"], rnd.random() < 0.5))
                    if k in ("Platz", "Herzplatz", "Garten") and rnd.random() < 0.6:
                        o.append(self.mensch(s_ + 1.0, "stehen", C["anthrazit"], True))
        if self.key == "BB":                                              # Leute auf den Sitzstufen
            sm = self.s(*HERZ)
            for sg, r, z in ((-1, 9.5, 0.9), (1, 12, 0.45), (1, 9.3, 0.9)):
                o.append(f'<g transform="translate(0,{-z * K:.2f})">' + self.mensch(sm + sg * r, "stehen", C["anthrazit"], sg > 0, 0.72) + "</g>")
        self.beschriften(W)
        self.ebene(None)
        return self

    def beschriften(self, W):
        o, c = self.o, self.c
        t = lambda x, y, s_, size=2.2, farbe=C["anthrazit"], weight=None, anchor=None: self.text(x, y, s_, size, farbe, weight, anchor)
        th = lambda *a, **k: t(*a, **k).replace("<text ", '<text paint-order="stroke" stroke="#FFFFFF" stroke-width="0.55" stroke-linejoin="round" ')
        self.ebene("Zonen", clip=False)
        for a, b, name in c["zonen"]:
            s0, s1 = max(0, a - (c["p0"][0] if c["u"][0] else c["p0"][1])), min(self.L, b - (c["p0"][0] if c["u"][0] else c["p0"][1]))
            if s1 - s0 < 5:
                continue
            x0, x1, y = self.X(s0) + 0.6, self.X(s1) - 0.6, 5.0
            o.append(f'<line x1="{x0:.2f}" y1="{y + 1.4:.2f}" x2="{x1:.2f}" y2="{y + 1.4:.2f}" stroke="{C["altrosadunkel"]}" stroke-width="0.25"/>'
                     + f'<line x1="{x0:.2f}" y1="{y + 0.6:.2f}" x2="{x0:.2f}" y2="{y + 2.2:.2f}" stroke="{C["altrosadunkel"]}" stroke-width="0.25"/>'
                     + f'<line x1="{x1:.2f}" y1="{y + 0.6:.2f}" x2="{x1:.2f}" y2="{y + 2.2:.2f}" stroke="{C["altrosadunkel"]}" stroke-width="0.25"/>'
                     + t((x0 + x1) / 2, y, name.upper(), 2.3, C["altrosadunkel"], "bold", "middle"))
        self.ebene("Geschosse_Koten", clip=False)
        for (s0, s1), (z, G) in sorted(self.oben.items()):
            if s1 - s0 < 3:
                continue
            xm = self.X((s0 + s1) / 2)
            o.append(t(xm, self.Y(z + 0.45) - 4.2, ROEM.get(G, ""), 3.4, C["schwarz"], "bold", "middle")
                     + t(xm, self.Y(z + 0.45) - 1.2, f"+{z + 0.45:.2f}".replace(".", ","), 1.6, C["anthrazit"], anchor="middle"))
        self.ebene("Beschriftung_Freiraum", clip=False)
        for s0, s1, k in self.runs:
            if k == "Garten" and s1 - s0 > 8:
                xm = self.X((s0 + s1) / 2)
                o.append(th(xm, self.Y(5.2), "Gemeinschaftsgarten", 1.9, C["schwarz"], "bold", "middle")
                         + th(xm, self.Y(5.2) + 2.4, "halböffentlich · abends abgeschlossen", 1.6, C["anthrazit"], anchor="middle"))
            if k == "Hof" and s1 - s0 > 12:
                o.append(th(self.X((s0 + s1) / 2), self.Y(5.2), "Hof · öffentlich durchwegbar", 1.6, C["anthrazit"], anchor="middle"))
        if self.key == "BB":
            sm, zd = self.dach
            o.append(t(self.X(sm), self.Y(zd) - 1.5, "Dach über den Sitzstufen", 1.7, C["anthrazit"], anchor="middle"))
        # Fahrtrichtung in der Bewegungsader (A–A' blickt nach Norden: ↓ Süd = auf uns zu ⊙, ↑ Nord = von uns weg ⊗)
        if self.key == "AA":
            for s0, s1, k in self.runs:
                if k == "Fahrbahn" and s1 - s0 > 2.5:
                    nord = self.entlang((s0 + s1) / 2) > ACHSE_X
                    xm = self.X((s0 + s1) / 2)
                    o.append(th(xm, self.Y(4.6), "↑ Nord" if nord else "↓ Süd", 2.0, C["schwarz"], "bold", "middle")
                             + th(xm, self.Y(3.4), "Einbahn", 1.6, C["anthrazit"], anchor="middle"))
        self.ebene("Masskette_Belag", clip=False)
        yk = self.Y(0) + 4.0
        kanten = sorted({0.0, self.L} | {round(v, 1) for k in self.oben for v in k} | {round(v, 1) for r in self.runs for v in r[:2]})
        kette = [kanten[0]]
        for p in kanten[1:]:
            if p - kette[-1] >= 1.8:
                kette.append(p)
        o.append(f'<line x1="{self.X(0):.2f}" y1="{yk:.2f}" x2="{self.X(self.L):.2f}" y2="{yk:.2f}" stroke="{C["schwarz"]}" stroke-width="0.12"/>')
        for a, b in zip(kette, kette[1:]):
            if b - a >= 3.2:
                o.append(t((self.X(a) + self.X(b)) / 2, yk - 0.6, f"{b - a:.1f}".replace(".", ",").replace(",0", ""), 1.5, C["schwarz"], anchor="middle"))
        for p in kette:
            o.append(f'<line x1="{self.X(p) - 0.6:.2f}" y1="{yk + 0.6:.2f}" x2="{self.X(p) + 0.6:.2f}" y2="{yk - 0.6:.2f}" stroke="{C["schwarz"]}" stroke-width="0.2"/>')
        for s0, s1, k in self.runs:
            if s1 - s0 >= 1.6:
                xm, y = self.X((s0 + s1) / 2) + 0.55, yk + 2.0
                o.append(f'<text transform="translate({xm:.2f},{y:.2f}) rotate(90)" font-size="1.55" fill="{C["schwarz"]}">{TEXT[k]}</text>')
        for (s0, s1), (z, G) in self.oben.items():
            if s1 - s0 >= 3:
                o.append(t(self.X((s0 + s1) / 2), yk + 3.6, "Haus", 1.55, C["schwarz"], anchor="middle"))
        o.append(t(1.5, self.Y(0) - 0.8, "±0,00", 1.6, C["schwarz"]))
        # Fuß: Lageskizze, Legende, Blickrichtung, Maßstab (unten rechts bleibt frei für den Titel der Vorlage)
        self.ebene("Lageskizze", clip=False)
        self.lageskizze(2.0, self.H - 19.2, 15.0)
        self.ebene("Titel_Legende_Massstab", clip=False)
        x, y = 20.0, self.H - 17.0
        o.append(t(x, y, f"Schnitt {c['titel']} · M 1:500 · {c['blick']}", 2.2, C["schwarz"], "bold"))
        for i, k in enumerate(("Fahrbahn", "Radweg", "Fußweg", "Platz", "Hof", "Grün", "Garten", "Wasser")):
            xi, yi = x + (i % 4) * 22, y + 3.4 + (i // 4) * 3.0
            o.append(f'<rect x="{xi:.2f}" y="{yi - 1.6:.2f}" width="3.2" height="1.8" fill="{BAND[k]}" stroke="{C["schwarz"]}" stroke-width="0.08"/>'
                     + t(xi + 4.0, yi, {"Garten": "Gemeinschaftsgarten", "Wasser": "Wasser / Retention", "Hof": "Hof"}.get(k, k), 1.6, C["schwarz"]))
        o.append(t(x, y + 9.8, "Geschosse als römische Ziffer · Höhen in m über Gelände · EG 4,20 m (Gewerbe 5,00 m), OG 3,10 m", 1.5, C["schwarz"]))
        xm, ym = x + 92, y - 1.6
        o.append(f'<rect x="{xm:.2f}" y="{ym:.2f}" width="{10 * K:.2f}" height="0.9" fill="{C["schwarz"]}"/>'
                 f'<rect x="{xm + 10 * K:.2f}" y="{ym:.2f}" width="{10 * K:.2f}" height="0.9" fill="none" stroke="{C["schwarz"]}" stroke-width="0.12"/>'
                 + t(xm, ym + 3.2, "0", 1.5, C["schwarz"], anchor="middle") + t(xm + 10 * K, ym + 3.2, "10", 1.5, C["schwarz"], anchor="middle")
                 + t(xm + 20 * K, ym + 3.2, "20 m", 1.5, C["schwarz"], anchor="middle"))

    def lageskizze(self, x0, y0, b):
        o = self.o
        xa, ya, xb, yb = -200, -300, 300, 320
        k = b / (xb - xa)
        P = lambda x, y: (x0 + (x - xa) * k, y0 + (yb - y) * k)
        d = lambda g: "M" + " L".join("%.2f,%.2f" % P(x, y) for x, y in g.exterior.coords) + "Z"
        o.append(f'<rect x="{x0:.2f}" y="{y0:.2f}" width="{b:.2f}" height="{(yb - ya) * k:.2f}" fill="{C["papier"]}" stroke="{C["schwarz"]}" stroke-width="0.1"/>')
        for bo in D["boden"]:
            if tuple(bo["farbe"]) == (0.49, 0.7, 0.71):
                o.append(f'<path d="{d(Polygon(bo["ring"]).buffer(0))}" fill="{BAND["Radweg"]}"/>')
        for h in D["haeuser"]:
            o.append(f'<path d="{d(Polygon(h["ring"]).buffer(0))}" fill="{C["anthrazit"]}"/>')
        (ax, ay), (bx, by) = self.linie.coords
        (u0, v0), (u1, v1) = P(ax, ay), P(bx, by)
        o.append(f'<line x1="{u0:.2f}" y1="{v0:.2f}" x2="{u1:.2f}" y2="{v1:.2f}" stroke="{C["altrosa"]}" stroke-width="0.5"/>')
        vx, vy = self.c["v"]
        for u, v in ((u0, v0), (u1, v1)):
            o.append(f'<path d="M{u:.2f},{v:.2f} l{vx * 2:.2f},{-vy * 2:.2f}" stroke="{C["altrosa"]}" stroke-width="0.5"/>')
        o.append(self.text(x0 + b - 0.8, y0 + 2.2, "N↑", 1.6, C["schwarz"], "bold", "end"))

    def svg(self):
        return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{self.W}mm" height="{self.H}mm" viewBox="0 0 {self.W} {self.H}" '
                f'font-family=\'{FONT}\'>' + "".join(self.o) + "</svg>")


def main():
    for key in SCHNITTE:
        sch = Schnitt7(key).zeichnen()
        pfad = os.path.join(OUT, f"schnitt_{key}_500.svg")
        open(pfad, "w", encoding="utf-8").write(sch.svg())
        print(pfad, f"{sch.W} × {sch.H} mm", [(round(a, 1), round(b, 1), k) for a, b, k in sch.runs][:40])
        subprocess.run(["node", os.path.join(HIER, "werkzeuge", "svg_pdf.js"), OUT, pfad], check=True)
        subprocess.run(["node", os.path.join(HIER, "werkzeuge", "shot2.js"), "4000", pfad.replace(".svg", ".png"), pfad], check=True)


if __name__ == "__main__":
    main()
