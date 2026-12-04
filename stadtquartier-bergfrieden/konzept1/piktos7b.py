"""
Stand 7 – alle Einzel-Piktos (K, V, R, T, U, O, W, N) neu im Diagramm-Stil der Referenzen der Nutzerin:
Plan als schräge Ebene (Axonometrie), Häuser als weiße Volumen mit schwarzer Linie, Kontext hellgrau, Bäume als graue Lollis,
Thema des Piktos in Rot/Lachs mit dicken roten Pfeilen, schwarze Figuren. Wasser bleibt hellblau.
Nutzt alle Pikto-Funktionen aus piktos7 unverändert: nur die Kachel (Plan → Axonometrie) und die Farben werden getauscht.
Ausgabe: out7/pikto_axo/*.svg (Reihen) und out7/pikto_ai_axo/<Serie>/*.svg (Einzelkacheln). Aufruf: python3 piktos7b.py
"""
import colorsys, os, random, re
from shapely.geometry import Point, box
from shapely import affinity
import piktos3 as P3
import piktos3c as P3c
import piktos4 as P4
import piktos5 as P5
import piktos7 as P
from piktos3 import C, geo, linie, kreis, text

HIER = P.HIER
P3.OUT = P4.OUT = os.path.join(HIER, "out7", "pikto_axo")
P4.OUT_AI = os.path.join(HIER, "out7", "pikto_ai_axo")
ROT, ROT_D, ROT_H, ROT_HH = "#E05A4E", "#B5392F", "#F2A79E", "#FBE2DE"
SCHWARZ = "#1E2022"
AKTIV = []
GESCHOSS = {6: ROT_D, 5: ROT, 4: ROT_H, 3: "#FFFFFF"}                   # Höhen als Rot-Abstufung
BEHALTEN = {c.lower() for c in (ROT, ROT_D, ROT_H, ROT_HH)}             # schon im Zielschema: nicht umfärben


# ---------------------------------------------------------------- Farben: ein roter Akzent, Grün wird Kontext, Wasser bleibt blau
_cache = {}


def farbe_neu(hx):
    k = hx.lower()
    if k in _cache:
        return _cache[k]
    if k in BEHALTEN:
        return k
    r, g, b = (int(k[i:i + 2], 16) / 255 for i in (1, 3, 5))
    h, l, s = colorsys.rgb_to_hls(r, g, b)
    hd = h * 360
    if s < 0.1 or l < 0.16:
        neu = k                                                         # Schwarz, Grau, Weiß
    elif 165 <= hd < 235:
        neu = "#%02X%02X%02X" % tuple(round(v * 255) for v in colorsys.hls_to_rgb(h, l, min(s, 0.32)))   # Wasser
    elif 60 <= hd < 165:
        neu = "#%02X%02X%02X" % tuple(round(v * 255) for v in colorsys.hls_to_rgb(h, min(0.97, l + 0.02), s * 0.22))  # Grün → Kontext
    elif 28 <= hd < 60 and max(r, g, b) - min(r, g, b) < 0.3:
        neu = "#%02X%02X%02X" % ((round(l * 255),) * 3)                # Sand/Erde → Grau
    elif 28 <= hd < 60:
        neu = ROT_HH if l > 0.86 else ROT_H                            # Gelb/Ocker (Plätze) → Lachs
    else:
        neu = ROT_HH if l > 0.9 else ROT_H if l > 0.76 else ROT if l > 0.5 else ROT_D
    _cache[k] = neu
    return neu


def umfaerben(svg):
    return re.sub(r"#[0-9a-fA-F]{6}(?![0-9a-zA-Z])", lambda m: farbe_neu(m.group()), svg)


