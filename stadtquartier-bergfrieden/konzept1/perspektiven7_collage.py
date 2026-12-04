"""
Stand 7 – Schritt 2 der Perspektiven: Blender-Rohbild (perspektiven7.py) im Collage-Stil fertigstellen:
heller Dunsthimmel, gedeckte warme Farben, Menschen als flache Figuren in Pastelltönen, Blattwerk im Vordergrund, Papierkorn.
Ausgabe: out7/perspektive_quartiersherz.png, out7/perspektive_wasserplatz.png   Aufruf: python3 perspektiven7_collage.py
"""
import json, math, os, random
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

HIER = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HIER, "out7")
KLEID = [(204, 178, 158), (176, 126, 116), (150, 156, 126), (228, 222, 208), (128, 118, 112), (196, 184, 168), (164, 140, 128)]
GRUEN = [(110, 124, 84), (140, 152, 104), (170, 178, 132), (92, 104, 72), (186, 190, 150)]
ANSICHT = {"quartiersherz": dict(busch=[(0.0, 1.0, 0.30, 0.13), (0.82, 1.0, 0.26, 0.10)], baum=(0.0, 0.42, 0.20, 0.30)),
           "wasserplatz": dict(busch=[(0.02, 1.0, 0.24, 0.10), (0.95, 0.98, 0.22, 0.12)], baum=(0.0, 0.40, 0.15, 0.24),
                               foto=("stand7/fotos/teltowkanal_kran.jpg", 905, 380, True))}   # Foto der Nutzerin: Zeile Fluchtpunkt, x-Versatz, spiegeln
UFER_Y = 748                                                     # Bildzeile des gegenüberliegenden Ufers im Rohbild (Wasser beginnt hier)


def himmel(w, h):
    y = np.linspace(0, 1, h)[:, None, None]
    oben, unten = np.array([232, 229, 222]), np.array([246, 243, 237])
    return Image.fromarray(np.repeat((oben + (unten - oben) * y), w, axis=1).astype("uint8"))


def tonen(im):
    a = np.asarray(im).astype(float) / 255
    grau = a.mean(axis=2, keepdims=True)
    a = grau + (a - grau) * 0.9                                   # etwas entsättigen
    a = 0.07 + a * 0.93                                            # Schwarz anheben (matt)
    a *= np.array([1.06, 1.0, 0.92])                               # warm wie im Beispiel
    return Image.fromarray((np.clip(a, 0, 1) * 255).astype("uint8"))


def blatt(d, x, y, l, winkel, farbe):
    pts = []
    for t in range(12):
        s = t / 11
        b = math.sin(math.pi * s) * l * 0.32
        for sg in (1, -1) if t == 0 else (1,):
            pass
        pts.append((s * l, b))
    pts += [(s * l, -math.sin(math.pi * s) * l * 0.32) for s in np.linspace(1, 0, 12)]
    c, si = math.cos(winkel), math.sin(winkel)
    d.polygon([(x + px * c - py * si, y + px * si + py * c) for px, py in pts], fill=farbe)


def blattwerk(lage, cx, cy, rx, ry, n, seed, blattgroesse):
    rnd = random.Random(seed)
    d = ImageDraw.Draw(lage)
    for i in range(n):
        a, r = rnd.uniform(0, 2 * math.pi), math.sqrt(rnd.random())
        x, y = cx + math.cos(a) * r * rx, cy + math.sin(a) * r * ry
        f = rnd.choice(GRUEN) + (rnd.randint(200, 245),)
        blatt(d, x, y, rnd.uniform(0.6, 1.3) * blattgroesse, rnd.uniform(0, 2 * math.pi), f)


def mensch(lage, schatten, x, y, h, rnd):
    d, ds = ImageDraw.Draw(lage), ImageDraw.Draw(schatten)
    oben, unten = rnd.choice(KLEID), rnd.choice(KLEID)
    haut = rnd.choice([(222, 196, 176), (190, 150, 124), (150, 112, 92)])
    ds.ellipse([x - 0.22 * h, y - 0.03 * h, x + 0.3 * h, y + 0.03 * h], fill=(0, 0, 0, 60))
    schritt = rnd.uniform(-0.06, 0.06) * h
    for dx in (-0.045, 0.045):
        bx = x + dx * h
        d.polygon([(bx - 0.035 * h, y - 0.48 * h), (bx + 0.035 * h, y - 0.48 * h), (bx + 0.03 * h + schritt * (1 if dx > 0 else -1), y),
                   (bx - 0.03 * h + schritt * (1 if dx > 0 else -1), y)], fill=unten + (255,))
    d.polygon([(x - 0.13 * h, y - 0.84 * h), (x + 0.13 * h, y - 0.84 * h), (x + 0.11 * h, y - 0.45 * h), (x - 0.11 * h, y - 0.45 * h)], fill=oben + (255,))
    d.rectangle([x - 0.03 * h, y - 0.89 * h, x + 0.03 * h, y - 0.83 * h], fill=haut + (255,))
    d.ellipse([x - 0.065 * h, y - 1.0 * h, x + 0.065 * h, y - 0.87 * h], fill=haut + (255,))
    if rnd.random() < 0.35:                                        # Tasche
        d.rectangle([x + 0.11 * h, y - 0.62 * h, x + 0.2 * h, y - 0.5 * h], fill=rnd.choice(KLEID) + (255,))


