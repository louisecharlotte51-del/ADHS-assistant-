"""
Stand 3 – Bebauung: jede Typologie folgt der Funktion ihres Quartiers (Morph West: geschlossen -> Park -> Wald;
Osten: durchlässig für Kultur und Wasser).
  A  Ankunft      Bahnhofsplatz im Osten von A.1, umrahmt: Markthallenblock (West), Arkadenriegel (Germaniastraße),
                  Scheibe (Rampe), Turm 14 G an der Südspitze; A.2: Winkel West, Eingangsplatz an der Komturstraße
  Q1 Werk         Werkhallen-Teppich (2 G) bis an die Baulinie, Werkhof mit Zufahrt, Wohn-/Büroriegel auf dem Hallendach (+5 G)
                  1.1 Schulcampus (L 4 G + Sporthalle, Hof zum Schulpark)
  Q2 Park         Stadtvillen 18 × 18 m, 6 G, frei im Park; 2.2 Platzhaus mit Arkade am Hauptplatz
  Q3 Wald         Waldhäuser: Gruppen à 4 Häuser (3–4 G) um eine Lichtung, Waldtürme (7 G) an der Erholungsachse
  Q4 Garten/Kultur Winkelhöfe als Windrad: L-Häuser 5 G, offene Ecken, Gartenhalle + Aussichtsturm am Gartenplatz
  Q5 Wasser       Terrassenhäuser parallel zum Kanal (6 -> 5 -> 3 G), Gassen zum Wasser, Kulturhaus an der Badebucht
Aufruf: python3 bebauung3.py -> bebauung3.json
"""
import json, math, os, random
import numpy as np
from shapely.geometry import Polygon, Point, LineString, box, mapping
from shapely.ops import unary_union
from shapely.geometry.polygon import orient
from shapely import affinity
import felder3 as F3
from felder3 import FELDER, ST, lokal, BAHNHOFSPLATZ, EINGANGSPLATZ
import bebauung2 as B2
from bebauung import hoehe, teile, durchsetzen, platziere, hauptachse, GRUEN4, HIER
from typologien import punkte
import ufer as U

rnd = random.Random(23)
NAME = {"A": "Platzrahmen + Turm", "1": "Werkhallen + Dachriegel", "2": "Villen im Park", "3": "Waldhäuser",
        "4": "Gartenzeilen", "5": "Terrassen zum Wasser"}


def H(geo, g, typ, eg="wohnen", gruppe=None, sockel=0):
    return dict(geo=geo, g=int(g), typ=typ, eg=eg, gruppe=gruppe, sockel=sockel)


def nordrahmen(P, winkel=0.0):
    c = P.centroid
    return (lambda g: affinity.rotate(g, -winkel, origin=c)), (lambda g: affinity.rotate(g, winkel, origin=c))


def band(P, linie, d):
    """Streifen der Tiefe d innerhalb von P entlang einer Kantenlinie (Baulinie)."""
    return linie.buffer(d, cap_style=2, single_sided=False).intersection(P)


def gierig(P, frei, form, abstand, schritt=3.0, winkel=None, max_n=99):
    """Setzt Kopien von form (Polygon um 0/0) im Feldrahmen von Nord nach Süd, solange sie in frei passen
    und den Abstand zu allen gesetzten halten. Gibt Liste von (Polygon, Mittelpunkt) zurück."""
    w = hauptachse(P) if winkel is None else winkel
    rot, zur = nordrahmen(P, w)
    r = rot(frei)
    if r.is_empty:
        return []
    x0, y0, x1, y1 = r.bounds
    out, gesetzt = [], []
    for y in np.arange(y1, y0, -schritt):
        for x in np.arange(x0, x1, schritt):
            q = affinity.translate(form, x, y)
            if q.within(r) and all(q.distance(g) >= abstand for g in gesetzt):
                gesetzt.append(q)
                out.append(zur(q))
                if len(out) >= max_n:
                    return out
    return out


