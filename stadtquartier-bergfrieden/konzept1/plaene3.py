"""
Stand 3 – Pläne im Designsystem, Querformat:
  out3/lageplan_baufelder_2000.svg   M 1:2000: nur Baufelder (Baulinie / Baugrenze, Typologie-Kürzel), Freiraum, Loop, Wasserader, Wald
  out3/regelplan_ankunft_1000.svg    M 1:1000: Ankunft + Q1 mit Bebauung, Baulinien, öffentlich / halböffentlich / privat, Eingänge, Zufahrten, Regeln
  out3/hauptplatz_1000.svg           M 1:1000: Hauptplatz, Q2, Q4, Erholungsachse mit Staffage und Zonen
  out3/schwarzplan_5000.svg          M 1:5000: Schwarzplan Stand 3
Aufruf: python3 plaene3.py   (nach bebauung3.py)
"""
import json, math, os, random
from shapely.geometry import shape, box, Point, LineString, Polygon
from shapely.ops import unary_union
from shapely import affinity
import plaene as PL
from plaene import Blatt, PARKS, GEBIET, ST, retention, hoehe, HIER
import plaene2 as P2
from plaene2 import F, FONT, DEFS, mm, schatten, stufe, dachlinien, pfeil, ort, mittellinie
import felder3 as F3
import ufer as U
from bebauung import hauptachse

_L3 = os.path.join(HIER, "loop3.json")                 # Loop als echter Weg (loop3.py), sonst Skizzenlinie aus felder3
if os.path.exists(_L3):
    F3.LOOP = LineString(json.load(open(_L3))["loop"])

OUT = os.path.join(HIER, "out3")
os.makedirs(OUT, exist_ok=True)
N3 = json.load(open(os.path.join(HIER, "bebauung3.json")))
HS = [dict(h, geo=shape(h["geo"])) for h in N3["haeuser"]]
FELD_U = unary_union([P for _, _, P in F3.FELDER])
GEB = unary_union([h["geo"] for h in HS])
KUERZEL = {"A": "Platzrahmen", "1": "Werkhallen + Dachriegel", "2": "Villen im Park", "3": "Waldhäuser", "4": "Gartenzeilen", "5": "Terrassen"}
# Fünf Grünraum-Qualitäten (+ Platz an der Ankunft): Farbe des Feld-Freiraums, Name
GRUEN = {"A": (F["sandhell"], "Platz"), "1": (F["grau05"], "Dach"), "2": (F["salbeihell"], "Park"), "3": ("#C9D0A0", "Wald"),
         "4": (F["salbeihell"], "Garten"), "5": (F["aquahell"], "Wasser")}
QF = {n: q for n, q, P in F3.FELDER}
rnd = random.Random(5)

# Baulinie (Pflicht, an Achse/Platz/Park) vs. Baugrenze (darf zurückspringen)
_PFLICHT = unary_union([PL.E.KOMTUR_ACHSE.buffer(16), F3.WEST2.buffer(14), F3.PLAETZE.buffer(10),
                        unary_union([g for n, g in PARKS]).buffer(8), PL.STRASSEN["Germaniastraße"].buffer(16),
                        PL.STRASSEN["Sachsenhauser Straße"].buffer(18), PL.STRASSEN["Teilestraße"].buffer(16)])


def kanten_art(P):
    c = list(P.exterior.coords)
    out = []
    for a, b in zip(c, c[1:]):
        l = LineString([a, b])
        out.append((l, "baulinie" if l.interpolate(0.5, normalized=True).within(_PFLICHT) else "baugrenze"))
    return out


