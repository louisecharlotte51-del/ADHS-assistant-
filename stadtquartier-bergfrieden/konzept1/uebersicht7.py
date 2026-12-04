"""
Stand 7 – illustrierte Übersichts-Axonometrie des ganzen Quartiers im Stil der Referenz der Nutzerin (Pastell-Zonen mit Punktraster,
Linienhäuser, Lolli- und Pappelbäume, große transparente Pfeile, flache Figuren, Beschriftung). Geometrie und Geschosse aus dem Modell
(plan7.json / szene7.json über piktos7), die drei Hof-Typologien als Zonen: Gewerbehöfe oben, Gartenhöfe Mitte, Klammern unten am Wasser.
Ausgabe: out7/uebersicht_hoefe.svg/.pdf/.png (Ebenen als Gruppen, für Illustrator: danach python3 illustrator7.py)
Aufruf: python3 uebersicht7.py
"""
import os, random, subprocess
from shapely.geometry import Point, LineString, box
from shapely.geometry.polygon import orient
from shapely.ops import unary_union
import piktos3 as P3
import piktos3c as P3c
import piktos7 as P
from piktos3 import C, FONT, linie, kreis, text

W, H = 1600, 1100
OUT = os.path.join(P.HIER, "out7", "uebersicht_hoefe.svg")
ZONEN = {  # Name: (Farbe Zone, Tönung Häuser, Titelfarbe)
    "GEWERBEHÖFE": ("#F2B8C6", "#F7E1E7", "#D46F8E"),
    "GARTENHÖFE": ("#BFD8A8", "#E4EFD9", "#7FA35B"),
    "KLAMMERN": ("#A9CFD8", "#DCECEF", "#4F8796"),
}
GEWERBE_EG = "#E9A6B5"
LACHS = "#F2A38F"


MITTE_GEWERBE = min(P.BLOECKE, key=lambda b: b["mitte"].distance(Point(19, 65)))["hof"].buffer(8)   # Hof rechts neben dem Herz (Schule) gehört zu den Gewerbehöfen


def zone(g):
    if MITTE_GEWERBE.contains(g.centroid):
        return "GEWERBEHÖFE"
    y = g.centroid.y
    return "GEWERBEHÖFE" if y > 84 else "KLAMMERN" if y < -60 else "GARTENHÖFE"


ax = P3c.Axo(Point(45, 30), -55, 42)
_pts = [ax.p(x, y, 0) for x, y in ((-215, -330), (310, -330), (310, 390), (-215, 390))] + [ax.p(x, y, 25) for x, y in ((-215, 390), (310, 390))]
_x0, _x1 = min(p[0] for p in _pts), max(p[0] for p in _pts)
_y0, _y1 = min(p[1] for p in _pts), max(p[1] for p in _pts)
ax.s = min((W - 120) / (_x1 - _x0), (H - 140) / (_y1 - _y0))
ax.dx, ax.dy = W / 2 - ax.s * (_x0 + _x1) / 2, H / 2 - ax.s * (_y0 + _y1) / 2 + 20
PX = ax.s                                                            # px je m (für Baum- und Figurengrößen)


def fl(g, **kw):
    return ax.flaeche(g, **kw)


def halo(s, breite=4):
    return s.replace("<text ", f'<text paint-order="stroke" stroke="#FFFFFF" stroke-width="{breite}" stroke-linejoin="round" ', 1)


def pfeil_welt(pts, w, farbe, op):
    q = [ax.p(x, y, 0) for x, y in pts]
    return f'<g opacity="{op}">' + P3.pfeil(P3.chaikin(q, 2) if hasattr(P3, "chaikin") else q, w, farbe) + "</g>"