# ---------------- A Ankunft ----------------
def ankunft_a1(P):
    hs = []
    platz = BAHNHOFSPLATZ.buffer(0.1)
    west = P.intersection(lokal([(-200, 0), (-8, 0), (-8, -300), (-200, -300)])).difference(platz)
    ring = west.difference(west.buffer(-13, join_style=2))
    for st in teile(ring, P, 26):
        hs.append(H(st, 7, "rand", "publikum", "A1W"))
    kern = west.buffer(-13, join_style=2)
    if not kern.is_empty:
        hs.append(H(kern, 2, "markthalle", "publikum", "A1W"))
    sued = P.intersection(LineString([ST.w(77, -175), ST.w(-8, v_g(-8))]).buffer(13, cap_style=2)).difference(west).difference(platz.buffer(-0.2))
    sued = sued.difference(lokal([(16, -400), (36, -400), (36, 0), (16, 0)]))      # Tor 20 m: Bahnhofsplatz – Teppich – Eingangsplatz
    ost = P.intersection(LineString([ST.w(47, -99), ST.w(59, -115), ST.w(77, -175)]).buffer(13, cap_style=2, join_style=2)).difference(west)
    turm = platziere(P, 21, 21, -26, Point(*ST.w(70, -168)))
    for geo, g, typ in ((sued.difference(ost).difference(turm), 7, "rand"), (ost.difference(turm), 8, "scheibe")):
        for st in teile(geo, P, 26):
            hs.append(H(st, g, typ, "publikum", "A1O"))
    hs.append(H(turm, 14, "hochpunkt", "publikum", "A1O"))
    return hs


v_g = lambda u: -175 - 0.2595 * (u - 77)


def ankunft_a2(P):
    west = P.difference(EINGANGSPLATZ.buffer(4))
    ks = B2.kanten(P)
    nord = [k["i"] for k in ks if k["dir"] == "N" or k["L"] > 50][:2]
    bd = B2.baender(P, ks, nord + [k["i"] for k in ks if k["dir"] == "W"][:1], 13)
    hs = []
    for i, s in bd.items():
        for st in teile(s.intersection(west), P, 24):
            hs.append(H(st, 6, "rand", "publikum", "A2"))
    return hs


# ---------------- Q1 Werk ----------------
def werkblock(P, name):
    rot, zur = nordrahmen(P)
    r = rot(P)
    x0, y0, x1, y1 = r.bounds
    # Werkhof: offener Ladehof in der Feldmitte + Zufahrt zur nächsten Straße (Tor)
    c = r.representative_point()
    hof = box(c.x - 13, c.y - 10, c.x + 13, c.y + 10).intersection(r.buffer(-14))
    if hof.area < 200:
        hof = Polygon()
    ziel = min([F3.WEST2, F3.E.KOMTUR_ACHSE], key=lambda l: l.distance(P))
    zp = rot(Point(*[(a, b) for a, b in [list(ziel.interpolate(ziel.project(P.centroid)).coords)[0]]][0]))
    zufahrt = LineString([c, zp]).buffer(3.5, cap_style=2).intersection(r) if not hof.is_empty else Polygon()
    halle = r.buffer(-0.3, join_style=2).difference(hof.buffer(0.1)).difference(zufahrt)
    hs = [H(zur(p), 2, "werkhalle", "gewerbe", name) for p in getattr(halle, "geoms", [halle]) if p.area > 150]
    # Riegel auf dem Hallendach: Ost-West, 12 m tief, Achsabstand 26 m (Abstand 14 m > 0,8 H)
    frei = r.buffer(-4, join_style=2).difference(hof.buffer(6)).difference(zufahrt.buffer(2))
    y = y1 - 16
    while y > y0 + 4:
        for p in getattr(box(x0, y, x1, y + 12).intersection(frei), "geoms", [box(x0, y, x1, y + 12).intersection(frei)]):
            if p.geom_type == "Polygon" and p.area > 180 and not p.buffer(-4).is_empty:
                for st in teile(zur(p), P, 34):
                    if st.area > 150:
                        hs.append(H(st, 7, "werkriegel", "wohnen", name, sockel=2))
        y -= 26
    return hs, zur(zufahrt), zur(hof)


# ---------------- Q2 Park ----------------
SPORT = {}


