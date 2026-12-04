# Projektstand Gartenquartier Bergfrieden (Übergabe für neue Sitzungen)

Stand: 30.11.2026 · Branch `claude/stoic-fermat-pe2j98` · Sprache: Deutsch, ADHS-Format (kurz, nummeriert, erster Satz = nächste Aktion)

## Aufgabe
Entwurfsstudie neues Stadtquartier auf der Kleingartenkolonie Bergfrieden (Berlin-Tempelhof, südl. Tempelhofer Feld) bis zum Teltowkanal.
Grundlage ist das Handblatt der Entwerferin (Skizze bleibt das Gerüst):
- **Bewegungsader** Komturstraße (Auto/Rad/Fuß, Tempo 30, Straßenbegleitgrün), neuer S-Bahn-Halt Komturstraße im Norden
- **Wasserader** Tempelhofer Feld → Teltowkanal, Äste und Schwammflächen zwischen den Baufeldern
- **Erholungsader** Ost-West (Biodiversität, Ruhe, Parks verbinden)
- **Trichter** öffentlich → privat, **Quartiershauptplatz** am Kanal (Grün, Gastro, Retention, Gewerbe)
- 13 polygonale Baufelder (9,1 ha), Phasen P0 2027–29 … P4 2038–42 von der S-Bahn zum Kanal
- Kleingärten: KEP 2030 Kategorie 1 (dauerhaft gesichert) → FNP-Änderung + Ersatzland nötig

## Ergebnisse (alle in `gartenquartier/`)
| Stand | Inhalt | Seite |
|---|---|---|
| V1–V5 | 5 Bebauungsvarianten, Regeln, Phasen, Blender | https://claude.ai/artifact/7XSSdVs4tovei1V22WfnYk |
| V6–V8 | 3 Varianten ohne Höfe, Nutzungskonzept, Phase 1 im Detail | https://claude.ai/artifact/GSak6PnuiRjjSXa6nLtkD7 |
| Fünf Quartiere | Neuer Plan (A, Q1–5, Stadtwald): Typologien je Quartier, Achsenschnitte, Wasserkette, Q4-Themen, DXF für Vectorworks (`fuenf_quartiere/`) | https://claude.ai/artifact/HzCV9feEQuiFhYSDUQ6FZs |
| Konzept I | Euer 5-Quartiere-Plan georeferenziert (±3 m), 18 Baufelder; Varianten A „Kante und Garten“ / B „Nachbarschaften“, S-Bahn (A100-Deckel, Stationsbrücke, 2 Landschaftsbrücken), Regelwerk Erschließung + Öffentlichkeit, Schnitte 1:500, Piktogramme, 6 Perspektiven + Nano-Banana-Prompts (`konzept1/`) | https://claude.ai/artifact/WG3U9dYhMNK6wmKjbAqG6e |
| S1–S6 | 6 Schwarzpläne (Typologie-Mix), Höhenpläne, Schnitte A–D, 3D-Modell, Luftbilder, Schnittperspektiven, 5 Situationsskizzen | https://claude.ai/artifact/QEXWAqikMT72k4kAQZ23eb |

Dateien zum Weitergeben: `schwarzplaene_S1-S6.pdf`, `situationen_renderings.pdf`, `bergfrieden_3d_FBX.zip`, `bergfrieden_3d_OBJ.zip`, `3d/bergfrieden_typologien_S1-S6.blend`.

## Konzept I (`konzept1/`, Stand 28.11.)
Reihenfolge: `georef.py` → `digitalisieren.py` → `felder.py` → `bebauung.py` → `geruest.py` → `plaene.py` → `blaetter.py` → `dxf_export.py` → `szene_k1.py` → `blender -b --python blender_k1.py -- --render | --export`.
Kanten je Baufeld stehen von Hand in `SPEC` (bebauung.py): k = immer geschlossen, s = Seitenachse (A geschlossen, B Kopfbauten), o = offen.
Ergebnisse in `konzept1/out/`: Pläne maßstäblich als PDF, DXF (lokaler Nullpunkt 391250 / 5813550), FBX/OBJ-Zip, .blend, Seite `index.html`.
Kennwerte A: ca. 1.150 WE, GFZ 1,51 netto / 0,62 brutto, Feuerwehr 109/109. B: ca. 1.100 WE.
Offen: Variante wählen; DXF der Baufelder aus Vectorworks; A100-Deckel bestätigen; Hallen im Stadtwald (8.400 m²) entfallen?; Literatur-Ordner fehlt; Konzept II „Höfe“ folgt.

