"""
Konzept I „Grüne Adern“ – das komplette Regelwerk für Stand 6, aus einer Quelle als Text (REGELWERK.md) und Seite (out6/regelwerk.html).
Quellen der Regeln: Regelwerk B/E-Piktos (Stand 4), Checkliste Literatur, Stand 5 (Geschosse, Gewerbehof), Stand 6 (Prüfung), Wasser-Piktos.
Aufruf: python3 regelwerk6.py   (nach stand6_pruefung.py und schnitte6.py)
"""
import html, json, os

HIER = os.path.dirname(os.path.abspath(__file__))
P = json.load(open(os.path.join(HIER, "out6", "pruefung6.json")))
d = P["dichte"]
we = sum(x["we"] for x in d.values())
de = lambda v: f"{v:,.0f}".replace(",", ".")

LEITIDEE = ("Das Quartier funktioniert wie ein Körper. Das Feld und der Kreisel-Bahnhof sind die Lunge, die Mitte am Spielplatz ist das Herz. "
            "Ader, Erholungsachse und Wege sind die Arterien, Hofgärten und Mulden die Kapillaren. Wasserkette, Ader und Fingerbecken reinigen "
            "und führen das Wasser zum Kanal. Die Körnung wird von Nord nach Süd feiner: vom großen Gewerbehof am Bahnhof zu kleinen Häusern im Wald. "
            "Zuerst wird die Landschaft gesetzt, dann die Häuser.")

