"""
Stand 7 – die beiden Schnitte noch einmal minimalistisch in Schwarz-Weiß, gleiche Rahmen wie die Layoutvorlage
(A–A' 274 × 100 mm, B–B' 423 × 100 mm, M 1:500):
  geschnittene Wände/Decken schwarz (0,35 m, eine Decke zwischen Gewerbe-EG und 1. OG), Ansicht dahinter als dünne Linie,
  Bäume als Umriss, Menschen/Räder/Autos als Silhouette, nur Geschosse (römisch), Zonen, A/A' und Titel als Text.
  Schnittführung: Schlüsselplan im Rahmen + out7/schnittfuehrung_M2000.svg (beide Linien genau im Lageplan 1:2000 zum Überlegen).
Ausgabe: out7/schnitt_AA_500_sw.svg/.pdf/.png, out7/schnitt_BB_500_sw.svg/.pdf/.png, out7/schnittfuehrung_M2000.svg/.pdf
Aufruf: python3 schnitte7_sw.py   (nach stand7_modell.py)
"""
import os, random, subprocess
from shapely.geometry import Polygon
import schnitte7 as S7
from schnitte7 import K, ROEM, HERZ, ACHSE_X, S, D, FONT

SW, WS, GRAU = "#000000", "#FFFFFF", "#9A9A9A"
WAND = 0.35                                                       # m, Wände und Decken im Schnitt
NAH = 80.0                                                        # m, so tief wird die Ansicht dahinter gezeichnet


def haeuser():
    """Ein Körper je Haus (Gewerbe-EG + OG zusammengelegt, sonst liegt dazwischen eine doppelte Decke)."""
    h = {}
    for k in S["koerper"]:
        a = h.setdefault(k["id"], dict(ring=k["ring"], z0=k["z0"], z1=k["z1"], G=k["G"], gewerbe=False))
        a["z0"], a["z1"] = min(a["z0"], k["z0"]), max(a["z1"], k["z1"])
        a["gewerbe"] |= k["ebene"] == "EG_Gewerbe"
    return list(h.values())