def villen(P, name, s=16.0, luecke=14.2):
    """Perlenkette: Stadtvillen 16 × 16 m (5 G) auf der Feldkante, Lücken 14 m = Blick und Weg in den Parkhof."""
    ring = P.exterior
    out, gesetzt = [], []
    d = 0.0
    while d < ring.length:
        p, q = ring.interpolate(d), ring.interpolate(min(d + 1, ring.length))
        tx, ty = q.x - p.x, q.y - p.y
        n = math.hypot(tx, ty) or 1
        tx, ty = tx / n, ty / n
        nx, ny = -ty, tx                                            # innen (Feld gegen den Uhrzeigersinn)
        c = Point(p.x + nx * (s / 2 + 0.6) + tx * s / 2, p.y + ny * (s / 2 + 0.6) + ty * s / 2)
        v = affinity.rotate(box(c.x - s / 2, c.y - s / 2, c.x + s / 2, c.y + s / 2), math.degrees(math.atan2(ty, tx)), origin=c)
        if v.within(P.buffer(-0.3, join_style=2)) and all(v.distance(g) >= luecke for g in gesetzt):
            gesetzt.append(v)
            out.append(H(v, 5, "villa"))
            d += s + luecke
        else:
            d += 2.0
    hof = P.buffer(-(s + luecke), join_style=2)
    if name == "2.5" and not hof.is_empty:                          # Q2-Mitte: Sport, Spiel, Gemeinschaftsgärten (Board)
        c = hof.representative_point()
        SPORT[name] = affinity.rotate(box(c.x - 15, c.y - 9, c.x + 15, c.y + 9), hauptachse(P), origin=c).intersection(hof)
    elif not hof.is_empty and hof.area > 700:
        for g in gierig(P, hof.buffer(-1), box(-7.5, -7.5, 7.5, 7.5), luecke, max_n=2):
            if all(g.distance(x) >= luecke for x in gesetzt):
                out.append(H(g, 5, "villa"))
    return out


def platzhaus(P, name):
    ks = B2.kanten(P)
    platzseite = max(ks, key=lambda k: (k["dir"] == "S", k["L"]))
    bd = B2.baender(P, ks, [platzseite["i"]], 13)
    hs = [H(st, 5, "platzhaus", "gemein", name) for s in bd.values() for st in teile(s, P, 25)]
    rest = P.buffer(-4, join_style=2).difference(unary_union([h["geo"] for h in hs]).buffer(14)) if hs else P
    hs += [H(h["geo"], 6, "villa") for h in punkte(P, rest, g=6, s=16, abstand=14, raster=3)]
    return hs


# ---------------- Q3 Wald ----------------
def waldhaeuser(P, name):
    """Waldhäuser: Gruppen à 4 Häuser (3/4 G) im Windrad um eine Lichtung, dazwischen Wald; Waldtürme 6–7 G in den Resten."""
    gruppe_form = []
    for i, (ox, oy) in enumerate([(-11, 5), (5, 11), (11, -5), (-5, -11)]):
        w, d = (12, 10) if i % 2 == 0 else (10, 12)
        gruppe_form.append(box(ox - w / 2, oy - d / 2, ox + w / 2, oy + d / 2))
    huelle = unary_union(gruppe_form).convex_hull
    frei = P.buffer(-4, join_style=2)
    hs = []
    for k, g in enumerate(gierig(P, frei, huelle, 12.0, schritt=3.0)):
        c = g.centroid
        dreh = rnd.uniform(-18, 18)
        ang = hauptachse(P)
        for i, f in enumerate(gruppe_form):
            hb = affinity.rotate(affinity.translate(affinity.rotate(f, ang, origin=(0, 0)), c.x, c.y), dreh, origin=c)
            if hb.within(frei):
                hs.append(H(hb, 4 if i % 2 else 3, "waldhaus", "wohnen", f"{name}_{k}"))
    rest = frei.difference(unary_union([h["geo"] for h in hs]).buffer(14)) if hs else frei
    for g in gierig(P, rest, box(-8, -8, 8, 8), 24.0, max_n=5):           # Waldtürme 8 G zwischen den Gruppen
        hs.append(H(g, 8, "waldturm"))
    return hs


# ---------------- Q4 Garten / Kultur ----------------
def windrad(P, gid, t=12.0, ecke=11.0):
    """Rand 12 m an allen Kanten, an jeder Ecke eine Seite offen (Windrad): tags Durchgang, nachts Tor zu."""
    ks = B2.kanten(P)
    bd = B2.baender(P, ks, [k["i"] for k in sorted(ks, key=lambda k: -k["L"])], t)
    hs = []
    for i, s in bd.items():
        k = ks[i]
        offen = Point(k["b"]).buffer(ecke, cap_style=3)                # Ende jeder Kante bleibt frei
        for st in teile(s.difference(offen), P, 26):
            if st.area > 150 and not st.buffer(-4).is_empty:
                hs.append(H(st, 5, "winkelhaus", "wohnen", gid))
    return hs


def winkelhoefe(P, name):
    if P.area < 7000:
        return windrad(P, name)
    c = P.centroid
    a = hauptachse(P)
    kreuz = unary_union([affinity.rotate(box(c.x - 200, c.y - 7, c.x + 200, c.y + 7), a, origin=c),
                         affinity.rotate(box(c.x - 7, c.y - 200, c.x + 7, c.y + 200), a, origin=c)])     # Wegekreuz 14 m
    hs = []
    for k, teil in enumerate(getattr(P.difference(kreuz), "geoms", [P.difference(kreuz)])):
        if teil.area > 900:
            hs += windrad(orient(teil, 1), f"{name}_{k}")
    return hs