## Konzept I, Stand 2 (28.11. abends) – aktueller Stand
Feedback der Nutzerin: zu wenig Bebauung, Typologien zu ähnlich, Bahnhof 90° drehen + spektakulärer, Kanal mit Steg, Designsystem nutzen.
Reihenfolge: `bebauung2.py` (Regelwerk R1–R6, Typologie je Quartier) → `ufer.py` → `plaene2.py` (Designsystem) → `K=2 python3 szene_k1.py` →
`blender -b --python blender_k1.py -- --render --k2` / `--export --k2` → `K=2 python3 dxf_export.py`. Ergebnisse in `konzept1/out2/`. Seite: https://claude.ai/artifact/HhQmM6PExudPfZ1krNhhY6
Kennwerte: GFZ 2,22 netto / 0,91 brutto, ca. 1.810 WE. Typologien: A Sockel+Scheibe+Turm, Q1 Werkblock, Q2 Platzrand+Winkel,
Q3 Zeilenhof (Kopfbau, Stadthäuser, Punkthäuser am Wald), Q4 Gartenhof offen nach Süden, Q5 Kamm zum Wasser.
Bahnhof: Blattdach 190 × 60 m längs der Gleise. Ufer: Badebucht 70 × 20 m mit Badeschiff 32,5 × 8,2 m hinter der Uferlinie.
Designsystem: https://claude.ai/artifact/SV9KP2gEM8xT9AKPRm693y · Drive: „Südring: Konzepte für Hannover“ (Hof-Regelwerk), „Literaturzusammenfassung“.
Hinweis: Ecovillage Hannover wurde nie gebaut (Insolvenz 2024); Oberbillwerder Hamburg ist das bessere Vorbild.

## Konzept I, Stand 3 (28.11. nachts) – aktueller Stand
Feedback der Nutzerin: Quartiere deutlicher unterscheiden (Typologie folgt Funktion, Morph Werk → Park → Wald), Wald nach Q3 und über die
Komturstraße, Bahnhofsplatz nach Osten + umrahmt, Westachse bis Germaniastraße, Q2-Mitte füllen, keine Finger am Kanal, alle Blätter QUER,
Piktos statt Tabellen, diagrammatische statt „kindlicher“ Perspektiven.
Reihenfolge (in `konzept1/`): `felder3.py` (Felder 2.5 + 1.5 neu, Plätze, Wald, Wasserader) → `bebauung3.py` → `loop3.py` (Loop als Weg
um alle Häuser) → `plaene3.py` → `piktos3.py` (A, B, D) + `piktos3c.py` (C Typologien-Axo, E Dichte/Höhe/Material) → `schnitte3.py` →
`szene_k3.py` → `blender -b --python blender_k1.py -- --k3 --render` / `--k3 --export` → `K=3 python3 dxf_export.py` → `layout3.py`.
Ergebnisse in `konzept1/out3/` (Blatt 1 quer 130 × 90, Blatt 2 quer 130 × 70, PDF, DXF, 3D-Zip, Seite `index.html`). Seite: https://claude.ai/artifact/1ZrdXmPtHqaxK1Cxvs9aHK
Kennwerte: GFZ 1,98 netto, ca. 1.625 WE, ca. 3.100 EW, Loop 2,4 km. Typologien: A Platzrahmen + Turm XIV, Q1 Werkhallen + Dachriegel,
Q2 Villen im Park, Q3 Waldhäuser, Q4 Windradhöfe, Q5 Terrassen parallel zum Kanal.