def grund(bl):
    """Umgebung, Straßen, Freiraum, Wald, Wasser – gemeinsam für alle Pläne."""
    a = bl.path
    s = lambda x: f"{mm(bl, x):.2f}"
    bl.o.append(f'<rect width="{bl.W:.0f}" height="{bl.H:.0f}" fill="{F["papier"]}"/>')
    a(PL.E.FELD, fill=F["salbeihell"])
    a(PL.PARKS_BESTAND, fill=F["salbeihell"])
    a(ST.EINSCHNITT.union(ST.A100_TROG), fill=F["grau05"], stroke=F["grau40"], stroke_width=s(0.13))
    for l in ST.GLEISE:
        a(l, fill="none", stroke=F["grau40"], stroke_width=s(0.13))
    a(PL.WASSER, fill=F["aqua"])
    strassen = unary_union([g.buffer(PL.BREITE(n) / 2, cap_style=2) for n, g in PL.STRASSEN.items()] +
                           [F3.WEST2.buffer(4, cap_style=2), PL.E.KOMTUR_ACHSE.buffer(11, cap_style=2).intersection(GEBIET.buffer(30))])
    a(strassen.difference(F3.PLAETZE), fill=F["wassergrau"])
    a(F3.PLAETZE.union(U.UFERWEG).union(U.KANALHOF.difference(FELD_U)), fill=F["sandhell"], stroke=F["sanddunkel"], stroke_width=s(0.13))
    for k, l, b in PL.WEGE:
        if k == "wohnweg" and b >= 7:
            a(l.buffer(1.75), fill=F["sand"])
    gruen = unary_union([g for n, g in PARKS if n != "Stadtwald"] + [PL.ACHSE_EW, ST.HANG]).difference(F3.WALD)
    a(gruen, fill=F["salbei"], stroke=F["olivdunkel"], stroke_width=s(0.13))
    a(F3.WALD, fill=F["oliv"], stroke=F["olivdunkel"], stroke_width=s(0.13))
    # Wasserader als Bach + Retention
    a(F3.WASSERADER.buffer(2.2), fill=F["aqua"])
    ret = unary_union([retention(g) for n, g in PARKS if n not in ("Stadtwald",)]).difference(F3.WALD)
    a(ret, fill=F["aquahell"], stroke=F["petrol"], stroke_width=s(0.13))
    # Ufer
    a(U.BUCHT, fill=F["aqua"])
    a(U.DECKS, fill=F["sand"], stroke=F["sanddunkel"], stroke_width=s(0.13))
    a(U.BADESCHIFF, fill="#ffffff", stroke=F["schwarz"], stroke_width=s(0.25))
    a(U.BADESCHIFF.buffer(-1.2, join_style=2), fill=F["aquahell"])
    ring = U.BUCHT.centroid.buffer(13).exterior.buffer(2)                          # Ringsteg über der Bucht
    a(ring, fill=F["sand"], stroke=F["schwarz"], stroke_width=s(0.18))
    # Station
    for b_ in (ST.BRUECKE_W, ST.BRUECKE_O):
        a(b_, fill=F["salbei"], stroke=F["schwarz"], stroke_width=s(0.25))
    a(ST.FELDBALKON, fill=F["sandhell"], stroke=F["grau40"], stroke_width=s(0.13))
    a(ST.BAHNSTEIG, fill="none", stroke=F["grau60"], stroke_width=s(0.18), stroke_dasharray="4 3")
    # Bestand mit Schatten
    sch = unary_union([schatten(g, stufe(n)) for g, n in PL.KONTEXT if g.intersects(bl.clip)] + [schatten(ST.DACH, 3)])
    return sch


def baeume(bl, dichte_wald=0.85, aus=None):
    bm = [(p, 3.2) for p in PL.BAEUME if p.within(bl.clip) and not p.within(FELD_U)]
    bm += PL.baumraster(F3.WALD.buffer(-2), 7, dichte_wald, seed=11)
    for n, g in PARKS:
        if n != "Stadtwald":
            bm += PL.baumraster(g.buffer(-3).difference(F3.WALD), 11, 0.45, seed=len(n) + int(g.area) % 97)
    bm += PL.reihe_baeume(PL.E.KOMTUR_ACHSE.intersection(GEBIET.buffer(20)), 12, 7.5) + PL.reihe_baeume(PL.E.KOMTUR_ACHSE.intersection(GEBIET.buffer(20)), 12, -7.5)
    bm += PL.reihe_baeume(F3.WASSERADER, 15, 7) + PL.reihe_baeume(U.UFER, 14, 8) + PL.reihe_baeume(F3.WEST2, 13, 6)
    for n, q, P in F3.FELDER:                                    # Morph im Feld: Park locker, Wald dicht, Garten Obstbäume
        a_, d_ = {"2": (12, 0.6), "3": (6.5, 0.9), "4": (15, 0.35), "5": (16, 0.3)}.get(q, (0, 0))
        if a_:
            bm += PL.baumraster(P.difference(GEB.buffer(3.5)).buffer(-1), a_, d_, seed=len(n) * 13 + 7)
    if aus is not None:
        bm = [(p, r) for p, r in bm if not p.within(aus)]
    return bm