# ---------------------------------------------------------------- Zeichenbausteine
def baum(x, y, art, farbe, rnd, gross=1.0):
    """Lolli, Pappel oder Astbaum wie in der Referenz; Größe bewusst überzeichnet."""
    h = (9 + rnd.uniform(-1.5, 2.5)) * gross
    bx, by = ax.p(x, y, 0)
    kx, ky = ax.p(x, y, h)
    st = linie([(bx, by), (kx, ky + 2)], "#7A8F6A", 0.9)
    if art == "pappel":
        rx, ry = 2.2 * PX * gross, 5.0 * PX * gross
        return st + f'<ellipse cx="{kx:.1f}" cy="{ky:.1f}" rx="{rx:.1f}" ry="{ry:.1f}" fill="{farbe}" fill-opacity="0.85" stroke="#7A8F6A" stroke-width="0.5"/>'
    if art == "ast":
        r = 3.4 * PX * gross
        o = st + kreis(kx, ky, r, farbe, op=0.55)
        for dx in (-0.6, 0, 0.6):
            o += linie([(kx, ky + r * 0.6), (kx + dx * r, ky - r * 0.5)], "#7A8F6A", 0.7)
        return o
    r = 3.2 * PX * gross
    return st + kreis(kx, ky, r, farbe, "#7A8F6A", 0.5, op=0.9)


def figur(x, y, rnd, art="stehen", hoehe=52):
    """Flache Vektorfigur in Pastell, Füße am Weltpunkt (x, y)."""
    u, v = ax.p(x, y, 0)
    haut = rnd.choice(["#E9C9B1", "#C99A78", "#8A5E45", "#5B3A2C"])
    oben, unten = rnd.choice(["#F2A38F", "#9CC3C9", "#F3D98B", "#B8A1C9", "#FFFFFF", "#A7C48C"]), rnd.choice(["#46494B", "#6A7A8C", "#C9B79C", "#2F3A4A"])
    k = hoehe / 34
    if art == "rad":
        o = ""
        for dx in (-9, 9):
            o += kreis(u + dx * k, v - 6 * k, 6 * k, "none", "#46494B", 1.4)
        o += linie([(u - 9 * k, v - 6 * k), (u - 1 * k, v - 15 * k), (u + 9 * k, v - 6 * k)], "#46494B", 1.4)
        o += f'<path d="M{u - 3 * k:.1f},{v - 16 * k:.1f} l{3 * k:.1f},{-12 * k:.1f} l{6 * k:.1f},0 l{-1 * k:.1f},{12 * k:.1f}Z" fill="{oben}"/>'
        o += linie([(u, v - 16 * k), (u + 4 * k, v - 8 * k)], unten, 2.6 * k) + kreis(u + 4 * k, v - 32 * k, 3.6 * k, haut)
        return o
    schritt = 4 * k if art == "gehen" else 1.2 * k
    o = linie([(u - 1.5 * k, v - 14 * k), (u - schritt, v)], unten, 3 * k, cap="round") + linie([(u + 1.5 * k, v - 14 * k), (u + schritt, v)], unten, 3 * k, cap="round")
    o += f'<path d="M{u - 5 * k:.1f},{v - 27 * k:.1f} L{u + 5 * k:.1f},{v - 27 * k:.1f} L{u + 4 * k:.1f},{v - 13 * k:.1f} L{u - 4 * k:.1f},{v - 13 * k:.1f}Z" fill="{oben}"/>'
    if art == "arme":                                                # tanzend / winkend wie im Beispiel
        o += linie([(u - 4 * k, v - 25 * k), (u - 10 * k, v - 33 * k)], haut, 2 * k, cap="round") + linie([(u + 4 * k, v - 25 * k), (u + 10 * k, v - 33 * k)], haut, 2 * k, cap="round")
    return o + kreis(u, v - 31 * k, 3.8 * k, haut)


