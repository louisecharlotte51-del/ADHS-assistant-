// SVG (mit mm-Größe) auf feste Pixelbreite rendern: node shot2.js breite out.png datei.svg
const {chromium}=require('playwright');const fs=require('fs');
(async()=>{const [,,breite,out,f]=process.argv;const b=await chromium.launch();
const svg=fs.readFileSync(f,'utf8');const vb=svg.match(/viewBox="0 0 ([\d.]+) ([\d.]+)"/);const r=vb[2]/vb[1];
const p=await b.newPage({viewport:{width:+breite,height:Math.ceil(+breite*r)}});
await p.setContent(`<html><body style="margin:0"><img src="data:image/svg+xml;base64,${Buffer.from(svg).toString('base64')}" style="width:${breite}px;display:block"></body></html>`);
await p.waitForTimeout(300);await p.screenshot({path:out});await b.close()})()
