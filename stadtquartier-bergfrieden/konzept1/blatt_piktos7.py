"""
Stand 7 – alle 36 Piktos (K, V, R, O, W, N) auf einem Blatt 130 × 90 cm quer + A3. Nutzt blatt_piktos6, nur Quelle, Reihen und Kachelgröße anders.
Ausgabe: out7/blatt_piktos_130x90.svg/.pdf/.png und out7/blatt_piktos_A3.*   Aufruf: python3 blatt_piktos7.py   (nach piktos7.py)
"""
import os
import blatt_piktos6 as B

B.AI = os.path.join(B.HIER, "out7", "pikto_ai")
B.ZIEL = os.path.join(B.HIER, "out7", "blatt_piktos_130x90.svg")
B.KH = 124                                   # 6 Reihen: (900 − 98 − 40) / 6 = 127 mm je Reihe
B.KB = round(B.KH * 300 / 356)               # Seitenverhältnis der Kachel (viewBox 300 × 356)
B.LUECKE = (B.W - 2 * B.RAND - B.SPALTE - 6 * B.KB) // 5   # Kacheln über die ganze Blattbreite verteilen
B.REIHEN = [("K", "Herzkreislauf", "Herz, Aorta, Adern, Kapillaren, Venen, Niere"),
            ("V", "Erschließung", "Bewegungsader, Gegenverkehr, Einbiegen"),
            ("R", "Regeln", "Bautiefen, Einrückung, Geschosse"),
            ("O", "Öffentlichkeit", "Nur die Gärten sind halböffentlich"),
            ("W", "Wasser", "Becken, Wasserwege, Starkregen"),
            ("N", "Besondere Orte", "Wo das Quartier sich trifft")]
B.UNTER = "Stand 7 · auf dem Plan „Grüne Adern“ 1:1000 · Kreislauf, Erschließung, Regeln, Öffentlichkeit, Wasser, Orte"

if __name__ == "__main__":
    B.main()
