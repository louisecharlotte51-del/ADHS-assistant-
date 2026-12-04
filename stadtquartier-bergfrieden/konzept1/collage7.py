"""
Stand 7 – Rendering im Collage-Look der Referenz (stand7/fotos/referenz_collage_hilltop.jpg) umfärben, Inhalt und Komposition 1:1:
Flächen geglättet (flach, vektorartig), entsättigt und aufgehellt, warmer heller Dunst nach oben, feine Schraffur auf ruhigen
Oberflächen (Fassaden, Pflaster), Personen behalten ihre Details. Keine Punkte, kein Korn.
Aufruf: python3 collage7.py <eingabe> <ausgabe.png>
"""
import sys
import cv2
import numpy as np


def glatt(x, a, b):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def schraffur(h, w, abstand=7, winkel=-35):
    """Feine parallele Linien (wie Ziegel-/Pflaster-Raster in der Referenz), 0..1."""
    ys, xs = np.mgrid[0:h, 0:w].astype(np.float32)
    a = np.radians(winkel)
    d = xs * np.cos(a) + ys * np.sin(a)
    return (np.abs((d % abstand) - abstand / 2) < 0.55).astype(np.float32)


def main(ein, aus):
    src = cv2.imread(ein, cv2.IMREAD_COLOR)
    h, w = src.shape[:2]
    # 1) flach: Kanten erhaltend glätten (Farbflächen statt Fototextur)
    klein = cv2.resize(src, (w // 2, h // 2), interpolation=cv2.INTER_AREA)
    flach = cv2.pyrMeanShiftFiltering(klein, 8, 22)
    flach = cv2.resize(flach, (w, h), interpolation=cv2.INTER_CUBIC)
    flach = cv2.bilateralFilter(flach, 7, 30, 7)
    g = cv2.cvtColor(src, cv2.COLOR_BGR2GRAY).astype(np.float32) / 255
    detail = cv2.GaussianBlur(np.abs(g - cv2.GaussianBlur(g, (0, 0), 2)), (0, 0), 6)
    personen = glatt(detail, 0.035, 0.06)                          # feinteilige Stellen (Menschen, Laub) behalten etwas Foto
    bild = (flach.astype(np.float32) * (1 - 0.35 * personen[..., None]) + src.astype(np.float32) * (0.35 * personen[..., None])) / 255

    # 2) Farbe wie Referenz: entsättigt, Schwarz angehoben, warm, hell
    grau = bild.mean(axis=2, keepdims=True)
    bild = grau + (bild - grau) * 0.62
    bild = 0.16 + bild * 0.8
    bild *= np.array([0.965, 0.995, 1.03], np.float32)            # BGR: leicht warm
    yy = np.linspace(0, 1, h, dtype=np.float32)[:, None, None]
    dunst = np.clip(1.15 - yy * 1.6, 0, 1) * 0.42                   # oben heller, wie der verwaschene Himmel der Referenz
    papier = np.array([0.93, 0.95, 0.965], np.float32)             # BGR warmes Weiß
    bild = bild * (1 - dunst) + papier * dunst

    # 3) Schraffur auf ruhigen, mittelhellen Flächen (Fassaden, Pflaster, Wasser), nicht im Himmel
    ruhig = 1 - glatt(detail, 0.012, 0.03)
    L = cv2.cvtColor((np.clip(bild, 0, 1) * 255).astype(np.uint8), cv2.COLOR_BGR2GRAY).astype(np.float32) / 255
    mitte = glatt(L, 0.3, 0.45) * (1 - glatt(L, 0.74, 0.82))                # helle Flächen (Himmel, Dunst) ohne Linien
    sat = cv2.cvtColor(src, cv2.COLOR_BGR2HSV)[..., 1].astype(np.float32) / 255
    himmel = ((cv2.GaussianBlur(g, (0, 0), 8) > 0.82) & (sat < 0.12)).astype(np.float32)
    maske = cv2.GaussianBlur(ruhig * mitte * (1 - himmel), (0, 0), 3)
    linien = np.maximum(schraffur(h, w, 7, -35) * 0.8, schraffur(h, w, 14, 55) * 0.5)
    bild *= (1 - 0.09 * linien * maske)[..., None]

    # 4) leise Papierstruktur (große Wolken, kein Korn)
    r = np.random.default_rng(3).random((h // 60 + 2, w // 60 + 2)).astype(np.float32)
    wolke = cv2.resize(r, (w, h), interpolation=cv2.INTER_CUBIC)
    bild *= (1 - 0.03 * (wolke - 0.5))[..., None]
    out = (np.clip(bild, 0, 1) * 255).astype(np.uint8)
    assert out.shape == src.shape
    cv2.imwrite(aus, out)
    print(aus, out.shape)


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
