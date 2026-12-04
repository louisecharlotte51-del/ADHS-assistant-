"""
Konzept I „Grüne Adern“ – das komplette Regelwerk für Stand 6, aus einer Quelle als Text (REGELWERK.md) und Seite (out6/regelwerk.html).
Jede Regel ist ein kurzer Absatz: was gilt, woran man es misst und warum. Kapitel P regelt öffentlich – halböffentlich – halbprivat – privat.
Quellen der Regeln: Regelwerk B/E-Piktos (Stand 4), Checkliste Literatur, Stand 5 (Geschosse, Gewerbehof), Stand 6 (Prüfung), Wasser-Piktos.
Aufruf: python3 regelwerk6.py   (nach stand6_pruefung.py und schnitte6.py)
"""
import html, json, os

HIER = os.path.dirname(os.path.abspath(__file__))
P = json.load(open(os.path.join(HIER, "out6", "pruefung6.json")))
d = P["dichte"]
we = sum(x["we"] for x in d.values())
de = lambda v: f"{v:,.0f}".replace(",", ".")
GEWERBE = de(round(d["1"]["gewerbe_eg"], -2))
KALT = f"{P['schneise_min']}–{P['schneise_median']} m"

LEITIDEE = ("Das Quartier funktioniert wie ein Körper. Das Tempelhofer Feld und der Kreisel-Bahnhof sind die Lunge: Von hier kommen frische Luft "
            "und die Menschen ins Quartier. Die Mitte am Spielplatz ist das Herz, an dem Wasserkette, Erholungsachse und Ader zusammenlaufen. "
            "Ader, Achse und Wege sind die Arterien, Hofgärten und Mulden die Kapillaren, die den Regen aufnehmen. Wasserkette, Ader und "
            "Fingerbecken reinigen das Wasser und führen es zum Teltowkanal – sie sind Venen und Niere. Die Bebauung wird von Nord nach Süd "
            "feiner: vom großen Gewerbehof am Bahnhof bis zu den kleinen Häusern im Wald. Und es gilt immer: zuerst die Landschaft, dann das Haus.")