def zeichne_baeume(bl, bm):
    s = mm(bl, 0.13)
    for p, r in bm:
        x, y = bl.xy(p.x + 2, p.y - 2)
        bl.o.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r * bl.S:.1f}" fill="{F["olivdunkel"]}" fill-opacity=".35"/>')
    for p, r in bm:
        x, y = bl.xy(p.x, p.y)
        bl.o.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r * bl.S:.1f}" fill="{F["salbei"]}" stroke="{F["olivdunkel"]}" stroke-width="{s:.2f}"/>')


def bestand(bl, sch):
    s = lambda x: f"{mm(bl, x):.2f}"
    bl.path(sch, fill=F["anthrazit"], fill_opacity=".2")
    bl.path(unary_union([g for g, n in PL.KONTEXT]), fill=F["grau05"], stroke=F["grau40"], stroke_width=s(0.13))
    bl.path(ST.STIEL, fill="#ffffff", stroke=F["schwarz"], stroke_width=s(0.25), stroke_dasharray="3 1.5")      # Stiel: überdachter Weg
    bl.path(ST.DACH, fill="#ffffff", stroke=F["schwarz"], stroke_width=s(0.35))
    bl.path(unary_union(ST.ADERN).intersection(ST.DACH.buffer(-0.8)), fill="none", stroke=F["schwarz"], stroke_width=s(0.13))  # Lotus-Adern
    bl.path(ST.STIEL.centroid.buffer(0.01), fill="none")
    for k in ST.KIOSKE + [ST.RADSTATION]:
        bl.path(k, fill="#ffffff", stroke=F["schwarz"], stroke_width=s(0.25))
    bl.path(U.KRAN, fill="none", stroke=F["schwarz"], stroke_width=s(0.25), stroke_dasharray="4 2")


def bewegung(bl, haupt=2.5):
    pfeil(bl, F3.LOOP, haupt)
    for b_ in (ST.BRUECKE_W, ST.BRUECKE_O):
        pfeil(bl, mittellinie(b_), 1.2)


def kopf(bl, titel, kapitel, massstab, nr):
    P2.kopf(bl, titel, kapitel, massstab, nr)


def legende(bl, eintraege, x0=None, y0=None, breite=330):
    """Legende (Komponente Legende): Feld 22 × 12 + 9-pt-Text, Papiergrund."""
    x0 = 28 if x0 is None else x0
    y0 = bl.H - 40 - 22 * len(eintraege) if y0 is None else y0
    o = [f'<g transform="translate({x0:.0f},{y0:.0f})" font-family=\'{FONT}\'><rect x="-12" y="-22" width="{breite}" height="{22 * len(eintraege) + 26}" fill="{F["papier"]}" fill-opacity=".95"/>']
    for i, (art, f, t) in enumerate(eintraege):
        y = i * 22
        if art == "fl":
            o.append(f'<rect y="{y - 11}" width="26" height="13" fill="{f}" stroke="{F["grau40"]}" stroke-width=".5"/>')
        elif art == "li":
            o.append(f'<line x1="0" x2="26" y1="{y - 4}" y2="{y - 4}" stroke="{f[0]}" stroke-width="{f[1]}" stroke-dasharray="{f[2]}"/>')
        elif art == "pf":
            o.append(f'<line x1="0" x2="26" y1="{y - 4}" y2="{y - 4}" stroke="{F["altrosa"]}" stroke-width="6" stroke-linecap="round"/>')
        o.append(f'<text x="36" y="{y}" font-size="12" fill="{F["anthrazit"]}">{t}</text>')
    bl.o.append("".join(o) + "</g>")


