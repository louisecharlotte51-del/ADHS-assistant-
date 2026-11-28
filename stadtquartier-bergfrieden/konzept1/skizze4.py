"""
Stand 4 – Nachbearbeitung der Blender-Renders zu Skizzen: Papiergrund mit Korn, Bleistift-Schraffur in Schattenflächen
(mehr Plastizität), Linien bleiben aus Freestyle. Farben bleiben im Designsystem.
Aufruf: python3 skizze4.py [name ...]   (Standard: luft bahnhofsplatz hauptplatz waldhaeuser; nimmt *_klein.png, wenn kein Vollbild da ist)
"""
import os, sys
import numpy as np
from PIL import Image, ImageFilter

HIER = os.path.dirname(os.path.abspath(__file__))
PAPIER = np.array([254, 254, 253], float)
ANTHRAZIT = np.array([70, 73, 75], float)


def papier(h, w, seed=1):
    """Feines Papierkorn: weich gezeichnetes Rauschen, ±2,5 % Helligkeit."""
    rnd = np.random.default_rng(seed)
    n = Image.fromarray((rnd.random((h, w)) * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(1.2))
    return 1.0 + (np.asarray(n, float) / 255 - 0.5) * 0.05


def schraffur(h, w, abstand, winkel=45):
    """Diagonale Linien (1 px) im Abstand in Pixeln."""
    y, x = np.mgrid[0:h, 0:w]
    t = (x * np.cos(np.radians(winkel)) + y * np.sin(np.radians(winkel))) % abstand
    return (t < 1.1).astype(float)


def skizze(src, ziel):
    im = Image.open(src).convert("RGBA")
    a = np.asarray(im, float)
    alpha = a[..., 3:4] / 255
    rgb = a[..., :3] * alpha + PAPIER * (1 - alpha)              # auf Papier
    h, w = rgb.shape[:2]
    L = (0.299 * rgb[..., 0] + 0.587 * rgb[..., 1] + 0.114 * rgb[..., 2]) / 255
    s = max(w / 1800, 0.3)
    # Schatten: einfache Schraffur ab L < 0,86, Kreuzschraffur ab L < 0,70 (nur in graustufigen Flächen = Wände, Schatten)
    sat = rgb.max(axis=2) - rgb.min(axis=2)
    grau = (sat < 18).astype(float)
    m1 = np.clip((0.86 - L) / 0.12, 0, 1) * grau
    m2 = np.clip((0.70 - L) / 0.12, 0, 1) * grau
    lin = np.maximum(schraffur(h, w, 7 * s, 45) * m1, schraffur(h, w, 9 * s, -45) * m2)
    rgb = rgb * (1 - 0.28 * lin[..., None]) + ANTHRAZIT * 0.28 * lin[..., None]
    # Flächen leicht aufhellen (Aquarell-Lasur statt Vollton) und Papierkorn
    rgb = rgb * 0.9 + PAPIER * 0.1
    rgb = np.clip(rgb * papier(h, w)[..., None], 0, 255)
    Image.fromarray(rgb.astype(np.uint8)).save(ziel, quality=90)
    return ziel


if __name__ == "__main__":
    namen = sys.argv[1:] or ["luft", "bahnhofsplatz", "hauptplatz", "waldhaeuser"]
    os.makedirs(os.path.join(HIER, "out4", "web"), exist_ok=True)
    for n in namen:
        src = next((p for p in (os.path.join(HIER, "3d", f"k4_{n}{x}.png") for x in ("", "_klein")) if os.path.exists(p)), None)
        if src:
            print(skizze(src, os.path.join(HIER, "out4", "web", f"k4_{n}.jpg")))
