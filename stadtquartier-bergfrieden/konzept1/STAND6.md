# Stand 6 – überarbeiteter Plan „Grüne Adern CAD“ (01.12.2026)

**Ansehen:** `out6/index.html` (veröffentlicht, Link im PROJEKTSTAND) · 3D: `out6/konzept1_stand6.3dm`, `out6/konzept1_stand6.blend`, Luftbild `out6/konzept1_stand6_luft.png`

Grundlage: `stand6/pdf/Gruene_Adern_CAD.pdf` (Vectorworks, Vektor, 1:2000). Eingepasst über den Bestand (ECC 0,78), Abweichung < 2 m.

## Ablauf
`stand6_einlesen.py` → `stand6_pruefung.py` → `stand6_modell.py` →
`python3 ../konzept2/blender_hoefe.py --szene out6/szene6.json --ziel out6/konzept1_stand6 --mitte 40,150 --breite 1000 --render` →
`piktos6.py` → `stand6_seite.py`

## Kennwerte (Geschosse aus Stand 5 übernommen)
| Quartier | Häuser | Geschosse | GFZ* | BGF | Wohnungen |
|---|---|---|---|---|---|
| A Bahnhof | 7 | 3/5 G | 0,97 | 13.103 m² | ca. 150 |
| Nordost an der A100 | 3 | 2/5 G | 0,73 | 2.741 m² | ca. 30 |
| Q1 Höfe (Gewerbe) | 17 | 6 G | 1,28 | 86.687 m² | ca. 790 |
| Q2 Park | 8 | 5 G | 0,91 | 23.059 m² | ca. 260 |
| Q3 Stadtwald | 18 | 3/4 G | 0,78 | 21.230 m² | ca. 240 |
| Q4 Gartenstadt | 18 | 2/4 G | 0,87 | 32.418 m² | ca. 370 |
| Q5 Wassergarten 5,1 | 3 | 4 G | 0,81 | 5.339 m² | ca. 60 |

*GFZ auf Hülle der Häuser + 15 m (PDF hat keine Feldgrenzen). Q1: EG 5 m Gewerbe (ca. 16,909 m²), Obergeschosse 3 m vom Hof zurück.

## Prüfung
- Kaltluft an der Ader: 29–37 m frei ✓
- 39 Stellen knapper als 0,4 H + 0,4 H: Q1 Hofecken, Q3 kleine Waldhäuser, einzelne Anbauten Q4.
- Regen: Teiche halten ca. 983 m³ von 1615 m³; Rest über Ader ins Fingerbecken (1841 m²) oder Mulden in Q2/Q4.

## Konzept-Piktos (aus deiner Geometrie, `out6/pikto/`, Einzelkacheln `out6/pikto_ai/`)
- **K Herzkreislauf:** Herz = Mitte am Spielplatz (Wasserkette, Erholungsachse, Ader) · Lunge = Feld + Kreisel · Arterien = Ader, Achse, Wege ·
  Kapillaren = Hofgärten und Mulden · Venen/Niere = Wasserkette → Ader → Fingerbecken · Organe = Ankommen, Arbeiten, Treffen, Atmen, Ernten, Baden
- **W Wasser:** trocken / Starkregen auf deinem Plan, Kaskade, Retentionsweg, Hofteich (echter Q1-Hof), Fingerbecken
- **S Besondere Orte:** Kreisel, Mitte am Spielplatz, Sportpark, Lichtungen im Stadtwald, Gemeinschaftsgärten, Wassergarten am Becken
- **M Vom Gewerbe zum Wald:** Axonometrien deiner Häuser: Q1 Hof, Q2 Park, Q4 Gartenstadt, Q3 Waldhäuser, Q5 Wassergarten, Bahnhof

## Offen
1. Geschosse bestätigen (Q1 6, Q2 5, Q3 3–4, Q4 4, 5.1 4, Bahnhof 5).
2. Drei Häuser Nordost an der A100: Werkhof/Garage oder Wohnen?
3. DXF-Export aus Vectorworks wäre genauer als das PDF.
