# Stand 5 – Prüfung und Vorschläge zu deinem Vectorworks-Plan (30.11.2026)

**Erst ansehen:** `out5/vorschlagsplan.png` (dein Plan + eine Ebene mit Vorschlägen; dein Entwurf ist unverändert).

Grundlage: deine 8 Screenshots (`stand5/screens/`). Die Screenshots sind auf meine Plan-DXF eingepasst (die bekannten Bestandsgebäude decken sich, ca. 0,3–0,7 m pro Pixel).
**Update 30.11. nachmittags:** Geschosse jetzt mit deinen roten Zahlen (IMG_7978): 1.4 Süd 5 und 6 G, Waldhäuser 3 und 4 G.
Sonst: Q1 6 G, Q2 5 G, Q3 3 G (große Häuser 4 G), Q4 4 G, Anbauten 2 G (`stand5/geschosse.json`).
Q1 als Gewerbehof: EG volle Tiefe (gemessen 15–19 m) = Gewerbe, Obergeschosse 3 m schmaler = Wohnen (Pikto T1).
Die umrandeten Quadrate im Wald (aus meiner alten DXF) zählen jetzt als Waldhäuser mit.

## 1 Prüfung deiner Bebauung (nichts geändert)

| Thema | Ergebnis | Bewertung |
|---|---|---|
| Kaltluftschneise Komturstraße + Ader | 29–37 m frei zwischen 2.2 und 4.2 | ✓ passt |
| Q1 Gewerbehöfe | 16 Häuser, 5/6 G, GRZ 0,41, GFZ 2,03, ca. 15.900 m² Gewerbe im EG, ca. 710 WE | ✓ |
| Q2 Park | 6 Häuser, 5 G, GFZ 1,83, ca. 270 WE | ✓ |
| Q3 Wald | 18 Häuser, 3/4 G, GFZ 1,14, ca. 220 WE | ✓ locker |
| Q4 Gartenstadt | 15 Häuser, 4 G, GFZ 1,93, ca. 380 WE | ✓ (bezogen auf die Stand-4-Felder) |
| Summe Q1–Q4 | ca. 1.570 WE + 15.900 m² Gewerbe | ohne Bahnhof A und Q5 |
| Abstandsflächen 0,4 H (BauO Bln §6) | 35 Stellen knapper als 0,4 H + 0,4 H | ⚠ prüfen |

Die deutlichsten Stellen:
1. **1.1, 1.2, 1.4, 1.5** Block-Ecken 5,7–8,3 m, nötig 15,8 m (6 G) → Ecke schließen oder weiter öffnen. Der Rücksprung oben hilft auf der Hofseite.
2. **3.1** 12 Stellen zwischen den kleinen Waldhäusern (3 G brauchen 8,3 m) → paarweise koppeln oder Gruppen lockern.
3. **4.2** 5,0 m und **4.1** 6,4 m → die zwei kleinen Häuser in 4.2 zu einer Zeile verbinden.

Hinweis: Gemessen wird der kürzeste Abstand. An offenen Ecken stehen die Wände oft nicht gegenüber – dann ist es weniger schlimm.

## 1a Typologien am Quartiersplatz: vom Gewerbe zum Wald (Plan `out5/typologie_q2.png`, Piktos M)
Die Körnung wird von Feld zu Feld feiner: Q1 Gewerbehof (6 G, 16–18 m) → 2.2 Sockel + Köpfe → 2.1 Werkstatt-Kamm → Q3 Waldhäuser (3–4 G).
- **2.2 Sockel + Köpfe:** eingeschossiger Sockel über das ganze Feld (Markthalle, Saal), Dachgarten nach Süden mit Sitzstufen zum Platz;
  darauf drei Köpfe 13 × 24 m, zur Komturstraße hin höher: 4 · 5 · 6 G.
- **2.1 Werkstatt-Kamm (Variante A):** drei T-Häuser. Kopf im Norden 6 G (Q1-Maß), Stiel nach Süden 5 → 4 G, im EG Werkstätten/Ateliers
  (kleines Gewerbe als Fortsetzung von Q1), am Ende ein Punkthaus 3 G (Wald-Maß). Zwischen den Stielen 25 m öffentliche Gartengassen.
  Kita im Ost-Stiel, Kiosk (braunes Objekt) bleibt.
- **Alternativen für 2.1:** B Hofgruppen (vier kleine Häuser um einen Garten, der Q1-Hof in klein) · C Tischhäuser (Häuser auf Stützen,
  Park und Regenmulden laufen darunter durch).