def gartenzeilen(P, name, tiefe=12.0, garten=20.0, lang=46.0, weg=14.0):
    """Q4 Garten: freistehende Zeilen, dazwischen 20 m Gartenparzellen (Erinnerung an die Kleingartenkolonie).
    Keine Höfe: jede Zeile steht frei im Garten, alle 46 m ein 14-m-Gartenweg quer durch (Abstand 0,4 H je Seite).
    Richtung: längs oder quer zur langen Feldseite, je nachdem was mehr Wohnfläche ergibt."""
    beste = []
    for w in (hauptachse(P) - 90, hauptachse(P)):
        rot, zur = nordrahmen(P, w)
        r = rot(P).buffer(-3, join_style=2)
        x0, y0, x1, y1 = r.bounds
        wege = unary_union([box(x0 - 5, y, x1 + 5, y + weg) for y in np.arange(y0 + lang, y1, lang + weg)])
        hs = []
        for x in np.arange(x0 + 2, x1 - tiefe, tiefe + garten):
            st = box(x, y0, x + tiefe, y1).intersection(r).difference(wege)
            for p in getattr(st, "geoms", [st]):
                if p.geom_type == "Polygon" and p.area > 220 and not p.buffer(-4).is_empty:
                    hs.append(H(zur(p), 5, "gartenzeile", "wohnen", name))
        if sum(h["geo"].area for h in hs) > sum(h["geo"].area for h in beste):
            beste = hs
    return beste


# ---------------- Q5 Wasser ----------------
def terrassen(P, name):
    ang = math.degrees(math.atan2(U.UFER.coords[-1][1] - U.UFER.coords[0][1], U.UFER.coords[-1][0] - U.UFER.coords[0][0]))
    rot, zur = nordrahmen(P, ang)
    r = rot(P).buffer(-3, join_style=2)
    x0, y0, x1, y1 = r.bounds
    hs = []
    reihen = [(7, 14), (6, 13), (4, 12)]                        # Geschosse, Tiefe: Norden hoch, zum Wasser niedrig
    y = y1
    for k, (g, d) in enumerate(reihen):
        streifen = box(x0, y - d, x1, y).intersection(r)
        gassen = unary_union([box(x, y0 - 5, x + 16, y1 + 5) for x in np.arange(x0 + 32, x1 - 10, 48)])  # Gassen zum Wasser (16 m)
        for p in getattr(streifen.difference(gassen), "geoms", [streifen.difference(gassen)]):
            if p.geom_type == "Polygon" and p.area > 150 and not p.buffer(-4).is_empty:
                hs.append(H(zur(p), g, "terrasse", "wohnen" if k < 2 else "kultur"))
        if k + 1 < len(reihen):
            y -= d + math.ceil(0.4 * (hoehe(g) + hoehe(reihen[k + 1][0])) + 1)
    if name == "5.2":
        rest = rot(P).buffer(-3, join_style=2).difference(unary_union([rot(h["geo"]) for h in hs]).buffer(10)) if hs else r
        kh = platziere(zur(rest), 30, 16, ang, Point(U.BUCHT.centroid.x, U.BUCHT.centroid.y + 25))
        if kh is not None:
            hs.append(H(kh, 2, "kulturhaus", "kultur"))
    return hs


# ---------------- Zusammensetzen ----------------
KALTLUFT = F3.WASSERADER.buffer(8)                                   # 16 m frei (Checkliste 3.1, Sieverts S. 43)
NICHT_WOHNEN = {"markthalle", "werkhalle", "schulhalle", "sporthalle", "schule", "kita", "gartenhalle", "kulturhaus", "turm"}
INFO = {}