class SchnittSW(S7.Schnitt7):
    def baum(self, s_, r, seed):
        rnd = random.Random(seed)
        st = rnd.uniform(2.6, 3.4)
        rx, rz = r * rnd.uniform(0.9, 1.1), r * rnd.uniform(0.95, 1.15)
        cx, cy = self.X(s_), self.Y(st + rz)
        return (f'<line x1="{self.X(s_):.2f}" y1="{self.Y(0):.2f}" x2="{self.X(s_):.2f}" y2="{self.Y(st + rz * 0.6):.2f}" stroke="{SW}" stroke-width="0.18"/>'
                f'<ellipse cx="{cx:.2f}" cy="{cy:.2f}" rx="{rx * K:.2f}" ry="{rz * K:.2f}" fill="{WS}" fill-opacity="0.85" stroke="{SW}" stroke-width="0.12"/>')

    def zeichnen(self):
        o, c = self.o, self.c
        o.append(f'<defs><clipPath id="blatt{self.key}"><rect width="{self.W}" height="{self.H}"/></clipPath></defs>'
                 f'<rect width="{self.W}" height="{self.H}" fill="{WS}"/>')
        # --- Ansicht dahinter: nur Umrisse, fern zuerst
        self.ebene("Ansicht_dahinter")
        bg = []
        for k in haeuser() + [dict(ring=k["ring"], z0=0, z1=k["h"]) for k in S["kontext"]]:
            if Polygon(k["ring"]).buffer(0).intersects(self.linie):
                continue
            s0, s1, d = self.projektion(k["ring"])
            if 0 < d < NAH and s1 > 0 and s0 < self.L:
                bg.append((d, s0, s1, k["z0"], k["z1"]))
        for d, s0, s1, z0, z1 in sorted(bg, reverse=True):
            o.append(self.rect(s0, s1, z0, z1, fill=WS, stroke=GRAU if d > 40 else SW, stroke_width=0.08))
        # --- Gelände: eine Linie, Wasser als Mulde mit Wasserspiegel
        self.ebene("Gelaende_Wasser")
        W = self.wasser()
        prof = [(-10, 0.0)]
        for s0, s1, spiegel, sohle, name in W:
            br = min(2.0, (s1 - s0) / 3)
            prof += [(s0, 0.0), (s0 + br, sohle), (s1 - br, sohle), (s1, 0.0)]
            t = spiegel / sohle if sohle else 0
            o.append(f'<line x1="{self.X(s0 + br * t):.2f}" y1="{self.Y(spiegel):.2f}" x2="{self.X(s1 - br * t):.2f}" y2="{self.Y(spiegel):.2f}" '
                     f'stroke="{SW}" stroke-width="0.12"/>')
        prof.append((self.L + 10, 0.0))
        o.append(self.poly(prof + [(self.L + 10, -2.0), (-10, -2.0)], fill=WS))
        o.append(f'<path d="M{" L".join(f"{self.X(s_):.2f},{self.Y(z):.2f}" for s_, z in prof)}" fill="none" stroke="{SW}" stroke-width="0.45" stroke-linejoin="round"/>')
        self.runs = self.belag()
        # --- Quartiersherz: Sitzstufen geschnitten, Dach als Linie
        if self.key == "BB":
            self.ebene("Herz_Sitzstufen_Dach")
            sm = self.s(*HERZ)
            for i, r in enumerate((13.0, 10.5, 8.0)):
                for sg in (-1, 1):
                    o.append(self.rect(min(sm + sg * r, sm + sg * (r - 2.5)), max(sm + sg * r, sm + sg * (r - 2.5)), 0, 0.45 * (i + 1), fill=SW))
            for sg in (-1, 1):
                o.append(self.rect(sm + sg * 12 - 0.15, sm + sg * 12 + 0.15, 0, 6.2, fill=SW))
            o.append(f'<path d="M{self.X(sm - 16):.2f},{self.Y(6.0):.2f} Q{self.X(sm):.2f},{self.Y(9.5):.2f} {self.X(sm + 16):.2f},{self.Y(6.0):.2f}" '
                     f'fill="none" stroke="{SW}" stroke-width="0.4"/>')
        # --- geschnittene Häuser: Wände und Decken schwarz
        self.ebene("Gebaeude_geschnitten")
        oben = {}
        for k in haeuser() + [dict(ring=k["ring"], z0=0, z1=k["h"], G=None, gewerbe=False, bestand=True) for k in S["kontext"]]:
            g = Polygon(k["ring"]).buffer(0)
            for s0, s1 in self.intervalle(g):
                z0, z1 = k["z0"], k["z1"]
                o.append(self.rect(s0, s1, z0, z1, fill=WS))
                ebenen, zz = [], z0
                while zz < z1 - 0.5 and not k.get("bestand"):
                    ebenen.append(zz)
                    zz += 5.0 if (zz == z0 and k["gewerbe"]) else 4.2 if zz == z0 else 3.1
                for zb in ebenen + [z1 - WAND]:
                    o.append(self.rect(s0, s1, zb, zb + WAND, fill=SW))
                o.append(self.rect(s0, s0 + WAND, z0, z1, fill=SW) + self.rect(s1 - WAND, s1, z0, z1, fill=SW))
                if k.get("G"):
                    oben[(round(s0, 1), round(s1, 1))] = (z1, k["G"])
        self.oben = oben
        # --- Bäume: aus dem Plan in der Schnittzone, dazu wenige in Grünflächen ab 8 m
        self.ebene("Baeume")
        frei = lambda s_: not any(a - 1 < s_ < b + 1 for a, b in oben)
        baum_s = []
        for i, (x, y, r) in enumerate(D["baeume"]):
            d, s_ = self.d(x, y), self.s(x, y)
            if -r - 6 <= d <= r + 6 and 0 < s_ < self.L and frei(s_) and all(abs(s_ - b) > 4 for b in baum_s):   # dicht stehende Planbäume nur einmal
                o.append(self.baum(s_, min(4.0, max(2.5, r * 1.1)), 1000 + i))
                baum_s.append(s_)
        rb = random.Random(3)
        for s0, s1, k in self.runs:
            if k in ("Grün", "Garten") and s1 - s0 > 8:
                s_ = s0 + rb.uniform(3, 5)
                while s_ < s1 - 3:
                    if all(abs(s_ - b) > 8 for b in baum_s) and frei(s_) and not (self.key == "BB" and abs(s_ - self.s(*HERZ)) < 17):
                        o.append(self.baum(s_, rb.uniform(2.6, 3.8), int(s_ * 10) + 7))
                        baum_s.append(s_)
                    s_ += rb.uniform(11, 16)
        # --- wenige Menschen, Räder, Autos als Silhouette
        self.ebene("Menschen_Raeder_Autos")
        rnd = random.Random(len(self.key) + 7)
        for s0, s1, k in self.runs:
            b = s1 - s0
            if k == "Fahrbahn" and b > 2.5:
                gegen = self.entlang((s0 + s1) / 2) > ACHSE_X if self.key == "AA" else rnd.random() < 0.5
                o.append(self.auto((s0 + s1) / 2, SW, gegen))
            elif k == "Radweg" and b > 2:
                o.append(self.mensch(s0 + b * 0.5, "rad", SW))
            elif k in ("Fußweg", "Platz", "Hof", "Herzplatz", "Garten", "Grün") and b > 6:
                for j in range(max(1, int(b / 22))):
                    o.append(self.mensch(s0 + b * (j + rnd.uniform(0.3, 0.7)) / max(1, int(b / 22)), rnd.choice(("gehen", "stehen")), SW, rnd.random() < 0.5))
        self.beschriften(W)
        self.ebene(None)
        return self

    def beschriften(self, W):
        o, c = self.o, self.c
        t = lambda x, y, s_, size=1.8, weight=None, anchor=None: self.text(x, y, s_, size, SW, weight, anchor)
        self.ebene("Geschosse", clip=False)
        for (s0, s1), (z, G) in sorted(self.oben.items()):
            if s1 - s0 >= 3:
                o.append(t(self.X((s0 + s1) / 2), self.Y(z) - 1.6, ROEM.get(G, ""), 2.6, anchor="middle"))
        self.ebene("Zonen_A", clip=False)
        a0 = c["p0"][0] if c["u"][0] else c["p0"][1]
        for a, b, name in c["zonen"]:
            s0, s1 = max(0, a - a0), min(self.L, b - a0)
            if s1 - s0 >= 5:
                o.append(t(self.X((s0 + s1) / 2), self.Y(0) + 3.2, name, 1.7, anchor="middle"))
        buchst = c["titel"].split("–")[0]
        o.append(t(2.0, 6.0, buchst, 4.2, "bold") + t(self.W - 2.0, 6.0, buchst + "'", 4.2, "bold", "end"))
        o.append(t(self.X(0) + 0.6, self.Y(0) - 0.8, "±0,00", 1.5))
        # Fuß: Schlüsselplan + Titel + Maßstab
        self.ebene("Schluesselplan", clip=False)
        self.schluessel(2.0, self.H - 34.0, 34.0)
        self.ebene("Titel_Massstab", clip=False)
        x, y = 30.0, self.H - 9.0
        o.append(t(x, y, f"Schnitt {c['titel']}", 2.6, "bold") + t(x, y + 3.6, f"M 1:500 · {c['blick']}", 1.8))
        xm, ym = x + 48, y - 1.2
        o.append(f'<rect x="{xm:.2f}" y="{ym:.2f}" width="{10 * K:.2f}" height="0.7" fill="{SW}"/>'
                 f'<rect x="{xm + 10 * K:.2f}" y="{ym:.2f}" width="{10 * K:.2f}" height="0.7" fill="none" stroke="{SW}" stroke-width="0.12"/>'
                 + t(xm, ym + 3.0, "0", 1.5, anchor="middle") + t(xm + 20 * K, ym + 3.0, "20 m", 1.5, anchor="middle"))

    def schluessel(self, x0, y0, hoch):
        """Schlüsselplan: Häuser schwarz, Schnittlinie mit Blickpfeilen und A / A' an den Enden."""
        o = self.o
        xa, ya, xb, yb = -215, -320, 305, 385
        k = hoch / (yb - ya)
        P = lambda x, y: (x0 + (x - xa) * k, y0 + (yb - y) * k)
        d = lambda g: "M" + " L".join("%.2f,%.2f" % P(x, y) for x, y in g.exterior.coords) + "Z"
        o.append(f'<rect x="{x0:.2f}" y="{y0:.2f}" width="{(xb - xa) * k:.2f}" height="{hoch:.2f}" fill="{WS}" stroke="{SW}" stroke-width="0.1"/>')
        for h in D["haeuser"]:
            o.append(f'<path d="{d(Polygon(h["ring"]).buffer(0))}" fill="{GRAU}"/>')
        (ax, ay), (bx, by) = self.linie.coords
        (u0, v0), (u1, v1) = P(ax, ay), P(bx, by)
        o.append(f'<line x1="{u0:.2f}" y1="{v0:.2f}" x2="{u1:.2f}" y2="{v1:.2f}" stroke="{SW}" stroke-width="0.35" stroke-dasharray="1.6 0.5 0.3 0.5"/>')
        vx, vy = self.c["v"]
        ux, uy = self.c["u"]
        buchst = self.c["titel"].split("–")[0]
        for (u, v), name, rueck in (((u0, v0), buchst, -1), ((u1, v1), buchst + "'", 1)):
            pu, pv = u + vx * 2.2, v - vy * 2.2
            o.append(f'<line x1="{u:.2f}" y1="{v:.2f}" x2="{pu:.2f}" y2="{pv:.2f}" stroke="{SW}" stroke-width="0.35"/>'
                     f'<path d="M{pu + vx * 0.9:.2f},{pv - vy * 0.9:.2f} L{pu - vy * 0.6:.2f},{pv - vx * 0.6:.2f} L{pu + vy * 0.6:.2f},{pv + vx * 0.6:.2f}Z" fill="{SW}"/>')
            o.append(self.text(u + rueck * ux * 2.2 + vx * 1.2, v - rueck * uy * 2.2 - vy * 1.2 + 0.6, name, 1.7, SW, "bold", "middle"))
        o.append(self.text(x0 + (xb - xa) * k - 0.8, y0 + 2.2, "N↑", 1.5, SW, "bold", "end"))