## Konzept I, Stand 4 (28.11. nachts) – aktueller Stand
Feedback: Höfe raus (kommen in Konzept II), Grünraum-Qualität je Quartier, Regelwerk sichtbar in Baufeld/Zwischenraum/Freiraum/Erschließung,
Entstehungs-Pikto, Schnitt B–B neu, Station überarbeiten, Perspektiven skizzenhafter, 3D als DWG/3DM/Blend, Piktos für Illustrator.
Neu: Q4 Gartenzeilen (Parzellen), Schule auf der Halle (1.1), Lotusblatt-Station mit Stiel (`station.py` ADERN/STIEL), `piktos4.py`
(A, B Regelwerk, C, D Grünräume, E, F Entstehung + Illustrator-Kacheln in `out4/pikto_ai/`), `export_3dm.py` (Rhino), `skizze4.py`
(Schraffur/Papier), Blender `--k3 --skizze`. Ergebnisse in `konzept1/out4/`. Seite: https://claude.ai/artifact/ViZQaTssa8by6ohCvEHArL
DWG: nicht direkt erzeugbar (LibreDWG-Build blockiert) – 3DM/DXF in Rhino/AutoCAD/Vectorworks als DWG speichern.
Weitere Dateien Stand 4: `export_dxf3d.py` (DXF 2D + 3D-Mesh), `export_plan_dxf.py` (DXF mit Füllungen wie Lageplan),
`werkzeuge/svg_pdf.js` (SVG-Blatt → maßstäbliches PDF: `node werkzeuge/svg_pdf.js out4 out4/blatt1_quer_130x90.svg`),
`werkzeuge/shot2.js` (SVG → PNG-Vorschau).

## Letzter Stand (30.11.) – hier weitermachen
- `konzept1/CHECKLISTE_baufelder_typologien.md`: 45 Prüfpunkte (gestalterisch/logisch/rechtlich) aus der Drive-„Literaturzusammenfassung“
  (Ordner Südring-Tempelhof Next → Literatur), je Punkt Quelle + „bei uns ✓/⚠“.
- Offene ⚠ (Top 5): Kaltluft – Q5-Terrassen/Q1-Dachriegel nicht quer zur Wasserader; Fugen Z1 an Wald/Feld (kein „Korridorgrün“);
  Hauptplatz-Breite vs. Randhöhe (1–2 × H); Pikto „trocken / nach Starkregen“; Gastgeber + Regendach im Park/Wald.
- Kaltluft geprüft (30.11.): 3 Häuser lagen quer auf der Wasserader (Werkhalle 1.2, Platzhaus 2.2, Terrasse 5.2 an der Bucht).
  Fix in `bebauung3.py`: `KALTLUFT` = 16 m Schneise längs der Ader. Kosten ca. 20 WE (1.496 → 1.476), GFZ 2,03 → 2,00.
  Neu erzeugt: `bebauung3.json`, `loop3.json`, Pläne in `out3/`.
- Stand 4 komplett neu (30.11. vormittags): Piktos C/E + Illustrator-Kacheln, `3d/szene_k3.json`, 4 Renders + Skizzen, Blender-Export,
  DXF (`stand4.dxf` = Kopie von `out3/konzept1_stand3.dxf`), `_komplett.dxf`, `_plan.dxf`, 3DM, 3D-Zip, Blätter + PDF, Seite (1.476 WE, GFZ 2,00).
  Checkliste 3.1 Kaltluft jetzt ✓. Blender im Container: `pip install bpy` (5.3), Aufruf `python3 blender_k1.py -- --k3 --skizze --render`;
  außerdem `pip install shapely ezdxf rhino3dm pillow pypdf`. Blätter-PDF: `svg_pdf.js` je Blatt, dann mit pypdf zusammenfügen.