# ---------------------------------------------------------------- Kachel als Axonometrie
def mensch(u, v, hp, rnd):
    hp *= rnd.uniform(0.9, 1.08)
    sp = rnd.uniform(-0.08, 0.08) * hp
    return (f'<circle cx="{u:.1f}" cy="{v - 0.9 * hp:.1f}" r="{0.1 * hp:.2f}" fill="{SCHWARZ}"/>'
            f'<path d="M{u - 0.15 * hp:.1f},{v - 0.77 * hp:.1f} L{u + 0.15 * hp:.1f},{v - 0.77 * hp:.1f} L{u + 0.11 * hp:.1f},{v - 0.42 * hp:.1f} '
            f'L{u - 0.11 * hp:.1f},{v - 0.42 * hp:.1f}Z" fill="{SCHWARZ}"/>'
            + linie([(u - 0.05 * hp, v - 0.45 * hp), (u - 0.06 * hp - sp, v)], SCHWARZ, 0.11 * hp, cap="round")
            + linie([(u + 0.05 * hp, v - 0.45 * hp), (u + 0.06 * hp + sp, v)], SCHWARZ, 0.11 * hp, cap="round"))


WEG_F = {(0.93, 0.93, 0.94), (0.88, 0.67, 0.47), (0.95, 0.93, 0.84), (0.87, 0.82, 0.75), (0.88, 0.82, 0.75)}


class AxoKachel(P3c.Axo):
    """Gleiche Schnittstelle wie piktos6.Kachel (g, p, plan, pfeil, schrift, rahmen), aber schräg von Südwesten."""

    def __init__(self, ausschnitt, rand=10):
        x0, y0, x1, y1 = ausschnitt
        super().__init__(Point((x0 + x1) / 2, (y0 + y1) / 2), -32, 40)
        self.aus = box(x0, y0, x1, y1)
        self.rahmen = box(x0 - 50, y0 - 50, x1 + 50, y1 + 50)
        self.fac = 1.7 if max(x1 - x0, y1 - y0) > 300 else 1.0            # im Gesamtplan Höhen überzeichnen, sonst sieht man sie nicht
        ecken = [(x, y) for x in (x0, x1) for y in (y0, y1)]
        self.einpassen([(x, y, 0) for x, y in ecken] + [(x, y, 22 * self.fac) for x, y in ecken], rand=4)
        a, bx, by = self.p(0, 0), self.p(1, 0), self.p(0, 1)
        self.m = [bx[0] - a[0], by[0] - a[0], bx[1] - a[1], by[1] - a[1], a[0], a[1]]
        self.farben = {}

    def _reg(self):
        if self not in AKTIV:
            AKTIV.append(self)

    def g(self, geom):
        return affinity.affine_transform(geom, self.m)

    def plan(self, blass=0.55, haeuser="weiss", mit_station=True):
        self._reg()
        o = [geo(self.g(self.rahmen), "#FFFFFF")]
        for f, g, w in P.BODEN:
            if not g.intersects(self.rahmen):
                continue
            gg = self.g(g.intersection(self.rahmen))
            if w:
                o.append(geo(gg, "#DCE8EB", "#A9C2C9", 0.35))
            elif f in WEG_F or f == (1.0, 1.0, 1.0):
                o.append(geo(gg, "#FFFFFF", "#C9CCCE", 0.35))
            else:
                o.append(geo(gg, "#F1F2EF", "#DADCDA", 0.25))
        return "".join(o)

    def pfeil(self, pts, w=3, farbe=C["altrosa"], glatt=True):
        self._reg()
        q = [self.p(*a) for a in pts]
        q = P3.chaikin(q, 2) if glatt and len(q) > 2 else q
        h = colorsys.rgb_to_hls(*(int(farbe[i:i + 2], 16) / 255 for i in (1, 3, 5)))
        if not (165 <= h[0] * 360 < 235 or h[2] < 0.1):                  # Pfeile immer Akzent-Rot (außer Wasser und Weiß/Schwarz)
            farbe = ROT
        return f'<g data-oben="1" opacity="0.92">{P3.pfeil(q, w * 1.4, farbe)}</g>'

    def schrift(self, x, y, s, size=11, farbe=C["schwarz"]):
        u, v = self.p(x, y)
        return P5.schrift(u, v, s, size, farbe)

    def abschluss(self):
        """Häuser, Bäume und Figuren nach Tiefe – kommt über alle flachen Flächen der Pikto-Funktion."""
        obj, rnd = [], random.Random(int(self.o.x * 7 + self.o.y))
        for i, g in P.HAUS.items():
            if g.intersects(self.rahmen):
                z1 = max(k["z1"] for k in P.KOERPER[i]) * self.fac
                c = g.centroid
                obj.append((-self.tiefe(c.x, c.y), P.prisma(self, g, 0, z1, self.farben.get(i, "#FFFFFF"), 0.7)))
        hb = 7.5 * self.fac
        for x, y, r in P.D["baeume"]:
            if self.rahmen.contains(Point(x, y)):
                st = linie([self.p(x, y, 0), self.p(x, y, hb * 0.75)], "#9EA3A6", 0.6)
                krone = self.flaeche(Point(x, y).buffer(max(r, 2.5) * 0.85, 6), z=hb, fill="#FFFFFF", stroke="#A3A8AB", sw=0.5, op=0.9)
                obj.append((-self.tiefe(x, y) + 0.01, st + krone))
        wege = [g for f, g, w in P.BODEN if f in WEG_F and g.intersects(self.aus)]
        hp = max(7.0, 1.75 * self.s * self.ce * 3.2)
        n, versuche = (7 if self.fac > 1 else 14), 0
        while n and wege and versuche < 600:
            versuche += 1
            g = rnd.choice(wege)
            x0, y0, x1, y1 = g.bounds
            q = Point(rnd.uniform(x0, x1), rnd.uniform(y0, y1))
            if g.contains(q) and self.aus.contains(q) and not P.GEB.buffer(2).contains(q):
                u, v = self.p(q.x, q.y)
                obj.append((-self.tiefe(q.x, q.y) + 0.02, mensch(u, v, hp, rnd)))
                n -= 1
        self.farben = {}
        return '<g data-name="Volumen">' + "".join(s for _, s in sorted(obj, key=lambda t: t[0])) + "</g>"