def haus(i, tint):
    """Prisma mit schwarzer Linie, Tönung je Zone, Gewerbe-EG rosa, wenige Fenster auf den sichtbaren Wänden."""
    teile = sorted(P.KOERPER[i], key=lambda k: k["z0"])
    z1 = max(k["z1"] for k in teile)
    g = P.HAUS[i]
    eg = next((k["z1"] for k in teile if k["ebene"] == "EG_Gewerbe"), None)
    o = (P.prisma(ax, g, 0, eg, GEWERBE_EG, 1.0) + P.prisma(ax, g, eg, z1, tint, 1.0)) if eg else P.prisma(ax, g, 0, z1, tint, 1.0)
    for p in P3.polys(orient(g, 1)):                                 # Fensterstriche (gleiche Umlaufrichtung wie prisma)
        cs = list(p.exterior.coords)
        for a, b in zip(cs, cs[1:]):
            xa, ya = ax.rot(*a)
            xb, yb = ax.rot(*b)
            L = LineString([a, b]).length
            if xb - xa <= 1e-6 or L < 7:
                continue
            zz = (eg or 4.2) + 1.0
            while zz < z1 - 1.5:
                t = 3.0
                while t < L - 2.5:
                    f = t / L
                    x, y = a[0] + (b[0] - a[0]) * f, a[1] + (b[1] - a[1]) * f
                    o += linie([ax.p(x, y, zz), ax.p(x, y, zz + 1.5)], "#46494B", 0.45)
                    t += 5.0
                zz += 3.1
    return o