- Nächster offener ⚠ aus der Checkliste: Fugen Z1 an Wald/Feld (kein „Korridorgrün“).
- PR #18 (Branch → main): Cloudflare-„Workers Builds“ scheitert seit PR #16, nicht durch diese Dateien; einmal kommentiert, Check-ins gestoppt.
- Abgabe: Upload Do 03.12.2026 22:00, Wettbewerb Sa 05.12. Hannover. Blätter quer: 1 = 130 × 90, 2 = 130 × 70.

## Stand 5 (30.11. mittags) – Plan der Nutzerin aus Vectorworks – HIER WEITERMACHEN
Die Nutzerin hat in Vectorworks auf Basis von `out4/konzept1_stand4_plan.dxf` weitergezeichnet: Q1 offene Blöcke (Gewerbe), Q4 Gartenstadt
(Gartenküche), Ader jetzt in der Komturstraße, Q2 Quartiersplatz mit 2 Teichen, Fingerbecken 5.2 am Kanal, rosa = Sonderflächen (offen).
Konzeptname: „Herzkreislauf“. Sie will: Bebauung prüfen (nichts Gravierendes ändern, erst fragen), Hilfe für Sonderflächen + Q2-Platz,
kleinere Retentionsbecken?, Piktos dazu.
- Screenshots: `konzept1/stand5/screens/IMG_7958–7965.png`. Reihenfolge: `stand5_einlesen.py` (Einpassung über Bestand, Häuser = Füllung 255,
  Felder 254) → `stand5_pruefung.py` (Abstände, Dichte, Kaltluft, Regen) → `stand5_vorschlag.py` → `piktos5.py` (K Kreislauf, W Wasser, S Sonder).
- Ergebnisse `konzept1/out5/` + `konzept1/STAND5_vorschlaege.md`. Seite: https://claude.ai/artifact/9EEWnDMia6fWy4vc6KdQhm
- Kernaussagen: Kaltluft 29–31 m ✓; ca. 1.900 WE Q1–Q4 (Geschosse ANGENOMMEN); 28 Abstandsstellen (Block-Ecken 1.2/1.4, Wald, 4.1/4.2);
  Regen: Q2 +292 m³, A −236, Q1 −190, Q4 −103, Q3 −96 → Wasserplatz, 4 Hof-Regengärten, Waldtümpel, Gartenteich.
- Update nachmittags: Geschosse der Nutzerin (rote Zahlen IMG_7978) in `konzept1/stand5/geschosse.json`; Q1 = Gewerbehof
  (EG 16–18 m Gewerbe, OG 3 m schmaler). Neu: ca. 1.570 WE Q1–Q4 + 15.900 m² Gewerbe, 35 Abstandsstellen. Q3-Quadrate = alte Stand-4-Waldhäuser,
  zählen mit. Treffpunkt 2.1/2.2: `stand5_nutzung.py` (N1 Markthaus, N2 Quartiershaus, N3 Lernhaus, N4 Kita, N5 Generationenhaus,
  N6 Kiosk = ihr braunes Objekt), Piktos N + T1 in `piktos5.py`, Seite aus `stand5_seite.py`.
- 01.12.: Typologien 2.1/2.2 (`stand5_typologie.py`, Felder = ihre Strichpunktlinien): A = 2.2 Sockel + Köpfe (4/5/6 G) + 2.1 Werkstatt-Kamm
  (T-Häuser 6 → 5 → 4 G, Punkthaus 3 G), BGF 21.555 m² (−9 % ggü. ihrem Plan), 5.104 m² Werkstatt/Markt/Kita, keine Abstandskonflikte.
  Alternativen B Hofgruppen, C Tischhäuser (ca. −40 % BGF). Piktos M (Morph Gewerbe → Wald, Axonometrien).
- Offen an die Nutzerin: Q1 überall 6 G?, Typologie A/B/C für 2.1, Auswahl N1–N6, DXF/DWG-Export aus Vectorworks.
- 01.12.: Bahnhofsplatz (Trichter, Einkaufsgasse A.1, Torhaus) + Feld 5.1 (Terrassenhäuser, Wasserrinnen) in `stand5_orte.py`,
  Blätter `out5/vorschlag_bahnhof.png`, `out5/vorschlag_51.png`. (Die Blätter in `konzept2/` zu Bahnhof/Uferpark waren ein Missverständnis.)