KAPITEL = [
    ("G", "Gesamtgebiet", "Diese Regeln gelten für das ganze Quartier. Sie legen fest, was zuerst kommt und was nie verbaut wird.", [
        ("G1", "Drei Adern zuerst",
         "Drei Linien tragen das Quartier: die Bewegungsader Komturstraße, die Wasserader in ihr und die Erholungsachse von West nach Ost. "
         "Die Komturstraße ist Tempo-30-Straße mit Radweg, breiten Gehwegen und Baumreihen auf beiden Seiten. In ihr fließt die Wasserader als "
         "offenes Gerinne vom Bahnhof bis zum Kanal. Diese drei Adern werden zuerst gebaut und nie überbaut, weil alle Felder, Wege und "
         "Wasserläufe an sie anschließen."),
        ("G2", "Kaltluft",
         f"Kalte Luft fließt nachts vom Tempelhofer Feld nach Süden zum Kanal und kühlt das Quartier. Damit sie durchkommt, bleibt entlang "
         f"der Ader eine Nord–Süd-Schneise von mindestens 20 m frei. Heute sind es {KALT}. Kein Haus steht quer auf Ader oder Wasserkette, "
         f"und in Q3 und Q5 laufen die Längsseiten der Häuser in Nord–Süd-Richtung."),
        ("G3", "Morph vom Gewerbe zum Wald",
         "Höhe und Größe der Häuser nehmen von Nord nach Süd ab. Am Bahnhof und in den Gewerbehöfen ist es am dichtesten: Bahnhof bis 5 G, Q1 6 G. "
         "Danach folgen Q2 mit 5 G, die Gartenstadt Q4 und der Wassergarten Q5 mit 4 G, am Ende die Waldhäuser in Q3 mit 3–4 G. "
         "Hochpunkte gibt es nur am Bahnhof, damit man die Ankunft von weitem erkennt."),
        ("G4", "Trichter von öffentlich zu privat",
         "Wer ins Quartier kommt, geht immer vom Öffentlichen ins Private: von der Straße über den gemeinsamen Garten bis zur eigenen Tür. "
         "Es gibt vier Stufen: öffentlich, halböffentlich, halbprivat, privat. Wie das im Einzelnen geregelt ist, steht in Kapitel P."),
        ("G5", "Landschaftsmeer",
         "Feld, Wasserkette, Stadtwald und Kanal bilden zusammen ein durchgehendes Grün, das man ohne Unterbrechung durchlaufen kann. "
         "Die Häuser stehen darin wie Inseln. So kühlt das Grün wirklich (große Flächen statt schmaler Streifen), und Tiere finden durchgehende Wege."),
        ("G6", "Mischung",
         f"Mindestens 15 % der Geschossfläche sind keine Wohnungen. Den größten Teil liefern die Erdgeschosse der Q1-Höfe mit heute ca. {GEWERBE} m² "
         f"Gewerbe. Dazu kommen Läden, Cafés und Gemeinschaftsräume am Bahnhofsplatz, an der Ader und an der Mitte. Wer hier wohnt, kann hier "
         f"auch arbeiten, einkaufen und sich treffen."),
        ("G7", "Autoarm",
         "Autos parken in Quartiersgaragen am Rand: im Nordosten an der A100 und am Bahnhof. Im Inneren fahren nur Lieferung, Rettung und Müllabfuhr. "
         "Dadurch werden Straßen zu Aufenthaltsräumen, und Kinder können sich frei bewegen."),
        ("G8", "Phasen",
         "Gebaut wird von der S-Bahn zum Kanal, damit jede Phase gleich gut angebunden ist. P0 (2027–29): Bahnhof und Q1. P1: Q2 und die Ader. "
         "P2: die Gartenstadt Q4. P3: Q3 und der Stadtwald. P4 (bis 2042): der Wassergarten Q5 und das Fingerbecken."),
    ]),
    ("Q", "Quartiere", "Jedes Quartier hat eine eigene Aufgabe und eine eigene Form. Die Form folgt dem Grünraum, an dem es liegt.", [
        ("A", "Bahnhof am Kreisel",
         "Man kommt mit der S-Bahn an und steigt über den Kreisel ohne Stufe auf den Bahnhofsplatz. Der Platz hat einen Teichgarten und wird von "
         "Häusern mit 3–5 G gerahmt. In deren Erdgeschossen liegen Läden, ein Café und die Radstation. Die Fassaden sind aus hellem Klinker, "
         "damit der Ort fest und einladend wirkt."),
        ("Q1", "Gewerbehöfe",
         "Vier Höfe, jeder mit einem runden Hofgarten und einem Hofteich. Die Hofhäuser haben 6 G. Ihr Erdgeschoss ist 5,0 m hoch und 16–18 m tief, "
         "damit Werkstätten, Läden und kleine Betriebe Platz haben. Darüber wird gewohnt; die Wohngeschosse springen 3 m zum Hof zurück, so entsteht "
         "eine begrünte Terrasse auf dem Gewerbe. Hofecken sind entweder ganz geschlossen oder mindestens 0,8 × Gebäudehöhe offen. Material: Blech und Glas."),
        ("Q2", "Park und Mitte",
         "Die Häuser (5 G) stehen frei im Park. Ihre Erdgeschosse zur Mitte haben Gemeinschaftsräume, ein Café oder eine Kita. Der Spielplatz ist "
         "das Herz des Quartiers, der große Teich daneben hält bei Starkregen das Wasser zurück. Material: helles Holz."),
        ("Q3", "Waldhäuser und Stadtwald",
         "Kleine Häuser mit 3 G (größere mit 4 G) stehen in Gruppen zwischen den Bäumen. Jeweils zwei Häuser werden aneinandergebaut; zwischen "
         "den Gruppen bleiben mindestens 10 m frei, damit Licht und Bäume Platz haben. Im Stadtwald liegen Lichtungen mit kleinen Pavillons. "
         "Material: Lärchenholz, das grau verwittert und sich in den Wald einfügt."),
        ("Q4", "Gartenstadt",
         "Zeilen mit 4 G, kleine Anbauten mit 2 G. Diagonale Wege verbinden die Gemeinschaftsgärten mit der Achse und der Ader. Die alte "
         "Parzellenspur der Kleingartenkolonie bleibt in den Gärten lesbar. Material: Kalkputz."),
        ("Q5", "Wassergarten 5.1",
         "Drei Häuser in Nord–Süd-Richtung mit 4 G. Zwischen ihnen liegen Wassergärten, die das Regenwasser sammeln und ins Fingerbecken leiten. "
         "Material: Beton und Holz, robust am Wasser."),
        ("NO", "Nordost an der A100",
         "Die Bebauung an der A100 schützt das Quartier vor Lärm. Hier liegen Werkhof und Quartiersgarage. Ob dort auch gewohnt wird, ist noch offen."),
        ("SP", "Sportpark Ost",
         "Spielfelder für Schule und Verein, die allen offenstehen. Bei Jahrhundertregen darf der Sportpark geflutet werden."),
        ("FB", "Fingerbecken",
         "Das Becken am Kanal hat vier Arme: einen zum Klären mit Schilf, einen zum Baden, einen mit Sitzstufen und einen für Boote. Ringsum "
         "läuft ein Steg. Zum Kanal gibt es nur einen Überlauf mit Wehr, damit kein ungeklärtes Wasser in die Bundeswasserstraße fließt."),
    ]),
    ("B", "Baufeld und Block", "Diese Regeln bestimmen, wo auf einem Feld gebaut wird und wie nah Häuser zusammenstehen dürfen.", [
        ("B1", "Baulinie",
         "An Ader, Achse, Plätzen und Park steht das Haus genau auf der Feldgrenze. So entstehen klare Kanten, und der öffentliche Raum ist gut gefasst. "
         "Zu den Gärten hin gilt nur eine Baugrenze: Dort darf das Haus zurückspringen."),
        ("B2", "Grünraum im Feld",
         "Mindestens 40 % jeder Feldfläche bleiben unversiegelt und grün. Dieser Freiraum gehört nicht einem Haus allein, sondern ist "
         "halböffentlich (siehe P1). So bleibt das Quartier durchlässig, und Regen versickert dort, wo er fällt."),
        ("B3", "Abstandsflächen",
         "Vor jeder Wand bleibt ein Abstand von 0,4 × Wandhöhe frei, mindestens 3 m (Bauordnung Berlin §6). Zwei sechsgeschossige Häuser brauchen "
         "also rund 16 m zwischen sich. An Hofecken heißt das: entweder die Häuser zusammenbauen oder die Lücke mindestens 0,8 × Höhe breit lassen."),
        ("B4", "Feuerwehr",
         "Jedes Haus muss von außen mit der Leiter erreichbar sein oder über eine Durchfahrt von 3,5 m Breite und 3,5 m Höhe. Höfe haben Lücken "
         "von mindestens 5 m, durch die Feuerwehr und Rettung hineinkommen."),
        ("B5", "Gebäudetiefe",
         "Wohnhäuser sind 11–13 m tief, wenn sie Ost–West liegen, und 9–11 m, wenn sie Nord–Süd liegen. So bekommt jede Wohnung Licht von zwei Seiten "
         "und lässt sich quer lüften. Nur das Gewerbe-Erdgeschoss in Q1 ist tiefer (16–18 m)."),
        ("B6", "Adresse",
         "Jedes Haus hat seinen Eingang an einem öffentlichen Weg oder Platz, nicht im Hinterhof. Man findet es leicht, und die Wege sind belebt."),
    ]),
    ("Z", "Zwischenraum", "Was zwischen den Häusern passiert, entscheidet über Luft, Licht und Durchlässigkeit.", [
        ("Z1", "Fugen",
         "Die Lücken zwischen den Häusern bleiben offen und laufen möglichst Nord–Süd, damit kühle Luft hindurchströmt. Jede Fuge führt in ein "
         "großes Grün (Park, Wald, Achse) und nicht in einen schmalen Grünstreifen, der kaum kühlt."),
        ("Z2", "Hofecken als Tore",
         "In Q1 sind die offenen Hofecken die Tore in den Hof. Sie liegen dort, wo Kaltluft und Wege ankommen, und geben den Blick in den Hofgarten frei."),
        ("Z3", "Schwelle statt Zaun",
         "Wo zwei Zonen aneinanderstoßen, zeigt eine Schwelle den Übergang: eine Hecke, eine Stufe, ein anderer Belag. Zäune gibt es nur dort, "
         "wo sie Kinder oder Wasser schützen (siehe P3)."),
    ]),
    ("P", "Öffentlich, halböffentlich, privat", "Wem gehört welcher Raum, wer darf hinein, wer pflegt ihn? Diese Regeln machen das für jeden Ort eindeutig. "
     "Klare Zuständigkeit ist die Voraussetzung dafür, dass Räume genutzt und gepflegt werden.", [
        ("P1", "Vier Stufen",
         "Es gibt vier Stufen. Öffentlich: jederzeit für alle, die Stadt pflegt (Ader, Achse, Plätze, Wasserkette, Stadtwald, Uferweg, Fingerbecken, "
         "Sportpark). Halböffentlich: für alle zugänglich, aber einem Ort zugeordnet und von den Anliegern mitgepflegt (Hofgärten Q1, Felder in Q2, "
         "Gemeinschaftsgärten Q4, Wassergärten Q5, Lichtungen). Halbprivat: nur für die Hausgemeinschaft (Gemeinschaftsterrassen, Mietergärten, "
         "Radräume). Privat: die Wohnung mit Balkon, Terrasse und der Vorzone am Erdgeschoss."),
        ("P2", "Keine Sprünge",
         "Die Stufen folgen immer aufeinander: öffentlich → halböffentlich → halbprivat → privat. Ein privater Garten grenzt nie direkt an die "
         "Ader oder einen Platz. Dazwischen liegt mindestens eine halböffentliche Zone oder ein erhöhtes Erdgeschoss. So fühlt sich niemand "
         "beobachtet, und niemand fühlt sich als Eindringling."),
        ("P3", "Wie man Grenzen erkennt",
         "Grenzen werden gestaltet, nicht gebaut: Belagswechsel, eine Stufe von 15–45 cm, eine Hecke bis 1,2 m (darüber hinaus muss man sehen können), "
         "eine Pergola oder ein Torbogen in der Hofecke. Zäune sind nur erlaubt an Kitas, an Kleinkinderspielplätzen, am Badearm des Fingerbeckens "
         "und an der Bahn."),
        ("P4", "Wohnen im Erdgeschoss",
         "Wo im Erdgeschoss gewohnt wird, liegt der Fußboden 0,6–0,9 m über dem Gelände (Hochparterre) oder es gibt eine 3 m tiefe private Vorzone "
         "mit Hecke. Fenster zeigen trotzdem zum öffentlichen Raum, denn Augen auf der Straße machen Wege sicher. An der Ader, am Bahnhofsplatz "
         "und an der Mitte wird im Erdgeschoss nicht gewohnt: Dort sind Läden, Werkstätten und Gemeinschaftsräume."),
        ("P5", "Höfe in Q1",
         "Die Hofgärten sind halböffentlich. Tagsüber kann jeder über die offenen Hofecken hindurchgehen. Hofgarten und Hofteich pflegen Hausgemeinschaft "
         "und Gewerbe gemeinsam. Das Gewerbe öffnet sich zur Straße (öffentlich) und wird von außen beliefert, nicht über den Hof. Die Terrassen auf dem "
         "Rücksprung über dem Gewerbe sind privat oder gehören der Hausgemeinschaft."),
        ("P6", "Park Q2 und Wald Q3",
         "Park und Wald sind öffentlich bis an die Häuser. Privat ist nur eine Zone von 3 m am Haus mit Terrasse. Die Waldhäuser haben keine eigenen "
         "Gärten, der Wald ist der Garten. Gemeinschaftsräume im Erdgeschoss sind halbprivat."),
        ("P7", "Gartenstadt Q4",
         "Die Diagonalwege sind öffentlich. Die Gemeinschaftsgärten sind halböffentlich: Beete kann man pachten, die Wege dazwischen sind offen. "
         "Direkt am Haus gibt es kleine Mietergärten als halbprivate Zone."),
        ("P8", "Ufer und Wassergarten Q5",
         "Uferweg und Fingerbecken sind öffentlich. Der Badearm ist saisonal betrieben und hat Öffnungszeiten. Die Wassergärten zwischen den Häusern "
         "sind halböffentlich, die Dachterrassen privat."),
        ("P9", "Dächer",
         "Extensive Gründächer betritt man nicht. Gemeinschaftsdächer sind halbprivat. Öffentlich sind das Kreisel-Deck am Bahnhof und, wenn "
         "es gebaut wird, ein Sportdach auf der Quartiersgarage."),
        ("P10", "Pflege und Verantwortung",
         "Für jeden Raum ist klar, wer ihn pflegt. Öffentlich: der Bezirk. Halböffentlich: eine Quartiersgenossenschaft zusammen mit den Hausgemeinschaften "
         "und einem Quartiersmanagement. Halbprivat: die Hausgemeinschaft. Privat: die Bewohnerinnen und Bewohner. Zielwert (Annahme): Vom Freiraum "
         "sind mindestens 55 % öffentlich, etwa 30 % halböffentlich und höchstens 15 % halbprivat oder privat."),
    ]),
    ("F", "Freiraum", "Der Freiraum ist die Hauptfigur des Entwurfs. Diese Regeln sorgen dafür, dass er genutzt wird und kühlt.", [
        ("F1", "Loop",
         "Ein durchgehender Fuß- und Radweg verbindet alle Grünräume: Bahnhof, Höfe, Mitte, Wald, Gärten, Ufer. Mindestens alle 300 m gibt es "
         "eine Querung über die Ader. So wird jeder Ort zu Fuß in wenigen Minuten erreichbar."),
        ("F2", "Plätze",
         "Plätze sind von Häusern gefasst. Ihre Breite liegt bei etwa dem 1- bis 2-Fachen der Randhöhe, sonst wirken sie leer. Die Mitte bleibt frei "
         "für Markt und Feste. Ein Baumdach, Wasser und ein Regendach gehören zu jedem Platz, damit man ihn bei Hitze und Regen nutzen kann."),
        ("F3", "Bäume",
         "Baumreihen begleiten Ader und Achse im Abstand von 8–10 m, Plätze bekommen ein Baumdach, der Stadtwald ist dicht. Gepflanzt werden heimische "
         "Großbäume (Linde, Ahorn, Eiche, am Wasser Erle und Weide). Jeder Baum bekommt mindestens 15–20 m³ Wurzelraum, sonst wird er nicht groß."),
        ("F4", "Spiel und Sport",
         "Der Spielplatz liegt an der Mitte, der Sportpark im Osten, informeller Sport (Calisthenics, Parkour, Laufen) am Loop. Jede Altersgruppe "
         "findet so ihren Ort, ohne dass sich alle an einer Stelle drängen."),
        ("F5", "Gärten",
         "Gärten erinnern an die Kleingartenkolonie und halten die Nachbarschaft zusammen: Gemeinschaftsgärten in Q4, Hofgärten in Q1, Lichtungen in Q3."),
    ]),
    ("W", "Wasser (Schwammstadt)", "Regen wird nicht abgeleitet, sondern gesammelt, gezeigt und genutzt. Das kühlt und schützt vor Überflutung.", [
        ("W1", "Kaskade",
         "Regenwasser läuft immer denselben Weg bergab: Dach → Rinne → Mulde oder Teich → Ader → Fingerbecken → Kanal. Auf jeder Stufe wird es "
         "gebremst und gereinigt, und man sieht es, statt dass es im Kanal verschwindet."),
        ("W2", "Dächer",
         "Alle Dächer sind begrünt, mindestens extensiv mit 10 cm Substrat. Die Dächer der Gewerbe-Erdgeschosse in Q1 sind Retentionsdächer, die Wasser zurückhalten."),
        ("W3", "Speicher",
         "Teiche dürfen bei Starkregen um 0,5 m steigen. Mulden sind 30 cm tief und nehmen 3–5 % der befestigten Fläche ein, Regengärten 5–7 %. "
         "So bleiben die meisten Starkregen im Quartier."),
        ("W4", "Notflutflächen",
         "Erholungsachse und Sportpark liegen 0,5–0,8 m tiefer als die Umgebung. Bei einem Jahrhundertregen laufen sie voll, und die Häuser bleiben trocken."),
        ("W5", "Kanal",
         "Zum Teltowkanal gibt es nur einen gedrosselten Überlauf mit Wehr. Der Kanal ist Bundeswasserstraße und darf nicht stoßweise belastet werden."),
        ("W6", "Zwei Zustände",
         "Alle Wasserorte sind im Trockenen nutzbar: Die Achse ist Wiese, der Sportpark Spielfeld. Nach Starkregen werden sie für einige Stunden "
         "zu Wasserflächen. Beide Zustände werden gezeigt und gestaltet."),
    ]),
    ("E", "Erschließung und Mobilität", "Kurze Wege, wenig Autos, sichere Querungen.", [
        ("E1", "Komturstraße",
         "Auf der Komturstraße gilt Tempo 30. Am Bahnhof, an der Mitte und an der Achse gibt es erhöhte Querungen mit Tempo 20 im Belag der Plätze. "
         "So wird die Straße kein Riss im Quartier."),
        ("E2", "Innere Wege",
         "Wohnstraßen sind verkehrsberuhigt. Wege für Rettung und Müll sind 3,5 m breit und gleichzeitig Fuß- und Radwege."),
        ("E3", "Stellplätze",
         "Je Wohnung gibt es 0,3 Autostellplätze in den Quartiersgaragen und 2 Radplätze am Haus, dazu Plätze für Lastenräder. "
         "Das Rad ist schneller vor der Tür als das Auto."),
        ("E4", "Bahnhof",
         "Vom Bahnsteig geht es ohne Stufe über den Kreisel auf den Platz. Die Radstation liegt direkt am Platz, damit Umsteigen einfach ist."),
    ]),
    ("H", "Haus und Gestaltung", "Regeln für das einzelne Haus: Höhe, Dach, Fassade, Material.", [
        ("H1", "Geschosshöhen",
         "Das Erdgeschoss ist beim Wohnen 4,2 m hoch, beim Gewerbe 5,0 m (lichte Höhe mindestens 3,25 m). Obergeschosse sind 3,1 m hoch. "
         "Hohe Erdgeschosse lassen sich später leicht umnutzen."),
        ("H2", "Dach",
         "Dächer tragen Grün und Photovoltaik. Über den Rücksprüngen liegen Dachterrassen."),
        ("H3", "Fassade",
         "Fassaden wechseln spätestens alle 20 m in Material, Farbe oder Rhythmus, damit keine langen, gleichen Wände entstehen. "
         "Das Erdgeschoss ist sichtbar höher und offener als die Geschosse darüber."),
        ("H4", "Material",
         "Jedes Quartier hat sein Material: Bahnhof heller Klinker, Q1 Blech und Glas, Q2 helles Holz, Q3 Lärche, Q4 Kalkputz, Q5 Beton und Holz. "
         "So erkennt man, in welchem Teil des Quartiers man ist."),
        ("H5", "Bauweise",
         "Häuser bis 5 G werden bevorzugt in Holz-Hybridbauweise errichtet. Q1 wird als Skelettbau geplant, damit die Gewerbe-Erdgeschosse "
         "später umgebaut werden können."),
    ]),
    ("R", "Rechtliches (kurz)", "Was rechtlich zu klären ist.", [
        ("R1", "Kleingärten",
         "Die Kolonie ist im Kleingartenentwicklungsplan 2030 als Kategorie 1 (dauerhaft gesichert) eingestuft. Für die Bebauung braucht es "
         "eine Änderung des Flächennutzungsplans und Ersatzland für die Gärten."),
        ("R2", "Gebietsart",
         "Für die Mischung aus Wohnen und Arbeiten passt ein Urbanes Gebiet (MU) oder ein Mischgebiet (MI)."),
        ("R3", "Lärm",
         "An der A100 und an der S-Bahn schirmen Riegel ab. Die Wohnungen dort sind durchgesteckt: Schlafräume liegen auf der ruhigen Seite."),
    ]),
]