# ------------------------------------------------------------------ 1:2000 nur Baufelder
def lageplan_baufelder():
    bl = Blatt((390880, 5813120, 391660, 5814250), 2000, 2.0)
    sch = grund(bl)
    zeichne_baeume(bl, baeume(bl, aus=FELD_U))
    bestand(bl, sch)
    s = lambda x: f"{mm(bl, x):.2f}"
    for name, q, P in F3.FELDER:
        bl.path(P, fill=GRUEN[q][0], fill_opacity=".55")
        for l, art in kanten_art(P):
            if art == "baulinie":
                bl.path(l, fill="none", stroke=F["schwarz"], stroke_width=s(0.7))
            else:
                bl.path(l, fill="none", stroke=F["schwarz"], stroke_width=s(0.25), stroke_dasharray="5 3")
        c = P.representative_point()
        bl.text(c.x, c.y + 4, name, 11, F["anthrazit"], weight=700)
        bl.text(c.x, c.y - 8, f"{GRUEN[q][1]} · {KUERZEL[q]}", 8, F["grau60"], italic=True)
    bewegung(bl)
    for n, p in F3.ORTE.items():
        ort(bl, p, 12, n)
    legende(bl, [("li", (F["schwarz"], 3, "none"), "Baulinie: Haus steht auf der Feldgrenze"),
                 ("li", (F["schwarz"], 1, "5 3"), "Baugrenze: Haus darf zurückspringen"),
                 ("pf", None, "Loop: ein Weg verbindet alle Orte"), ("fl", F["aqua"], "Wasserader, Kanal, Badebucht"),
                 ("fl", F["oliv"], "Wald (wandert über die Komturstraße)"), ("fl", F["salbei"], "Parks, Erholungsachse"),
                 ("fl", F["sandhell"], "Plätze, Uferweg"), ("fl", F["grau05"], "Feld: Grünraum je Quartier (Dach, Park, Wald, Garten, Wasser)")])
    kopf(bl, "Südring – Quartiere am Tempelhofer Feld", "Konzept I „Grüne Adern“ · Baufelder", 2000, "Plan 01")
    return bl


# ------------------------------------------------------------------ 1:1000 Regel- und Detailpläne
def zonen(bl):
    """Kein Hof: der Freiraum im Feld ist öffentlich zugänglicher Grünraum in der Qualität des Quartiers;
    privat nur ein 3-m-Streifen an der Gartenfassade (Hecke gestrichelt = Schwelle)."""
    s = lambda x: f"{mm(bl, x):.2f}"
    privat = unary_union([h["geo"].buffer(3, join_style=2) for h in HS if h["typ"] in ("villa", "waldhaus", "terrasse", "gartenzeile", "rand")])
    privat = privat.intersection(FELD_U).difference(GEB)
    for n, q, P in F3.FELDER:
        if not P.intersects(bl.clip):
            continue
        frei = P.difference(GEB).difference(privat).difference(F3.PLAETZE)
        bl.path(frei, fill=GRUEN[q][0])
        if q == "4":                                              # Gartenparzellen 10 × 15 m, jede vierte mit Glashaus
            a = hauptachse(P)
            c = P.centroid
            lin, haus = [], []
            for k in range(-20, 21):
                lin.append(affinity.rotate(LineString([(c.x + k * 10, c.y - 200), (c.x + k * 10, c.y + 200)]), a, origin=c))
                lin.append(affinity.rotate(LineString([(c.x - 200, c.y + k * 15), (c.x + 200, c.y + k * 15)]), a, origin=c))
                for j in range(-13, 14):
                    if (k + j) % 4 == 0:
                        haus.append(affinity.rotate(box(c.x + k * 10 + 2, c.y + j * 15 + 2, c.x + k * 10 + 5, c.y + j * 15 + 6), a, origin=c))
            innen = frei.buffer(-2)
            bl.path(unary_union(lin).intersection(innen), fill="none", stroke=F["olivdunkel"], stroke_width=s(0.13))
            bl.path(unary_union([h for h in haus if h.within(innen)]), fill="#ffffff", stroke=F["grau60"], stroke_width=s(0.13))
    bl.path(privat, fill="#ffffff")
    bl.path(privat.boundary.intersection(FELD_U.difference(GEB).buffer(-0.3)), fill="none", stroke=F["olivdunkel"], stroke_width=s(0.18), stroke_dasharray="2 2")