| Variante | Baukörper | BGF | Werkstatt, Markt, Kita | WE | Abstände knapp |
|---|---|---|---|---|---|
| A Sockel + Köpfe / Werkstatt-Kamm | 14 | 21.555 m² | 5.104 m² | ca. 187 | keine |
| B Sockel + Köpfe / Hofgruppen | 13 | 13.905 m² | 2.397 m² | ca. 131 | keine |
| C Sockel + Köpfe / Tischhäuser | 9 | 15.045 m² | 2.397 m² | ca. 144 | keine |
| heute (dein Plan) | 6 | 23.676 m² | 0 | ca. 269 | – |

Regeln: Stiele Nord–Süd (Kaltluft frei, Ost-/Westsonne in den Gärten), 0,4 H überall eingehalten, Köpfe auf der Feldkante zum Platz (B1), Gassen öffentlich (B2, Z1).
Skript: `stand5_typologie.py`.

## 1b Treffpunkt am Quartiersplatz: Nutzungen für 2.1 und 2.2 (Plan `out5/nutzung_q2.png`, Piktos N)
Unten öffentlich, oben Wohnen. Ein Angebot zum Auswählen:
- **N1 Markthaus (2.2 Ost, an der Komturstraße):** EG Markthalle, Bäckerei, Café mit Terrasse in der Sonne; 1.–2. OG Ärzte, Apotheke, Physio.
- **N2 Quartiershaus (2.2 West):** EG Nachbarschaftscafé, Saal, Mietküche; 1. OG Repair-Café, Werkstätten, Coworking.
- **N3 Lernhaus (2.1 Nord):** EG + 1. OG Stadtteilbibliothek, Musikschule, Lernräume; darüber Wohnen für Azubis/Studierende.
- **N4 Kita im Park (2.1 Mitte, zwei Häuser):** Kita + Familienzentrum, Gärten im geschützten Feld.
- **N5 Generationenhaus (2.1 West):** EG Pflege-WG und Tagespflege; darüber Ältere und Familien.
- **N6 Kiosk am Teich (dein braunes Objekt):** Kiosk, Terrasse, öffentliches WC.

## 2 Regenwasser: braucht es kleinere Becken? → Ja, 4 Stellen

Überschlag: 30 mm Starkregen (Annahme, ~1 h), Gründach Abflussbeiwert 0,5, Wege 0,6; Teiche speichern 0,5 m über Dauerwasser.

| Quartier | Bedarf | vorhanden (Teiche) | Saldo | Vorschlag |
|---|---|---|---|---|
| A Bahnhof | 236 m³ | 0 | −236 | Wasserplatz 600 m² (Nr. 2) |
| Q1 Blöcke | 440 m³ | 501 m² → 251 m³ | −190 | 4 Hof-Regengärten je 250–330 m² (Nr. 7) |
| Q2 Park | 116 m³ | 817 m² → 408 m³ | **+292** | nimmt Überlauf aus Q1 auf (Rinne nach Süden) |
| Q3 Wald | 96 m³ | 0 | −96 | Waldtümpel 200 m² (Nr. 8) |
| Q4 Gärten | 175 m³ | 144 m² → 72 m³ | −103 | Gartenteich auf 300 m² + 2 Regengärten (Nr. 9) |
| Q5 Becken | – | 1.784 m² → ca. 900 m³ | Puffer | letzter Speicher vor dem Kanal (Nr. 10) |

Faustregeln dahinter: Regengarten 5–7 % der befestigten Fläche, Mulde 3–5 %. Für die Abgabe reicht dieser Überschlag; echte Bemessung später mit KOSTRA-DWD-Regendaten.

## 3 Vorschläge (Nummern wie im Plan)