def kennwerte_md():
    z = ["| Quartier | Häuser | Geschosse | GFZ* | Wohnungen |", "|---|---|---|---|---|"]
    for x in d.values():
        z.append(f"| {x['name']} | {x['haeuser']} | {'/'.join(map(str, x['geschosse']))} G | {x['gfz']:.2f}".replace(".", ",") + f" | ca. {de(round(x['we'], -1))} |")
    return "\n".join(z)


def md():
    o = ["# Regelwerk Konzept I „Grüne Adern“ – Stand 6 (01.12.2026)", "", "## Leitidee", "", LEITIDEE, ""]
    for k, titel, intro, regeln in KAPITEL:
        o += [f"## {k} – {titel}", "", f"*{intro}*", ""]
        for c, t, s in regeln:
            o += [f"### {c} {t}", "", s, ""]
    o += ["## Kennwerte (Stand 6, Geschosse nach G3)", "", kennwerte_md(), "",
          f"Gesamt ca. {de(round(we, -1))} Wohnungen · Kaltluft {KALT} frei · {len(P['abstand'])} Stellen knapp nach B3 (vor allem Q1-Hofecken und Q3-Waldhäuser).",
          "", "*GFZ auf die Hülle der Häuser + 15 m (das PDF enthält keine Feldgrenzen).", "",
          "## Pikto P", "", "`out6/pikto/pikto_P_oeffentlich_privat.svg` (Einzelkacheln für Illustrator in `out6/pikto_ai/P/`).", "",
          "## Schnitte", "", "`out6/schnitt_AA_500.pdf` (Hof · Wasserkette · Hof · Ader) und `out6/schnitt_BB_500.pdf` "
          "(Fingerbecken · Wassergarten · Achse · Gartenstadt), M 1:500."]
    return "\n".join(o) + "\n"