def bebauung(bl, eingaenge=True):
    s = lambda x: f"{mm(bl, x):.2f}"
    bl.path(unary_union([schatten(h["geo"], stufe(h["g"])) for h in HS if h["geo"].intersects(bl.clip)]), fill=F["anthrazit"], fill_opacity=".2")
    for h in sorted(HS, key=lambda h: h["typ"] not in ("werkhalle", "markthalle", "schulhalle")):
        g = h["geo"]
        if not g.intersects(bl.clip):
            continue
        dach = {"werkhalle": F["salbeihell"], "schulhalle": F["sandhell"]}.get(h["typ"], "#ffffff")
        bl.path(g, fill=dach, stroke=F["schwarz"], stroke_width=s(0.35))
        if h["typ"] in ("werkhalle", "schulhalle"):                               # Gartendach: Beete in Reihen / Schulhof
            x0, y0, x1, y1 = g.bounds
            sh = unary_union([LineString([(x, y0), (x, y1)]) for x in range(int(x0) + 3, int(x1), 5)]).intersection(g.buffer(-0.8))
            bl.path(sh, fill="none", stroke=F["schwarz"], stroke_width=s(0.1))
            continue
        inn, linien = dachlinien(g, 1.8 if h["g"] <= 3 else 2.4)
        if not inn.is_empty:
            bl.path(inn, fill="none", stroke=F["schwarz"], stroke_width=s(0.18))
        for l in linien:
            bl.path(l, fill="none", stroke=F["schwarz"], stroke_width=s(0.18))
        c = g.representative_point()
        bl.text(c.x, c.y - 1.5, P2.ROEM[min(h["g"], 14)], 7, F["grau60"], halo=False)
    if eingaenge:                                                                  # Eingänge: kleine Dreiecke an der Seite zum öffentlichen Raum
        oeff = unary_union([F3.PLAETZE, unary_union([g for n, g in PARKS]), PL.ACHSE_EW]).buffer(25)
        for h in HS:
            g = h["geo"]
            if h["typ"] in ("werkhalle", "markthalle", "schulhalle") or not g.intersects(bl.clip) or g.area < 120:
                continue
            ring = g.exterior
            p = ring.interpolate(ring.project(g.centroid.buffer(1).centroid) if False else 0.0)
            ziel = oeff if g.distance(oeff) < 1 else FELD_U.boundary
            from shapely.ops import nearest_points
            p = nearest_points(g.exterior, ziel)[0]
            x, y = bl.xy(p.x, p.y)
            r = mm(bl, 1.0)
            bl.o.append(f'<path d="M{x - r:.1f},{y + r:.1f} L{x + r:.1f},{y + r:.1f} L{x:.1f},{y - r:.1f}z" fill="{F["schwarz"]}"/>')


