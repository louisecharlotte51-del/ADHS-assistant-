'use strict';
/* Zentrale – UI. Reine Logik steht in logic.js (Global `Logic`). Daten nur lokal. */

const STORE_KEY = 'zentrale-v1';
const AREAS = [
  { id: 'uni', name: 'Uni' },
  { id: 'arbeit', name: 'Arbeit' },
  { id: 'privat', name: 'Privat' },
  { id: 'partei', name: 'Partei' },
  { id: 'adhs', name: 'ADHS-Projekt' },
];
const WORK_DAYS = [0, 3]; // Montag, Donnerstag (Drees & Sommer)
const PRAISE = ['Stark.', 'Geschafft.', 'Ein Ding weniger.', 'Gut gemacht.', 'Das zählt.'];
const DAYNAMES = ['Montag', 'Dienstag', 'Mittwoch', 'Donnerstag', 'Freitag', 'Samstag', 'Sonntag'];

const $ = (sel) => document.querySelector(sel);
const esc = (s) => String(s).replace(/[&<>"']/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
const uid = () => Date.now().toString(36) + Math.random().toString(36).slice(2, 7);
const today = () => new Date().toLocaleDateString('sv');
const pick = (a) => a[Math.floor(Math.random() * a.length)];
// Eigene Namen aus den Einstellungen; IDs und Farben bleiben fest
const areas = () => { const n = getCfg().names || {}; return AREAS.map((a) => ({ ...a, name: n[a.id] || a.name })); };
const area = (id) => areas().find((a) => a.id === id) || areas()[0];
const facts = (arr) => arr.filter(Boolean).map((x) => `<span>${esc(x)}</span>`).join('');
const chip = (id) => `style="--chip:var(--${area(id).id})"`;

/* ---------- Speicher ---------- */

function load() {
  try {
    const s = JSON.parse(localStorage.getItem(STORE_KEY));
    if (s && Array.isArray(s.tasks)) return s;
  } catch (e) { /* leer oder blockiert */ }
  return { tasks: [] };
}
let state = load();
function save() {
  try { localStorage.setItem(STORE_KEY, JSON.stringify(state)); } catch (e) { toast('Speichern nicht möglich (Privatmodus?)'); }
}
const find = (id) => state.tasks.find((t) => t.id === id);
function touch(t) { t.updatedAt = Date.now(); save(); }

/* ---------- Einstellungen (nur dieses Gerät, nicht im Backup) ---------- */

const CFG_KEY = 'zentrale-cfg-v1';
function getCfg() { try { return JSON.parse(localStorage.getItem(CFG_KEY)) || {}; } catch (e) { return {}; } }
function setCfg(c) { try { localStorage.setItem(CFG_KEY, JSON.stringify(c)); } catch (e) { toast('Speichern nicht möglich'); } }

/* ---------- Apple-Kalender (nur lesen, über den Connector) ---------- */

const CAL_KEY = 'zentrale-cal-v1';
let cal = (() => { try { return JSON.parse(localStorage.getItem(CAL_KEY)) || { at: 0, events: [] }; } catch (e) { return { at: 0, events: [] }; } })();
async function syncCalendar(force) {
  const base = getCfg().splitUrl;
  if (!base || (!force && Date.now() - cal.at < 15 * 60000)) return;
  try {
    const res = await fetch(base.replace('/split/', '/calendar/') + '?days=8');
    const data = await res.json().catch(() => ({}));
    if (!res.ok) throw new Error(data.error || `Fehler ${res.status}`);
    cal = { at: Date.now(), events: data.events || [] };
  } catch (e) {
    cal = { ...cal, error: e instanceof TypeError ? 'Keine Verbindung – zeige zuletzt geladene Termine.' : e.message };
  }
  try { localStorage.setItem(CAL_KEY, JSON.stringify(cal)); } catch (e) { /* ignorieren */ }
  if (view === 'now' || view === 'week') render();
}
const hhmm = (iso) => new Date(iso).toLocaleTimeString('de-DE', { hour: '2-digit', minute: '2-digit' });
const eventItem = (ev) => `<div class="item ev" style="--chip:var(--adhs)"><span class="t"><b><span class="time">${ev.ganztaegig ? 'ganztägig' : esc(hhmm(ev.startIso))}</span>${esc(ev.titel || '(ohne Titel)')}</b><span class="m">${facts([ev.ort, ev.kalender])}</span></span><span class="tag" style="--chip:var(--adhs)">${svg('week')}Termin</span></div>`;

/* ---------- Zustand der Ansicht ---------- */

let view = 'now';
let skip = [];
let lastArea = 'uni';

/* ---------- Aufgaben-Aktionen ---------- */

function addTask(title, areaId, dueKey) {
  const t = title.trim();
  if (!t) return null;
  const due = dueKey === 'today' ? today() : dueKey === 'tomorrow' ? Logic.addDays(today(), 1) : dueKey === 'week' ? Logic.addDays(today(), 7) : undefined;
  const task = { id: uid(), area: areaId, title: t.slice(0, 120), status: 'todo', steps: [], createdAt: Date.now(), updatedAt: Date.now() };
  if (due) task.due = due;
  state.tasks.push(task);
  save();
  return task;
}

function completeTask(t) {
  if (t.repeat && t.due) {
    t.due = Logic.nextDue(t.due, t.repeat);
    t.steps.forEach((s) => { s.done = false; });
    t.status = 'todo';
  } else {
    t.status = 'done';
    t.doneAt = today();
    t.steps.forEach((s) => { s.done = true; });
  }
  touch(t);
  toast(pick(PRAISE));
}

function doneStep(t) {
  const s = t.steps.find((x) => !x.done);
  if (s) {
    s.done = true;
    s.doneAt = today();
    if (t.status === 'todo') t.status = 'doing';
    touch(t);
    if (t.steps.every((x) => x.done)) completeTask(t);
    else toast(pick(PRAISE));
  } else {
    completeTask(t);
  }
}

/* ---------- Bausteine ---------- */

function quickAdd(fixedArea) {
  const sel = fixedArea ? `<input type="hidden" name="area" value="${fixedArea}">`
    : `<select name="area" aria-label="Bereich">${areas().map((a) => `<option value="${a.id}"${a.id === lastArea ? ' selected' : ''}>${esc(a.name)}</option>`).join('')}</select>`;
  return `<form class="capture" data-quick autocomplete="off">
    <div class="add">${svg('pen')}<input type="text" name="title" maxlength="120" placeholder="Was geht dir im Kopf rum?" enterkeyhint="done" aria-label="Neue Aufgabe"><button class="addbtn" type="submit" aria-label="Aufschreiben">${svg('plus')}</button></div>
    <div class="opts">${sel}<select name="due" aria-label="Frist"><option value="">Ohne Frist</option><option value="today">Heute</option><option value="tomorrow">Morgen</option><option value="week">In 1 Woche</option></select></div>
  </form>`;
}

function taskItem(t, opts = {}) {
  const td = today();
  const late = t.due && t.due < td && t.status !== 'done';
  const steps = t.steps || [];
  const doneN = steps.filter((s) => s.done).length;
  const meta = facts([t.due ? Logic.dueLabel(t.due, td) : '', steps.length ? `Schritt ${Math.min(doneN + 1, steps.length)} von ${steps.length}` : '', t.repeat ? (t.repeat === 'weekly' ? 'jede Woche' : 'jeden Monat') : '']);
  return `<button class="item${late ? ' late' : ''}${t.status === 'done' ? ' done' : ''}" ${chip(t.area)} data-open="${t.id}">
    <span class="t"><b>${esc(t.title)}</b><span class="m">${meta}</span></span>
    ${opts.tag ? `<span class="tag" ${chip(t.area)}>${svg(t.area)}${esc(area(t.area).name)}</span>` : ''}
  </button>`;
}

/* ---------- Ansichten ---------- */

function greet() {
  const h = new Date().getHours();
  return h < 11 ? 'Guten Morgen' : h < 18 ? 'Hallo' : 'Guten Abend';
}

// Heute abgehakte Schritte; eine Aufgabe ohne Schritte zählt als einer
const doneToday = () => {
  const td = today();
  return state.tasks.reduce((n, t) => n + Math.max((t.steps || []).filter((s) => s.doneAt === td).length, t.doneAt === td ? 1 : 0), 0);
};
const WD = ['So', 'Mo', 'Di', 'Mi', 'Do', 'Fr', 'Sa'];
function dueShort(due, td) {
  const n = Logic.daysBetween(td, due);
  const wd = WD[new Date(due + 'T00:00:00Z').getUTCDay()];
  const dm = `${due.slice(8)}.${due.slice(5, 7)}.`;
  if (n === 0) return 'heute';
  if (n === 1) return 'morgen';
  if (n < 0) return n > -7 ? `seit ${wd}` : `seit ${dm}`;
  return n < 7 ? `${wd} ${due.slice(8)}.` : dm;
}
function isoWeek(iso) {
  const d = new Date(iso + 'T00:00:00Z');
  d.setUTCDate(d.getUTCDate() + 3 - (d.getUTCDay() + 6) % 7);
  const jan4 = new Date(Date.UTC(d.getUTCFullYear(), 0, 4));
  return 1 + Math.round(((d - jan4) / 86400000 - 3 + (jan4.getUTCDay() + 6) % 7) / 7);
}
const openCount = () => state.tasks.filter((t) => t.status !== 'done').length;

function renderNow() {
  const td = today();
  const open = state.tasks.filter((t) => t.status !== 'done');
  const week = Logic.weekDays(td);
  const overdue = open.filter((t) => t.due && t.due < td).length;
  const dueWeek = open.filter((t) => t.due && t.due >= td && t.due <= week[6]).length;
  const kpis = `<div class="kpis">
      <button class="kpi" data-view="week"><b>${overdue}${overdue ? '<i aria-hidden="true"></i>' : ''}</b><span>überfällig</span></button>
      <button class="kpi" data-view="week"><b>${dueWeek}</b><span>Fristen diese Woche</span></button>
      <div class="kpi"><b>${doneToday()}</b><span>heute erledigt</span></div></div>`;
  const tiles = areas().map((a, i, arr) => {
    const mine = open.filter((t) => t.area === a.id);
    const nd = mine.filter((t) => t.due).sort((x, y) => (x.due < y.due ? -1 : 1))[0];
    const sub = nd ? `${Logic.dueLabel(nd.due, td)}: ${nd.title}` : mine.length ? 'ohne Frist' : 'nichts offen';
    return `<button class="tile${i === arr.length - 1 ? ' wide' : ''}" style="--t:var(--${a.id})" data-view="${a.id}"><span class="ic">${svg(a.id)}</span><b><span class="nm">${esc(a.name)}</span><span class="mono">${mine.length}</span></b><span>${esc(sub)}</span></button>`;
  }).join('');
  return `<div class="now">
    <div class="col">
      <header class="hello"><p class="date">${new Date().toLocaleDateString('de-DE', { weekday: 'long', day: 'numeric', month: 'long' })}</p><h1>${greet()}, Charlotte.</h1></header>
      ${quickAdd()}
      ${renderDeck(open)}
    </div>
    <aside class="rail" aria-label="Überblick">${kpis}${renderAgenda(td)}${renderFristen(open, td)}</aside>
    <section class="sec areasec" id="areas"><h2>Bereiche <small>${open.length} offen</small></h2><div class="areas">${tiles}</div></section>
  </div>`;
}

function renderAgenda(td) {
  const head = `<h2>Heute <small class="mono">KW ${isoWeek(td)}</small></h2>`;
  if (!getCfg().splitUrl) return `<section class="sec" id="agenda">${head}<p class="note">Termine anzeigen: unter Setup den Connector verbinden.</p></section>`;
  const now = Date.now();
  const evs = Logic.eventsOn(cal.events, td);
  const next = Logic.nextEvent(evs, now);
  const rows = evs.map((ev) => {
    const past = !ev.ganztaegig && Date.parse(ev.endeIso || ev.startIso) < now;
    let soon = '';
    if (ev === next) {
      const min = Math.round((Date.parse(ev.startIso) - now) / 60000);
      soon = `<small class="mono">als Nächstes, in ${min < 60 ? `${min} Min` : `${Math.floor(min / 60)} Std ${min % 60} Min`}</small>`;
    }
    const where = [ev.ort, ev.kalender].filter(Boolean).join(', ');
    return `<li class="${past ? 'past' : ''}${ev === next ? ' next' : ''}"><div class="r"><time>${ev.ganztaegig ? 'ganztags' : esc(hhmm(ev.startIso))}</time><p class="what">${esc(ev.titel || '(ohne Titel)')}${where ? `<small>${esc(where)}</small>` : ''}${soon}</p><span class="dot"></span></div></li>`;
  });
  return `<section class="sec" id="agenda">${head}${rows.length ? `<ol class="agenda">${rows.join('')}</ol>` : '<p class="note">Heute keine Termine.</p>'}${cal.error ? `<p class="note">${esc(cal.error)}</p>` : ''}</section>`;
}

function renderFristen(open, td) {
  const list = open.filter((t) => t.due).sort((a, b) => (a.due < b.due ? -1 : a.due > b.due ? 1 : 0)).slice(0, 5);
  const rows = list.map((t) => `<li class="${t.due < td ? 'hot' : ''}" style="--t:var(--${t.area})"><button class="r" data-open="${t.id}"><time>${dueShort(t.due, td)}</time><span class="what">${esc(t.title)}<small>${esc(area(t.area).name)}</small></span><span class="dot"></span></button></li>`).join('');
  return `<section id="fristen"><h3 class="sub">Fristen <small>die nächsten</small></h3>${rows ? `<ol class="agenda dl">${rows}</ol>` : '<p class="note">Keine Fristen offen.</p>'}</section>`;
}

/* ---------- Kartendeck (Jetzt) ---------- */

const RM = matchMedia('(prefers-reduced-motion: reduce)');
// Tiefe über echte Perspektive (translateZ), Papier auf dem Tisch
const FAN = [{ x: 0, y: 0, z: 0, rx: 3, r: 0, s: 1 }, { x: 0, y: 15, z: -50, rx: 3, r: -1.3, s: 1 }, { x: 0, y: 28, z: -100, rx: 3, r: 1.1, s: 1 }, { x: 0, y: 39, z: -150, rx: 3, r: -0.7, s: 1 }];
const FAN_RM = [{ x: 0, y: 0, z: 0, rx: 0, r: 0, s: 1 }, { x: 0, y: 12, z: 0, rx: 0, r: 0, s: 0.96 }, { x: 0, y: 22, z: 0, rx: 0, r: 0, s: 0.92 }, { x: 0, y: 30, z: 0, rx: 0, r: 0, s: 0.88 }];
const slot = (i) => (RM.matches ? FAN_RM : FAN)[Math.min(i, 3)];
const tf = (p) => `translate3d(${p.x}px,${p.y}px,${p.z}px) rotateX(${p.rx}deg) rotateZ(${p.r}deg) scale(${p.s})`;
const mix = (a, b, k) => { const o = {}; for (const key in a) o[key] = a[key] + (b[key] - a[key]) * k; return o; };
const clamp = (v, a, b) => Math.min(b, Math.max(a, v));
// Ruhige Feder als CSS linear(): Dämpfung 0,78, rund 2 % Überschwingen; nur nach einem Ziehen
const SPRING = (() => {
  if (!CSS.supports('transition-timing-function', 'linear(0, 1)')) return 'cubic-bezier(.23,1,.32,1)';
  const z = 0.78, w = 6.9 / z, wd = w * Math.sqrt(1 - z * z), p = [];
  for (let i = 0; i <= 40; i++) { const t = i / 40; p.push((1 - Math.exp(-z * w * t) * (Math.cos(wd * t) + (z * w / wd) * Math.sin(wd * t))).toFixed(4)); }
  p[40] = 1;
  return `linear(${p.join(',')})`;
})();
let busy = false;
let drag = null;
const deckCards = () => [...document.querySelectorAll('#deck .dcard:not(.filing)')];

function deckCard(t, i) {
  const steps = t.steps || [];
  const k = steps.findIndex((s) => !s.done);
  const step = steps[k];
  const td = today();
  const due = t.due ? Logic.dueLabel(t.due, td) : '';
  return `<article class="dcard${i === 0 ? ' top' : ''}" data-card="${t.id}" style="z-index:${10 - i};transform:${tf(slot(i))}"${i ? ' aria-hidden="true"' : ''}>
    <div class="margin">${step && step.min ? `<span class="dur">${step.min}<small>Min</small></span>` : ''}</div>
    <div class="body">
      <div class="meta"><span class="achip" style="--t:var(--${t.area})">${svg(t.area)}${esc(area(t.area).name)}</span>${due ? `<span class="due${t.due <= td ? ' hot' : ''}">${esc(due.startsWith('überfällig') ? due : `Frist ${due}`)}</span>` : ''}</div>
      ${step ? `<p class="from">aus ${esc(t.title)}</p><h2 class="step">${esc(step.text)}</h2><p class="foot">Schritt ${k + 1} von ${steps.length}</p>`
    : `<p class="from">Noch kein Schritt, zerlegen?</p><h2 class="step">${esc(t.title)}</h2>`}
    </div>
    <span class="dtag r">${svg('check')}Ablegen</span><span class="dtag l">Später</span>
  </article>`;
}

function pileHTML() {
  const n = doneToday();
  const slips = Array.from({ length: Math.min(n, 4) }, (_, i) => `<span class="slip" style="transform:perspective(260px) translateY(${-i * 4}px) rotateX(58deg) rotateZ(${[0, -3, 2.5, -1.5][i]}deg)"></span>`).join('');
  return `<div class="pile" id="pile" role="img" aria-label="Heute erledigt: ${n}"><div class="tray" id="tray">${slips}</div><span class="lbl" aria-hidden="true">Erledigt <span class="mono" id="pileN">${n}</span></span></div>`;
}

function renderDeck(open) {
  const cards = Logic.rank(state.tasks, today(), skip).slice(0, 4);
  const mins = open.reduce((n, t) => n + (((t.steps || []).find((s) => !s.done) || {}).min || 0), 0);
  const empty = !state.tasks.length
    ? '<div class="deck-empty"><b>Noch nichts hier, das ist okay.</b><p>Schreib oben auf, was dir gerade im Kopf rumgeht. Ein Wort reicht.</p></div>'
    : !cards.length ? '<div class="deck-empty"><b>Alles abgelegt.</b><p>Der Stapel ist leer. Zeit für eine echte Pause.</p></div>' : '';
  const id = cards.length ? cards[0].id : '';
  const off = cards.length ? '' : ' disabled';
  return `<section class="deckSec" id="deckSec" aria-label="Stapel">
    <div class="head"><span class="big" aria-hidden="true">${open.length}</span>
      <p class="headTxt"><b><span class="sr">${open.length} </span>${open.length === 1 ? 'Schritt' : 'Schritte'} im Stapel</b>${mins ? `<span>zusammen <span class="mono">${mins} Min</span></span>` : ''}</p>${pileHTML()}</div>
    <div class="deck" id="deck" aria-live="polite">${cards.map(deckCard).join('')}${empty}</div>
    <div class="actions">
      <button class="act primary" data-act="done" data-id="${id}"${off}>${svg('check')}Fertig</button>
      <button class="act" data-act="later" data-id="${id}"${off}>${svg('later')}Später</button>
      <button class="act" data-act="split" data-id="${id}"${off}>${svg('split')}Zerlegen</button>
      <a class="act" href="../index.html">${svg('focus')}Fokus</a>
    </div>
    <p class="hint">Nach rechts ablegen, nach links für später.</p></section>`;
}

// Karten starten an ihrer alten Stelle (from: id -> transform) oder von hinten, dann 45 ms versetzt
function settleDeck(from) {
  const els = deckCards();
  els.forEach((el, i) => {
    const f = from && from.get(el.dataset.card);
    el.style.transition = 'none';
    el.style.transform = f || tf(slot(i + 1));
    el.style.opacity = f ? 1 : 0;
  });
  void document.body.offsetWidth;
  els.forEach((el, i) => { el.style.transition = ''; el.style.transitionDelay = RM.matches ? '0ms' : `${i * 45}ms`; el.style.transform = tf(slot(i)); el.style.opacity = 1; });
}

function dtags(el, dx, w) {
  const v = clamp(Math.abs(dx) / (w * 0.3), 0, 1);
  el.querySelector('.dtag.r').style.opacity = dx > 0 ? v : 0;
  el.querySelector('.dtag.l').style.opacity = dx < 0 ? v : 0;
}
function pileHot(p) { // folgt dem Ziehen
  const pile = $('#pile');
  if (!pile) return;
  pile.style.setProperty('--hot', p);
  pile.style.transition = p ? 'none' : '';
  pile.style.transform = RM.matches || !p ? '' : `scale(${1 + 0.06 * p})`;
}

// dir 1 = Fertig (ablegen), -1 = Später (unterschieben). instant = Tastatur: nur Zustand, keine Bewegung
function act(dir, { v = 0, instant = false } = {}) {
  const el = document.querySelector('#deck .dcard.top');
  const t = el && find(el.dataset.card);
  if (busy || !t) return;
  if (dir < 0 && openCount() < 2) { toast('Nur noch dieser Schritt. Einfach anfangen?'); snapBack(); return; }
  const prev = new Map(deckCards().map((c) => [c.dataset.card, c.style.transform]));
  prev.delete(t.id);
  if (dir > 0) doneStep(t); else skip.push(t.id);
  const ended = openCount() === 0;
  render();
  if (instant) { if (ended) party(); return; }
  busy = true;
  // Die alte Karte kommt in den neuen Stapel zurück und fliegt von dort weiter
  const deck = $('#deck');
  el.classList.remove('top', 'tracking');
  el.classList.add('filing');
  el.setAttribute('aria-hidden', 'true');
  el.style.transition = 'none';
  el.style.transitionDelay = '0ms';
  el.style.zIndex = dir > 0 ? 200 : 1;
  deck.appendChild(el);
  dtags(el, 0, 1);
  settleDeck(prev);
  const landed = () => { el.remove(); const p = $('#pile'); if (p) p.classList.remove('pending'); pileHot(0); busy = false; if (ended) party(); };
  if (RM.matches) {
    void el.offsetWidth;
    el.style.transition = 'opacity 200ms ease'; el.style.opacity = 0;
    setTimeout(landed, 220);
    return;
  }
  const w = deck.offsetWidth;
  if (dir > 0) {
    const tray = $('#tray');
    $('#pile').classList.add('pending');
    const d = deck.getBoundingClientRect();
    const pr = tray.getBoundingClientRect();
    const tx = (pr.left + pr.width / 2) - (d.left + d.width / 2);
    const ty = pr.bottom - (d.top + el.offsetHeight);
    const s = pr.width / d.width;
    // Abwurfgeschwindigkeit mitnehmen: die Kurve startet mit Steigung 2,25
    const dur = v ? clamp(2.25 * Math.hypot(tx, ty) / v, 340, 640) : 640;
    const from = el.style.transform || tf(slot(0));
    el.animate([
      { transform: from, opacity: 1 },
      { transform: tf({ x: tx * 0.3, y: ty * 0.22, z: 0, rx: 48, r: -2, s: 0.72 }), opacity: 1, offset: 0.42 },
      { transform: tf({ x: tx, y: ty, z: 0, rx: 66, r: -3, s }), opacity: 1, offset: 0.85 },
      { transform: tf({ x: tx, y: ty, z: 0, rx: 66, r: -3, s }), opacity: 0 },
    ], { duration: dur, easing: v ? 'cubic-bezier(.32,.72,0,1)' : 'cubic-bezier(.45,.1,.25,1)', fill: 'forwards' });
    pileHot(1);
    setTimeout(landed, dur);
  } else {
    const out = -w * 0.72;
    const dur = v ? clamp(2.25 * Math.abs(out) / v, 200, 320) : 280;
    void el.offsetWidth;
    el.style.transition = `transform ${dur}ms var(--ease-out), opacity ${dur}ms ease`;
    el.style.transform = tf({ x: out, y: 10, z: -40, rx: 0, r: -7, s: 1 });
    el.style.opacity = 0;
    setTimeout(landed, dur);
  }
}

function snapBack() {
  deckCards().forEach((c, i) => {
    c.classList.remove('tracking');
    c.style.transition = `transform 480ms ${SPRING}, opacity 300ms ease`;
    c.style.transitionDelay = '0ms';
    c.style.transform = tf(slot(i));
    c.querySelectorAll('.margin,.body').forEach((x) => { x.style.opacity = ''; });
    dtags(c, 0, 1);
  });
  pileHot(0);
}

document.addEventListener('pointerdown', (e) => {
  const el = e.target.closest('#deck .dcard.top');
  if (!el || busy || drag || e.button > 0) return; // nur ein Finger
  drag = { el, id: e.pointerId, sx: e.clientX, sy: e.clientY, dx: 0, dy: 0, w: $('#deck').offsetWidth, s: [{ x: 0, t: e.timeStamp }] };
  el.setPointerCapture(e.pointerId);
  deckCards().forEach((c) => { c.classList.add('tracking'); c.style.transitionDelay = '0ms'; });
});
document.addEventListener('pointermove', (e) => {
  if (!drag || e.pointerId !== drag.id) return;
  const raw = e.clientX - drag.sx;
  // nichts dahinter: nach links Widerstand statt 1:1
  drag.dx = raw < 0 && openCount() < 2 ? raw * 0.2 : raw;
  drag.dy = (e.clientY - drag.sy) * 0.2;
  drag.s.push({ x: raw, t: e.timeStamp });
  if (drag.s.length > 10) drag.s.shift();
  const { dx, dy, w, el } = drag;
  const p = clamp(Math.abs(dx) / (w * 0.4), 0, 1);
  el.style.transform = tf(RM.matches ? { x: dx, y: dy, z: 0, rx: 0, r: 0, s: 1 } : { x: dx, y: dy, z: 0, rx: 3 * (1 - p), r: clamp((dx / w) * 16, -12, 12), s: 1 });
  const cards = deckCards();
  for (let i = 1; i < cards.length; i++) cards[i].style.transform = tf(mix(slot(i), slot(i - 1), p));
  if (cards[1]) cards[1].querySelectorAll('.margin,.body').forEach((x) => { x.style.opacity = p; });
  dtags(el, dx, w);
  pileHot(dx > 0 ? p : 0);
});
function dragEnd(e) {
  if (!drag || e.pointerId !== drag.id) return;
  const d = drag;
  drag = null;
  deckCards().forEach((c) => c.classList.remove('tracking'));
  const last = d.s[d.s.length - 1];
  const first = d.s.find((p) => last.t - p.t <= 100) || d.s[0];
  const v = last.t > first.t ? (last.x - first.x) / (last.t - first.t) : 0; // px/ms
  const dir = Math.sign(d.dx);
  const fling = Math.abs(v) > 0.11 && Math.sign(v) === dir && Math.abs(d.dx) > 16;
  const go = e.type !== 'pointercancel' && (Math.abs(d.dx) > d.w * 0.4 || fling);
  if (go && (dir > 0 || openCount() > 1)) return act(dir, { v: Math.abs(v) });
  snapBack();
}
document.addEventListener('pointerup', dragEnd);
document.addEventListener('pointercancel', dragEnd);

// Kurz feiern, nur wenn der Stapel leer wird
function party() {
  const mode = getCfg().celebrate || 'dezent';
  const pile = $('#pile');
  if (mode === 'aus' || RM.matches || !pile) return;
  if (mode === 'dezent') {
    pile.animate([{ transform: 'scale(1)' }, { transform: 'scale(1.08)' }, { transform: 'scale(1)' }], { duration: 520, easing: 'cubic-bezier(.23,1,.32,1)' });
    pile.style.setProperty('--hot', 1);
    setTimeout(() => pileHot(0), 900);
    return;
  }
  const r = $('#tray').getBoundingClientRect();
  const cols = ['#FBFAF5', '#AEB8A0', '#D9603E', '#E8DEE3', '#DCEAF2'];
  for (let i = 0; i < 14; i++) {
    const s = document.createElement('i');
    s.className = 'confetti';
    s.style.cssText = `position:fixed;z-index:90;left:${r.left + r.width / 2}px;top:${r.top + 10}px;width:7px;height:11px;border-radius:1.5px;background:${cols[i % 5]};box-shadow:0 0 0 .5px rgba(53,30,40,.25);pointer-events:none`;
    document.body.appendChild(s);
    const a = -Math.PI / 2 + (i / 13 - 0.5) * 2.4;
    const dd = 60 + (i * 37 % 50);
    s.animate([
      { transform: 'translate(-50%,0) rotate(0)', opacity: 1 },
      { transform: `translate(calc(-50% + ${Math.cos(a) * dd}px), ${Math.sin(a) * dd}px) rotate(${(i % 2 ? 1 : -1) * 140}deg)`, opacity: 1, offset: 0.6 },
      { transform: `translate(calc(-50% + ${Math.cos(a) * dd * 1.1}px), ${Math.sin(a) * dd + 26}px) rotate(${(i % 2 ? 1 : -1) * 200}deg)`, opacity: 0 },
    ], { duration: 950, easing: 'cubic-bezier(.23,1,.32,1)', fill: 'forwards' }).onfinish = () => s.remove();
  }
}

function renderArea(id) {
  const a = area(id);
  const mine = state.tasks.filter((t) => t.area === id);
  const rankIds = Logic.rank(mine, today()).map((t) => t.id);
  const sortOpen = (list) => list.slice().sort((x, y) => rankIds.indexOf(x.id) - rankIds.indexOf(y.id));
  const doing = sortOpen(mine.filter((t) => t.status === 'doing'));
  const todo = sortOpen(mine.filter((t) => t.status === 'todo'));
  const done = mine.filter((t) => t.status === 'done').sort((x, y) => (y.updatedAt || 0) - (x.updatedAt || 0));
  const sec = (title, list, limit) => list.length ? `<h3>${title} (${list.length})</h3><div class="list">${list.slice(0, limit).map((t) => taskItem(t)).join('')}</div>${list.length > limit ? `<p class="hint">… und ${list.length - limit} weitere</p>` : ''}` : '';
  return `<div class="inner"><header class="top"><h1>${esc(a.name)}</h1><p class="lead">${doing.length + todo.length} offen</p></header>
    ${quickAdd(id)}<div style="height:20px"></div>
    ${!mine.length ? '<div class="empty">Hier ist noch nichts. Schreib oben die erste Aufgabe auf.</div>' : ''}
    ${sec('Dran', doing, 5)}${sec('Offen', todo, 8)}${sec('Fertig', done, 5)}</div>`;
}

function renderWeek() {
  const td = today();
  const days = Logic.weekDays(td);
  const open = state.tasks.filter((t) => t.status !== 'done');
  const late = open.filter((t) => t.due && t.due < td);
  const undated = open.filter((t) => !t.due).length;
  return `<div class="inner"><header class="top"><h1>Diese Woche</h1><p class="lead">Fristen und Termine auf einen Blick</p></header>
    ${late.length ? `<div class="card" style="margin-bottom:12px"><h2>Überfällig</h2><div class="list">${late.map((t) => taskItem(t, { tag: true })).join('')}</div></div>` : ''}
    <div class="week">${days.map((d, i) => {
      const items = open.filter((t) => t.due === d);
      const evs = Logic.eventsOn(cal.events, d);
      return `<section class="day${d === td ? ' today' : ''}"><header><b>${DAYNAMES[i]} ${d.slice(8)}.${d.slice(5, 7)}.</b>${WORK_DAYS.includes(i) ? '<span class="work">Drees & Sommer</span>' : ''}</header>
        ${items.length || evs.length ? `<div class="list">${evs.map(eventItem).join('')}${items.map((t) => taskItem(t, { tag: true })).join('')}</div>` : '<span class="muted">–</span>'}</section>`;
    }).join('')}</div>
    <p class="hint">${undated} offene Aufgaben ohne Frist – die findest du in den Bereichen.</p>
    <p class="hint">${getCfg().splitUrl ? `Apple-Kalender${cal.at ? `, Stand ${esc(hhmm(new Date(cal.at).toISOString()))} Uhr` : ''}${cal.error ? `<br>${esc(cal.error)}` : ''} <button class="btn small" data-act="cal-sync">Neu laden</button>` : 'Termine anzeigen: unter Setup den Connector verbinden.'}</p></div>`;
}

function renderSettings() {
  return `<div class="inner"><header class="top"><h1>Einstellungen</h1><p class="lead">Deine Daten bleiben nur auf diesem Gerät.</p></header>
    <div class="card"><h2>Backup</h2>
      <p class="muted">Speichere eine Datei (z. B. in iCloud Drive), um Daten zwischen iPad, iPhone und Mac zu tauschen. Beim Laden wird <b>zusammengeführt</b>, nichts überschrieben.</p>
      <div class="row"><button class="btn primary" data-act="export">Datei speichern</button>
      <label class="btn" style="cursor:pointer">Datei laden<input type="file" accept="application/json,.json" data-import hidden></label></div></div>
    <div class="card" style="margin-top:14px"><h2>Claude zerlegt für dich</h2>
      <p class="muted">Füge hier deinen <b>Connector-Link</b> ein (der mit <b>/mcp/…</b> oder <b>/setup/…</b>). Beim Zerlegen wird nur der <b>Titel</b> der Aufgabe (und deine Notiz) an Claude gesendet.</p>
      <form class="quick" data-cfg autocomplete="off"><input type="text" name="url" placeholder="https://adhs-assistant.….workers.dev/setup/…" value="${esc(getCfg().splitUrl ? '(gespeichert)' : '')}" aria-label="Connector-Link"><button class="btn primary" type="submit">Speichern</button></form>
      ${getCfg().splitUrl ? `<p class="hint">Verbunden</p><div class="row"><a class="btn primary" href="${esc(getCfg().splitUrl.replace('/split/', '/setup/'))}" target="_blank" rel="noopener">Einrichtungsseite öffnen</a><button class="btn small" data-act="cfg-clear">Trennen</button></div>` : ''}</div>
    <div class="card" style="margin-top:14px"><h2>Feiern</h2>
      <p class="muted">Wenn der Stapel leer ist. Bei „Bewegung reduzieren“ gibt es keine Animation.</p>
      <div class="seg" role="radiogroup" aria-label="Feiern">${['voll', 'dezent', 'aus'].map((v) => `<button type="button" role="radio" data-act="celebrate" data-v="${v}" aria-checked="${(getCfg().celebrate || 'dezent') === v}">${v}</button>`).join('')}</div></div>
    <div class="card" style="margin-top:14px"><h2>Bereiche benennen</h2>
      <p class="muted">Leer lassen = Standardname.</p>
      <form class="quick" data-names autocomplete="off">${areas().map((a, i) => `<input type="text" name="${a.id}" maxlength="30" value="${esc(a.name)}" placeholder="${AREAS[i].name}" aria-label="Name für ${AREAS[i].name}">`).join('')}<button class="btn primary" type="submit">Speichern</button></form></div>
    <p class="hint">Bitte keine sensiblen Daten (Gesundheit, Passwörter) eintragen.</p></div>`;
}

function render() {
  $('#main').classList.remove('enter');
  $('#main').innerHTML = view === 'now' ? renderNow() : view === 'week' ? renderWeek() : view === 'settings' ? renderSettings() : renderArea(view);
  renderNav();
}

const ICONS = {
  now: '<path d="M3.5 16.5h17M6.5 16.5a5.5 5.5 0 0 1 11 0M12 5v2.5M5.2 9.2l1.6 1.4M18.8 9.2l-1.6 1.4M8 20h8"/>',
  week: '<rect x="4" y="5" width="16" height="15" rx="2.2"/><path d="M4 9.5h16M8.5 3v3.5M15.5 3v3.5M8 13.5h2M8 16.5h5"/>',
  areas: '<rect x="4" y="4" width="7" height="7" rx="1.8"/><rect x="13" y="4" width="7" height="7" rx="3.5"/><rect x="4" y="13" width="7" height="7" rx="3.5"/><rect x="13" y="13" width="7" height="7" rx="1.8"/>',
  uni: '<path d="M4 6.5c3-1.5 5.5-1.5 8 0v12c-2.5-1.5-5-1.5-8 0zM20 6.5c-3-1.5-5.5-1.5-8 0v12c2.5-1.5 5-1.5 8 0z"/>',
  arbeit: '<rect x="3.5" y="7.5" width="17" height="12" rx="2.2"/><path d="M9 7.5V6a1.5 1.5 0 0 1 1.5-1.5h3A1.5 1.5 0 0 1 15 6v1.5M3.5 12.5h17"/>',
  privat: '<path d="M4.5 11 12 4.5l7.5 6.5V19a1 1 0 0 1-1 1h-13a1 1 0 0 1-1-1z"/><path d="M10 20v-5h4v5"/>',
  partei: '<path d="M6 21V4M6 4.5c4-2 7 2 12 0v8.5c-5 2-8-2-12 0"/>',
  adhs: '<circle cx="12" cy="12" r="8"/><path d="m14.8 9.2-1.9 3.7-3.7 1.9 1.9-3.7z"/>',
  settings: '<path d="M4 7.5h9M17 7.5h3M4 16.5h3M11 16.5h9"/><circle cx="15" cy="7.5" r="2"/><circle cx="9" cy="16.5" r="2"/>',
  mark: '<rect x="3.5" y="5" width="13" height="15" rx="2"/><path d="M7.5 3.5h11a2 2 0 0 1 2 2v12.5M7 10h6M7 13.5h4"/>',
  check: '<path d="m5 12.5 4.5 4.5L19 7.5"/>',
  x: '<path d="M6 6l12 12M18 6 6 18"/>',
  later: '<circle cx="12" cy="12" r="8"/><path d="M12 7.5V12l3 2"/>',
  split: '<path d="M5 6h14M8 12h11M11 18h8"/><path d="M5 6v12h3"/>',
  focus: '<circle cx="12" cy="12" r="8"/><circle cx="12" cy="12" r="3.5"/>',
  plus: '<path d="M12 5.5v13M5.5 12h13"/>',
  pen: '<path d="M4.5 19.5h4l10-10a2.1 2.1 0 0 0-3-3l-10 10z"/><path d="m13.5 8.5 3 3"/>',
  spark: '<path d="M12 3c.6 4.2 2.8 6.4 7 7-4.2.6-6.4 2.8-7 7-.6-4.2-2.8-6.4-7-7 4.2-.6 6.4-2.8 7-7Z"/>',
};
const svg = (id) => `<svg viewBox="0 0 24 24" aria-hidden="true">${ICONS[id] || ICONS.now}</svg>`;

function renderNav() {
  const isArea = AREAS.some((a) => a.id === view);
  const cur = (on) => (on ? ' aria-current="page"' : '');
  const item = (id, label) => `<button type="button" data-view="${id}"${cur(view === id)}>${svg(id)}<span>${label}</span></button>`;
  $('#nav').innerHTML = `<p class="brand">${svg('mark')}Zentrale</p>
    <div class="sidenav">${item('now', 'Heute')}${item('week', 'Woche')}<div class="sep"></div>${areas().map((a) => item(a.id, esc(a.name))).join('')}</div>
    <div class="sidefoot"><p>Ein Schritt nach dem anderen. Der Rest wartet geduldig.</p><div class="sidenav">${item('settings', 'Einstellungen')}</div></div>`;
  $('#bar').innerHTML = `<p class="brand">${svg('mark')}Zentrale</p><button class="iconbtn" type="button" data-view="settings" aria-label="Einstellungen"${cur(view === 'settings')}>${svg('settings')}</button>`;
  $('#tabs').innerHTML = `${item('now', 'Heute')}${item('week', 'Woche')}<button type="button" data-act="areas"${cur(isArea)}>${svg('areas')}<span>Bereiche</span></button>`;
}

function go(v) {
  const changed = v !== view;
  view = v; skip = []; render(); window.scrollTo(0, 0);
  if (changed) {
    $('#main').classList.add('enter'); // ruhiges Einblenden nur beim Wechsel der Ansicht
    if (v === 'now') settleDeck(null);
  }
  if (v === 'now' || v === 'week') syncCalendar();
}

/* ---------- Sheet + Toast ---------- */

let toastTimer;
function toast(msg) {
  const el = $('#toast');
  el.textContent = msg; el.hidden = false;
  clearTimeout(toastTimer);
  toastTimer = setTimeout(() => { el.hidden = true; }, 2200);
}
function openSheet(html) {
  $('#sheet-card').innerHTML = html;
  $('#sheet').hidden = false;
  document.body.classList.add('locked');
}
function closeSheet() {
  $('#sheet').hidden = true;
  document.body.classList.remove('locked');
  render();
}

function editSheet(id) {
  const t = find(id);
  if (!t) return closeSheet();
  const opt = (v, label, cur) => `<option value="${v}"${v === (cur || '') ? ' selected' : ''}>${label}</option>`;
  openSheet(`<h2>Aufgabe</h2>
    <label>Titel</label><input data-f="title" value="${esc(t.title)}" maxlength="120">
    <label>Bereich</label><select data-f="area">${areas().map((a) => opt(a.id, esc(a.name), t.area)).join('')}</select>
    <label>Frist</label><input type="date" data-f="due" value="${t.due || ''}">
    <label>Wiederholen</label><select data-f="repeat">${opt('', 'Nie', t.repeat)}${opt('weekly', 'Jede Woche', t.repeat)}${opt('monthly', 'Jeden Monat', t.repeat)}</select>
    <label>Status</label><select data-f="status">${opt('todo', 'Offen', t.status)}${opt('doing', 'Dran', t.status)}${opt('done', 'Fertig', t.status)}</select>
    <h3>Schritte</h3>
    ${t.steps.map((s) => `<div class="stepline${s.done ? ' done' : ''}"><input type="checkbox" data-step="${s.id}"${s.done ? ' checked' : ''} aria-label="erledigt"><span>${esc(s.text)}</span>${s.min ? `<em>${s.min} Min</em>` : ''}<button class="btn small" data-rmstep="${s.id}" aria-label="Schritt löschen">${svg('x')}</button></div>`).join('') || '<p class="muted">Noch keine Schritte.</p>'}
    <div class="row" style="margin-top:16px"><button class="btn" data-act="split" data-id="${t.id}">${svg('split')}Zerlegen</button><button class="btn primary" data-act="close">Fertig</button><button class="btn danger" data-act="delete" data-id="${t.id}">Löschen</button></div>`);
  $('#sheet-card').dataset.id = id;
}

function splitSheet(id, focus = true) {
  const t = find(id);
  if (!t) return closeSheet();
  const n = t.steps.length;
  openSheet(`<h2>${esc(t.title)}</h2>
    ${t.steps.map((s) => `<div class="stepline"><span>${esc(s.text)}</span>${s.min ? `<em>${s.min} Min</em>` : ''}</div>`).join('')}
    <form data-split="${t.id}" autocomplete="off">
      <label>${n ? 'Und was kommt danach?' : 'Was ist der allererste Handgriff? (unter 20 Minuten)'}</label>
      <input name="text" maxlength="120" placeholder="${n ? 'Nächster kleiner Schritt' : 'z. B. Datei öffnen und Titel tippen'}" ${focus ? 'autofocus' : ''}>
      <div class="mins" role="radiogroup" aria-label="Dauer">${[5, 10, 20].map((m, i) => `<label class="btn small"><input type="radio" name="min" value="${m}"${i === 1 ? ' checked' : ''} style="width:auto"> ${m} Min.</label>`).join('')}</div>
      <div class="row"><button class="btn primary" type="submit">${svg('plus')}Schritt</button><button class="btn" type="button" data-act="close">Fertig</button></div>
    </form>
    <div id="ai-box">${getCfg().splitUrl
      ? `<button class="btn" type="button" data-act="ai" data-id="${t.id}" style="margin-top:14px">${svg('spark')}Claude schlägt Schritte vor</button>`
      : '<p class="hint">Automatische Vorschläge: in den Einstellungen verbinden.</p>'}</div>
    <p class="hint">Kleine Schritte zuerst – du musst nicht alle kennen. Du kannst später ergänzen.</p>`);
  const input = $('#sheet-card input[name=text]');
  if (input) input.focus();
}

/* ---------- Claude-Vorschläge ---------- */

let aiProposal = [];
async function aiSuggest(t) {
  const box = $('#ai-box');
  box.innerHTML = '<p class="hint">Claude überlegt …</p>';
  try {
    const res = await fetch(getCfg().splitUrl, { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify({ title: t.title }) });
    const data = await res.json().catch(() => ({}));
    if (!res.ok) throw new Error(data.error || `Fehler ${res.status}`);
    aiProposal = data.steps;
    box.innerHTML = `<h3>Vorschlag</h3>${aiProposal.map((s) => `<div class="stepline"><span>${esc(s.text)}</span><em>${s.min} Min</em></div>`).join('')}
      <div class="row" style="margin-top:12px"><button class="btn primary" type="button" data-act="ai-take" data-id="${t.id}">Übernehmen</button><button class="btn" type="button" data-act="ai" data-id="${t.id}">Nochmal</button></div>`;
  } catch (err) {
    const offline = err instanceof TypeError;
    box.innerHTML = `<p class="hint" style="color:var(--warm)">${esc(offline ? 'Keine Verbindung zum Server. Du kannst die Schritte auch selbst eintippen.' : err.message)}</p>
      <button class="btn small" type="button" data-act="ai" data-id="${t.id}">Nochmal versuchen</button>`;
  }
}
function takeAi(id) {
  const t = find(id);
  if (!t || !aiProposal.length) return;
  aiProposal.forEach((s) => t.steps.push({ id: uid(), text: s.text, min: s.min, done: false }));
  aiProposal = [];
  touch(t);
  splitSheet(id);
  toast('Schritte übernommen');
}

/* ---------- Backup ---------- */

function exportData() {
  const blob = new Blob([JSON.stringify(state, null, 1)], { type: 'application/json' });
  const a = document.createElement('a');
  a.href = URL.createObjectURL(blob);
  a.download = `zentrale-${today()}.json`;
  document.body.appendChild(a); a.click(); a.remove();
  setTimeout(() => URL.revokeObjectURL(a.href), 1000);
}
function importFile(file) {
  const r = new FileReader();
  r.onload = () => {
    try {
      state = Logic.mergeData(state, JSON.parse(r.result));
      save(); render(); toast('Daten zusammengeführt');
    } catch (e) { toast('Datei nicht lesbar – nichts wurde geändert'); }
  };
  r.readAsText(file);
}

/* ---------- Ereignisse ---------- */

document.addEventListener('click', (e) => {
  const v = e.target.closest('[data-view]');
  if (v) return go(v.dataset.view);
  const o = e.target.closest('[data-open]');
  if (o) return editSheet(o.dataset.open);
  const rm = e.target.closest('[data-rmstep]');
  if (rm) {
    const t = find($('#sheet-card').dataset.id);
    t.steps = t.steps.filter((s) => s.id !== rm.dataset.rmstep); touch(t); return editSheet(t.id);
  }
  const b = e.target.closest('[data-act]');
  if (!b) return;
  const t = b.dataset.id ? find(b.dataset.id) : null;
  switch (b.dataset.act) {
    case 'done': if (t) act(1); break;
    case 'later': if (t) act(-1); break;
    case 'areas': if (view !== 'now') go('now'); $('#areas').scrollIntoView({ behavior: RM.matches ? 'auto' : 'smooth', block: 'start' }); break;
    case 'celebrate': setCfg({ ...getCfg(), celebrate: b.dataset.v }); render(); break;
    case 'split': if (t) splitSheet(t.id); break;
    case 'close': closeSheet(); break;
    case 'delete': if (t && confirm('Diese Aufgabe löschen?')) { state.tasks = state.tasks.filter((x) => x.id !== t.id); save(); closeSheet(); } break;
    case 'export': exportData(); break;
    case 'ai': if (t) aiSuggest(t); break;
    case 'ai-take': takeAi(b.dataset.id); break;
    case 'cal-sync': syncCalendar(true); toast('Lade Termine …'); break;
    case 'cfg-clear': { const { splitUrl, ...rest } = getCfg(); setCfg(rest); } render(); toast('Getrennt'); break;
    default:
  }
});

document.addEventListener('submit', (e) => {
  const f = e.target;
  if (f.matches('[data-quick]')) {
    e.preventDefault();
    const el = f.elements;
    const title = el.title.value;
    if (!title.trim()) return;
    lastArea = el.area.value;
    addTask(title, el.area.value, el.due.value);
    render(); toast('Aufgeschrieben. Aus dem Kopf raus.');
    const inp = $('[data-quick] input[type=text]'); if (inp) inp.focus();
  } else if (f.matches('[data-cfg]')) {
    e.preventDefault();
    const url = Logic.splitEndpoint(f.elements.url.value);
    if (!url) return toast('Link ohne Schlüssel: Er muss /mcp/… oder /setup/… mit dem langen Code danach enthalten.');
    setCfg({ ...getCfg(), splitUrl: url });
    render(); toast('Verbunden'); syncCalendar(true);
  } else if (f.matches('[data-names]')) {
    e.preventDefault();
    const names = {};
    AREAS.forEach((a) => { const v = f.elements[a.id].value.trim().slice(0, 30); if (v && v !== a.name) names[a.id] = v; });
    setCfg({ ...getCfg(), names });
    render(); toast('Namen gespeichert');
  } else if (f.matches('[data-split]')) {
    e.preventDefault();
    const t = find(f.dataset.split);
    const text = f.elements.text.value.trim();
    if (t && text) {
      t.steps.push({ id: uid(), text: text.slice(0, 120), min: Number(f.elements.min.value) || 10, done: false });
      touch(t);
    }
    splitSheet(f.dataset.split);
  }
});

document.addEventListener('change', (e) => {
  const el = e.target;
  if (el.matches('[data-import]')) { if (el.files[0]) importFile(el.files[0]); el.value = ''; return; }
  const id = $('#sheet-card').dataset.id;
  const t = id && !$('#sheet').hidden ? find(id) : null;
  if (!t) return;
  if (el.dataset.f) {
    const f = el.dataset.f;
    if (f === 'title') { if (el.value.trim()) t.title = el.value.trim().slice(0, 120); }
    else if (f === 'due' || f === 'repeat') { if (el.value) t[f] = el.value; else delete t[f]; }
    else { t[f] = el.value; if (f === 'status' && el.value === 'done') t.doneAt = today(); }
    touch(t);
  } else if (el.dataset.step) {
    const s = t.steps.find((x) => x.id === el.dataset.step);
    if (s) { s.done = el.checked; s.doneAt = el.checked ? today() : undefined; touch(t); editSheet(t.id); }
  }
});

$('#sheet').addEventListener('click', (e) => { if (e.target.id === 'sheet') closeSheet(); });
document.addEventListener('keydown', (e) => {
  if (e.key === 'Escape' && !$('#sheet').hidden) return closeSheet();
  if ((e.key === 'ArrowRight' || e.key === 'ArrowLeft') && view === 'now' && $('#sheet').hidden && !e.target.closest('input,select,textarea')) {
    e.preventDefault();
    act(e.key === 'ArrowRight' ? 1 : -1, { instant: true }); // Tastatur: keine Bewegung
  }
});

render();
settleDeck(null);
syncCalendar();
if ('serviceWorker' in navigator) navigator.serviceWorker.register('sw.js').catch(() => {});
