// SVG mit mm-Maßen -> maßstabsgetreue PDF-Seite: node svg_pdf.js out_dir datei1.svg ...
const {chromium}=require('playwright');const fs=require('fs');const path=require('path');
(async()=>{const [,,od,...files]=process.argv;const b=await chromium.launch();
for(const f of files){const svg=fs.readFileSync(f,'utf8');const w=svg.match(/width="([\d.]+)mm"/)[1],h=svg.match(/height="([\d.]+)mm"/)[1];
const p=await b.newPage();await p.setContent(`<html><head><style>@page{margin:0}body{margin:0}</style></head><body>${svg}</body></html>`);
await p.waitForTimeout(200);await p.pdf({path:path.join(od,path.basename(f).replace('.svg','.pdf')),width:w+'mm',height:h+'mm',printBackground:true,margin:{top:'0',bottom:'0',left:'0',right:'0'}});await p.close()}
await b.close()})()