KAPITEL = [
    ("G", "Gesamtgebiet", [
        ("G1", "Drei Adern zuerst", "Bewegungsader Komturstraße (Tempo 30, Rad, Fuß, Baumreihen beidseitig), Wasserader als offenes Gerinne in der Komturstraße, Erholungsachse Ost–West. Sie werden zuerst gebaut und nicht überbaut."),
        ("G2", "Kaltluft", f"Nord–Süd-Schneisen an der Ader mindestens 20 m frei (heute {P['schneise_min']}–{P['schneise_median']} m). Keine Querriegel auf Ader und Wasserkette. Längsachsen der Häuser in Q3 und Q5 Nord–Süd."),
        ("G3", "Morph Gewerbe → Wald", "Körnung und Höhe nehmen nach Süden ab: Bahnhof bis 5 G, Q1 6 G, Q2 5 G, Q4 4 G, Q5 4 G, Q3 3–4 G. Hochpunkte nur am Bahnhof."),
        ("G4", "Trichter öffentlich → privat", "Ader, Achse und Plätze sind öffentlich, Hof- und Feldgrün halböffentlich, am Haus eine private Zone von 3 m. Übergänge über Schwellen, nicht über Zäune."),
        ("G5", "Landschaftsmeer", "Feld, Wasserkette, Stadtwald und Kanal bilden ein zusammenhängendes Grün. Die Bebauung steht als Inseln darin."),
        ("G6", "Mischung", f"Mindestens 15 % Nicht-Wohnen. Gewerbe im EG der Q1-Höfe (heute ca. {de(round(d['1']['gewerbe_eg'], -2))} m²), aktive Erdgeschosse am Bahnhofsplatz, an der Ader und an der Mitte."),
        ("G7", "Autoarm", "Parken in Quartiersgaragen am Rand (Nordost an der A100, Bahnhof). Innen nur Lieferung, Rettung und Müll."),
        ("G8", "Phasen", "Gebaut wird von der S-Bahn zum Kanal: P0 Bahnhof + Q1 (2027–29), P1 Q2 + Ader, P2 Q4, P3 Q3 + Stadtwald, P4 Q5 + Fingerbecken (bis 2042)."),
    ]),
    ("Q", "Quartiere", [
        ("A", "Bahnhof am Kreisel", "Kreisel-Deck über den Gleisen als Ankunft, Bahnhofsplatz mit Teichgarten. Häuser 3–5 G rahmen den Platz. EG: Läden, Café, Radstation. Material: Klinker hell."),
        ("Q1", "Gewerbehöfe", "Vier Höfe mit rundem Hofgarten und Hofteich. Hofhäuser 6 G. EG 5,0 m hoch und 16–18 m tief für Gewerbe, die Obergeschosse springen 3 m zum Hof zurück (Terrasse, Gründach). Hofecken geschlossen oder mindestens 0,8 H offen. Material: Blech + Glas."),
        ("Q2", "Park und Mitte", "Häuser im Park, 5 G. EG mit Gemeinschaftsnutzung zur Mitte. Spielplatz als Herz, großer Teich als Rückhalt. Material: Holz hell."),
        ("Q3", "Waldhäuser und Stadtwald", "Hausgruppen 3 G (größere Häuser 4 G) zwischen Bäumen. Häuser paarweise koppeln, zwischen den Gruppen mindestens 10 m. Im Stadtwald Lichtungen mit Pavillons. Material: Lärche."),
        ("Q4", "Gartenstadt", "Zeilen 4 G, Anbauten 2 G. Diagonalwege, Gemeinschaftsgärten, Teich. Die Parzellenspur der Kolonie bleibt lesbar. Material: Kalkputz."),
        ("Q5", "Wassergarten 5.1", "Drei Häuser Nord–Süd, 4 G, dazwischen Wassergärten, die ins Fingerbecken führen. Material: Beton + Holz."),
        ("NO", "Nordost an der A100", "Lärmschutz zur A100: Werkhof und Quartiersgarage. Die Nutzung ist noch offen."),
        ("SP", "Sportpark Ost", "Spielfelder für Schule und Verein, öffentlich, bei Jahrhundertregen flutbar."),
        ("FB", "Fingerbecken", "Vier Arme: klären (Schilf), baden, sitzen, Boote. Steg ringsum. Zum Kanal nur ein Überlauf mit Wehr."),
    ]),
    ("B", "Baufeld und Block", [
        ("B1", "Baulinie", "An Ader, Achse, Plätzen und Park steht das Haus auf der Feldgrenze (feste Kante). Zu Gärten gilt eine Baugrenze."),
        ("B2", "Grünraum im Feld", "Der Freiraum im Feld ist halböffentlich und grün. Mindestens 40 % der Feldfläche bleiben unversiegelt."),
        ("B3", "Abstandsflächen", "0,4 H je Seite, mindestens 3 m (BauO Bln §6). An Hofecken entweder geschlossen bauen oder eine Lücke von mindestens 0,8 H lassen."),
        ("B4", "Feuerwehr", "Jedes Haus ist von außen anleiterbar oder über Durchfahrten 3,5 × 3,5 m erreichbar. Höfe haben Lücken von mindestens 5 m."),
        ("B5", "Gebäudetiefe", "Wohnen 11–13 m (Ost–West) bzw. 9–11 m (Nord–Süd). Gewerbe-EG in Q1 16–18 m."),
        ("B6", "Adresse", "Jedes Haus hat seinen Eingang am öffentlichen Weg oder Platz."),
    ]),
    ("Z", "Zwischenraum", [
        ("Z1", "Fugen", "Fugen zwischen Häusern bleiben offen, laufen Nord–Süd und binden an großes Grün an. Kein „Korridorgrün“."),
        ("Z2", "Hofecken als Tore", "In Q1 sind die Hofecken Tore: offen in Kaltluftrichtung, mit Blick in den Hofgarten."),
        ("Z3", "Schwelle statt Zaun", "Hecke, Stufe oder Belagswechsel markieren die private Zone von 3 m."),
    ]),
    ("F", "Freiraum", [
        ("F1", "Loop", "Jeder Grünraum liegt an einem durchgehenden Fuß- und Radweg. Mindestens alle 300 m eine Querung."),
        ("F2", "Plätze", "Plätze sind gefasst, ihre Breite liegt bei dem 1- bis 2-fachen der Randhöhe. Die Mitte bleibt frei. Baumdach, Wasser und ein Regendach gehören dazu."),
        ("F3", "Bäume", "Baumreihen an Ader und Achse alle 8–10 m, Baumdach auf Plätzen, dichter Stadtwald. Heimische Großbäume (Linde, Ahorn, Eiche, am Wasser Erle und Weide) mit mindestens 15–20 m³ Wurzelraum."),
        ("F4", "Spiel und Sport", "Spielplatz an der Mitte, Sportpark Ost, informeller Sport am Loop."),
        ("F5", "Gärten", "Gemeinschaftsgärten in Q4, Hofgärten in Q1, Lichtungen in Q3."),
    ]),
    ("W", "Wasser (Schwammstadt)", [
        ("W1", "Kaskade", "Dach → Rinne → Mulde/Teich → Ader → Fingerbecken → Kanal. Das Wasser bleibt sichtbar."),
        ("W2", "Dächer", "Alle Dächer begrünt (extensiv mindestens 10 cm), die Gewerbe-EG in Q1 als Retentionsdach."),
        ("W3", "Speicher", "Teiche mit 0,5 m Einstau, Mulden 30 cm tief auf 3–5 % der befestigten Fläche, Regengärten auf 5–7 %."),
        ("W4", "Notflutflächen", "Erholungsachse und Sportpark liegen 0,5–0,8 m tiefer und nehmen den 100-jährlichen Regen auf."),
        ("W5", "Kanal", "Zum Teltowkanal nur ein gedrosselter Überlauf mit Wehr (Bundeswasserstraße)."),
        ("W6", "Zwei Zustände", "Trocken sind alle Wasserorte nutzbar, nach Starkregen werden sie zu Wasserflächen."),
    ]),
    ("E", "Erschließung und Mobilität", [
        ("E1", "Komturstraße", "Tempo 30. Erhöhte Querungen (Tempo 20) am Bahnhof, an der Mitte und an der Achse."),
        ("E2", "Innere Wege", "Wohnstraßen verkehrsberuhigt. Wege für Rettung und Müll 3,5 m breit."),
        ("E3", "Stellplätze", "0,3 Autostellplätze je Wohnung in den Quartiersgaragen, 2 Radplätze je Wohnung am Haus plus Lastenräder."),
        ("E4", "Bahnhof", "Ankunft ohne Stufe vom Bahnsteig über den Kreisel auf den Platz, Radstation am Platz."),
    ]),
    ("H", "Haus und Gestaltung", [
        ("H1", "Geschosshöhen", "EG Wohnen 4,2 m, EG Gewerbe 5,0 m (lichte Höhe mindestens 3,25 m), Obergeschoss 3,1 m."),
        ("H2", "Dach", "Gründach plus PV, Dachterrassen über den Rücksprüngen."),
        ("H3", "Fassade", "Abschnitte von höchstens 20 m, hohes EG, Material je Quartier."),
        ("H4", "Material", "A Klinker hell · Q1 Blech + Glas · Q2 Holz hell · Q3 Lärche · Q4 Kalkputz · Q5 Beton + Holz."),
        ("H5", "Bauweise", "Bis 5 G bevorzugt Holz-Hybrid, Q1 als Skelett, damit die Gewerbe-EG umnutzbar bleiben."),
    ]),
    ("R", "Rechtliches (kurz)", [
        ("R1", "Kleingärten", "Die Kolonie ist im KEP 2030 Kategorie 1 (dauerhaft gesichert): Dafür braucht es eine FNP-Änderung und Ersatzland."),
        ("R2", "Gebietsart", "Urbanes Gebiet (MU) bzw. Mischgebiet (MI) für die Mischung."),
        ("R3", "Lärm", "An A100 und S-Bahn schirmen Riegel ab, die Grundrisse sind durchgesteckt."),
    ]),
]