STUFEN = [("öffentlich", "#E3E8CB", "Ader, Achse, Plätze, Wasserkette, Wald, Ufer"), ("halböffentlich", "#F2ECD6", "Hofgärten, Parkfelder, Gemeinschaftsgärten"),
          ("halbprivat", "#F8DEDF", "Gemeinschaftsterrassen, Mietergärten"), ("privat", "#F1BABC", "Wohnung, Balkon, Vorzone 3 m")]


def seite():
    css = open(os.path.join(HIER, "out4", "index.html"), encoding="utf-8").read()
    css = css[css.index("<style>") + 7:css.index("</style>")].split("*/", 1)[1]
    e = html.escape
    nav = "".join(f'<a href="#{k}">{e(t.split(" (")[0])}</a>' for k, t, *_ in KAPITEL)
    kap = ""
    for k, titel, intro, regeln in KAPITEL:
        extra = ""
        if k == "P":
            extra = '<div class="stufen" role="img" aria-label="Vier Stufen von öffentlich bis privat">' + "".join(
                f'<div style="background:{f}"><b>{e(n)}</b><span>{e(b)}</span></div>' for n, f, b in STUFEN) + "</div>"
            extra += ('<figure class="breit"><a href="web/pikto_P.jpg"><img src="web/pikto_P.jpg" alt="Pikto-Reihe P: Zonen im ganzen Quartier, Trichter, '
                      'Schwellen, Wohnen im EG, Hof in Q1, Gartenstadt Q4" loading="lazy"></a><figcaption>Pikto P · öffentlich, halböffentlich, halbprivat, privat</figcaption></figure>')
        regel = "".join(f'<article class="regel"><h3><span>{e(c)}</span>{e(t)}</h3><p>{e(s)}</p></article>' for c, t, s in regeln)
        kap += (f'<section class="band" id="{k}"><div class="wrap"><h2>{k} · {e(titel)}</h2><p class="lead">{e(intro)}</p>{extra}'
                f'<div class="regeln">{regel}</div></div></section>')
    kw = "".join(f'<tr><td>{e(x["name"])}</td><td class="n">{x["haeuser"]}</td><td class="n">{"/".join(map(str, x["geschosse"]))} G</td>'
                 f'<td class="n">{x["gfz"]:.2f}'.replace(".", ",") + f'</td><td class="n">ca. {de(round(x["we"], -1))}</td></tr>' for x in d.values())
    return f'''<!DOCTYPE html>
<html lang="de">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Regelwerk Grüne Adern</title>
<style>
/* VOICE: Satzung im Designsystem „Südring Tempelhof“: jede Regel ein kurzer Absatz – was gilt, woran man es misst, warum.
   IDEA: das Regelwerk als Planwerk – erst die zwei Schnitte als Beweis, dann die Regeln vom Großen ins Kleine.
   PICTURE: die Schnitte A–A und B–B in voller Breite; im Kapitel P ein Band mit den vier Stufen.
   COLOUR and TYPE: Papier, Anthrazit, Altrosa dunkel für Titel; Helvetica.
   LAYOUT: Kopf, Schnitte, dann ein Band je Kapitel mit Regel-Absätzen in zwei Spalten. */
{css}
.regeln{{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:18px 34px;margin-top:18px}}
.regel h3{{font-size:17px;letter-spacing:0;color:var(--ink);margin:0 0 .35em;display:flex;gap:10px;align-items:baseline}}
.regel h3 span{{color:var(--tit);font-size:14px;min-width:2.6em}}
.regel p{{margin:0;max-width:68ch}}
.stufen{{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:2px;margin:16px 0 6px}}
.stufen div{{padding:12px 14px;color:#1E2022}}.stufen b{{display:block;font-size:15px}}.stufen span{{font-size:13px}}
@media(max-width:800px){{.regeln,.stufen{{grid-template-columns:minmax(0,1fr)}}}}
</style>
</head>
<body>
<nav class="nav scroll" aria-label="Abschnitte"><a href="#schnitte">Schnitte</a>{nav}<a href="#kennwerte">Kennwerte</a></nav>
<section class="band"><div class="wrap">
<h1>Regelwerk Konzept I „Grüne Adern“</h1>
<p class="lead">{e(LEITIDEE)}</p>
<p class="mut">Stand 6, 01.12.2026 · gilt für das ganze Gebiet, vom Gesamtgebiet (G) bis zum Haus (H). Neu: Kapitel P regelt öffentlich, halböffentlich und privat.</p>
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
<p class="mut">Gesamt ca. {de(round(we, -1))} Wohnungen · Kaltluft {KALT} frei · {len(P["abstand"])} Stellen knapp nach B3. GFZ auf die Hülle der Häuser + 15 m.</p>
</div></section>
</body>
</html>
'''


if __name__ == "__main__":
    open(os.path.join(HIER, "REGELWERK.md"), "w", encoding="utf-8").write(md())
    open(os.path.join(HIER, "out6", "regelwerk.html"), "w", encoding="utf-8").write(seite())
    n = sum(len(r) for *_, r in KAPITEL)
    print("REGELWERK.md + out6/regelwerk.html,", n, "Regeln in", len(KAPITEL), "Kapiteln,", len(md().split()), "Wörter")