# ---------------------------------------------------------------- Blatt
def main():
    rnd = random.Random(7)
    o = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{W / 2}mm" height="{H / 2}mm" viewBox="0 0 {W} {H}" font-family=\'{FONT}\'>', "<defs>"]
    for n_, (f, _, _) in ZONEN.items():
        o.append(f'<pattern id="pkt{len(o)}" width="7" height="7" patternUnits="userSpaceOnUse"><circle cx="3.5" cy="3.5" r="1.5" fill="{f}"/></pattern>')
    o.append(f'<pattern id="pktw" width="6" height="6" patternUnits="userSpaceOnUse"><circle cx="3" cy="3" r="1.1" fill="{C["aqua"]}"/></pattern>')
    o.append(f'</defs><rect width="{W}" height="{H}" fill="#FFFFFF"/>')
    muster = {n_: f"pkt{2 + j}" for j, n_ in enumerate(ZONEN)}

    # Ebene 1: Zonen als weiche Flecken mit Punktraster
    o.append('<g id="Zonen">')
    hz = {n_: [g for i, g in P.HAUS.items() if zone(g) == n_ and g.centroid.y > -215] for n_ in ZONEN}
    for n_, gs in hz.items():
        fleck = unary_union([g.buffer(32) for g in gs]).buffer(18).buffer(-12).intersection(box(-230, -230, 330, 400))
        o.append(fl(fleck, fill=ZONEN[n_][0], op=0.28) + fl(fleck.buffer(-10), fill=f"url(#{muster[n_]})", op=0.55))
    o.append("</g>")

    # Ebene 2: Boden – Grün der Adern, Gärten, Plätze, Wasser, Kanal
    o.append('<g id="Gruen_Wasser_Plaetze">')
    o.append(fl(P.ADERN, fill="#DCEBCB", op=0.75))
    for g in P.GAERTEN:
        o.append(fl(g, fill="#B5D19A", stroke="#7FA35B", sw=0.6))
    for g in P.PLAETZE:
        o.append(fl(g, fill="#F6D98C", op=0.85))
    for f, g, w in P.BODEN:                                         # Sitzstufen-Strahlen am Herz lachsfarben (wie „Quartiersmitte“)
        if f in ((0.77, 0.55, 0.32), (0.95, 0.93, 0.84)) and g.distance(Point(P.HERZ)) < 60:
            o.append(fl(g, fill=LACHS if f == (0.77, 0.55, 0.32) else "#FBE3DA", op=0.9))
    for g in P.WASSER:
        if g.intersects(box(-260, -420, 360, 420)):
            o.append(fl(g.intersection(box(-260, -420, 360, 420)), fill="#BFE0E6", stroke="#6FA8B6", sw=0.7))
            o.append(fl(g.intersection(box(-260, -420, 360, 420)).buffer(-2), fill="url(#pktw)", op=0.5))
    for f, g, w in P.BODEN:                                         # Teltowkanal (liegt außerhalb von P.WASSER)
        if w and g.area > 50000:
            k = g.intersection(box(-110, -400, 330, -280))                # nur das Stück vor dem Quartier
            o.append(fl(k, fill="#BFE0E6", stroke="#6FA8B6", sw=0.7) + fl(k.buffer(-2), fill="url(#pktw)", op=0.5))
    for g in P.RAD:
        o.append(fl(g, fill="#9CCFD2", op=0.8))
    o.append("</g>")

    # Ebene 3: Pfeile – Aorta (groß, transparent), Bewegungsader (gestrichelt), Strahlen vom Herz
    o.append('<g id="Pfeile">')
    o.append(pfeil_welt(P.AORTA, 34, "#8FC3BB", 0.45))
    y0, y1 = -215, 345
    a, b = ax.p(P.achse_x(y0), y0, 0), ax.p(P.achse_x(y1), y1, 0)
    o.append(linie([a, b], "#5FA8A0", 7, dash="2 5", op=0.9))
    o.append(P3.pfeil([ax.p(P.achse_x(y1 - 40), y1 - 40, 0), b], 4, "#5FA8A0") + P3.pfeil([ax.p(P.achse_x(y0 + 40), y0 + 40, 0), a], 4, "#5FA8A0"))
    for pts in (P.ARME["Wasserader"][:2], P.ARME["Wasserader "][:2], [P.HERZ, (40, -60)], [P.HERZ, (-50, 0)]):
        q = LineString(pts)
        q = [q.interpolate(d).coords[0] for d in (8, min(q.length, 55))]
        o.append(f'<g opacity="0.75">{P3.pfeil([ax.p(x, y, 0) for x, y in q], 9, LACHS)}</g>')
    o.append("</g>")

    # Ebene 4: Häuser, Bäume, Figuren – nach Tiefe sortiert
    obj = []
    for i, g in P.HAUS.items():
        n_ = zone(g)
        tint = "#FCD9CF" if i in P.SCHULE_IDS else ZONEN[n_][1] if g.centroid.y > -215 else "#DCECEF"
        c = g.centroid
        obj.append((-ax.tiefe(c.x, c.y), "Haeuser", haus(i, tint)))
    for j, (x, y, r) in enumerate(P.D["baeume"]):
        if not (-230 < x < 330 and -330 < y < 400):
            continue
        n_ = zone(Point(x, y))
        if n_ == "GEWERBEHÖFE":
            farbe = rnd.choice(["#E7A9BC", "#F2C6D2", "#C9DDB4"])
        elif n_ == "KLAMMERN":
            farbe = rnd.choice(["#A9CFD8", "#C9DDB4", "#DCEBCB"])
        else:
            farbe = rnd.choice(["#C9DDB4", "#E6EBA0", "#A7C48C", "#DCEBCB"])
        art = rnd.choices(["lolli", "pappel", "ast"], [5, 2, 2])[0]
        obj.append((-ax.tiefe(x, y) + 0.01, "Baeume", baum(x, y, art, farbe, rnd, 2.0)))
    meide = P.GEB.buffer(4)
    for k in range(260):                                             # Adern dicht bepflanzen wie in der Referenz
        x, y = rnd.uniform(-220, 320), rnd.uniform(-300, 390)
        q = Point(x, y)
        if P.ADERN.contains(q) and not meide.contains(q) and not any(w.contains(q) for w in P.WASSER) and q.distance(Point(P.HERZ)) > 30:
            n_ = zone(q)
            farbe = rnd.choice(["#E7A9BC", "#C9DDB4"]) if n_ == "GEWERBEHÖFE" else rnd.choice(["#C9DDB4", "#E6EBA0", "#A7C48C", "#DCEBCB", "#B7D3C2"])
            obj.append((-ax.tiefe(x, y) + 0.01, "Baeume", baum(x, y, rnd.choices(["lolli", "pappel", "ast"], [5, 2, 3])[0], farbe, rnd, 1.8)))
    leute = [(P.HERZ[0] - 6, P.HERZ[1] + 2, "arme"), (P.HERZ[0] + 6, P.HERZ[1] - 4, "arme"), (P.HERZ[0] + 14, P.HERZ[1] + 10, "gehen"),
             (-110, 245, "gehen"), (-95, 255, "stehen"), (125, 40, "stehen"), (140, 28, "gehen"), (-20, -185, "stehen"), (5, -200, "gehen"),
             (200, -235, "stehen"), (P.achse_x(150) - 4, 150, "rad"), (P.achse_x(-120) + 4, -120, "rad"), (-5, 40, "gehen")]
    for x, y, art in leute:
        obj.append((-ax.tiefe(x, y) + 0.02, "Figuren", figur(x, y, rnd, art)))
    for ebene in ("Haeuser", "Baeume", "Figuren"):
        pass
    o.append('<g id="Haeuser_Baeume_Figuren">' + "".join(s for _, _, s in sorted(obj, key=lambda t: t[0])) + "</g>")

    # Ebene 5: Zeichen – Blasen über dem Wasser, Plus über den Gärten
    o.append('<g id="Zeichen">')
    for x, y in ((-60, -150), (-150, -120), (180, -300)):
        u, v = ax.p(x, y, 30)
        for k in range(5):
            o.append(kreis(u + rnd.uniform(-30, 30), v + rnd.uniform(-25, 15), rnd.uniform(2.5, 6), "none", "#6FA8B6", 1))
    for x, y in ((150, 60), (200, -20), (-110, 110)):
        u, v = ax.p(x, y, 30)
        for k in range(4):
            uu, vv, s = u + rnd.uniform(-35, 35), v + rnd.uniform(-25, 15), rnd.uniform(4, 7)
            o.append(linie([(uu - s, vv), (uu + s, vv)], "#7FA35B", 1.8) + linie([(uu, vv - s), (uu, vv + s)], "#7FA35B", 1.8))
    o.append("</g>")

    # Ebene 6: Beschriftung
    o.append('<g id="Beschriftung">')
    titel = {"GEWERBEHÖFE": (-150, 330), "GARTENHÖFE": (270, 110), "KLAMMERN": (-140, -230)}
    for n_, (x, y) in titel.items():
        u, v = ax.p(x, y, 40)
        o.append(halo(text(u, v, n_, 34, ZONEN[n_][2], weight="bold", anchor="middle"), 6))
    klein = [("Werkstätten im EG", (-60, 230), 26), ("Gewerbehof tagsüber offen", (40, 300), 26), ("Gemeinschaftsgärten", (190, -45), 30),
             ("abends zu", (190, -45), 22), ("Quartiersherz", P.HERZ, 18), ("Schule", (10, 30), 30), ("offen zum Wasser", (-150, -150), 26),
             ("Eventhalle", (150, -140), 30), ("Stadtbad „Niere“", (175, -265), 24), ("Teltowkanal", (60, -330), 0),
             ("Bewegungsader", (P.achse_x(260) + 28, 260), 8), ("Wasserader", (-100, -80), 4),
             ("Aktivity-Kapillar", (285, -40), 12)]
    for t, (x, y), z in klein:
        u, v = ax.p(x, y, z)
        if t == "abends zu":
            v += 17
        fett = "bold" if t in ("Quartiersherz", "Bewegungsader") else None
        farbe = "#4F8796" if t in ("Wasserader", "Teltowkanal") else C["schwarz"]
        o.append(halo(text(u, v, t, 15 if fett else 14, farbe, weight=fett, anchor="middle")))
    u, v = 60, 60
    o.append(text(u, v, "Konzept I „Grüne Adern“ – drei Hof-Typologien im Quartier", 18, C["schwarz"], weight="bold")
             + text(u, v + 22, "oben Gewerbehöfe (kleinteilig, Werkstätten im EG) · Mitte Gartenhöfe (blockig, Gemeinschaftsgärten) · unten Klammern (offen zum Wasser)", 13, C["anthrazit"]))
    o.append("</g></svg>")
    svg = "".join(o)
    open(OUT, "w", encoding="utf-8").write(svg)
    assert svg.count("<g id=") >= 6, "Ebenen fehlen"
    print(OUT, len(svg) // 1024, "kB")
    subprocess.run(["node", os.path.join(P.HIER, "werkzeuge", "svg_pdf.js"), os.path.dirname(OUT), OUT], check=True)
    subprocess.run(["node", os.path.join(P.HIER, "werkzeuge", "shot2.js"), "3200", OUT.replace(".svg", ".png"), OUT], check=True)


if __name__ == "__main__":
    main()
