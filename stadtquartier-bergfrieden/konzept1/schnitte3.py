"""
Stand 3 – Schnitte M 1:500 im Designsystem (1 m = 2 mm, SVG in mm):
  out3/schnitt_AA_500.svg   Ankunft: Ringbahn – Blattdach – Bahnhofsplatz – Tor – Teppich – Eingangsplatz
  out3/schnitt_BB_500.svg   Park und Garten: Q2 Villen – Hauptplatz – Komturstraße – Q4 Gartenhof
Geschnitten schwarz, Ansicht dahinter weiß mit Kontur (bis 60 m Tiefe), Loop und Wasserader als Marken am Boden.
Aufruf: python3 schnitte3.py
"""
import json, math, os
from shapely.geometry import shape, LineString, Point
from shapely.ops import unary_union
import plaene as PL
from plaene import PARKS, ST, hoehe
from plaene2 import F, FONT
import felder3 as F3
import ufer as U

HIER = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HIER, "out3")
HS = [dict(h, geo=shape(h["geo"])) for h in json.load(open(os.path.join(HIER, "bebauung3.json")))["haeuser"]]
LOOP = LineString(json.load(open(os.path.join(HIER, "loop3.json")))["loop"])
K = 2.0                                                    # mm je m (1:500)


def schnitt(datei, a, b, titel, namen, tiefe=60, extra=None):
    L = LineString([a, b])
    lang = L.length
    W, Hh = lang * K + 40, 56 * K + 46
    z0 = Hh - 30
    X = lambda s: 20 + s * K
    Z = lambda z: z0 - z * K
    o = [f'<rect width="{W:.1f}" height="{Hh:.1f}" fill="{F["papier"]}"/>']

    def stuecke(g):
        q = L.intersection(g)
        out = []
        for p in getattr(q, "geoms", [q]):
            if p.is_empty or p.geom_type != "LineString":
                continue
            out.append(tuple(sorted((L.project(Point(p.coords[0])), L.project(Point(p.coords[-1]))))))
        return out

    def ansicht(g, h, z_unten=0.0):
        s = [L.project(Point(c)) for p in getattr(g, "geoms", [g]) for c in p.exterior.coords]
        return min(s), max(s), h, z_unten

    # Ansicht dahinter (nur Seite links der Schnittlinie = Blickrichtung), fern zuerst
    vorn = L.buffer(tiefe, single_sided=True)
    alle = [(h["geo"], hoehe(h["g"]), hoehe(h["sockel"]) if h.get("sockel") else 0, "neu") for h in HS] + \
           [(g, hoehe(n), 0, "bestand") for g, n in PL.KONTEXT]
    for g, h, zu, art in sorted([t for t in alle if not t[0].intersects(L) and t[0].intersects(vorn)], key=lambda t: -t[0].distance(L)):
        s0, s1, hh, _ = ansicht(g, h)
        st = F["grau60"] if art == "neu" else F["grau40"]
        o.append(f'<rect x="{X(s0):.1f}" y="{Z(hh):.1f}" width="{(s1 - s0) * K:.1f}" height="{(hh - zu) * K:.1f}" fill="#fff" stroke="{st}" stroke-width="0.13"/>')
    # Boden: Flächenarten als 1,2-m-Band unter der Geländelinie
    for g, f in [(F3.PLAETZE, F["sandhell"]), (unary_union([g for n, g in PARKS]).union(PL.ACHSE_EW), F["salbeihell"]),
                 (F3.WALD, F["salbei"]), (PL.WASSER, F["aqua"])]:
        for s0, s1 in stuecke(g):
            o.append(f'<rect x="{X(s0):.1f}" y="{z0:.1f}" width="{(s1 - s0) * K:.1f}" height="2.4" fill="{f}"/>')
    if extra:
        o += extra(X, Z, L, stuecke)
    o.append(f'<line x1="8" x2="{W - 8:.1f}" y1="{z0:.1f}" y2="{z0:.1f}" stroke="{F["schwarz"]}" stroke-width="0.35"/>')
    # Bäume im Profil (bis 6 m neben der Linie)
    bm = PL.reihe_baeume(PL.E.KOMTUR_ACHSE, 13, 7.5) + PL.reihe_baeume(PL.E.KOMTUR_ACHSE, 13, -7.5) + [(q, 3.2) for q in PL.BAEUME] + \
        [x for n, g in PARKS for x in PL.baumraster(g.buffer(-3), 12, 0.45, seed=len(n) + int(g.area) % 97)] + \
        PL.baumraster(F3.WALD.buffer(-2), 8, 0.8, seed=11) + PL.baumraster(F3.BAHNHOFSPLATZ.buffer(-6), 13, 0.6, seed=5)
    geb = unary_union([h["geo"] for h in HS])
    for n_, q_, P_ in F3.FELDER:                          # Feldbäume wie im Plan: Park locker, Wald dicht, Garten Obst
        a_, d_ = {"2": (12, 0.6), "3": (6.5, 0.9), "4": (15, 0.35), "5": (16, 0.3)}.get(q_, (0, 0))
        if a_:
            bm += PL.baumraster(P_.difference(geb.buffer(3.5)).buffer(-1), a_, d_, seed=len(n_) * 13 + 7)
    for p, r in bm:
        if p.distance(L) < 8 and not p.within(geb):
            s = L.project(p)
            o.append(f'<line x1="{X(s):.1f}" x2="{X(s):.1f}" y1="{z0:.1f}" y2="{Z(5):.1f}" stroke="{F["olivdunkel"]}" stroke-width="0.25"/>'
                     f'<circle cx="{X(s):.1f}" cy="{Z(9.5):.1f}" r="{4.4 * K:.1f}" fill="{F["salbei"]}" fill-opacity=".75" stroke="{F["olivdunkel"]}" stroke-width="0.13"/>')
    # Geschnittene Häuser: schwarz
    for h in HS:
        if h["geo"].intersects(L):
            zu = hoehe(h["sockel"]) if h.get("sockel") else 0
            for s0, s1 in stuecke(h["geo"]):
                o.append(f'<rect x="{X(s0):.1f}" y="{Z(hoehe(h["g"])):.1f}" width="{(s1 - s0) * K:.1f}" height="{(hoehe(h["g"]) - zu) * K:.1f}" fill="{F["schwarz"]}"/>')
                if h["typ"] == "werkhalle":
                    o.append(f'<rect x="{X(s0):.1f}" y="{Z(hoehe(2)) - 1.2:.1f}" width="{(s1 - s0) * K:.1f}" height="1.2" fill="{F["oliv"]}"/>')
    for g, n in PL.KONTEXT:
        if g.intersects(L):
            for s0, s1 in stuecke(g):
                o.append(f'<rect x="{X(s0):.1f}" y="{Z(hoehe(n)):.1f}" width="{(s1 - s0) * K:.1f}" height="{hoehe(n) * K:.1f}" fill="{F["grau60"]}"/>')
    # Loop und Wasserader: Marken auf der Geländelinie
    for q in getattr(L.intersection(LOOP), "geoms", [L.intersection(LOOP)]):
        if q.geom_type == "Point":
            s = L.project(q)
            o.append(f'<rect x="{X(s) - 2.5:.1f}" y="{z0 - 0.9:.1f}" width="5" height="1.8" fill="{F["altrosa"]}"/>')
    ader = F3.WASSERADER.buffer(1.2)
    for s0, s1 in stuecke(ader):
        o.append(f'<path d="M{X(s0):.1f},{z0:.1f} Q{X((s0 + s1) / 2):.1f},{Z(-1.2):.1f} {X(s1):.1f},{z0:.1f}Z" fill="{F["aqua"]}"/>')
    # Menschen (Maßstab), Beschriftung, Höhenmarken
    for s in range(12, int(lang), 29):
        o.append(f'<g transform="translate({X(s):.1f},{z0:.1f})" fill="{F["anthrazit"]}"><circle cy="-3.2" r="0.42"/>'
                 f'<rect x="-0.4" y="-2.75" width="0.8" height="1.6" rx="0.3"/><rect x="-0.32" y="-1.25" width="0.64" height="1.25"/></g>')
    belegt = []
    for n, g in namen:
        for s0, s1 in stuecke(g):
            if s1 - s0 > 6 and all(abs((s0 + s1) / 2 - b) > 4 * len(n) / K for b in belegt):
                belegt.append((s0 + s1) / 2)
                o.append(f'<text x="{X((s0 + s1) / 2):.1f}" y="{z0 + 8:.1f}" font-size="3" text-anchor="middle" fill="{F["anthrazit"]}">{n}</text>')
                break
    for hz in (10, 20, 30, 40, 50):
        o.append(f'<text x="2" y="{Z(hz) + 1:.1f}" font-size="2.4" fill="{F["grau60"]}">+{hz}</text>'
                 f'<line x1="9" x2="13" y1="{Z(hz):.1f}" y2="{Z(hz):.1f}" stroke="{F["grau40"]}" stroke-width="0.13"/>')
    o.append(f'<text x="20" y="12" font-size="6.5" font-weight="500" fill="{F["altrosadunkel"]}">{titel}</text>'
             f'<text x="20" y="19" font-size="3.2" fill="{F["altrosadunkel"]}">M 1:500 · geschnitten schwarz, Ansicht dahinter weiß · '
             f'<tspan fill="{F["altrosa"]}">■</tspan> Loop  <tspan fill="{F["aqua"]}">■</tspan> Wasserader</text>')
    svg = (f'<svg xmlns="http://www.w3.org/2000/svg" width="{W:.1f}mm" height="{Hh:.1f}mm" viewBox="0 0 {W:.1f} {Hh:.1f}" '
           f"font-family='{FONT}'>" + "".join(o) + "</svg>")
    p = os.path.join(OUT, datei)
    open(p, "w").write(svg)
    return p, L