def kennwerte_md():
    z = ["| Quartier | Häuser | Geschosse | GFZ* | Wohnungen |", "|---|---|---|---|---|"]
    for x in d.values():
        z.append(f"| {x['name']} | {x['haeuser']} | {'/'.join(map(str, x['geschosse']))} G | {x['gfz']:.2f} | ca. {de(round(x['we'], -1))} |".replace("0.", "0,").replace("1.", "1,"))
    return "\n".join(z)


def md():
    o = ["# Regelwerk Konzept I „Grüne Adern“ – Stand 6 (01.12.2026)", "", "## Leitidee", LEITIDEE, ""]
    for k, titel, regeln in KAPITEL:
        o += [f"## {k} – {titel}", ""]
        o += [f"- **{c} {t}:** {s}" for c, t, s in regeln] + [""]
    o += ["## Kennwerte (Stand 6, Geschosse nach G3)", "", kennwerte_md(), "",
          f"Gesamt ca. {de(round(we, -1))} Wohnungen · Kaltluft {P['schneise_min']}–{P['schneise_median']} m frei · "
          f"{len(P['abstand'])} Stellen knapp nach B3 (v. a. Q1-Hofecken, Q3-Waldhäuser).",
          "*GFZ auf die Hülle der Häuser + 15 m (das PDF enthält keine Feldgrenzen).", "",
          "## Schnitte", "`out6/schnitt_AA_500.pdf` (Hof · Wasserkette · Hof · Ader) und `out6/schnitt_BB_500.pdf` (Fingerbecken · Wassergarten · Achse · Gartenstadt), M 1:500."]
    return "\n".join(o) + "\n"


