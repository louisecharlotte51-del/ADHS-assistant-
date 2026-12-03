"""
Stand 7 – Rendering in eine handgezeichnete Architekten-Aquarellskizze umzeichnen (Inhalt bleibt exakt, nur der Stil ändert sich):
Tuschelinien (XDoG, leicht verzittert), lockere lasierende Aquarellflächen nur auf Grün, Wasser und Wegen, viel Weiß, Häuser und
Figuren nur als Linie, warmes Gelb im Himmel, weißer ausfransender Rand, Papierkorn.
Aufruf: python3 skizze7.py <eingabe> <ausgabe.png>
"""
import sys
import cv2
import numpy as np

RND = np.random.default_rng(5)


def rauschen(h, w, teil, seed):
    r = np.random.default_rng(seed).random((h // teil + 2, w // teil + 2)).astype(np.float32)
    return cv2.resize(r, (w, h), interpolation=cv2.INTER_CUBIC)


def glatt(x, a, b):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def linien(bgr, gruen):
    """Formkanten aus der Farbsegmentierung (Umrisse von Kronen, Wegen, Wasser) + feine XDoG-Striche nur außerhalb der Wiesen."""
    h, w = bgr.shape[:2]
    klein = cv2.resize(bgr, (w // 2, h // 2), interpolation=cv2.INTER_AREA)
    seg = cv2.pyrMeanShiftFiltering(klein, 14, 32)
    kanten = cv2.Canny(cv2.cvtColor(seg, cv2.COLOR_BGR2GRAY), 30, 75)
    kanten = cv2.resize(kanten, (w, h), interpolation=cv2.INTER_LINEAR).astype(np.float32) / 255
    g = cv2.cvtColor(cv2.bilateralFilter(bgr, 9, 40, 9), cv2.COLOR_BGR2GRAY).astype(np.float32) / 255
    g1, g2 = cv2.GaussianBlur(g, (0, 0), 1.1), cv2.GaussianBlur(g, (0, 0), 1.1 * 1.6)
    d = g1 - 0.985 * g2
    fein = 1 - np.clip(np.where(d >= -0.0045, 1.0, 1 + np.tanh(80 * (d + 0.0045))), 0, 1)
    fein *= 1 - 0.9 * glatt(cv2.GaussianBlur(gruen, (0, 0), 4), 0.2, 0.6)      # kein Gekritzel in Wiese und Laub
    tinte = np.maximum(np.clip(kanten * 1.3, 0, 1) * 0.75 * (1 - 0.85 * gruen), fein)
    dx, dy = (rauschen(h, w, 40, 1) - 0.5) * 3.0, (rauschen(h, w, 40, 2) - 0.5) * 3.0   # Hand: leicht verschoben
    xs, ys = np.meshgrid(np.arange(w, dtype=np.float32), np.arange(h, dtype=np.float32))
    return cv2.remap(tinte, xs + dx, ys + dy, cv2.INTER_LINEAR), seg


# Flächen von Hand für dieses eine Bild (Pixel der 1500 × 2000-Vorlage): Wiese und Sand haben im Rendering fast dieselbe Farbe
WASSER = [[(170, 610), (350, 610), (370, 690), (250, 720), (140, 700)],
          [(200, 700), (300, 720), (330, 800), (300, 900), (275, 980), (330, 1050), (420, 1130), (470, 1220), (380, 1225), (300, 1120),
           (230, 1000), (200, 900), (185, 800)]]
BECKEN = [((730, 905), (120, 35)), ((1010, 1090), (195, 70))]
SAND = [[(590, 960), (820, 840), (1050, 830), (1250, 950), (1370, 1130), (1250, 1230), (950, 1200), (700, 1180), (560, 1100)],
        [(1070, 690), (1270, 700), (1450, 780), (1400, 830), (1150, 805)], [(820, 590), (1100, 600), (1080, 630), (830, 625)]]
WEGE = [((1100, 900), (1350, 700), 45), ((520, 905), (300, 960), 35), ((800, 840), (780, 690), 30), ((1300, 1180), (1480, 1600), 40)]
RADWEG_Y = 1865
HAEUSER = [[(100, 370), (280, 370), (280, 590), (100, 590)], [(280, 410), (510, 410), (510, 560), (280, 560)],
           [(580, 420), (760, 420), (760, 560), (580, 560)], [(760, 390), (1210, 390), (1210, 560), (760, 560)],
           [(1270, 330), (1500, 300), (1500, 740), (1270, 700)]]
FIGUREN = [[(130, 1630), (450, 1630), (450, 1930), (130, 1930)], [(1150, 1630), (1460, 1630), (1460, 1930), (1150, 1930)]]
FARBEN = {"wiese": (205, 222, 160), "krone": (150, 182, 112), "wasser": (172, 208, 220), "sand": (242, 226, 186),
          "rad": (226, 176, 160), "gelb": (252, 238, 188)}                 # RGB


def feder(tinte):
    """Pixelkanten als Federstriche neu ziehen: Konturen glätten, leicht verzittern, mit Kantenglättung zeichnen."""
    h, w = tinte.shape
    kont, _ = cv2.findContours((tinte > 0.35).astype(np.uint8), cv2.RETR_LIST, cv2.CHAIN_APPROX_NONE)
    blatt = np.zeros((h, w), np.uint8)
    r = np.random.default_rng(9)
    for c in kont:
        if len(c) < 14:
            continue
        q = c[:, 0, :].astype(np.float32)
        k = 5                                                               # gleitendes Mittel entlang der Kontur
        q = np.stack([np.convolve(np.r_[q[-k:, i], q[:, i], q[:k, i]], np.ones(2 * k + 1) / (2 * k + 1), "valid") for i in (0, 1)], 1)
        q = q[::3] + r.normal(0, 0.35, (len(q[::3]), 2))
        dick = 1 if len(c) < 120 else 2
        cv2.polylines(blatt, [(q * 16).astype(np.int32)], False, 255, dick, cv2.LINE_AA, 4)
    return blatt.astype(np.float32) / 255


def konturen(src, ruhig):
    """Durchgehende Konturen (Canny auf geglättetem Bild) als Fineliner: kurze Krümel weg, in der Wiese nur lange Linien,
    leicht verzittert und ein zweiter, versetzter Strich wie bei einer schnellen Handskizze."""
    h, w = src.shape[:2]
    g = src
    for _ in range(2):
        g = cv2.bilateralFilter(g, 9, 60, 9)
    e = cv2.Canny(cv2.cvtColor(g, cv2.COLOR_BGR2GRAY), 40, 120)
    n, lab, st, _ = cv2.connectedComponentsWithStats((e > 0).astype(np.uint8), 8)
    flaeche = st[:, cv2.CC_STAT_AREA]
    in_wiese = np.zeros(n, bool)
    np.logical_or.at(in_wiese, lab[ruhig], True)
    keep = (flaeche >= 30) & (~in_wiese | (flaeche >= 90))
    keep[0] = False
    e = keep[lab].astype(np.float32)
    xs, ys = np.meshgrid(np.arange(w, dtype=np.float32), np.arange(h, dtype=np.float32))
    striche = []
    for seed, staerke, versatz in ((1, 1.0, 0.0), (2, 0.45, 1.3)):
        dx, dy = (rauschen(h, w, 45, seed) - 0.5) * 2.6 + versatz, (rauschen(h, w, 45, seed + 10) - 0.5) * 2.6 - versatz * 0.6
        s_ = cv2.remap(e, xs + dx, ys + dy, cv2.INTER_LINEAR)
        s_ = cv2.dilate(s_, np.ones((2, 2), np.uint8))                     # Fineliner 0,3 statt Haarlinie
        striche.append(np.clip(cv2.GaussianBlur(s_, (0, 0), 0.7) * 2.5, 0, 1) * staerke)
    return np.maximum(*striche)


def schraffur(wiese, val, h, w):
    """Lockere Grasbüschel: je 3–5 gefächerte Striche von einem Fußpunkt, vorne größer und häufiger."""
    blatt = np.zeros((h, w), np.uint8)
    r = np.random.default_rng(21)
    n = 0
    while n < 520:
        x, y = int(r.uniform(0, w)), int(h * (0.45 + 0.55 * r.random() ** 0.6))
        if y >= h or wiese[y, x] < 0.6 or val[y, x] > 0.62:
            continue
        n += 1
        L = (7 + 20 * (y / h - 0.45) / 0.55) * r.uniform(0.8, 1.25)
        for k in range(r.integers(3, 6)):
            a = np.radians(-90 + r.uniform(-28, 28))
            l = L * r.uniform(0.6, 1.1)
            x0 = x + r.uniform(-2, 2)
            p1 = (int((x0 + np.cos(a) * l) * 16), int((y + np.sin(a) * l) * 16))
            cv2.line(blatt, (int(x0 * 16), y * 16), p1, 200, 1, cv2.LINE_AA, 4)
    return blatt.astype(np.float32) / 255


def maske(h, w, polys=(), ellipsen=(), wege=(), blur=5):
    m = np.zeros((h, w), np.uint8)
    for p in polys:
        cv2.fillPoly(m, [np.array(p, np.int32)], 255)
    for (c, r) in ellipsen:
        cv2.ellipse(m, c, r, 0, 0, 360, 255, -1)
    for a, b, d in wege:
        cv2.line(m, a, b, 255, d)
    return cv2.GaussianBlur(m.astype(np.float32) / 255, (0, 0), blur)


def bgr(name):
    r, g, b = FARBEN[name]
    return np.array([b, g, r], np.float32) / 255


def main(ein, aus):
    src = cv2.imread(ein, cv2.IMREAD_COLOR)
    h, w = src.shape[:2]
    assert (w, h) == (1500, 2000), "Flächen sind für die 1500 × 2000-Vorlage gezeichnet"
    hsv = cv2.cvtColor(src, cv2.COLOR_BGR2HSV).astype(np.float32)
    sat, val = hsv[..., 1] / 255, cv2.GaussianBlur(hsv[..., 2] / 255, (0, 0), 4)
    yy = np.linspace(0, 1, h, dtype=np.float32)[:, None] * np.ones((1, w), np.float32)
    wasser = np.maximum(maske(h, w, WASSER, blur=14), maske(h, w, ellipsen=BECKEN))   # Bach weich, Becken scharf
    sand = np.clip(maske(h, w, SAND, wege=WEGE, blur=7) - wasser, 0, 1)
    rad = (yy * h > RADWEG_Y).astype(np.float32)
    gebaeude = maske(h, w, HAEUSER, blur=3)                                  # Häuser bleiben weiß
    gruen = np.clip((yy * h > 380) * (1 - rad) - wasser - sand - gebaeude, 0, 1).astype(np.float32)
    krone = gruen * glatt(1 - cv2.GaussianBlur(val, (0, 0), 9), 0.45, 0.55)  # dunkleres Laub = Kronen, Hecken (zusammenhängend)
    wiese = np.clip(gruen - krone, 0, 1)

    papier = np.ones((h, w, 3), np.float32) * np.array([0.985, 0.99, 0.995], np.float32)
    himmel = cv2.GaussianBlur((1 - glatt(sat, 0.05, 0.1)) * glatt(val, 0.7, 0.8), (0, 0), 25) * (1 - glatt(yy, 0.17, 0.21))   # weich, keine Streifen
    glow = np.exp(-((yy - 0.2) / 0.1) ** 2) * himmel * (0.5 + 0.5 * rauschen(h, w, 120, 6))
    bild = papier * (1 - glow[..., None] * 0.85) + bgr("gelb") * (glow[..., None] * 0.85)

    flecken = glatt(rauschen(h, w, 110, 3), 0.3, 0.62)                    # lockere Lasur, viel Weiß (nur große Flecken)
    frei_lasur = 1 - 0.7 * maske(h, w, FIGUREN, blur=12)
    wiese, krone = wiese * frei_lasur, krone * frei_lasur
    for m, name, a in ((wiese, "wiese", 0.55), (krone, "krone", 0.6), (sand, "sand", 0.6), (wasser, "wasser", 0.75), (rad, "rad", 0.55)):
        al = m * a * (0.4 + 0.6 * flecken)
        al = np.clip(al + np.clip(cv2.GaussianBlur(al, (0, 0), 3) - cv2.GaussianBlur(al, (0, 0), 11), 0, 1) * 0.8, 0, 0.85)  # Pigmentrand
        bild = bild * (1 - al[..., None]) + bgr(name) * al[..., None]

    u = np.minimum(np.minimum(np.arange(w)[None, :], w - 1 - np.arange(w)[None, :]) / w, np.minimum(yy, (1 - yy) * 2.2) * h / w)
    zitter = (rauschen(h, w, 60, 7) - 0.5) * 0.05
    rand_farbe, rand_linie = glatt(u + zitter, 0.04, 0.13), glatt(u + zitter, 0.012, 0.05)
    bild = papier * (1 - rand_farbe[..., None]) + bild * rand_farbe[..., None]

    frei = maske(h, w, FIGUREN, blur=6)                                     # Radfahrer: volle Linien, keine Lasur
    ruhig = (wiese * (1 - frei) > 0.5)
    tinte = konturen(src, ruhig)
    ufer = cv2.Canny((maske(h, w, ellipsen=BECKEN, blur=1) > 0.5).astype(np.uint8) * 255, 50, 150).astype(np.float32) / 255   # nur Beckenränder (Bachmaske ist grob)
    tinte = np.maximum(tinte, np.clip(cv2.GaussianBlur(cv2.dilate(ufer, np.ones((2, 2), np.uint8)), (0, 0), 0.8) * 2, 0, 1))
    tinte = np.maximum(tinte, schraffur(wiese, val, h, w) * 0.8) * rand_linie
    stift = np.array([0.20, 0.21, 0.22], np.float32)
    bild = bild * (1 - tinte[..., None] * 0.95) + stift * (tinte[..., None] * 0.95)
    bild *= (1 - 0.025 * (rauschen(h, w, 6, 11) - 0.5))[..., None]          # ganz leise Papierstruktur, kein Korn
    out = (np.clip(bild, 0, 1) * 255).astype(np.uint8)
    cv2.imwrite(aus, out)
    print(aus, out.shape)


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