def foto_hinten(pfad, zeile, dx, spiegeln, w, h, ufer):
    """Foto als Hintergrund über dem gegenüberliegenden Ufer, entsättigt und warm wie die Collage (Kran rechts: gespiegelt)."""
    f = Image.open(os.path.join(HIER, pfad)).convert("RGB")
    if spiegeln:
        f = f.transpose(Image.FLIP_LEFT_RIGHT)
    a = np.asarray(f).astype(float) / 255
    grau = a.mean(axis=2, keepdims=True)
    a = grau + (a - grau) * 0.55
    a = a * 0.8 + np.array([0.93, 0.9, 0.84]) * 0.2
    f = Image.fromarray((np.clip(a, 0, 1) * 255).astype("uint8"))
    bild = Image.new("RGB", (w, h), (236, 232, 225))
    bild.paste(f, (-dx, ufer - zeile))
    return bild.convert("RGBA")


def struktur(im, seed):
    """Rubbelige Oberflächen: Flecken in drei Größen + feine Fasern, wie gescanntes Papier und Beton."""
    rnd = np.random.default_rng(seed)
    w, h = im.size
    m = np.zeros((h, w))
    for teil, staerke in ((40, 0.025), (12, 0.03), (3, 0.035)):
        n = Image.fromarray((rnd.random((h // teil + 1, w // teil + 1)) * 255).astype("uint8")).resize((w, h), Image.BICUBIC)
        m += (np.asarray(n).astype(float) / 255 - 0.5) * 2 * staerke
    fasern = Image.new("L", (w, h), 0)
    d = ImageDraw.Draw(fasern)
    r = random.Random(seed)
    for i in range(int(w * h / 900)):
        x, y = r.uniform(0, w), r.uniform(0, h)
        a = r.uniform(0, math.pi)
        l = r.uniform(4, 14)
        d.line([(x, y), (x + math.cos(a) * l, y + math.sin(a) * l)], fill=r.randint(30, 90), width=1)
    m -= np.asarray(fasern.filter(ImageFilter.GaussianBlur(0.6))).astype(float) / 255 * 0.08
    a = np.asarray(im).astype(float) * (1 + m)[..., None]
    return Image.fromarray(np.clip(a, 0, 255).astype("uint8"))


def papier(im, seed):
    rnd = np.random.default_rng(seed)
    w, h = im.size
    grob = Image.fromarray((rnd.random((h // 8, w // 8)) * 255).astype("uint8")).resize((w, h), Image.BICUBIC).filter(ImageFilter.GaussianBlur(6))
    fein = rnd.normal(0, 1, (h, w))
    a = np.asarray(im).astype(float)
    a *= (1 - 0.05 * (np.asarray(grob).astype(float) / 255))[..., None]
    a += fein[..., None] * 4.5
    return Image.fromarray(np.clip(a, 0, 255).astype("uint8"))


def main():
    for name, cfg in ANSICHT.items():
        roh = Image.open(os.path.join(OUT, f"persp_{name}_roh.png")).convert("RGBA")
        w, h = roh.size
        getoent = tonen(roh.convert("RGB")).convert("RGBA")              # nur das Modell tönen, der Himmel bleibt hell
        getoent.putalpha(roh.getchannel("A"))
        if "foto" in cfg:                                              # gegenüberliegendes Ufer + Kran aus dem Foto der Nutzerin
            al = np.asarray(getoent).copy()
            al[:UFER_Y, :, 3] = 0
            getoent = Image.fromarray(al)
            bild = foto_hinten(*cfg["foto"], w, h, UFER_Y)
        else:
            bild = himmel(w, h).convert("RGBA")
        bild.alpha_composite(getoent)
        rnd = random.Random(len(name))
        # Baum am Bildrand (wie im Beispiel links), dahinter die Menschen
        bx, by, brx, bry = cfg["baum"]
        stamm = ImageDraw.Draw(bild)
        tx = bx * w + (0.06 * w if bx < 0.5 else -0.06 * w)
        stamm.line([(tx, h * 0.78), (tx, by * h)], fill=(96, 86, 72), width=max(6, w // 160))
        lage = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        blattwerk(lage, bx * w, by * h, brx * w, bry * h, 2600, 3, w * 0.014)
        bild.alpha_composite(lage)
        # Menschen nach Tiefe (fern zuerst)
        punkte = json.load(open(os.path.join(OUT, f"persp_{name}_punkte.json")))
        schatten, leute = Image.new("RGBA", (w, h), (0, 0, 0, 0)), Image.new("RGBA", (w, h), (0, 0, 0, 0))
        for p in sorted(punkte, key=lambda p: -p["tiefe"]):
            mensch(leute, schatten, p["u"] * w, p["v"] * h, p["h"] * h, rnd)
        bild.alpha_composite(schatten.filter(ImageFilter.GaussianBlur(3)))
        bild.alpha_composite(leute)
        # Büsche im Vordergrund
        lage = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        for j, (x, y, rx, ry) in enumerate(cfg["busch"]):
            blattwerk(lage, x * w, y * h, rx * w, ry * h, 1800, 10 + j, w * 0.02)
        bild.alpha_composite(lage)
        bild = papier(struktur(bild.convert("RGB"), 11), 7)
        ziel = os.path.join(OUT, f"perspektive_{name}.png")
        bild.save(ziel, dpi=(300, 300))
        print(ziel, bild.size, len(punkte), "Menschen")


if __name__ == "__main__":
    main()