def fertig(fn, kippen_=False):
    """Pikto-Funktion ausführen, Volumen über die flachen Flächen legen, Pfeile und Texte nach oben, Farben tauschen."""
    def w(*a, **kw):
        AKTIV.clear()
        body = fn(*a, **kw)
        if kippen_:
            body = kippen(body)
        if AKTIV:
            texte = re.findall(r"<text\b.*?</text>", body, flags=re.S)
            pfeile = re.findall(r'<g data-oben="1".*?</g>', body, flags=re.S)
            for t in texte + pfeile:
                body = body.replace(t, "", 1)
            body += "".join(k.abschluss() for k in AKTIV) + "".join(pfeile) + "".join(texte)
            AKTIV.clear()
        return umfaerben(body)
    return w


def kippen(body):
    """Schemazeichnung (300er-Kachel, flach) als schräge Ebene; Texte bleiben gerade und wandern mit."""
    ax = P3c.Axo(Point(150, -150), -32, 40)
    ax.einpassen([(x, -y, 0) for x in (10, 290) for y in (10, 290)], rand=14)
    a, bx, by = ax.p(0, 0), ax.p(1, 0), ax.p(0, -1)                         # Kachel-y zeigt nach unten
    m = [bx[0] - a[0], bx[1] - a[1], by[0] - a[0], by[1] - a[1], a[0], a[1]]
    texte = re.findall(r"<text\b.*?</text>", body, flags=re.S)
    for t in texte:
        body = body.replace(t, "", 1)
    neu = []
    for t in texte:
        x, y = float(re.search(r' x="([-\d.]+)"', t).group(1)), float(re.search(r' y="([-\d.]+)"', t).group(1))
        u, v = m[0] * x + m[2] * y + m[4], m[1] * x + m[3] * y + m[5]
        neu.append(re.sub(r' y="[-\d.]+"', f' y="{v:.1f}"', re.sub(r' x="[-\d.]+"', f' x="{u:.1f}"', t, 1), 1))
    return f'<g transform="matrix({",".join(f"{v:.5f}" for v in m)})">{body}</g>' + "".join(neu)


# ---------------------------------------------------------------- Funktionen, die Häuser selbst einfärben: jetzt als farbige Volumen
P.STUFE.update(oeff="#FFFFFF", halb=ROT_H, priv="#D3D6D7")