1. **Bahnhofsplatz bekommt einen Rahmen:** West Mobilitätshaus 5 G (Radstation, Läden, Paketstation) + Hochpunkt 12 G. Ost Kopfbau 4 G unter dem Blattdach. Mitte bleibt frei, dort landet der Stiel der Station.
2. **Wasserplatz am Bahnhof (A.2):** abgesenkter Platz ca. 600 m², trocken Sport und Spiel, nach Regen 0,5 m Wasser. Hier beginnt die Ader.
3. **Werkhof + Quartiersgarage (Nordost, rosa):** Garage 4 G (ca. 450 Stellplätze, PV + Gründach), Werkhof im EG, Lärmschutz zur A100.
4. **Sport- und Regenpark (Ost, rosa):** Großspielfeld 0,8 m tiefer = Notflutfläche bei Jahrhundertregen. Die Fläche reicht genau für das Feld; Halle/Kita ins EG von 4.1.
5. **Waldlichtung (rosa im Stadtwald):** Regendach-Pavillon als Gastgeber, Waldkita, Tümpel. Wald bleibt Wald.
6. **Quartiersplatz Q2:** harter Platz ca. 80 × 45 m südlich von 2.2 (dort ist im Frühling und Herbst Sonne, Schatten von 2.2 reicht ca. 22 m), Gastro im EG an der Südkante, Regendach in der Mitte. Kleiner Teich = Quelle, großer Teich = Rückhalt mit Sitzstufen, Überlauf über die Erholungsachse in die Ader.
7. **Hof-Regengärten Q1:** siehe Tabelle.
8. **Waldtümpel Q3:** in deiner Lichtung in 3.2.
9. **Gartenteich + Regengärten Q4:** Wasser gießt die Gärten (Zisterne an der Gartenküche).
10. **Fingerbecken 5.2:** vier Arme (Klären mit Schilf, Baden gefiltert, Sitzstufen, Boote), ringsum Steg. Zum Kanal nur Überlauf mit Wehr – der Teltowkanal ist Bundeswasserstraße.
11. **Idee 5.1:** drei schmale Terrassenhäuser Nord–Süd, zum Wasser 6 → 4 G, EG Café/Bootswerkstatt. Nur Idee.

## 4 Konzept „Herzkreislauf“ (Piktos K)
Herz = Quartiersplatz · Lunge = Feld + Bahnhof · Arterien = Wege · Kapillaren = Retentionswege · Venen + Niere = Teiche und Ader zum Kanal · Organe = Quartiere mit Aufgabe (Ankommen, Arbeiten, Treffen, Ernten, Atmen, Baden).

## Dateien
- `out5/vorschlagsplan.svg` / `.png` – Ebenen „Plan_Nutzerin“, „Pruefung“, „Vorschlaege“, „Legende“ (in Illustrator getrennt bearbeitbar)
- `out5/pikto/pikto_K_kreislauf.svg`, `pikto_W_wasser.svg`, `pikto_S_sonderflaechen.svg` + Einzelkacheln für Illustrator in `out5/pikto_ai/K|W|S/`
- `out5/nutzung_q2.svg` / `.png` – Nutzungsplan 2.1/2.2 · Piktos `pikto_N_treffpunkt.svg`, Einzelkachel `pikto_ai/T/T1_Gewerbehof_Q1.svg`
- Skripte: `stand5_einlesen.py` → `stand5_pruefung.py` → `stand5_vorschlag.py` → `stand5_nutzung.py` → `stand5_typologie.py` → `piktos5.py` → `stand5_seite.py`

## Offen (an dich)
1. Q1: Stimmen 6 Geschosse für alle Blöcke außer 1.4 Süd?
2. Typologie für 2.1: A, B oder C? Und welche Nutzungen von N1–N6?
3. Export aus Vectorworks als DXF/DWG → dann zeichne ich alles exakt in deine Geometrie statt auf Screenshots.

## 5 Bahnhofsplatz und Feld 5.1 (01.12., `stand5_orte.py`)
Blätter: `out5/vorschlag_bahnhof.png/.svg`, `out5/vorschlag_51.png/.svg` (auf deinen Screenshots, Vorschlag als eigene Ebene).
- **Bahnhofsplatz „vom Lotus in die Stadt“:** Platz mit lockerem Baumdach öffnet sich vom Lotus-Stiel wie ein Trichter.
  Dein beiges A.1-Band wird Einkaufsgasse bis zur Komturstraße. Rahmen: Markthalle + Mobilitätshaus 4 G an der Straße (Nahversorger,
  Radstation) mit Hochpunkt 12 G an der Westspitze; Bahnhofspassage 4 G an der A100 (Läden unter Arkade, Lärmschutz); Torhaus 10 G
  am Eingang der Komturstraße. Erhöhte Querung (Tempo 20) in die Einkaufsstraße, zweite Querung in den Bahnhofsgarten A.2,
  Weg weiter in die grüne Mitte von Q1. BGF ca. 12.100 m².
- **Feld 5.1 „Wassergarten mit Terrassenhäusern“:** drei Häuser Nord–Süd, zum Kanal 5 → 4 → 3 G (Kaltluft frei, Dachterrassen),
  zwei offene Wasserrinnen als Verlängerung der Becken-Arme, Rinne von deinem Teich an der Ader, Durchlass unter der Straße
  zum Becken, Uferplatz mit Cafés, Läden zur Ader im westlichen Haus. BGF ca. 6.500 m².