- Python im Container: `pip install shapely ezdxf opencv-python-headless pypdf rhino3dm bpy`.

## Konzept I, Stand 7 (03.12.) – Plan „Grüne Adern“ 1:1000 mit römischen Geschossen – HIER WEITERMACHEN
PDFs der Nutzerin in `konzept1/stand7/pdf/` (plan_1000_lang = Hauptquelle, Layoutvorlage 90×130 + 70×130) + Verkehrsskizze `stand7/verkehr_skizze.webp`.
Kette: `stand7_einlesen.py` (59 Häuser, Geschosse III–VI aus den Ziffern, Mehrfach-Ziffern per Voronoi) → `stand7_modell.py` (Zonen, Gewerbe-EG
an der Gewerbeader y > 84) → `../konzept2/blender_hoefe.py --szene out7/szene7.json --ziel out7/konzept1_stand7 --mitte 50,20 --breite 700 --render`
→ `schnitte7.py` (A–A' 274 mm / B–B' 423 mm, genau die Rahmen der Vorlage, M 1:500) → `piktos7.py` (36 Piktos K/V/R/O/W/N, Einzeln in
`out7/pikto_ai/`) → `blatt_piktos7.py` (Gesamtblatt 130×90 + A3) → `illustrator7.py` (alle 45 SVGs Illustrator-tauglich in `out7/illustrator/` + `illustrator_stand7.zip`:
pt statt mm, Freistellung als 2 Textobjekte, Schnitte mit Ebenen Himmel/Hintergrund/Gelände/Gebäude/Bäume/Menschen/Beschriftung). BGF ca. 277.700 m², davon Gewerbe-EG 17.500 m².
Rückmeldung 03.12. abends (umgesetzt): Piktos nur noch einzeln (kein Gesamtblatt), K1 Herz mit Grünverbindungen zu Kanal/Parks,
K3 Bewegungsader neu, V2 = Außenachsen + Einbiegen, R1 = Bautiefe + Eingang, R3 = öffentliches EG (Gewerbe + Plätze + Wasserader),
T1–T3 Typologie-Axos (Klammern unten, Gartenhöfe Mitte, Gewerbehöfe oben), U1 Nutzungs-Axo. Gewerbe-EG jetzt oben an der Gewerbeader
UND vorne an den Achsen (VORNE_IDS in piktos7, auch im 3D und in den Schnitten), Schule = Häuser 24/29/32, Eventhalle = 44.
Öffentlichkeit: Gärten + Gewerbehöfe halböffentlich (nachts zu), Wasseradern/Plätze öffentlich; Gärten = nur von Häusern umschlossenes Dunkelgrün.
Annahmen (älter): Höfe außerhalb Gewerbe öffentlich durchwegbar; 2 Häuser ohne Ziffer → nächste Ziffer;
Herz-Dach schematisch (im PDF Bild); Querstraßen-Lage genähert; Bewegungsader-Spuren im Pikto V1 überzeichnet.

