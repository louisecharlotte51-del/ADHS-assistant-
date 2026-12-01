# Konzept II „Höfe“ – 3D-Modell (01.12.2026)

**Dateien:** `out/konzept2_hoefe.3dm` (Rhino, Meter) · `out/konzept2_hoefe.blend` (Blender) · `out/konzept2_luft.png` (Luftbild)

Grundlage: Lagepläne der Nutzerin `pdf/Suedring1_hoefe.pdf` (Höfe), `pdf/Suedring2_verkehr.pdf` (Verkehr, Quartiersgaragen),
Regeln `pdf/Suedring3_regeln.pdf`. Gleicher Standort und gleiche lokalen Koordinaten wie Konzept I (Nullpunkt 391250 / 5813550, EPSG:25833).

## Ablauf
1. `python3 einlesen_pdf.py` – liest die ArchiCAD-Vektoren (Häuser = schwarz umrandet + weiß, Höfe = Farben, EG-Aktivität = rote
   Zickzacklinien, Quartiersgaragen = braun) und passt den Plan über den Bestand ein (Maßstab ≈ 1:2000, Abweichung < 2 m).
2. `python3 modell_hoefe.py` – Höhen nach Regelwerk, Szene + 3DM.
3. `python3 blender_hoefe.py --render` – Blender-Datei + Luftbild.

## Regeln im Modell (Annahmen, in `modell_hoefe.py` → `REGEL` änderbar)
| Hoftyp (Farbe im Plan) | Geschosse | EG |
|---|---|---|
| Gewerbehof (gelb) | 6 | 5,0 m hoch, Obergeschosse 3 m zurück vom Hof („tiefere EG-Geschosse“) |
| Werkhof (orange) | 5 | 5,0 m, Rücksprung 3 m |
| Naturhof (grün, geschlossen) | 5 | 4,2 m |
| Tempelhof (Sonderbau, halböffentlicher Platz) | 5 | 4,2 m |
| Nachbarschaftshof (blau, offen) | 4 | 4,2 m |
| Gartenhof (hellgrün) | 4 | 4,2 m |
| Häuser an Plätzen / ohne Hof | 5 | 4,2 m |

- EG-Aktivität (rot im Plan) ist im EG eigener Körper (Ebene `EG_Aktivitaet`, rosa).
- Quartiersgaragen in Neubaublöcken: Parkdeck 2 G (6 m) im Hof mit Gründach; auf Bestandsgrundstücken nur als Fläche.
- Bahnhof über den Gleisen: Halle 8 m.

## Kennwerte (Modell)
BGF ca. 244.500 m² · 184 Baukörper · Naturhöfe 96.100 m², Gewerbehöfe 54.500 m², Nachbarschaftshöfe 34.600 m², Gartenhöfe 21.200 m²,
Tempelhof 14.300 m², Werkhof 12.200 m², an Plätzen 8.700 m².

## Korrekturen 01.12.
- Grundrisse aus den weißen Füllflächen statt aus den schwarzen Umrissen (die Umrisse überlappen sich im PDF → vorher offene,
  schiefe Teilflächen). Hofflächen reichen im PDF unter die Häuser → werden jetzt abgezogen, bevor der 3-m-Rücksprung entsteht.
- Blender: Materialien haben jetzt auch eine Viewport-Farbe. In Blender: Viewport Shading „Solid“ → Dropdown rechts oben → Color: **Material**.

## 3DM-Ebenen
`EG_<Hoftyp>`, `OG_<Hoftyp>`, `EG_Aktivitaet`, `Quartiersgarage`, `Station`, `Kontext_Bestand` (Volumen) · `Hof_<Typ>`,
`Boden_<Farbe>`, `Quartiersgarage_Flaeche` (Netze) · `Baeume` (Stamm + Kronenkreis). DWG: in Rhino „Speichern unter → DWG“.