def schnittfuehrung(schnitte):
    """Beide Schnittlinien im Lageplan M 1:2000 (0,5 mm je m) zum Überlegen auf den eigenen Lageplan; Häuser als Passer."""
    xa, ya, xb, yb = -225, -330, 315, 395
    m = 0.5
    W, H = (xb - xa) * m, (yb - ya) * m
    P = lambda x, y: ((x - xa) * m, (yb - y) * m)
    d = lambda g: "M" + " L".join("%.2f,%.2f" % P(x, y) for x, y in g.exterior.coords) + "Z"
    o = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{W:.2f}mm" height="{H:.2f}mm" viewBox="0 0 {W:.2f} {H:.2f}" font-family=\'{FONT}\'>',
         '<g id="Haeuser_als_Passer">'] + [f'<path d="{d(Polygon(h["ring"]).buffer(0))}" fill="none" stroke="{GRAU}" stroke-width="0.15"/>' for h in D["haeuser"]] + ["</g>"]
    for sch in schnitte:
        (ax, ay), (bx, by) = sch.linie.coords
        (u0, v0), (u1, v1) = P(ax, ay), P(bx, by)
        vx, vy = sch.c["v"]
        ux, uy = sch.c["u"]
        b = sch.c["titel"].split("–")[0]
        g = [f'<g id="Schnitt_{sch.key}"><line x1="{u0:.2f}" y1="{v0:.2f}" x2="{u1:.2f}" y2="{v1:.2f}" stroke="{SW}" stroke-width="0.5" stroke-dasharray="6 1.5 1 1.5"/>']
        for (u, v), name, r in (((u0, v0), b, -1), ((u1, v1), b + "'", 1)):
            pu, pv = u + vx * 7, v - vy * 7
            g.append(f'<line x1="{u:.2f}" y1="{v:.2f}" x2="{pu:.2f}" y2="{pv:.2f}" stroke="{SW}" stroke-width="0.7"/>'
                     f'<path d="M{pu + vx * 2.6:.2f},{pv - vy * 2.6:.2f} L{pu - vy * 1.7:.2f},{pv - vx * 1.7:.2f} L{pu + vy * 1.7:.2f},{pv + vx * 1.7:.2f}Z" fill="{SW}"/>'
                     f'<text x="{u + r * ux * 5 + vx * 3:.2f}" y="{v - r * uy * 5 - vy * 3 + 1.6:.2f}" font-size="5" font-weight="bold" text-anchor="middle">{name}</text>')
        o += g + ["</g>"]
    o.append(f'<text x="{W - 3:.2f}" y="7" font-size="4" font-weight="bold" text-anchor="end">N↑</text>'
             f'<text x="3" y="{H - 3:.2f}" font-size="3">Schnittführung A–A\' und B–B\' · M 1:2000 · graue Häuser nur zum Ausrichten</text></svg>')
    return "".join(o)