def seite():
    css = open(os.path.join(HIER, "out4", "index.html"), encoding="utf-8").read()
    css = css[css.index("<style>") + 7:css.index("</style>")].split("*/", 1)[1]
    e = html.escape
    nav = "".join(f'<a href="#{k}">{e(t.split(" (")[0])}</a>' for k, t, _ in KAPITEL)
    kap = ""
    for k, titel, regeln in KAPITEL:
        rows = "".join(f'<tr><td>{e(c)}</td><td><b>{e(t)}</b></td><td>{e(s)}</td></tr>' for c, t, s in regeln)
        kap += (f'<section class="band" id="{k}"><div class="wrap"><h2>{k} · {e(titel)}</h2>'
                f'<div class="scroll"><table class="stack"><thead><tr><th>Regel</th><th>Thema</th><th>Inhalt</th></tr></thead><tbody>{rows}</tbody></table></div></div></section>')
    kw = "".join(f'<tr><td>{e(x["name"])}</td><td class="n">{x["haeuser"]}</td><td class="n">{"/".join(map(str, x["geschosse"]))} G</td>'
                 f'<td class="n">{x["gfz"]:.2f}</td><td class="n">ca. {de(round(x["we"], -1))}</td></tr>'.replace(f'{x["gfz"]:.2f}', f'{x["gfz"]:.2f}'.replace(".", ",")) for x in d.values())
    return f'''<!DOCTYPE html>
<html lang="de">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Regelwerk Grüne Adern</title>
<style>
/* VOICE: Satzung im Designsystem „Südring Tempelhof“: jede Regel ein Satz, Code vorne, Maße in Zahlen.
   IDEA: das Regelwerk als Planwerk – erst die zwei Schnitte als Beweis, dann die Regeln vom Großen ins Kleine.
   PICTURE: die Schnitte A–A und B–B in voller Breite.
   COLOUR and TYPE: Papier, Anthrazit, Altrosa dunkel für Titel; Helvetica.
   LAYOUT: Kopf, Schnitte, dann ein Band je Kapitel mit Regeltabelle. */
{css}
td:nth-child(2){{white-space:nowrap}}
</style>
<script>new MutationObserver(()=>{{for(const c of document.querySelectorAll('.stack td:not([data-l])')){{let i=0,p=c;while(p=p.previousElementSibling)i+=p.colSpan;c.dataset.l=c.closest('table').rows[0].cells[i]?.textContent||''}}}}).observe(document,{{childList:true,subtree:true}})</script>
</head>
<body>
<nav class="nav scroll" aria-label="Abschnitte"><a href="#schnitte">Schnitte</a>{nav}<a href="#kennwerte">Kennwerte</a></nav>
<section class="band"><div class="wrap">
<h1>Regelwerk Konzept I „Grüne Adern“</h1>
<p class="lead">{e(LEITIDEE)}</p>
<p class="mut">Stand 6, 01.12.2026 · gilt für das ganze Gebiet, vom Gesamtgebiet (G) bis zum Haus (H).</p>
</div></section>
<section class="band" id="schnitte"><div class="wrap reihe">
<h2>Zwei Schnitte M 1:500</h2>
<figure><a href="web/schnitt_AA.jpg"><img src="web/schnitt_AA.jpg" alt="Schnitt A–A: Q1-Hofhäuser 6 Geschosse mit Gewerbe-EG und Rücksprung, Wasserkette, Ader in der Komturstraße mit Baumreihen"></a><figcaption>A–A · Hof · Wasserkette · Hof · Ader – Blick nach Norden</figcaption></figure>
<figure><a href="web/schnitt_BB.jpg"><img src="web/schnitt_BB.jpg" alt="Schnitt B–B: Teltowkanal, Uferweg, Fingerbecken, Wassergarten, Erholungsachse mit Baumdach, Gartenstadt" loading="lazy"></a><figcaption>B–B · Fingerbecken · Wassergarten · Achse · Gartenstadt – Blick nach Westen</figcaption></figure>
</div></section>
{kap}
<section class="band" id="kennwerte"><div class="wrap">
<h2>Kennwerte Stand 6</h2>
<div class="scroll"><table><thead><tr><th>Quartier</th><th>Häuser</th><th>Geschosse</th><th>GFZ</th><th>Wohnungen</th></tr></thead><tbody>{kw}</tbody></table></div>
<p class="mut">Gesamt ca. {de(round(we, -1))} Wohnungen · Kaltluft {P["schneise_min"]}–{P["schneise_median"]} m frei · {len(P["abstand"])} Stellen knapp nach B3. GFZ auf die Hülle der Häuser + 15 m.</p>
</div></section>
</body>
</html>
'''


if __name__ == "__main__":
    open(os.path.join(HIER, "REGELWERK.md"), "w", encoding="utf-8").write(md())
    open(os.path.join(HIER, "out6", "regelwerk.html"), "w", encoding="utf-8").write(seite())
    n = sum(len(r) for _, _, r in KAPITEL)
    print("REGELWERK.md + out6/regelwerk.html,", n, "Regeln in", len(KAPITEL), "Kapiteln")