def zonen(k, legende=False, nacht=False):
    o = P.grund(k, blass=0.85)
    for g in P.GAERTEN + P.GEWERBEHOEFE:
        if g.intersects(k.rahmen):
            o += geo(k.g(g), C["anthrazit"] if nacht else P.STUFE["halb"], SCHWARZ, 0.8, dash="4 3")
    k.farben = {i: P.STUFE["priv"] for i in P.HAUS}
    if legende:
        for j, (kk, t) in enumerate((("oeff", "öffentlich + Wasser"), ("halb", "halböffentlich"), ("priv", "privat"))):
            o += geo(box(188, 12 + j * 16, 200, 22 + j * 16), P.STUFE[kk], SCHWARZ, 0.4) + text(205, 21 + j * 16, t, 9, SCHWARZ)
    return o


def r4():
    k = P.GANZ
    o = P.grund(k, blass=0.85)
    k.farben = {i: GESCHOSS[P.G[i]] for i in P.HAUS}
    for j, Gs in enumerate((6, 5, 4, 3)):
        o += geo(box(206, 210 + j * 18, 220, 222 + j * 18), GESCHOSS[Gs], SCHWARZ, 0.4) + text(225, 220 + j * 18, P.ROEM[Gs], 11, SCHWARZ, weight="bold")
    return o


def r_oeffentliche_eg():
    k = P.GANZ
    o = P.grund(k, blass=0.8)
    for g in P.PLAETZE:
        o += geo(k.g(g), P.GELB, C["ocker"], 0.5)
    k.farben = {i: C["altrosa"] for i in P.HAUS if P.nutzung(i)[0] == "Gewerbe"}
    x, y = P.LAB["Gewerbeader"]
    o += P.s(k, x, y + 14, "Gewerbeader", 9.5) + P.s(k, P.LAB["Wasserader"][0], P.LAB["Wasserader"][1] - 10, "Wasserader", 9.5, C["petrol"])
    for j, (f, t) in enumerate(((C["altrosa"], "Gewerbe im EG"), (P.GELB, "Platz mit Läden"), (C["aqua"], "Wasserader"))):
        o += geo(box(196, 12 + j * 16, 208, 22 + j * 16), f, SCHWARZ, 0.4) + text(213, 21 + j * 16, t, 9, SCHWARZ)
    return o


def ort(ausschnitt, labels):
    """Besonderer Ort: Kontext grau, der Ort als rote Zone mit gestricheltem Rand (wie die Referenzen)."""
    k = P.Kachel(ausschnitt)
    o = P.grund(k, blass=0.35, haeuser="weiss")
    for x, y, t in labels:
        z = Point(x, y).buffer(38, 24)
        o += geo(k.g(z), ROT_H, ROT, 1.2, dash="5 3", op=0.6) + P.s(k, x, y, t, 10.5)
    return o


def main():
    P.Kachel = AxoKachel
    P.ort = ort
    P.GANZ, P.SUED, P.GARTEN_K = AxoKachel(P.SITE), AxoKachel((-205, -315, 300, 40)), AxoKachel((90, -95, 250, 125))
    P.zonen, P.r4, P.r_oeffentliche_eg = zonen, r4, r_oeffentliche_eg
    for n_ in ("k1b", "k2", "k_bewegung", "k3", "k4", "k5", "k6", "v1", "v_aussen_einbiegen", "v4", "v5", "v6", "r4", "r_oeffentliche_eg",
               "t_klammern", "t_gartenhoefe", "t_gewerbehoefe", "u_nutzung", "o_ganz", "o_tag", "o_nacht", "o_gewerbehof", "o_stufen",
               "w1", "w2", "w3", "w6", "ort"):
        setattr(P, n_, fertig(getattr(P, n_)))
    P.r_tiefe_eingang = fertig(P.r_tiefe_eingang, kippen_=True)
    P5.w3, P5.w4 = fertig(P5.w3), fertig(P5.w4)
    P.main()
    n = sum(len(f) for _, _, f in os.walk(P4.OUT_AI))
    assert n == 36, n
    print(n, "Einzelkacheln →", P4.OUT_AI)


if __name__ == "__main__":
    main()