def main():
    out = S7.OUT
    alle = []
    for key in S7.SCHNITTE:
        sch = SchnittSW(key).zeichnen()
        alle.append(sch)
        pfad = os.path.join(out, f"schnitt_{key}_500_sw.svg")
        open(pfad, "w", encoding="utf-8").write(sch.svg())
        assert "#A8EBFF" not in open(pfad).read()                    # Selbstprüfung: kein Himmelblau mehr
        print(pfad)
        subprocess.run(["node", os.path.join(S7.HIER, "werkzeuge", "svg_pdf.js"), out, pfad], check=True)
        subprocess.run(["node", os.path.join(S7.HIER, "werkzeuge", "shot2.js"), "4000", pfad.replace(".svg", ".png"), pfad], check=True)
    pfad = os.path.join(out, "schnittfuehrung_M2000.svg")
    open(pfad, "w", encoding="utf-8").write(schnittfuehrung(alle))
    subprocess.run(["node", os.path.join(S7.HIER, "werkzeuge", "svg_pdf.js"), out, pfad], check=True)
    subprocess.run(["node", os.path.join(S7.HIER, "werkzeuge", "shot2.js"), "1600", pfad.replace(".svg", ".png"), pfad], check=True)
    print(pfad)


if __name__ == "__main__":
    main()