def bahnhof(X, Z, L, stuecke):
    """Einschnitt Ringbahn und A100-Trog (−7,5 m), Deckel, Brückenhalle, Blattdach (First 26 m)."""
    o = []
    for g in (ST.EINSCHNITT, ST.A100_TROG):
        for s0, s1 in stuecke(g):
            o.append(f'<rect x="{X(s0):.1f}" y="{Z(0):.1f}" width="{(s1 - s0) * K:.1f}" height="{7.5 * K:.1f}" fill="{F["grau05"]}" stroke="{F["schwarz"]}" stroke-width="0.25"/>')
    for g, d in ((ST.DECKEL, 1.2), (ST.HALLE, 1.4)):
        for s0, s1 in stuecke(g):
            o.append(f'<rect x="{X(s0):.1f}" y="{Z(0):.1f}" width="{(s1 - s0) * K:.1f}" height="{d * K:.1f}" fill="{F["schwarz"]}"/>')
    for s0, s1 in stuecke(ST.DACH):
        m = (s0 + s1) / 2
        o.append(f'<path d="M{X(s0):.1f},{Z(7):.1f} Q{X(m):.1f},{Z(45):.1f} {X(s1):.1f},{Z(7):.1f}" fill="none" stroke="{"#D19E63"}" stroke-width="0.7"/>')
        for t in range(1, 8):
            xs = X(s0) + (X(s1) - X(s0)) * t / 8
            o.append(f'<line x1="{xs:.1f}" x2="{xs:.1f}" y1="{Z(0):.1f}" y2="{Z(7 + 13 * math.sin(math.pi * t / 8)):.1f}" stroke="{F["grau60"]}" stroke-width="0.13"/>')
        o.append(f'<text x="{X(m):.1f}" y="{Z(24):.1f}" font-size="2.8" text-anchor="middle" fill="{F["anthrazit"]}">Blattdach Holz, First 26 m</text>')
    return o


if __name__ == "__main__":
    namen_a = [("Ringbahn", ST.EINSCHNITT), ("A100", ST.A100_TROG), ("Deckel", ST.DECKEL), ("Bahnhofsplatz", F3.BAHNHOFSPLATZ),
               ("Teppich", F3.TEPPICH), ("Eingangsplatz", F3.EINGANGSPLATZ)]
    print(schnitt("schnitt_AA_500.svg", ST.w(26, 20), ST.w(26, -195), "Schnitt A–A · Ankunft durchs Tor", namen_a, extra=bahnhof)[0])
    fe = {n: P for n, q, P in F3.FELDER}
    namen_b = [(f"{n} Werk" if q == "1" else f"{n} Park" if q == "2" else f"{n} Wald", P) for n, q, P in F3.FELDER if q in "123"] + \
              [("Erholungsachse", PL.ACHSE_EW), ("Stadtwald", F3.WALD), ("Westachse", F3.WEST2.buffer(6))]
    print(schnitt("schnitt_BB_500.svg", (391115, 5813712), (391115, 5813345), "Schnitt B–B · Morph: Werk – Park – Wald", namen_b, tiefe=45)[0])