def staffage(bl, flaeche, n_pro_ha=260, seed=3):
    """Menschen (schwarze Figuren als Punkte mit Schatten), Bänke und Tische auf Plätzen und in Parks."""
    rnd = random.Random(seed)
    o = []
    x0, y0, x1, y1 = flaeche.bounds
    n = int(flaeche.area / 1e4 * n_pro_ha)
    k = 0
    while k < n:
        p = Point(rnd.uniform(x0, x1), rnd.uniform(y0, y1))
        if not p.within(flaeche):
            continue
        k += 1
        x, y = bl.xy(p.x, p.y)
        o.append(f'<circle cx="{x + 1.2:.1f}" cy="{y + 1.2:.1f}" r="{0.45 * bl.S:.1f}" fill="{F["anthrazit"]}" fill-opacity=".25"/>'
                 f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{0.38 * bl.S:.1f}" fill="{F["schwarz"]}"/>')
        if rnd.random() < 0.12:                                                    # Tisch mit Stühlen
            o.append(f'<circle cx="{x + 4:.1f}" cy="{y:.1f}" r="{0.6 * bl.S:.1f}" fill="#fff" stroke="{F["anthrazit"]}" stroke-width=".6"/>')
    bl.o.append("".join(o))


def baenke(bl, linie, abstand=18):
    s = mm(bl, 0.35)
    for d in range(8, int(linie.length), abstand):
        p, q = linie.interpolate(d), linie.interpolate(d + 2)
        bl.path(LineString([p, q]).parallel_offset(3.5, "left"), fill="none", stroke=F["anthrazit"], stroke_width=f"{s:.2f}")


def regel_marke(bl, p, nr):
    """Regelmarke mit dem Code des Piktos (B = Baufeld, Z = Zwischenraum, F = Freiraum, E = Erschließung)."""
    x, y = bl.xy(p.x, p.y)
    bl.o.append(f'<g transform="translate({x:.1f},{y:.1f})" font-family=\'{FONT}\'><circle r="14" fill="{F["altrosadunkel"]}"/>'
                f'<text y="4.5" font-size="12" font-weight="700" fill="#fff" text-anchor="middle">{nr}</text></g>')


def garagen():
    """Quartiersgaragen (0,3 Stellplätze je Wohnung): im Erdgeschoss der Werkhallen an der Zufahrt, sonst an der Feldkante zur Randstraße."""
    out = []
    fe = {n: P for n, q, P in F3.FELDER}
    for name, inf in N3.get("info", {}).items():
        if isinstance(inf, dict) and inf.get("zufahrt"):
            z = shape(inf["zufahrt"])
            out.append(max([Point(c) for c in z.exterior.coords], key=lambda p: p.distance(fe[name].centroid)))
    for name, strasse in (("4.3", "Sachsenhauser Straße"), ("5.1", "Sachsenhauser Straße"), ("A.2", "Germaniastraße")):
        from shapely.ops import nearest_points
        out.append(nearest_points(fe[name].buffer(-6), PL.STRASSEN[strasse])[0])
    return out


def zeichne_garagen(bl):
    for p in garagen():
        if p.within(bl.clip):
            x, y = bl.xy(p.x, p.y)
            bl.o.append(f'<g transform="translate({x:.1f},{y:.1f})" font-family=\'{FONT}\'><rect x="-11" y="-11" width="22" height="22" fill="{F["anthrazit"]}"/>'
                        f'<text y="5" font-size="14" font-weight="700" fill="#fff" text-anchor="middle">P</text></g>')


def detail(bb, titel, nr, staffage_an=False, regeln=None, orte=None):
    bl = Blatt(bb, 1000, 3.0)
    sch = grund(bl)
    zonen(bl)
    for name, inf in N3.get("info", {}).items():
        if isinstance(inf, dict) and inf.get("zufahrt"):
            bl.path(shape(inf["zufahrt"]), fill=F["sand"], stroke=F["sanddunkel"], stroke_width=f"{mm(bl, 0.13):.2f}")
    for g in N3.get("info", {}).get("sport", {}).values():
        g = shape(g)
        bl.path(g, fill="#ffffff", stroke=F["schwarz"], stroke_width=f"{mm(bl, 0.25):.2f}")
        bl.path(LineString([g.exterior.coords[0], g.exterior.coords[2]]).centroid.buffer(3).exterior, fill="none",
                stroke=F["schwarz"], stroke_width=f"{mm(bl, 0.18):.2f}")
    zeichne_baeume(bl, baeume(bl, aus=GEB.buffer(2)))
    bestand(bl, sch)
    bebauung(bl)
    if staffage_an:
        staffage(bl, unary_union([F3.PLAETZE, unary_union([g for n, g in PARKS]).difference(F3.WALD), PL.ACHSE_EW]).intersection(bl.clip), 220)
        staffage(bl, FELD_U.difference(GEB.buffer(1)).intersection(bl.clip), 60, seed=9)
        baenke(bl, F3.WASSERADER)
        baenke(bl, F3.LOOP, 30)
    bewegung(bl, 2.5)
    for n, p in (orte or {}).items():
        ort(bl, p, 14, n)
    zeichne_garagen(bl)
    for nr, p in (regeln or []):
        regel_marke(bl, p, nr)
    legende(bl, [("fl", F["sandhell"], "Platz (Ankunft) · öffentlich"), ("fl", F["salbeihell"], "Park / Garten / Gartendach Q1 · öffentlich zugänglich"),
                 ("fl", "#C9D0A0", "Wald Q3 · öffentlich zugänglich"), ("fl", F["aquahell"], "Wasser Q5: Regengärten, Ufer"),
                 ("fl", F["grau05"], "Werkplatz Q1 · Anlieferung"), ("fl", "#ffffff", "privat: 3 m Terrasse, Hecke gestrichelt = Schwelle"),
                 ("pf", None, "Loop"), ("li", (F["schwarz"], 1.5, "none"), "▲ Hauseingang · P Quartiersgarage · B1–E1 Regel = Pikto")], breite=440)
    kopf(bl, "Südring – Quartiere am Tempelhofer Feld", titel, 1000, nr)
    return bl


def schwarzplan():
    bl = Blatt((390700, 5813000, 391900, 5814400), 5000, 0.8)
    bl.o.append(f'<rect width="{bl.W:.0f}" height="{bl.H:.0f}" fill="{F["papier"]}"/>')
    bl.path(PL.WASSER, fill=F["aqua"])
    bl.path(unary_union([g for g, n in PL.KONTEXT]), fill=F["grau40"])
    bl.path(GEB, fill=F["schwarz"])
    bl.path(ST.DACH, fill=F["schwarz"])
    kopf(bl, "Schwarzplan", "Stand 3", 5000, "S")
    return bl


def speichere(bl, name):
    svg = bl.svg(DEFS).replace('font-family="Archivo, Arial, sans-serif"', f"font-family='{FONT}'")
    p = os.path.join(OUT, name)
    open(p, "w").write(svg)
    return p


if __name__ == "__main__":
    print(speichere(lageplan_baufelder(), "lageplan_baufelder_2000.svg"))
    fe = {n: P for n, q, P in F3.FELDER}
    hp = F3.ORTE["Hauptplatz"]
    print(speichere(detail((391020, 5813690, 391580, 5814110), "Regelplan · Ankunft und Q1 Werk", "Plan 02", regeln=[
        ("B1", fe["1.4"].exterior.interpolate(0.62, normalized=True)), ("B2", fe["1.2"].centroid), ("Z1", Point(*ST.w(26, -178))),
        ("F1", Point(F3.ORTE["Schulpark"].x - 22, F3.ORTE["Schulpark"].y + 14)), ("F2", Point(391228, 5813760)), ("E1", Point(391318, 5813842))],
        orte={"Bahnhofsplatz": F3.ORTE["Bahnhofsplatz"], "Schulpark": F3.ORTE["Schulpark"]}), "regelplan_ankunft_1000.svg"))
    print(speichere(detail((391040, 5813400, 391560, 5813760), "Vertiefung · Hauptplatz, Q2 Park und Q4 Gärten", "Plan 03", staffage_an=True,
                           regeln=[("B2", fe["2.5"].centroid), ("Z1", Point(391131, 5813600)), ("F1", Point(hp.x - 30, hp.y + 22)),
                                   ("F2", Point(hp.x + 12, hp.y - 30)), ("B1", fe["4.2"].exterior.interpolate(0.3, normalized=True)),
                                   ("E1", Point(391500, 5813520))],
                           orte={"Hauptplatz": hp, "Gartenplatz": F3.ORTE["Gartenplatz"]}), "hauptplatz_1000.svg"))
    print(speichere(schwarzplan(), "schwarzplan_5000.svg"))
