"""
Stand 5 – Seite out5/index.html aus pruefung.json, vorschlaege.json, nutzung_q2.json (CSS wie Stand 4).
Aufruf: python3 stand5_seite.py   (nach stand5_pruefung, stand5_vorschlag, stand5_nutzung, piktos5 und den Web-Bildern)
"""
import html, json, os, re
from collections import Counter

HIER = os.path.dirname(os.path.abspath(__file__))
O5 = os.path.join(HIER, "out5")
RAW = "https://github.com/louisecharlotte51-del/ADHS-assistant-/raw/claude/stoic-fermat-pe2j98/stadtquartier-bergfrieden/konzept1/"
e = html.escape
de = lambda v, k=2: f"{v:,.{k}f}".replace(",", " ").replace(".", ",").replace(" ", ".")


def main():
    css = open(os.path.join(HIER, "out4", "index.html"), encoding="utf-8").read()
    css = css[css.index("<style>") + 7:css.index("</style>")].split("*/", 1)[1]
    P = json.load(open(os.path.join(O5, "pruefung.json")))
    V = json.load(open(os.path.join(O5, "vorschlaege.json")))
    N = json.load(open(os.path.join(O5, "nutzung_q2.json")))
    TY = json.load(open(os.path.join(O5, "typologie_q2.json")))
    d, R, pr = P["pruefung"]["dichte"], P["regen"], P["pruefung"]
    we = sum(x["we"] for x in d.values())
    gewerbe = d["1"]["gewerbe_eg"]
    stellen = len(pr["abstand"])
    je_feld = Counter(x["felder"][0] for x in pr["abstand"])
    dichte = "".join(f'<tr><td>{e(x["name"])}</td><td class="n">{x["haeuser"]}</td><td class="n">{"/".join(map(str, x["geschosse"]))} G</td>'
                     f'<td class="n">{de(x["grz"])}</td><td class="n">{de(x["gfz"])}</td><td class="n">ca. {de(round(x["we"], -1), 0)}</td></tr>' for x in d.values())
    regen = ""
    for k, vorschlag in (("A", "Wasserplatz 600 m² (2)"), ("1", "4 Hof-Regengärten je 250–330 m² (7)"), ("2", "nimmt den Überlauf aus Q1 auf"),
                         ("3", "Waldtümpel 200 m² (8)"), ("4", "Gartenteich 300 m² + 2 Regengärten (9)"), ("5", "letzter Puffer vor dem Kanal (10)")):
        r = R[k]
        s = r.get("saldo_m3")
        s = "Puffer" if s is None else (f"+{s}" if s > 0 else f"−{-s}")
        bed = f'{r["bedarf_m3"]} m³' if "bedarf_m3" in r else "–"
        regen += f'<tr><td>{e(r["name"])}</td><td class="n">{bed}</td><td class="n">{r["teich_m2"]} m² → {r["speicher_m3"]} m³</td><td class="n">{s}</td><td>{e(vorschlag)}</td></tr>'
    vor = "".join(f'<li><b>{e(v["titel"])}.</b> {e(v["text"])}</li>' for v in V)
    tv = {"A": "Sockel + Köpfe / Werkstatt-Kamm", "B": "Sockel + Köpfe / Hofgruppen", "C": "Sockel + Köpfe / Tischhäuser"}
    typ = "".join(f'<tr><td>{k} {e(tv[k])}</td><td class="n">{v["haeuser"]}</td><td class="n">{de(v["bgf"], 0)} m²</td>'
                  f'<td class="n">{de(v["nicht_wohnen"], 0)} m²</td><td class="n">ca. {v["we"]}</td><td class="n">{len(v["knapp"]) or "keine"}</td></tr>'
                  for k, v in TY["varianten"].items())
    typ += f'<tr><td>heute (dein Plan)</td><td class="n">6</td><td class="n">{de(TY["heute"]["bgf"], 0)} m²</td><td class="n">0 m²</td><td class="n">ca. {TY["heute"]["we"]}</td><td class="n">–</td></tr>'
    nutz = "".join(f'<tr><td>{e(x["nr"])} {e(x["name"])}</td><td>{e(x["eg"])}</td><td>{e(x["oben"])}</td></tr>' for x in N)
    seite = f'''<!DOCTYPE html>
<html lang="de">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Konzept I Stand 5</title>
<style>
/* VOICE: Planblatt im Designsystem „Südring Tempelhof“: kurze Sätze, Befund vor Bild.
   IDEA: dein Plan mit einer Vorschlagsebene obendrauf – wie Transparentpapier über der Zeichnung.
   PICTURE: der Vorschlagsplan groß, danach Prüfung, Treffpunkt, Wasser, Piktos.
   COLOUR and TYPE: wie Stand 4: Papier, Anthrazit, Altrosa dunkel für Titel, Aqua nur für Wasser; Helvetica.
   LAYOUT: Kopf mit Plan, Bänder je Thema, Tabellen volle Breite. */
{css}
.ok{{color:#5E8898;font-weight:700}}.warn{{color:#8F4F56;font-weight:700}}
.t1{{max-width:360px}}
</style>
<script>new MutationObserver(()=>{{for(const c of document.querySelectorAll('.stack td:not([data-l])')){{let i=0,p=c;while(p=p.previousElementSibling)i+=p.colSpan;c.dataset.l=c.closest('table').rows[0].cells[i]?.textContent||''}}}}).observe(document,{{childList:true,subtree:true}})</script>
</head>
<body>
<nav class="nav scroll" aria-label="Abschnitte"><a href="#plan">Plan</a><a href="#pruefung">Prüfung</a><a href="#typologien">Typologien 2.1/2.2</a><a href="#treffpunkt">Nutzungen 2.1/2.2</a><a href="#wasser">Wasser</a><a href="#vorschlaege">Vorschläge</a><a href="#piktos">Piktos</a><a href="#fragen">Offene Fragen</a></nav>

<section class="band" id="plan"><div class="wrap kopf">
<figure><a href="web/vorschlagsplan.jpg"><img src="web/vorschlagsplan.jpg" alt="Dein Vectorworks-Plan mit Vorschlagsebene: Bahnhofsrahmen, Wasserplatz, Werkhof, Sportpark, Waldlichtung, Quartiersplatz, Regengärten, Fingerbecken"></a><figcaption>Dein Plan (30.11.) + Vorschlagsebene · Nummern = Liste unten · Bild antippen für groß</figcaption></figure>
<div>
<h1>Stand 5: dein Plan, geprüft und ergänzt</h1>
<p class="lead">Dein Entwurf bleibt unverändert. Prüfung und Vorschläge liegen als eigene Ebene darüber. Geschosse jetzt mit deinen roten Zahlen.</p>
<div class="zahlen">
<div><b>ca. {de(round(we, -1), 0)}</b><span>Wohnungen Q1–Q4</span></div>
<div><b>{de(round(gewerbe, -2), 0)} m²</b><span>Gewerbe im EG von Q1</span></div>
<div><b>{pr["schneise_min"]} m</b><span>Kaltluftschneise Komturstraße frei</span></div>
<div><b>{stellen}</b><span>Stellen mit knappen Abständen</span></div>
</div>
<div class="jetzt"><b>Als Nächstes:</b> Typologie für 2.1 wählen (A, B oder C) und Nutzungen N1–N6 auswählen. Danach Plan als DXF/DWG aus Vectorworks – dann zeichne ich alles exakt in deine Geometrie.</div>
<div class="dl"><a href="{RAW}out5/vorschlagsplan.svg" target="_blank" rel="noopener">Vorschlagsplan als SVG (Ebenen)</a><a href="{RAW}out5/nutzung_q2.svg" target="_blank" rel="noopener">Nutzungsplan 2.1/2.2 als SVG</a><a href="{RAW}STAND5_vorschlaege.md" target="_blank" rel="noopener">Text zum Nachlesen</a></div>
<p class="mut">Downloads öffnen sich über GitHub (eingeloggt).</p>
</div></div></section>

<section class="band" id="pruefung"><div class="wrap">
<h2>Prüfung deiner Häuser</h2>
<p class="lead">Kaltluft und Dichte passen. Eng wird es an Block-Ecken in Q1, bei den Waldhäusern in 3.1 und bei zwei kleinen Häusern in Q4.</p>
<div class="scroll"><table>
<thead><tr><th>Quartier</th><th>Häuser</th><th>Geschosse</th><th>GRZ</th><th>GFZ</th><th>Wohnungen</th></tr></thead>
<tbody>{dichte}</tbody></table></div>
<p class="mut">Geschosse: deine roten Zahlen (1.4 Süd 5 und 6, Wald 3 und 4). Sonst Q1 6 G, Q2 5 G, Q3 3 G (große Häuser 4 G), Q4 4 G, Anbauten 2 G.
Q1 als Gewerbehof gerechnet: EG volle Tiefe (gemessen 15–19 m) als Gewerbe, Obergeschosse 3 m schmaler als Wohnen. Flächen bezogen auf die Stand-4-Felder.</p>
<div class="zwei breit"><div>
<h3>DIE DEUTLICHSTEN ABSTÄNDE (0,4 H JE SEITE, BAUO BLN §6)</h3>
<ul class="kurz">
<li><span class="warn">1.1, 1.2, 1.4, 1.5:</span> Block-Ecken 5,7–8,3 m, nötig 15,8 m (6 G) → Ecke schließen oder weiter öffnen. Der Rücksprung oben hilft auf der Hofseite.</li>
<li><span class="warn">3.1:</span> {je_feld.get("3.1", 0)} Stellen zwischen den kleinen Waldhäusern (3 G brauchen 8,3 m) → Häuser paarweise koppeln oder Gruppen lockern.</li>
<li><span class="warn">4.1 und 4.2:</span> 5,0–6,4 m → die zwei kleinen Häuser in 4.2 zu einer Zeile verbinden.</li>
<li><span class="ok">Kaltluft:</span> zwischen 2.2 und 4.2 bleiben {pr["schneise_min"]}–{pr["schneise_median"]} m frei. Das reicht.</li>
</ul>
<p class="mut">Gemessen wird der kürzeste Abstand. An offenen Ecken stehen die Wände oft nicht gegenüber – dort ist es weniger kritisch.</p>
</div>
<figure class="t1"><img src="web/pikto_T1.jpg" alt="Schnitt Gewerbehof: EG 18 m Gewerbe, darüber Wohnen 15 m tief, 3 m Terrasse zum Hof" loading="lazy"><figcaption>T1 · dein Gewerbehof im Schnitt</figcaption></figure>
</div>
</div></section>

<section class="band" id="typologien"><div class="wrap">
<h2>Typologien am Quartiersplatz: vom Gewerbe zum Wald</h2>
<p class="lead">Die Körnung wird von Feld zu Feld feiner. 2.2 nimmt die Platzkante mit einem Sockel und drei Köpfen. 2.1 ist ein Werkstatt-Kamm, der nach Süden abtreppt und sich in Punkthäuser auflöst.</p>
<figure><a href="web/typologie_q2.jpg"><img src="web/typologie_q2.jpg" alt="Plan 2.1 und 2.2: drei T-Häuser 6-5-4 Geschosse mit Punkthäusern im Süden, Sockel mit drei Köpfen 4-5-6 Geschosse" loading="lazy"></a><figcaption>Variante A auf deinem Detailbild · Zahlen = Geschosse · deine Häuser blass dahinter</figcaption></figure>
<figure class="breit"><img src="web/pikto_M.jpg" alt="Morph in sechs Axonometrien: Gewerbehof, Sockel und Köpfe, Werkstatt-Kamm, Waldhäuser, Alternativen Hofgruppen und Tischhäuser" loading="lazy"><figcaption>M · Morph-Reihe, M5 und M6 sind Alternativen für 2.1</figcaption></figure>
<ul class="kurz breit">
<li><b>2.2 Sockel + Köpfe:</b> eingeschossiger Sockel über das ganze Feld (Markthalle, Saal – N1/N2), Dach als Garten nach Süden mit Sitzstufen zum Platz. Darauf drei Köpfe, zur Komturstraße hin höher: 4 · 5 · 6 G.</li>
<li><b>2.1 Werkstatt-Kamm:</b> drei T-Häuser. Kopf im Norden 6 G wie Q1, der Stiel treppt nach Süden auf 5 und 4 G ab, im EG Werkstätten und Ateliers (kleines Gewerbe als Fortsetzung von Q1). Am Ende steht ein Punkthaus 3 G wie im Wald. Zwischen den Stielen 25 m öffentliche Gartengassen zum Park. Kita im Ost-Stiel, dein Kiosk bleibt.</li>
<li><b>Regeln erfüllt:</b> Stiele Nord–Süd (Kaltluft frei, Gärten mit Ost- und Westsonne), Abstände 0,4 H überall eingehalten, Köpfe stehen auf der Feldkante zum Platz (B1), Gassen öffentlich (B2, Z1).</li>
</ul>
<div class="scroll breit"><table>
<thead><tr><th>Variante</th><th>Baukörper</th><th>BGF</th><th>Werkstatt, Markt, Kita</th><th>Wohnungen</th><th>Abstände knapp</th></tr></thead>
<tbody>{typ}</tbody></table></div>
<p class="mut">A hat 9 % weniger Baumasse als dein Plan, dafür mehr Arbeiten im Quartier. B und C sind lockerer (ca. −40 %) – eher als Bild für die Haltung, oder mit 1–2 Geschossen mehr.</p>
</div></section>

<section class="band" id="treffpunkt"><div class="wrap">
<h2>Nutzungen am Quartiersplatz: Vorschlag für 2.1 und 2.2</h2>
<p class="lead">Unten öffentlich, oben Wohnen. Die sechs Nutzungen sind ein Angebot – nimm, was passt, und tausch den Rest.</p>
<figure><a href="web/nutzung_q2.jpg"><img src="web/nutzung_q2.jpg" alt="Nutzungsplan 2.1 und 2.2: Markthaus, Quartiershaus, Lernhaus, Kita im Park, Generationenhaus, Kiosk am Teich" loading="lazy"></a><figcaption>Auf deinem Detailbild · N1–N6</figcaption></figure>
<div class="scroll breit"><table class="stack">
<thead><tr><th>Haus</th><th>Erdgeschoss</th><th>Darüber</th></tr></thead>
<tbody>{nutz}</tbody></table></div>
<figure class="breit"><img src="web/pikto_N.jpg" alt="Piktos N1–N6 als Ansichten: öffentliche Erdgeschosse farbig, darüber Wohnen" loading="lazy"><figcaption>N · Ansichten für das Blatt</figcaption></figure>
</div></section>

<section class="band" id="wasser"><div class="wrap">
<h2>Regenwasser: ja, kleinere Becken lohnen sich</h2>
<p class="lead">Q2 hat Speicher übrig, Bahnhof, Q1, Q3 und Q4 haben zu wenig. Vier kleine Becken gleichen das aus, der Rest läuft über die Ader ins Fingerbecken.</p>
<div class="scroll"><table class="stack">
<thead><tr><th>Bereich</th><th>Bedarf</th><th>Teiche heute</th><th>Saldo m³</th><th>Vorschlag</th></tr></thead>
<tbody>{regen}</tbody></table></div>
<p class="mut">Überschlag: 30 mm Starkregen, Gründach Abflussbeiwert 0,5, Wege 0,6, Teiche speichern 0,5 m über Dauerwasser. Faustregel Regengarten 5–7 % der befestigten Fläche. Echte Bemessung später mit KOSTRA-DWD.</p>
</div></section>

<section class="band" id="vorschlaege"><div class="wrap">
<h2>Vorschläge im Plan (Nummern wie im Plan)</h2>
<ol class="kurz">{vor}</ol>
</div></section>

<section class="band" id="piktos"><div class="wrap reihe">
<h2>Piktos</h2>
<p class="lead">Vier Reihen im Designsystem von Stand 4. Jede Kachel liegt auch einzeln für Illustrator vor (out5/pikto_ai).</p>
<figure><img src="web/pikto_K.jpg" alt="Herzkreislauf: Herz, Lunge, Arterien, Kapillaren, Venen und Niere, Organe" loading="lazy"><figcaption>K · Herzkreislauf – das Konzept in sechs Bildern</figcaption></figure>
<figure><img src="web/pikto_W.jpg" alt="Wasser: trocken, nach Starkregen, Kaskade, Retentionsweg, Hof-Regengarten, Fingerbecken" loading="lazy"><figcaption>W · Wasser trocken und nach Starkregen</figcaption></figure>
<figure><img src="web/pikto_S.jpg" alt="Sonderflächen: Bahnhofsplatz, Wasserplatz, Werkhof, Sportpark, Waldlichtung, Quartiersplatz" loading="lazy"><figcaption>S · Was auf die rosa Flächen kommt</figcaption></figure>
</div></section>

<section class="band" id="fragen"><div class="wrap">
<h2>Offene Fragen an dich</h2>
<ul class="kurz">
<li><b>Q1:</b> Stimmen 6 Geschosse für alle Blöcke außer 1.4 Süd?</li>
<li><b>Typologie:</b> A, B oder C für 2.1? (2.2 Sockel + Köpfe bei allen gleich)</li>
<li><b>Nutzungen:</b> Welche von N1–N6 nimmst du für 2.1 und 2.2?</li>
<li><b>Export:</b> Kannst du den Plan als DXF oder DWG aus Vectorworks exportieren?</li>
</ul>
</div></section>
</body>
</html>
'''
    assert not re.search(r"\{[a-z_]+\}", seite), "Platzhalter übrig"
    open(os.path.join(O5, "index.html"), "w", encoding="utf-8").write(seite)
    print(os.path.join(O5, "index.html"), we, "WE", stellen, "Stellen")


if __name__ == "__main__":
    main()