def feld(name, q, P):
    if name == "A.1":
        return ankunft_a1(P)
    if name == "A.2":
        return ankunft_a2(P)
    if name == "1.1":                                                   # Schule auf der Halle: Sporthalle + Werkstätten unten, Schulhof auf dem Dach
        hs, zuf, hof = werkblock(P, name)
        INFO[name] = dict(zufahrt=mapping(zuf) if not zuf.is_empty else None, werkhof=mapping(hof) if not hof.is_empty else None)
        return [dict(h, typ="schulhalle", eg="bildung") if h["typ"] == "werkhalle" else dict(h, typ="schule", eg="bildung", g=5) for h in hs]
    if q == "1":
        hs, zuf, hof = werkblock(P, name)
        INFO[name] = dict(zufahrt=mapping(zuf) if not zuf.is_empty else None, werkhof=mapping(hof) if not hof.is_empty else None)
        if name == "1.3":
            kita = platziere(P.buffer(-3), 20, 13, hauptachse(P), Point(P.bounds[2], P.centroid.y))
            if kita is not None:
                hs = [h for h in hs if h["geo"].distance(kita) > 9 or h["typ"] == "werkhalle"]
                hs = [dict(h, geo=h["geo"].difference(kita.buffer(1))) if h["typ"] == "werkhalle" else h for h in hs]
                hs.append(H(kita, 2, "kita", "bildung"))
        return hs
    if q == "2":
        return platzhaus(P, name) if name == "2.2" else villen(P, name)
    if q == "3":
        return waldhaeuser(P, name)
    if q == "4":
        hs = gartenzeilen(P, name)
        if name == "4.3":
            gh = platziere(P.buffer(-3).difference(unary_union([h["geo"] for h in hs]).buffer(3)) if hs else P, 30, 16,
                           hauptachse(P), GRUEN4.centroid)
            if gh is None:
                gh = platziere(P.buffer(-3), 30, 16, hauptachse(P), GRUEN4.centroid)
                hs = [h for h in hs if h["geo"].distance(gh) > 6]
            hs.append(H(gh, 2, "gartenhalle", "gastro"))
        return hs
    if q == "5":
        return terrassen(P, name)
    return []


def kennwerte(hs):
    bf = sum(P.area for _, _, P in FELDER)
    bgf = sum(h["geo"].area * (h["g"] - h.get("sockel", 0)) for h in hs)
    nw = sum(h["geo"].area * ((h["g"] - h.get("sockel", 0)) if h["typ"] in NICHT_WOHNEN else (1 if h["eg"] != "wohnen" else 0)) for h in hs)
    we = (bgf - nw) / 88
    jq = {}
    for q in NAME:
        hq = [h for h in hs if h["quartier"] == q]
        fq = sum(P.area for _, qq, P in FELDER if qq == q)
        b = sum(h["geo"].area * (h["g"] - h.get("sockel", 0)) for h in hq)
        jq[q] = dict(name=NAME[q], gfz=round(b / fq, 2), grz=round(unary_union([h["geo"] for h in hq]).area / fq, 2) if hq else 0,
                     g_max=max((h["g"] for h in hq), default=0), we=round(sum(h["geo"].area * (h["g"] - h.get("sockel", 0)) for h in hq
                                                                             if h["typ"] not in NICHT_WOHNEN) / 88 * 0.93))
    return dict(baufelder_ha=round(bf / 1e4, 2), gfz=round(bgf / bf, 2), gfz_brutto=round(bgf / 23.5e4, 2), bgf=round(bgf), we=round(we),
                ew=round(we * 1.9), nicht_wohnen=round(100 * nw / bgf), quartiere=jq)


if __name__ == "__main__":
    hs = []
    for name, q, P in FELDER:
        for h in feld(name, q, P):
            geo = h["geo"].difference(KALTLUFT)                         # Kaltluftschneise: nichts quer auf der Wasserader
            for p in getattr(geo, "geoms", [geo]):
                if p.geom_type == "Polygon" and p.area > 60:
                    hs.append(dict(h, geo=p, feld=name, quartier=q))
    ausnahme = lambda a, b: (a.get("gruppe") is not None and a.get("gruppe") == b.get("gruppe")) or \
                            (a["feld"] == b["feld"] and {a["typ"], b["typ"]} & {"werkhalle", "markthalle", "schulhalle"})
    hs, eingriffe = durchsetzen(hs, ausnahme=ausnahme, angebaut=1.6)
    k = kennwerte(hs)
    print({x: k[x] for x in ("gfz", "gfz_brutto", "we", "ew", "nicht_wohnen", "baufelder_ha")}, "Eingriffe", eingriffe)
    for q, v in k["quartiere"].items():
        print("  ", q, v)
    INFO["sport"] = {n: mapping(g) for n, g in SPORT.items()}
    json.dump(dict(haeuser=[dict(geo=mapping(h["geo"]), g=h["g"], typ=h["typ"], eg=h["eg"], feld=h["feld"], quartier=h["quartier"],
                                 sockel=h.get("sockel", 0)) for h in hs], kennwerte=k, info=INFO),
              open(os.path.join(HIER, "bebauung3.json"), "w"))