## Konzept I, Stand 6 (01.12.) – überarbeiteter Plan „Grüne Adern CAD“
Neuer Vectorworks-Plan der Nutzerin (PDF, Vektor 1:2000) in `konzept1/stand6/pdf/`: Kreisel-Bahnhof über den Gleisen, Q1 = vier Höfe mit
Gartenteichen, Wasserkette, Q2 Park mit Spielplatz-Mitte, Q3 Waldhäuser + Stadtwald mit Lichtungen, Q4 Gartenstadt mit Gemeinschaftsgärten,
Sportpark Ost, 5.1 Wassergarten, Fingerbecken. Auftrag: Konzept-Piktos + Text, Prüfung + Kennwerte, 3D (Blender + 3DM).
Kette: `stand6_einlesen.py` → `stand6_pruefung.py` → `stand6_modell.py` → `../konzept2/blender_hoefe.py --szene out6/szene6.json --ziel out6/konzept1_stand6
--mitte 40,150 --breite 1000 --render` → `piktos6.py` → `stand6_seite.py`. Text: `konzept1/STAND6.md`. Ca. 1.900 WE, 39 knappe Abstände, Kaltluft 29 m.
Geschosse aus Stand 5 übernommen (Annahme). Seite: https://claude.ai/artifact/VoZgaSKevdgbzzA8WKeTdc
Pikto-Blatt 130 × 90 quer (K, W, S, M ohne P): `konzept1/blatt_piktos6.py` → `out6/blatt_piktos_130x90.svg/.pdf/.png` und A3 quer `out6/blatt_piktos_A3.*`.
Regelwerk komplett (59 Regeln als Absätze, G/Q/B/Z/P/F/W/E/H/R; P = öffentlich/halböffentlich/halbprivat/privat): `konzept1/REGELWERK.md` aus `regelwerk6.py` (Seite out6/regelwerk.html).
Schnitte M 1:500: `schnitte6.py` → `out6/schnitt_AA_500.pdf` (Hof–Wasserkette–Hof–Ader, y = 135, Blick N) und
`out6/schnitt_BB_500.pdf` (Kanal–Fingerbecken–Wassergarten–Achse–Gartenstadt, x = 185, Blick W); gezeichnete Bäume, Tiefe, Maße.

## Konzept II „Höfe“ (01.12.) – `konzept2/`
Lagepläne der Nutzerin (ArchiCAD-PDF, Vektor) in `konzept2/pdf/`. `einlesen_pdf.py` → `modell_hoefe.py` → `blender_hoefe.py --render`.
Ergebnis: `konzept2/out/konzept2_hoefe.3dm`, `.blend`, `konzept2_luft.png`. Höhen nach Hoftyp (Annahme, siehe `konzept2/README.md`):
Gewerbehof 6 G (EG 5 m, OG 3 m Rücksprung), Naturhof 5, Nachbarschaftshof 4, Gartenhof 4, Tempelhof 5. BGF ca. 244.500 m².
Korrigiert: Grundrisse aus weißen Füllflächen (Umrisse überlappen), Hofflächen ohne Häuser, Viewport-Farben (diffuse_color).
Offen: Höhen je Hoftyp bestätigen; Quartiersgaragen als Hofdeck (2 G) richtig?

## Skripte (Reihenfolge)
1. `entwurf.py` Gerüst (Adern, Baufelder, Phasen) aus `daten/` (Geoportal Berlin, EPSG:25833)
2. `varianten.py` V1–V5 · `varianten2.py` V6–V8 · `nutzungen.py` Nutzungen · `typologien.py` S1–S6
3. Zeichnungen: `zeichnungen.py`, `zeichnungen2.py`, `schwarzplaene.py`, `schwarzplan_schnitte.py`
4. 3D: `situationen.py` → `3d/szene3.json`, dann `blender -b --python blender_typologien.py -- --luft | --situationen | --export | --fbx`
5. `skizzen_nachbearbeitung.py`, Seiten: `web_build.py`, `web_build2.py`, `web_build3.py`; PDF: `situationen_pdf.py`

Kennwerte: EG 4,2 m, OG 3,1 m, 88 m² BGF/WE, 1,9 EW/WE, Abstandsflächen 0,4 H (BauO Bln). Lokaler 3D-Nullpunkt = (391250, 5813550).

## Offen / letzte Frage an die Nutzerin
- Passen die Situationsskizzen (z. B. Bewegungsader)? Welche Variante soll weiter ausgearbeitet werden?
- Skizzen-Staffage ist Blockfiguren-Niveau (Arbeitsstand).

Miro-Board des Teams: https://miro.com/app/board/uXjVEQYDCGs=/ (Frame 3: S-Bahn-Ideen, Konzept I „Grüne Adern“, Leitideen/Phasen)
