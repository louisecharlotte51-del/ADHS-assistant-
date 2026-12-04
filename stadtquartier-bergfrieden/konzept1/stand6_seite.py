"""
Stand 6 – Seite out6/index.html aus pruefung6.json (CSS wie Stand 4/5). Aufruf: python3 stand6_seite.py   (nach piktos6 + Web-Bildern)
"""
import html, json, os
from collections import Counter

HIER = os.path.dirname(os.path.abspath(__file__))
O6 = os.path.join(HIER, "out6")
RAW = "https://github.com/louisecharlotte51-del/ADHS-assistant-/raw/claude/stoic-fermat-pe2j98/stadtquartier-bergfrieden/konzept1/"
e = html.escape
de = lambda v, k=2: f"{v:,.{k}f}".replace(",", " ").replace(".", ",").replace(" ", ".")


def main():
    css = open(os.path.join(HIER, "out4", "index.html"), encoding="utf-8").read()
    css = css[css.index("<style>") + 7:css.index("</style>")].split("*/", 1)[1]
    P = json.load(open(os.path.join(O6, "pruefung6.json")))
    d, R = P["dichte"], P["regen"]
    we = sum(x["we"] for x in d.values())
    je_q = Counter(x["q"][0] for x in P["abstand"])
    dichte = "".join(f'<tr><td>{e(x["name"])}</td><td class="n">{x["haeuser"]}</td><td class="n">{"/".join(map(str, x["geschosse"]))} G</td>'
                     f'<td class="n">{de(x["gfz"])}</td><td class="n">{de(x["bgf"], 0)} m²</td><td class="n">ca. {de(round(x["we"], -1), 0)}</td></tr>' for x in d.values())
    regen = "".join(f'<tr><td>{e(r["name"])}</td><td class="n">{r["bedarf_m3"]} m³</td><td class="n">{r["teich_m2"]} m² → {r["speicher_m3"]} m³</td>'
                    f'<td class="n">{("+" if r["saldo_m3"] > 0 else "−") + str(abs(r["saldo_m3"]))}</td></tr>' for r in R.values())
    bed, sp = sum(r["bedarf_m3"] for r in R.values()), sum(r["speicher_m3"] for r in R.values())
    pikto = [("K", "Herzkreislauf – das Konzept auf deinem Plan"), ("W", "Wasser trocken und nach Starkregen"), ("S", "Besondere Orte"),
             ("M", "Vom Gewerbe zum Wald – deine Häuser als Volumen"), ("P", "Öffentlich, halböffentlich, privat")]
    seite = f'''<!DOCTYPE html>
<html lang="de">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Konzept I Stand 6</title>
<style>
/* VOICE: Planblatt im Designsystem „Südring Tempelhof“: kurze Sätze, Befund vor Bild.
   IDEA: dein überarbeiteter Plan als Modell, geprüft, und das Konzept neu darauf gezeichnet.
   PICTURE: Luftbild des 3D-Modells, danach Kennwerte und vier Pikto-Reihen.
   COLOUR and TYPE: wie Stand 4/5: Papier, Anthrazit, Altrosa dunkel für Titel, Aqua nur für Wasser; Helvetica.
   LAYOUT: Kopf mit Bild, Bänder je Thema. */
{css}
.ok{{color:#5E8898;font-weight:700}}.warn{{color:#8F4F56;font-weight:700}}
</style>
</head>
<body>
<nav class="nav scroll" aria-label="Abschnitte"><a href="#modell">Modell</a><a href="#pruefung">Prüfung</a><a href="#wasser">Regen</a><a href="#piktos">Konzept-Piktos</a><a href="#fragen">Offene Fragen</a></nav>

<section class="band" id="modell"><div class="wrap kopf">
<figure><a href="web/luft.jpg"><img src="web/luft.jpg" alt="Luftbild des 3D-Modells: Kreisel-Bahnhof, vier Höfe in Q1, Wasserkette, Park, Gartenstadt, Waldhäuser, Wassergarten und Fingerbecken"></a><figcaption>3D-Modell aus deinem Plan „Grüne Adern CAD“ · Rosa = Gewerbe im EG</figcaption></figure>
<div>
<h1>Stand 6: dein überarbeiteter Plan als Modell</h1>
<p class="lead">Ich habe deinen neuen Plan eingelesen, gebaut und geprüft. Das Konzept „Herzkreislauf“ ist neu auf deinen Plan gezeichnet.</p>
<div class="zahlen">
<div><b>ca. {de(round(we, -1), 0)}</b><span>Wohnungen gesamt</span></div>
<div><b>{de(round(d["1"]["gewerbe_eg"], -2), 0)} m²</b><span>Gewerbe im EG der Höfe</span></div>
<div><b>{P["schneise_min"]} m</b><span>Kaltluftschneise an der Ader frei</span></div>
<div><b>{len(P["abstand"])}</b><span>Stellen mit knappen Abständen</span></div>
</div>
<div class="jetzt"><b>Als Nächstes:</b> Geschosse prüfen (Tabelle unten) – sie sind aus Stand 5 übernommen.</div>
<div class="dl"><a href="{RAW}out6/konzept1_stand6.3dm" target="_blank" rel="noopener">3D als Rhino (.3dm)</a><a href="{RAW}out6/konzept1_stand6.blend" target="_blank" rel="noopener">3D als Blender</a><a href="{RAW}STAND6.md" target="_blank" rel="noopener">Text zum Nachlesen</a></div>
<p class="mut">Downloads öffnen sich über GitHub (eingeloggt).</p>
</div></div></section>

<section class="band" id="pruefung"><div class="wrap">
<h2>Prüfung und Kennwerte</h2>
<p class="lead">Kaltluft passt. Eng wird es an den Hofecken in Q1 und zwischen den kleinen Waldhäusern in Q3.</p>
<div class="scroll"><table>
<thead><tr><th>Quartier</th><th>Häuser</th><th>Geschosse</th><th>GFZ</th><th>BGF</th><th>Wohnungen</th></tr></thead>
<tbody>{dichte}</tbody></table></div>
<p class="mut">Geschosse aus Stand 5: Q1 6 G (EG 5 m Gewerbe, Obergeschosse 3 m vom Hof zurück), Q2 5, Q3 3 (große Häuser 4), Q4 4 (Anbauten 2), 5.1 und Bahnhof 4–5.
GFZ bezogen auf die Hülle der Häuser + 15 m, weil dein PDF keine Feldgrenzen enthält – deshalb nicht 1:1 mit Stand 5 vergleichbar.</p>
<ul class="kurz breit">
<li><span class="warn">Q1 Höfe ({je_q.get("1", 0)} Stellen):</span> Hofecken 6–8 m, nötig 15,8 m bei 6 G → Ecken schließen oder weiter öffnen. Der Rücksprung oben hilft zur Hofseite.</li>
<li><span class="warn">Q3 Waldhäuser ({je_q.get("3", 0)} Stellen):</span> 6–7 m, nötig 9,6–10,8 m → je zwei koppeln oder Gruppen lockern.</li>
<li><span class="warn">Q4 Gartenstadt ({je_q.get("4", 0)} Stellen):</span> kleine Anbauten nah an den Zeilen – mit 2 G meist unkritisch.</li>
<li><span class="ok">Kaltluft:</span> zwischen den Häusern an der Ader bleiben {P["schneise_min"]}–{P["schneise_median"]} m frei.</li>
</ul>
</div></section>

<section class="band" id="wasser"><div class="wrap">
<h2>Regenwasser</h2>
<p class="lead">Die Teiche halten ca. {de(sp, 0)} m³ von {de(bed, 0)} m³ Starkregen. Den Rest nehmen Ader und Fingerbecken ({de(P["becken_m2"], 0)} m²) auf – oder Mulden in Q2 und Q4.</p>
<div class="scroll"><table>
<thead><tr><th>Bereich</th><th>Bedarf</th><th>Teiche</th><th>Saldo m³</th></tr></thead>
<tbody>{regen}</tbody></table></div>
<p class="mut">Überschlag wie Stand 5: 30 mm Starkregen, Gründach 0,5, Wege 0,6, Teiche 0,5 m Einstau. Wasserkette zählt zu Q1, weil sie zwischen den Höfen liegt.</p>
</div></section>

<section class="band" id="piktos"><div class="wrap reihe">
<h2>Konzept-Piktos auf deinem Plan</h2>
<p class="lead">Alle Kacheln sind aus deiner echten Geometrie gezeichnet. Jede liegt auch einzeln für Illustrator vor (out6/pikto_ai).</p>
{"".join(f'<figure><img src="web/pikto_{k}.jpg" alt="{e(t)}" loading="lazy"><figcaption>{k} · {e(t)}</figcaption></figure>' for k, t in pikto)}
</div></section>

<section class="band" id="fragen"><div class="wrap">
<h2>Offene Fragen an dich</h2>
<ul class="kurz">
<li><b>Geschosse:</b> Stimmen Q1 6, Q2 5, Q3 3–4, Q4 4, 5.1 4 und Bahnhof 5?</li>
<li><b>Bahnhofshäuser:</b> Die drei Häuser nordöstlich an der A100 (Nordost) – Werkhof/Garage oder Wohnen?</li>
<li><b>Export:</b> DXF aus Vectorworks wäre genauer als das PDF (Feldgrenzen, Höhen).</li>
</ul>
</div></section>
</body>
</html>
'''
    open(os.path.join(O6, "index.html"), "w", encoding="utf-8").write(seite)
    print(os.path.join(O6, "index.html"), we, "WE")


if __name__ == "__main__":
    main()
