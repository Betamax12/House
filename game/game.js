'use strict';
/* House - browser rebuild. Rooms, art, animation timing, door links, locks, lights and
   collision come from the original Stencyl export (see build.py). All behaviour, dialogue
   and sound below is newly written, because compiled scripts and audio were not in the export. */
(() => {
const W = 960, H = 540, Z = 1.5, VW = W / Z, VH = H / Z, MIN = 4;      // MIN = real seconds per game minute
const D = window.DATA, S = D.spr, IMG = {};
const cv = document.getElementById('c'), g = cv.getContext('2d');
const dark = Object.assign(document.createElement('canvas'), { width: W, height: H }), dg = dark.getContext('2d');
const clamp = (v, a, b) => v < a ? a : v > b ? b : v, rnd = (a, b) => a + Math.random() * (b - a);
const dist = (a, b, c, d) => Math.hypot(a - c, (b - d) * 1.4);

// ---------- save ----------
let save = { loops: 0, diary: [], ends: [] };
try { Object.assign(save, JSON.parse(localStorage.getItem('house-save') || '{}')); } catch (e) {}
const store = () => { try { localStorage.setItem('house-save', JSON.stringify(save)); } catch (e) {} };

// ---------- audio (all synthesised) ----------
const au = { ctx: null, mute: false };
function audio() {
  if (au.ctx) { if (au.ctx.state === 'suspended') au.ctx.resume(); return; }
  const C = window.AudioContext || window.webkitAudioContext; if (!C) return;
  const c = au.ctx = new C(); au.out = c.createGain(); au.out.gain.value = .55; au.out.connect(c.destination);
  const len = c.sampleRate * 2, b = au.noise = c.createBuffer(1, len, c.sampleRate), d = b.getChannelData(0);
  for (let i = 0; i < len; i++) d[i] = Math.random() * 2 - 1;
  const r = c.createBufferSource(), f = c.createBiquadFilter(), v = au.rain = c.createGain();
  r.buffer = b; r.loop = true; f.type = 'lowpass'; f.frequency.value = 900; v.gain.value = .035; r.connect(f).connect(v).connect(au.out); r.start();
  const dr = au.drone = c.createGain(); dr.gain.value = .03; dr.connect(au.out);
  for (const hz of [55, 55.6, 82.2]) { const o = c.createOscillator(); o.type = 'triangle'; o.frequency.value = hz; o.connect(dr); o.start(); }
}
function tone(hz, t, v = .2, type = 'square', to = hz, at = 0) {
  if (!au.ctx) return; const c = au.ctx, n = c.currentTime + at, o = c.createOscillator(), a = c.createGain();
  o.type = type; o.frequency.setValueAtTime(hz, n); o.frequency.exponentialRampToValueAtTime(Math.max(20, to), n + t);
  a.gain.setValueAtTime(v, n); a.gain.exponentialRampToValueAtTime(.0008, n + t); o.connect(a).connect(au.out); o.start(n); o.stop(n + t);
}
function hiss(t, v = .3, hz = 1200, q = 1, at = 0, type = 'bandpass') {
  if (!au.ctx) return; const c = au.ctx, n = c.currentTime + at, s = c.createBufferSource(), f = c.createBiquadFilter(), a = c.createGain();
  s.buffer = au.noise; f.type = type; f.frequency.value = hz; f.Q.value = q;
  a.gain.setValueAtTime(v, n); a.gain.exponentialRampToValueAtTime(.0008, n + t); s.connect(f).connect(a).connect(au.out); s.start(n, Math.random()); s.stop(n + t);
}
const SFX = {
  step: () => hiss(.06, .09, rnd(240, 380)), blip: () => tone(rnd(300, 340), .03, .05), ok: () => { tone(440, .07, .1); tone(660, .1, .1, 'square', 660, .07); },
  no: () => tone(140, .15, .12, 'square', 100), door: () => { hiss(.16, .25, 300); tone(90, .12, .2, 'triangle', 60, .08); },
  light: () => hiss(.03, .3, 3000), swing: () => hiss(.14, .2, 1500, 2), chop: () => { hiss(.12, .6, 500); tone(110, .15, .3, 'triangle', 50); },
  crash: () => { for (let i = 0; i < 7; i++) hiss(.25, .4, rnd(1200, 5000), 4, i * .05); tone(70, .6, .5, 'triangle', 30); },
  shot: () => { hiss(.5, 1, 700, .3, 0, 'lowpass'); tone(120, .3, .5, 'sawtooth', 30); }, trap: () => { hiss(.08, .7, 3500, 3); tone(900, .2, .15, 'square', 300); },
  sling: () => tone(260, .12, .15, 'triangle', 700), squeak: () => { tone(900, .09, .18, 'square', 1500); tone(1400, .09, .14, 'square', 800, .1); },
  meow: () => { tone(620, .18, .09, 'sawtooth', 860); tone(860, .25, .08, 'sawtooth', 480, .17); },
  knock: () => { for (let i = 0; i < 3; i++) { tone(85, .14, .8, 'triangle', 45, i * .32); hiss(.06, .5, 200, 1, i * .32); } },
  scare: () => { for (const f of [311, 330, 466, 494]) tone(f, .9, .11, 'sawtooth', f * 1.04); hiss(.7, .35, 1800); },
  groan: () => tone(95, .9, .2, 'sawtooth', 55), dead: () => { tone(220, 1.6, .2, 'sawtooth', 35); hiss(.8, .3, 300); },
  chime: () => { for (let i = 0; i < 12; i++) tone(196, 1.6, .22, 'sine', 195, i * .55); }, thunder: () => hiss(2, .5, 130, .4, .25, 'lowpass'),
  flush: () => hiss(1.4, .2, 600), drip: () => tone(1100, .05, .025, 'sine', 1500), slip: () => { tone(900, .3, .15, 'triangle', 200); tone(70, .2, .6, 'triangle', 35, .34); },
  tv: () => hiss(.25, .12, 4000), heal: () => [523, 659, 784].forEach((f, i) => tone(f, .35, .08, 'triangle', f, i * .1)),
};
const sfx = n => { if (!au.mute) SFX[n] && SFX[n](); };
let beat = 0, bn = 0;
const LULL = [0, 7, 12, 15, 14, 12, 7, 3, 0, 8, 12, 15, 17, 15, 12, 8, -2, 5, 10, 14, 12, 10, 5, 2, 0, 7, 12, 19, 15, 12, 7, 3];
function music(dt) {
  if (!au.ctx || au.mute) return; beat -= dt; if (beat > 0) return;
  const chase = G && G.mode === 'play' && G.mons.some(m => m.room === G.p.room && !m.dead && m.hunting);
  if (chase) { beat = .24; bn++; tone([55, 55, 58, 55][bn % 4], .2, .2, 'sawtooth', 50); if (bn % 8 === 0) tone(622, .5, .035, 'sawtooth', 660); }
  else if (G && G.mode === 'play' && G.sis.state === 'piano') {
    beat = .3; const near = G.p.room === 'dining room' ? .15 : ['entry room', 'kitchen'].includes(G.p.room) ? .05 : .02;
    tone(220 * 2 ** (LULL[bn++ % 32] / 12), .9, near, 'triangle');
  } else if (G && (G.mode === 'title' || G.mode === 'end')) { beat = .55; tone(220 * 2 ** (LULL[bn++ % 32] / 12), 1.6, .05, 'sine'); }
  else { beat = rnd(3, 7); tone([110, 116, 164, 174][Math.random() * 4 | 0], 3, .035, 'sine'); }
}

// ---------- drawing helpers ----------
const fontC = {};
function text(s, x, y, o = {}) {
  const k = o.k || 1, col = o.c || '#fff'; let f = fontC[col];
  if (!f) { f = fontC[col] = document.createElement('canvas'); f.width = IMG.font.width; f.height = IMG.font.height;
    const q = f.getContext('2d'); q.drawImage(IMG.font, 0, 0); q.globalCompositeOperation = 'source-in'; q.fillStyle = col; q.fillRect(0, 0, f.width, f.height); }
  s = String(s); const w = s.length * 12 * k; if (o.al === 'c') x -= w / 2; if (o.al === 'r') x -= w;
  x = Math.round(x); y = Math.round(y);
  for (const ch of s) { const c = D.font[ch.charCodeAt(0)]; if (c && c[2]) g.drawImage(f, c[0], c[1], c[2], c[3], x + c[4] * k, y + c[5] * k, c[2] * k, c[3] * k); x += 12 * k; }
}
const wrap = (s, n) => { const out = []; let l = ''; for (const w of s.split(' ')) { if ((l + w).length > n) { out.push(l.trim()); l = ''; } l += w + ' '; } out.push(l.trim()); return out; };
function blit(s, a, f, x, y, flip, sx = 1, sy = 1, c = g) {
  const A = S[s] && S[s].a[a]; if (!A) return; const im = IMG[s + '-' + a]; f = clamp(f | 0, 0, A.n - 1);
  const u = f % A.c * A.w, v = (f / A.c | 0) * A.h;
  if (!flip) c.drawImage(im, u, v, A.w, A.h, x + A.ox * (1 - sx), y + A.oy * (1 - sy), A.w * sx, A.h * sy);
  else { c.save(); c.translate(x + A.ox, 0); c.scale(-1, 1); c.drawImage(im, u, v, A.w, A.h, -A.ox * sx, y + A.oy * (1 - sy), A.w * sx, A.h * sy); c.restore(); }
}
function icon(ic, cx, cy, size) {
  const [s, a, f] = ic, A = S[s].a[a], b = f ? A.be : A.bb, k = Math.min(size / (b[2] - b[0]), size / (b[3] - b[1]), 2), w = (b[2] - b[0]) * k, h = (b[3] - b[1]) * k;
  g.drawImage(IMG[s + '-' + a], f % A.c * A.w + b[0], (f / A.c | 0) * A.h + b[1], b[2] - b[0], b[3] - b[1], cx - w / 2, cy - h / 2, w, h);
}
function box(x, y, w, h) { g.fillStyle = '#fff'; g.fillRect(x - 3, y - 3, w + 6, h + 6); g.fillStyle = '#000'; g.fillRect(x, y, w, h); }

// ---------- entities ----------
const FOOT = { 1: 160, 142: 166, 155: 166, 158: 166, 292: 166, 378: 176, 383: 176, 310: 160, 286: 160, 350: 165, 335: 165, 301: 165 };
class Ent {
  constructor(s, a, x, y, o = {}) { this.s = s; this.x = x; this.y = y; this.sx = this.sy = 1; this.set(a == null ? S[s].def_ : a); Object.assign(this, o); }
  set(a, cb) { if (this.a === a && !cb) return this; this.a = a; this.f = 0; this.t = 0; this.done = false; this.cb = cb; return this; }
  spr(s, a, cb) { const fx = this.fx, fy = this.fy; this.s = s; this.a = -1; this.set(a, cb); this.at(fx, fy); return this; }
  get A() { return S[this.s].a[this.a]; }
  get footY() { return FOOT[this.s] || S[this.s].a[S[this.s].def_].bb[3]; }
  get fx() { return this.x + this.A.ox; } get fy() { return this.y + this.footY; }
  at(fx, fy) { this.x = fx - this.A.ox; this.y = fy - this.footY; return this; }
  key() { return this.z != null ? this.z : this.chr ? this.fy : this.y + (this.A.bb ? this.A.bb[3] : this.A.h) * this.sy; }
  step(dt) {
    if (this.still) return; const A = this.A; this.t += dt * 1000; let guard = 0;
    while (this.t >= (A.d[this.f] || 100) && guard++ < 50) {
      this.t -= A.d[this.f] || 100;
      if (this.f < A.n - 1) this.f++; else if (A.loop || this.rep) this.f = 0;
      else { if (!this.done) { this.done = true; const c = this.cb; this.cb = null; c && c(); } break; }
    }
  }
  draw() { blit(this.s, this.a, this.f, Math.round(this.x), Math.round(this.y), this.flip, this.sx, this.sy); }
}

// ---------- world built from the exported scene ----------
const ROOMS = {}, DOORS = {}, LC = s => (s || '').toLowerCase();
for (const a of D.acts) {
  const sp = S[a.s], A = sp && sp.a[sp.def_]; if (!A) continue;
  if (a.l === 0 && A.w > 400) { const b = A.bb; ROOMS[LC(a.n)] = { a, vx: a.x + b[0], vy: a.y + b[1], vw: b[2] - b[0], vh: b[3] - b[1], solids: A.b.map(q => [a.x + q[0], a.y + q[1], q[2], q[3]]) }; }
  if (a.door) DOORS[a.id] = { id: a.id, x: a.x, y: a.y, dir: a.door.dir, room: LC(a.door.room), to: a.door.to, lock: a.door.lock, side: A.w < 60 };
}
ROOMS['entry room'].vh = Math.min(ROOMS['entry room'].vh, 620);
for (const a of D.acts) if (a.door && DOORS[a.door.to]) DOORS[a.door.to].room = LC(a.door.toRoom);   // the far door always knows this room
for (const d of Object.values(DOORS)) {   // where somebody stands after coming through
  const o = { Up: [39, 146], Down: [39, 119], Right: [-10, 128], Left: [44, 128] }[d.dir]; d.px = d.x + o[0]; d.py = d.y + o[1]; d.toRoom = DOORS[d.to].room;
}
for (const k in ROOMS) { const r = ROOMS[k]; r.name = k; r.top = Math.max(...r.solids.filter(s => s[2] > 700 && s[1] < r.vy + r.vh / 2).map(s => s[1] + s[3])); r.bot = r.vy + r.vh; }
const HATCH = { id: 'hatch', room: 'master bedroom', toRoom: 'secret room', to: 'stairs', px: 3925, py: 1130 }, STAIRS = { id: 'stairs', room: 'secret room', toRoom: 'master bedroom', to: 'hatch', px: 4450, py: 625 };
const LINKS = { ...DOORS, hatch: HATCH, stairs: STAIRS };
function nextDoor(from, to) {
  const q = [from], via = { [from]: null };
  while (q.length) { const r = q.shift(); if (r === to) break; for (const d of Object.values(LINKS)) if (d.room === r && !(d.toRoom in via) && !(d.id === 'hatch' && !G.hatch)) { via[d.toRoom] = d; q.push(d.toRoom); } }
  if (!(to in via)) return null; let d = via[to]; while (d && d.room !== from) d = via[d.room]; return d;
}
const roomAt = (x, y) => Object.keys(ROOMS).find(k => { const r = ROOMS[k]; return x >= r.vx - 30 && x <= r.vx + r.vw + 30 && y >= r.vy - 190 && y <= r.vy + r.vh + 20; });

// ---------- items ----------
const ITEMS = {
  hands: { n: 'Empty hands', arms: [3, 3, 6, 5] },
  doll: { n: 'Doll', arms: [415, 3, 11, 12], ic: [417, 2, 0], d: 'Her doll. She used to sleep with it.' },
  milk: { n: 'Milk', arms: [175, 3, 6, 7], ic: [99, 0, 0], d: 'The last carton.' },
  key: { n: 'Gold key', arms: [220, 3, 12, 13], ic: [193, 0, 0], d: 'Warm, and covered in cat hair.' },
  bucket: { n: 'Bucket', arms: [208, 0, 1, 3], ic: [222, 0, 0], d: 'Good for leaks.' },
  axe: { n: 'Axe', arms: [89, 3, 6, 5], ic: [385, 2, 0], d: 'Heavy. Takes a moment to swing.' },
  slingshot: { n: 'Slingshot', arms: [246, 3, 10, 5], ic: [432, 0, 0], d: 'Stuns things. Hits high things.' },
  trap: { n: 'Bear trap', arms: [284, 12, 13, 15], ic: [374, 0, 0], d: 'Put it where something will walk.' },
  shotgun: { n: 'Shotgun', arms: [322, 12, 11, 13], ic: [324, 2, 0], d: "Dad's. Two shells." },
  ducky: { n: 'Ducky', arms: [575, 3, 11, 12], ic: [577, 0, 10], d: 'Squeak. Nothing can ignore a squeak.' },
};
const DIARY = {
  sister: 'My sister plays the piano at 11:15. The chandelier above it is older than the house.',
  sisterDoll: "She only plays when she can't find her doll.", mom: 'The kitchen ceiling leaks. Mom carries the plates right through it at 11:32.',
  bucket: 'There is a bucket in the basement.', key: 'The cat is lying on something gold. It will move for milk.',
  rat: 'Something comes in by the basement window at 11:40. It wants the cat.', dad: 'Dad gets home at 11:52. That is not how Dad walks.',
  hatch: 'There is a hatch beside the master bed. Old wood. An axe would do it.', spirit: "Don't stand in the dark. It fills up.",
  trap: 'The trap on the dining room wall still works. It does not care who steps in it.', hug: 'He stopped at midnight. Everyone was alive and nobody had hurt him.',
  aka: 'The toilet does not like being flushed.',
};
const learn = k => { if (!save.diary.includes(k)) { save.diary.push(k); store(); toast('New diary entry'); } };

// ---------- state ----------
let G = null;
const keys = {}, hit = {};
const P = {};
function newGame() {
  G = { mode: 'play', t: 0, clock: 0, ents: [], props: {}, solids: [], lit: {}, mons: [], npcs: [], parts: [], inter: [], dlg: null, fade: 1, fadeTo: 0, flash: 0, shake: 0, darkT: 0, ev: {}, inv: ['hands'], sel: 0, ff: 0, hatch: false, toast: null, flushes: 0, quack: 0, nextFlash: 8, cam: { x: 0, y: 0 }, shells: 2 };
  const skip = new Set(['Darkness', 'Camera', 'A interface', 'S interface', 'Tab interface', 'Item panel', 'Mom', 'Chandelier shadow']);
  const flat = new Set(['Hatch', 'Puddle', 'Diary', 'Stairs', 'Corpse', 'Cat cushion', 'Gold key']);
  const solid = { 'Pot table': 1, 'Grandfather clock': 1, Vase: 1, Fridge: 1, 'Sister bed': 1, Toilet: 1, Wardrobe: 1, Piano: 1, Table: 1, Chair2: 1, Chair3: 1, Lamp: 1, Stool: 1 };
  for (const a of D.acts) {
    if (skip.has(a.n) || !S[a.s] || !(S[a.s].a[S[a.s].def_].bb || S[a.s].a[S[a.s].def_].be)) continue;
    const e = new Ent(a.s, null, a.x, a.y, { sx: a.sx, sy: a.sy, name: a.n, id: a.id });
    const isRoom = a.l === 0 && e.A.w > 400;
    if (isRoom) e.z = -1e6; else if (flat.has(a.n)) e.z = -1e5 + a.o; else if (a.n === 'Chandelier') e.z = 1e6;
    if (a.door && (a.door.dir === 'Down')) e.front = true;
    e.room = isRoom ? LC(a.n) : a.door ? DOORS[a.id].room : a.light ? LC(a.light.room) : roomAt(a.x + e.A.w / 2, a.y + e.A.h / 2);
    if (a.n === 'Stairs' || a.n === 'Corpse' || a.n === 'Flies') e.room = 'secret room'; if (a.n === 'Chandelier' || a.n === 'Bear trap hung') e.room = 'dining room'; if (a.n === 'Hatch' || a.n === 'Bloody bed' || a.n === 'Wardrobe') e.room = 'master bedroom';
    if (a.n === 'Water drop' || a.n === 'Table' || a.n === 'Fridge') e.room = 'kitchen'; if (a.n === 'Cat' || a.n === 'Cat cushion' || a.n === 'Gold key') e.room = 'entry room';
    if (a.light) { G.lit[e.room] = a.light.on; e.sw = true; }
    if (a.n === 'Bloody bed') continue;                 // original only shows this after something happens
    if (solid[a.n]) for (const b of e.A.b) G.solids.push([a.x + b[0], a.y + b[1], b[2], b[3], a.n]);
    G.ents.push(e); (G.props[a.n] = G.props[a.n] || []).push(e);
  }
  const one = n => G.props[n][0];
  for (const n of ['Puddle', 'Ducky', 'Gold key', 'Fridge', 'Vase', 'Basement window', 'Cutting board', 'Bucket', 'Basement Shelf', 'Diary', 'Doll']) one(n).still = true;
  const bed = P.bed = add(16, 0, 2778, 1962, 'bedroom'); bed.A.bb; G.solids.push([2778 + 104, 1962 + 50, 62, 96, 'bed']); bed.z = 2095;
  P.cat = one('Cat'); P.cat.still = false; P.cat.chr = true; P.cat.rep = true; P.key = one('Gold key'); P.key.hidden = true;
  P.chand = one('Chandelier'); P.piano = one('Piano'); P.puddle = one('Puddle'); P.sbed = one('Sister bed'); P.win = one('Basement window'); P.fridge = one('Fridge');
  P.hatch = one('Hatch'); P.ward = one('Wardrobe'); P.tv = one('TV'); P.drop = one('Water drop'); P.toilet = one('Toilet');
  // player
  const e = add(1, 0, 0, 0, 'bedroom'); e.chr = true; e.hidden = true; e.at(2866, 2105);
  G.p = { e, room: 'bedroom', st: 1, out: false, busy: null, hide: false, snail: false, dead: false, stepT: 0, arm: new Ent(3, 3, 0, 0), sn: new Ent(779, 8, 0, 0), grace: 0 };
  bed.set(0, () => { bed.set(1); e.hidden = false; G.started = true; if (!save.loops) say([['', '11:00 PM. The storm woke me up.'], ['Tabby', "Everyone's home but Dad. So why does the house feel so full?"]]); });
  // people
  G.mom = npc(142, 'master bedroom', 3690, 1150, { state: 'room', alive: true, name: 'Mom', idle: 0, walk: 7 });
  G.sis = npc(119, 'sister room', 2700, 1100, { state: 'sleep', alive: true, name: 'Sister', idle: 0, walk: 1, left: true }); G.sis.e.hidden = true;
  G.cat = { state: 'cushion', alive: true };
  for (const r of G.props['Baby Rat']) { r.chr = true; r.home = [r.fx, r.fy]; r.wander = 0; }
  // pickups
  const sl = place(432, 0, 2986, 1000, 'sister room'), sh = place(324, 2, 4520, 520, 'secret room'); P.sl = sl; P.sh = sh;
  setupInteractions(one); G.room = 'bedroom'; camera(1);
}
function add(s, a, x, y, room, o) { const e = new Ent(s, a, x, y, o); e.room = room; G.ents.push(e); return e; }
function place(s, a, cx, cy, room) { const b = S[s].a[a].bb; return add(s, a, cx - (b[0] + b[2]) / 2, cy - (b[1] + b[3]) / 2, room); }
const rm = e => { e.gone = true; };
function npc(s, room, x, y, o) { const e = add(s, o.idle, 0, 0, room, { chr: true }); e.at(x, y); const n = { e, room, path: null, speed: 110, ...o }; G.npcs.push(n); return n; }
const lineRoom = n => n.room === G.p.room;

// ---------- dialogue ----------
function say(lines, cb) { if (G.dlg) { G.dlg.lines.push(...lines); return; } G.dlg = { lines: lines.slice(), i: 0, n: 0, cb }; }
const think = (...l) => say(l.map(t => ['Tabby', t]));
function toast(t) { if (G) G.toast = { t, life: 2.8 }; }

// ---------- inventory ----------
const has = k => G.inv.includes(k), held = () => G.inv[G.sel];
function give(k, silent) { if (!has(k)) G.inv.push(k); G.sel = G.inv.indexOf(k); sfx('ok'); if (!silent) toast('Got: ' + ITEMS[k].n); }
function take(k) { const i = G.inv.indexOf(k); if (i > 0) { G.inv.splice(i, 1); G.sel = clamp(G.sel >= i ? 0 : G.sel, 0, G.inv.length - 1); } }

// ---------- interactions ----------
function setupInteractions(one) {
  const I = (room, x, y, label, fn, when, r = 52) => G.inter.push({ room, x, y: Math.max(y, ROOMS[room].top + 18), ly: y, label, fn, when, r });
  for (const e of G.props['Light switch']) I(e.room, e.x + 5, e.y + 30, 'Light', () => { G.lit[e.room] = !G.lit[e.room]; sfx('light'); }, null, 38);
  I('bedroom', 2755, 2030, 'TV', () => { const c = [7, 2, 11, 6, 4, 9, 3, 1]; P.tv.ch = ((P.tv.ch || 0) + 1) % c.length; P.tv.x = P.tv.ch ? 2727 - 2 : 2727; P.tv.spr(20, c[P.tv.ch]); sfx('tv'); tvFix(); if (c[P.tv.ch] === 3) think('There was a crash on the coast road tonight. The car looks like ours.'); });
  tvFix();
  I('bedroom', 2698, 2030, 'Frolly', () => say([['Frolly', hint()]]), null, 34);
  I('bedroom', 2915, 2168, 'Diary', () => { G.menu = { tab: 1 }; }, null, 44);
  I('bedroom', 2570, 2110, 'Doll', () => { rm(one('Doll')); give('doll'); G.took = 1; }, () => !one('Doll').gone);
  I('sister room', 2986, 1040, 'Slingshot', () => { rm(P.sl); give('slingshot'); }, () => !P.sl.gone);
  I('sister room', 2660, 1090, 'Sister', () => say(has('doll') ? [['Tabby', "Fast asleep. If I wake her she'll only scream."], ['Tabby', "I'll give her the doll when she gets up."]] : [['Tabby', "She's asleep. Her arms are wrapped around nothing."]]), () => G.sis.state === 'sleep', 60);
  I('hallway', 3030, 1555, 'Clock', () => { if (G.mons.some(m => !m.dead)) think('It is ticking too loudly. Something heard it.'); else { G.ff = MIN * 4; toast('Waiting...'); } }, () => G.t < 59, 44);
  const art = { 'Dad painting': 'Dad. The eyes never look at the same place twice.', 'Mom portrait': 'Mom, before the tired started.', 'Sister painting': 'My sister. She hated sitting still for this.', 'Tabby painting': "That's me. I don't remember anyone painting it." };
  for (const k in art) { const e = one(k); I('hallway', e.x + 28, e.y + 90, 'Look', () => think(art[k]), null, 34); }
  I('entry room', 4560, 1745, 'Cat', catTalk, () => G.cat.alive && G.cat.state !== 'gone', 60);
  I('entry room', 4578, 1700, 'Gold key', () => { rm(P.key); give('key'); learn('key'); }, () => !P.key.hidden && !P.key.gone, 60);
  I('entry room', 4340, 1560, 'Shelf', () => think('Trophies, bottles, an old phone with no cord. It rings sometimes.'), null, 60);
  I('kitchen', 5620, 1150, 'Fridge', () => { if (P.fridge.open) return think('Empty. Just the light, and a smell.'); P.fridge.open = true; P.fridge.still = false; P.fridge.set(1); sfx('door'); give('milk'); }, null, 52);
  I('kitchen', 5436, 1240, 'Place bucket', () => putBucket(), () => has('bucket') && !G.bucket, 64);
  I('kitchen', 5436, 1240, 'Leak', () => { think("The ceiling is leaking. Somebody is going to slip on that."); learn('mom'); }, () => !has('bucket') && !G.bucket && G.t > 3, 34);
  I('basement', 3330, 2545, 'Axe', () => { rm(one('Axe')); give('axe'); }, () => !one('Axe').gone, 60);
  I('basement', 3716, 2560, 'Bucket', () => { rm(one('Bucket')); give('bucket'); }, () => !one('Bucket').gone, 52);
  I('dining room', 5285, 1800, 'Bear trap', () => { rm(one('Bear trap hung')); give('trap'); learn('trap'); }, () => !one('Bear trap hung').gone, 56);
  I('dining room', 5540, 1955, 'Snail', () => { rm(one('Snail')); G.p.snail = true; sfx('heal'); think('Hello, snail. You can ride on my head.', 'It feels safer, somehow.'); }, () => !one('Snail').gone, 46);
  I('dining room', 5590, 1930, 'Vase', () => think("Mom's vase. Do not touch. Do not run near it."), () => !P.vase, 34);
  I('bathroom', 1855, 1610, 'Flush', flush, () => !G.aka, 54);
  I('bathroom', 2012, 1600, 'Ducky', () => { const d = one('Ducky'); if (d.fell) { if (d.done) { rm(d); give('ducky'); } return; } d.fell = true; d.still = false; d.set(0, () => { }); sfx('squeak'); }, () => !one('Ducky').gone, 60);
  I('master bedroom', 3490, 1030, 'Hide', () => { if (G.p.breath > 0) return toast('I need to catch my breath first'); const w = G.mons.find(m => !m.dead && m.room === G.p.room); if (w) return toast('It can see me!'); G.p.hide = true; G.p.hideT = 0; P.ward.set(1); P.ward.still = true; P.ward.f = 0; G.p.e.hidden = true; sfx('door'); G.mons.forEach(m => m.lost = 9); }, null, 56);
  I('master bedroom', 3925, 1128, 'Climb up', () => travel(HATCH), () => G.hatch, 54);
  I('master bedroom', 3925, 1128, 'Hatch', () => { think('A hatch, nailed shut. The wood is old.', has('axe') ? 'Good thing I brought the axe.' : 'Something heavy could break it.'); learn('hatch'); }, () => !G.hatch, 54);
  I('secret room', 4430, 625, 'Climb down', () => travel(STAIRS), null, 50);
  I('secret room', 4530, 560, 'Shotgun', () => { rm(P.sh); give('shotgun'); think("Dad's gun. Two shells in it.", 'He told us he threw it away.'); }, () => !P.sh.gone, 60);
  I('secret room', 4690, 665, 'Body', () => think("I don't know who this was.", 'They had a key to our house.'), null, 44);
}
function tvFix() { const big = P.tv.a !== 0; if (big) { const A = P.tv.A; P.tv.x = 2755 - 29 + 0; P.tv.y = 1954; P.tv.z = null; } }
function hint() {
  const t = G.t, s = G.sis, m = G.mom;
  if (s.alive && !s.safe && t < 26) return has('doll') ? 'Ribbit. She wakes at 11:10. Put the doll in her arms before the music ends.' : 'Ribbit. Your sister is missing something soft and white.';
  if (m.alive && !m.safe && t < 32) { if (G.bucket) return 'Ribbit. Mom will keep her feet tonight.'; if (has('bucket')) return 'Ribbit. Kitchen floor. Under the drip.'; if (has('key')) return 'Ribbit. Gold opens the door downstairs on the left. Buckets live in basements.'; return has('milk') ? 'Ribbit. Cats will stand up for milk.' : 'Ribbit. Look in the fridge. Then look under the cat.'; }
  if (G.cat.alive && !G.ratDead && t < 46) return 'Ribbit. It comes from the basement window at 11:40, straight for the cat. Leave it something with teeth.';
  if (t < 60) return G.sis.alive && G.mom.alive && G.cat.alive ? "Ribbit. Don't hurt him. Just last until midnight." : 'Ribbit. When he comes, hide. Or find what he keeps up the hatch.';
  return 'Ribbit.';
}
function catTalk() {
  const c = G.cat;
  if (c.state !== 'cushion') { sfx('meow'); return think('Good cat.'); }
  if (!has('milk')) { sfx('meow'); return think("She won't budge. There's something shiny under her.", 'She only moves for food.'); }
  take('milk'); c.state = 'milk'; sfx('meow'); P.cat.rep = false; const ml = add(177, 0, 4400, 1628, 'entry room'); ml.z = -9e4; P.key.hidden = false; P.cat.z = null;
  P.cat.set(5); P.cat.walk = [4506, 1700, () => { P.cat.set(6); P.cat.rep = true; }]; learn('key'); toast('The cat moved');
}
function putBucket() { take('bucket'); G.bucket = add(222, 2, 5436 - 122, 1240 - 151, 'kitchen'); G.bucket.z = -8e4; G.bucket.set(2, () => { G.bucket.spr(222, 1); G.bucket.x = 5436 - 117; G.bucket.y = 1240 - 151; }); sfx('door'); rm(P.puddle); toast('The leak is covered'); }
function flush() { G.flushes++; sfx('flush'); if (G.flushes < 3) return G.flushes === 2 && think('It gurgled. Like a word.'); startAka(); }
function startAka() {
  if (G.aka) return; G.aka = true; learn('aka'); P.toilet.still = false; if (G.p.room === 'bathroom') sfx('scare');
  P.toilet.set(3, () => P.toilet.set(4, () => { P.toilet.set(2); monster({ kind: 'aka', s: 341, room: 'bathroom', x: 1900, y: 1660, walk: 0, idle: 0, speed: 146, hp: 3, kill: [341, 3], faces: 1, grab: 44, why: 'The thing in the toilet got you.' }); }));
}
function travel(d) { const to = LINKS[d.to]; G.trans = { t: 0, to }; sfx('door'); }

// ---------- NPC walking ----------
function goTo(n, room, x, y, speed, cb) { n.path = { room, x, y, cb }; if (speed) n.speed = speed; }
function walkTo(n, x, y, sp, dt) {
  const dx = x - n.e.fx, dy = y - n.e.fy, d = Math.hypot(dx, dy), s = sp * dt;
  if (Math.abs(dx) > 3) n.e.flip = (dx < 0) !== !!n.left; if (d <= s) { n.e.at(x, y); return true; }
  n.e.at(n.e.fx + dx / d * s, n.e.fy + dy / d * s); return false;
}
function stepPath(n, dt) {
  const p = n.path; if (!p) return; n.e.set(n.walk);
  if (n.room === p.room) { if (walkTo(n, p.x, p.y, n.speed, dt)) { n.path = null; n.e.set(n.idle); p.cb && p.cb(); } return; }
  const d = nextDoor(n.room, p.room); if (!d) { n.path = null; return; }
  if (walkTo(n, d.px, d.py, n.speed, dt)) { if (lineRoom(n)) sfx('door'); const o = LINKS[d.to]; n.room = n.e.room = o.room; n.e.at(o.px, o.py); if (lineRoom(n)) { sfx('door'); if (n.kind) { sfx('groan'); G.p.grace = .8; n.stun = .6; } } }
}

// ---------- monsters ----------
function monster(o) {
  const e = add(o.s, o.idle, 0, 0, o.room, { chr: true }); e.at(o.x, o.y);
  const m = { e, stun: .6, lost: 0, dead: false, left: o.faces < 0, hunting: true, ...o }; G.mons.push(m); return m;
}
function hurt(m, dmg, from) {
  if (m.dead || m.pal) return; if (m.kind === 'spirit') { m.stun = .8; return; }
  if (m.kind === 'dad') G.hurtDad = true;
  m.hp -= dmg; m.stun = Math.max(m.stun, dmg >= 3 ? 1.5 : .75); G.shake = .25; blood(m.e.fx, m.e.fy - 45, 10); const r = ROOMS[m.room]; m.e.at(clamp(m.e.fx + (from < m.e.fx ? 34 : -34), r.vx + 30, r.vx + r.vw - 30), m.e.fy); sfx('chop');
  if (m.hp <= 0) kill(m, dmg >= 3 ? 'shot' : 'axe');
}
function kill(m, how) {
  if (m.dead) return; const e = m.e, done = () => { e.still = true; };
  if (m.kind === 'dad') {
    G.hurtDad = true; m.kind = 'torso'; m.s = 383; m.hp = 3; m.stun = 2.2; m.walk = 2; m.idle = 2; m.speed = 126; m.kill = [383, 1]; m.why = 'Half of him was enough.'; m.faces = 1; m.left = false;
    if (how === 'trap') { m.stun = 4.9; e.spr(378, 3, () => e.spr(383, 0)); } else { e.spr(383, 0); } sfx('groan'); return;
  }
  m.dead = true; m.hunting = false; sfx('groan');
  if (m.kind === 'torso') { e.spr(383, 3, done); toast('He has stopped moving'); }
  if (m.kind === 'mom') e.spr(292, 1, done);
  if (m.kind === 'rat') { G.ratDead = true; how === 'shot' ? e.spr(335, 0, done) : how === 'trap' ? (e.spr(350, 1), e.rep = false, setTimeoutG(1.1, () => { e.spr(350, 0, done); })) : e.spr(350, 0, done); toast('The rat is dead'); }
  if (m.kind === 'aka') { e.set(2, () => rm(e)); }
  if (m.kind === 'spirit') rm(e);
}
function stepMon(m, dt) {
  const p = G.p, e = m.e; if (m.dead || p.dead) return; if (m.stun > 0) { m.stun -= dt; if (m.kind !== 'torso' || (e.s === 383 && e.done)) { if (e.s === m.s) e.set(m.idle); } return; }
  if (e.s !== m.s) e.spr(m.s, m.walk); if (m.pal) return;
  if (m.kind === 'spirit') { if (G.lit[m.room] || p.room !== m.room) { m.dead = true; rm(e); G.darkT = 0; puff(e.fx, e.fy - 50); return; } }
  if (m.lost > 0) m.lost -= dt;
  const same = m.room === p.room && !p.hide && m.lost <= 0;
  for (const t of G.traps || []) if (!t.shut && t.room === m.room && m.kind !== 'spirit' && m.kind !== 'aka' && dist(t.e.fx, t.e.fy, e.fx, e.fy) < 30) { snapTrap(t); rm(t.e); m.hp = 0; kill(m, 'trap'); return; }
  if (m.kind === 'rat' && G.cat.alive && !(same && dist(p.e.fx, p.e.fy, e.fx, e.fy) < 190)) {
    const c = P.cat; if (m.room === 'entry room' && dist(e.fx, e.fy, c.fx, c.fy) < 26) { G.cat.alive = false; G.cat.state = 'gone'; c.hidden = true; const b = add(244, 0, c.fx - 17, c.fy - 12, 'entry room'); b.z = -9e4; b.sx = 2; learn('rat'); m.stun = 2; sfx('meow'); toast('The cat stopped crying'); return; }
    m.path = null; m.speed = 92; goTo(m, 'entry room', c.fx, c.fy); stepPath(m, dt); return;
  }
  if (same) {
    m.path = null; e.set(m.walk); const d = dist(e.fx, e.fy, p.e.fx, p.e.fy);
    if (d > m.grab * .6) walkTo(m, p.e.fx, p.e.fy, m.chase || m.speed, dt);
    if (d < m.grab && p.grace <= 0 && !p.dead && !G.trans) caught(m);
  } else if (p.hide || m.lost > 0) { if (!m.path) { const ks = ['hallway', 'entry room', 'kitchen', 'sister room', 'bedroom']; const r = ROOMS[ks[Math.random() * ks.length | 0]]; goTo(m, r.name, rnd(r.vx + 60, r.vx + r.vw - 60), r.top + 70, 100); } stepPath(m, dt); }
  else { m.path = null; goTo(m, p.room, p.e.fx, p.e.fy, m.speed); stepPath(m, dt); }
}
function caught(m) {
  const p = G.p;
  if (p.snail) { p.snail = false; p.grace = 1.6; m.stun = 2.6; sfx('squeak'); G.shake = .3; const s = add(823, 0, 0, 0, p.room); s.at(p.e.fx, p.e.fy); s.z = -8e4; return toast('The snail took it for you'); }
  p.dead = true; G.why = m.why; sfx('scare'); G.shake = .5; p.e.hidden = true; m.stun = 99; G.flash = .25;
  learn({ dad: 'dad', torso: 'dad', rat: 'rat', mom: 'mom', spirit: 'spirit', aka: 'aka' }[m.kind]);
  const over = () => setTimeoutG(1, gameOver);
  if (m.kind === 'rat') { const b = add(310, 2, 0, 0, p.room, { chr: true }); b.at(p.e.fx, p.e.fy); b.set(2, over); }
  else { const r = ROOMS[p.room]; m.e.at(clamp(p.e.fx, r.vx + 80, r.vx + r.vw - 80), p.e.fy); m.e.spr(m.kill[0], m.kill[1], over); }
}
function gameOver() { sfx('dead'); G.mode = 'over'; G.overT = 0; G.tip = hint().replace('Ribbit. ', ''); save.loops++; store(); }
function snapTrap(t) { t.shut = true; sfx('trap'); G.shake = .3; t.e.still = false; t.e.set(1); }
function setTimeoutG(s, fn) { (G.timers = G.timers || []).push({ s, fn }); }
function blood(x, y, n, col = '#a8324a') { for (let i = 0; i < n; i++) G.parts.push({ x, y, vx: rnd(-90, 90), vy: rnd(-130, 10), g: 420, life: rnd(.4, .9), c: col, r: 4, fl: y + 45 }); }
function puff(x, y) { for (let i = 0; i < 16; i++) G.parts.push({ x: x + rnd(-20, 20), y: y + rnd(-40, 40), vx: rnd(-20, 20), vy: rnd(-50, -10), g: 0, life: rnd(.5, 1.1), c: '#15101c', r: 7, fl: 1e9 }); }

// ---------- using held items ----------
function useItem() {
  const p = G.p, k = held(), e = p.e, dir = e.flip ? -1 : 1; if (p.busy) return;
  const near = (x, y, r) => dist(e.fx, e.fy, x, y) < r, foes = (reach, band) => G.mons.filter(m => !m.dead && m.room === p.room && Math.abs(m.e.fy - e.fy) < band && (m.e.fx - e.fx) * dir > -18 && (m.e.fx - e.fx) * dir < reach);
  if (k === 'axe') {
    p.busy = 'axe'; e.set(5, () => { sfx('swing'); let did = false;
      for (const m of foes(92, 46)) { hurt(m, 1, e.fx); did = true; }
      if (!did && p.room === 'master bedroom' && !G.hatch && near(3925, 1128, 84)) { P.hatch.set(2, () => { P.hatch.set(1); P.hatch.still = true; P.hatch.f = 5; }); G.hatch = true; sfx('crash'); blood(3935, 1100, 14, '#9a6232'); toast('The hatch is open'); }
      else if (!did && p.room === 'dining room' && !P.vase && near(5590, 1930, 74)) { P.vase = true; const v = G.props.Vase[0]; v.still = false; v.set(2); sfx('crash'); think('Oops.'); }
      for (const r of G.props['Baby Rat']) if (r.room === p.room && !r.squish && dist(r.fx, r.fy, e.fx + 40 * dir, e.fy) < 46) { r.squish = true; r.set(1); sfx('chop'); }
      e.set(6, () => { p.busy = null; }); });
  } else if (k === 'shotgun') {
    if (!G.shells) { sfx('no'); return toast('No shells left'); }
    const fam = [G.sis, G.mom].find(n => n.alive && !n.e.hidden && n.room === p.room && (n.e.fx - e.fx) * dir > 0 && Math.abs(n.e.fy - e.fy) < 40);
    if (fam && !foes(450, 60).length) return think('No. Not at her.');
    G.shells--; p.busy = 'gun'; e.set(12); setTimeoutG(.8, () => { p.busy = null; }); sfx('shot'); G.flash = .18; G.shake = .4;
    for (let i = 0; i < 12; i++) G.parts.push({ x: e.fx + 62 * dir, y: e.fy - 46, vx: dir * rnd(300, 760), vy: rnd(-70, 70), g: 0, life: .22, c: '#ffb13d', r: 4, fl: 1e9 });
    for (const m of foes(450, 60)) hurt(m, 3, e.fx);
  } else if (k === 'slingshot') {
    const up = p.room === 'dining room' && P.chand.a === 1 && Math.abs(e.fx - 5408) < 95;
    if (up && G.sis.state === 'piano') return think("Not while she's sitting under it!");
    p.busy = 'sling'; sfx('sling'); e.set(up ? 10 : 9); setTimeoutG(.5, () => { p.busy = null; });
    G.parts.push({ x: e.fx + 20 * dir, y: e.fy - 50, vx: up ? (5408 - e.fx) * 3 : 620 * dir, vy: up ? -430 : 0, g: 0, life: up ? .33 : .6, c: '#8a6a50', r: 6, fl: 1e9, seed: !up });
    if (up) setTimeoutG(.33, () => dropChandelier(false));
  } else if (k === 'trap') {
    take('trap'); const t = add(282, 0, 0, 0, p.room, { chr: true, still: true }); t.at(e.fx + 24 * dir, e.fy + 2); t.z = -7e4; (G.traps = G.traps || []).push({ e: t, room: p.room, armed: false }); sfx('trap'); toast('Trap set. Mind your feet.');
  } else if (k === 'bucket') near(5436, 1240, 80) && p.room === 'kitchen' ? putBucket() : think('There has to be a leak somewhere.');
  else if (k === 'ducky') {
    if (G.quack > 0) return toast('It needs to puff back up'); G.quack = 12; sfx('squeak'); setTimeoutG(.25, () => sfx('squeak'));
    let any = 0; for (const m of G.mons) if (!m.dead && m.room === p.room) { m.stun = 3.2; any++; } toast(any ? 'It stopped to listen' : 'Squeak');
  } else if (k === 'doll') near(G.sis.e.fx, G.sis.e.fy, 80) && lineRoom(G.sis) && G.sis.state !== 'sleep' ? giveDoll() : think('One button eye. It is looking at me.');
  else if (k === 'milk') p.room === 'entry room' && near(4560, 1745, 90) ? catTalk() : think('Not thirsty. Somebody else might be.');
  else if (k === 'key') think('It fits two locks in this house.');
}

// ---------- family story beats ----------
function dropChandelier(onHer) {
  if (P.chand.a !== 1) return; P.chand.set(2); sfx('crash'); G.shake = .7; if (G.p.room === 'dining room') blood(5408, 2000, 20, '#c9b98a');
  P.piano.y = 1884 + 0; P.piano.x = 5294; G.solids = G.solids.filter(s => s[4] !== 'Piano'); G.solids.push([5330, 2010, 150, 40, 'wreck']);
  const A1 = S[162].a[onHer ? 1 : 3], A0 = S[162].a[0]; P.piano.y += A0.oy - A1.oy - (A0.h - A1.oy); P.piano.y = 1884; P.piano.set(onHer ? 1 : 3); P.piano.z = 2049;
}
function giveDoll() { take('doll'); const s = G.sis; s.safe = true; s.state = 'doll'; s.s = 491; s.e.spr(491, 0); s.e.z = null; s.walk = 1; s.idle = 0; sfx('heal'); learn('sisterDoll');
  say([['Sister', 'You found her.'], ['Sister', "Then I don't have to play tonight. The piano was asking me to."], ['', 'Your sister is safe.']], () => goTo(s, 'sister room', 2720, 1120, 100)); }
function talkSis() {
  const s = G.sis; if (has('doll')) return giveDoll();
  if (s.state === 'piano') say([['Sister', "Shh. It wants the whole song."], ['Sister', "I can't sleep without my doll, so it may as well be this."]]);
  else if (s.safe) say([['Sister', s.state === 'doll' ? 'We are both staying right here.' : 'You broke it. Good.']]);
  else say([['Sister', "I can't find my doll. I'm going to play the piano instead."]]), learn('sister');
}
function talkMom() {
  const m = G.mom; if (m.safe) return say([['Mom', 'Sandwiches are on the table. Save one for your father.']]);
  if (m.state === 'room') return say([['Mom', "Can't sleep either? I'll make us something."]]);
  say(G.bucket ? [['Mom', 'You put a bucket down? Look at you, all grown up.']] : [['Mom', "Midnight sandwiches. Ready at half past."], ['Mom', "Mind the floor, the ceiling's dripping. The bucket is down in the basement."], ['Mom', "I'd fetch it, but that cat has hidden the key again."]]); learn('bucket');
}
const ev = (t, k, fn) => { if (G.t >= t && !G.ev[k]) { G.ev[k] = 1; fn(); } };
function story() {
  const s = G.sis, m = G.mom;
  ev(5, 'momGo', () => { m.state = 'walk'; goTo(m, 'kitchen', 5490, 1158, 115, () => { m.state = 'cook'; m.e.set(2); m.e.flip = false; const c = G.props['Cutting board'][0]; c.still = false; c.set(3); }); });
  ev(10, 'sisWake', () => P.sbed.set(1, () => { P.sbed.set(2); s.e.hidden = false; s.e.at(2680, 1120); s.state = 'walk'; const go = () => goTo(s, 'dining room', 5406, 2054, 138, () => {
    if (P.chand.a !== 1) { s.safe = true; s.state = 'safe'; if (lineRoom(s)) say([['Sister', 'The piano...'], ['Sister', 'It sounds better like this.'], ['', 'Your sister is safe.']]); else toast('Your sister is safe'); goTo(s, 'sister room', 2720, 1120, 100); return; }
    s.state = 'piano'; s.e.set(3); s.e.flip = false; s.e.z = 2052; if (!lineRoom(s)) toast('Somebody is playing the piano'); }); go(); }));
  if (s.state === 'piano') ev(27, 'chand', () => { s.alive = false; s.state = 'dead'; s.e.hidden = true; dropChandelier(true); learn('sister'); if (G.p.room === 'dining room') { G.flash = .3; say([['Tabby', 'No. No no no.']]); } else toast('The music stopped'); setTimeoutG(MIN * 9, startAka); });
  ev(32, 'momServe', () => { m.state = 'serve'; m.walk = 16; m.idle = 11; G.props['Cutting board'][0].set(2); goTo(m, 'kitchen', 5436, 1236, 70, () => {
    if (G.bucket) { goTo(m, 'kitchen', 5360, 1270, 80, () => { m.e.set(15); m.safe = true; m.state = 'safe'; m.walk = 7; m.idle = 0; setTimeoutG(2, () => m.e.set(0)); place(268, 2, 5388, 1268, 'kitchen').z = 1400; if (lineRoom(m)) say([['Mom', "Supper's up! Leave a plate for Dad."], ['', 'Mom is safe.']]); else toast('Mom is safe'); }); return; }
    m.alive = false; m.state = 'dead'; sfx('slip'); G.shake = .2; learn('mom'); m.e.spr(155, 0); if (!lineRoom(m)) toast('Something fell in the kitchen');
    setTimeoutG(MIN * 3, () => m.e.spr(155, 1, () => { rm(m.e); monster({ kind: 'mom', s: 158, room: 'kitchen', x: m.e.fx, y: m.e.fy, walk: 1, idle: 0, speed: 112, chase: 124, hp: 3, kill: [158, 2], faces: 1, grab: 36, why: 'Mom found you. She held on too tight.' }); sfx('groan'); toast('Something got up in the kitchen'); })); }); });
  ev(40, 'power', () => { for (const k in G.lit) G.lit[k] = false; sfx('thunder'); G.flash = .35; toast('The power went out'); });
  ev(40.5, 'rat', () => { P.win.still = false; P.win.set(5); sfx('crash'); G.rat = monster({ kind: 'rat', s: 301, room: 'basement', x: 3575, y: 2610, walk: 7, idle: 9, speed: 92, chase: 142, hp: 3, kill: [301, 8], faces: 1, grab: 40, why: 'The rat was hungry.' }); G.rat.e.set(4); G.rat.stun = 1; if (G.p.room !== 'basement') toast('Glass broke in the basement'); });
  for (const t of [49, 50, 51]) ev(t, 'k' + t, () => { sfx('knock'); G.shake = .12; if (t === 49) toast('Somebody is at the front door'); });
  ev(52, 'dad', () => { sfx('door'); learn('dad'); G.dad = monster({ kind: 'dad', s: 378, room: 'entry room', x: 4322, y: 1930, walk: 1, idle: 0, speed: 104, chase: 126, hp: 5, kill: [378, 2], faces: -1, grab: 42, why: 'Dad is home.' }); toast("Dad's home"); });
  ev(60, 'mid', midnight);
}
function midnight() {
  sfx('chime'); const d = G.dad, all = G.sis.alive && G.mom.alive && G.cat.alive; for (const m of G.mons) if (m !== d && !m.dead) { m.dead = true; puff(m.e.fx, m.e.fy - 40); rm(m.e); }
  if (G.p.hide) unhide();
  if (all && d && !G.hurtDad) { d.pal = true; d.hunting = false; d.path = null; G.waitHug = true; d.stun = 0; d.e.spr(378, 5); learn('hug'); for (const k in G.lit) G.lit[k] = true;
    say([['', 'The clock strikes twelve. The house lets go of something.'], ['Tabby', G.p.room === d.room ? "He stopped. He's... crying?" : 'The footsteps stopped. I should go and find him.']]); return; }
  const n = [G.sis, G.mom, G.cat].filter(x => x.alive).length; finish(n === 3 ? 'three' : n ? 'some' : 'none');
}
const ENDS = {
  hug: ['HOME', "Everybody was still awake when Dad got in. We had sandwiches at midnight. Nobody asked about the blood on his sleeve, and by morning there wasn't any."],
  three: ['THREE PLATES', 'We made it to morning, all of us but one. Mom still sets a plate for him.'],
  some: ["WHAT'S LEFT", 'The sun came up like it always does. It did not seem to know what it was missing.'],
  none: ['QUIET HOUSE', 'I lived. There is nobody left to tell. I think I will go back to bed, and try again.'],
  left: ['FRONT DOOR', 'He left it open behind him. I ran. I did not look back at the windows, and I did not count who was in them.'],
};
function finish(k) { G.fin = { k, t: 0 }; G.fadeTo = 1; G.p.busy = 'end'; setTimeoutG(1.6, () => { G.mode = 'end'; G.endT = 0; if (!save.ends.includes(k)) save.ends.push(k); save.loops++; store(); }); }
function hug() { const d = G.dad; G.waitHug = false; G.p.busy = 'hug'; G.p.e.hidden = true; d.e.set(6, () => setTimeoutG(1.5, () => finish('hug'))); sfx('heal'); }
function unhide() { const p = G.p; p.hide = false; p.e.hidden = false; P.ward.set(0); P.ward.still = false; p.e.at(3490, 1040); sfx('door'); p.grace = .5; p.breath = 9; }

// ---------- player ----------
function blocked(x, y) {
  const r = ROOMS[G.p.room]; const a = x - 14, b = y - 13, c = x + 14;
  for (const s of r.solids) if (c > s[0] && a < s[0] + s[2] && y > s[1] && b < s[1] + s[3]) return true;
  for (const s of G.solids) if (c > s[0] && a < s[0] + s[2] && y > s[1] && b < s[1] + s[3]) return true; return false;
}
function stepPlayer(dt) {
  const p = G.p, e = p.e; if (p.dead || !G.started) return; p.grace -= dt; p.breath = (p.breath || 0) - dt;
  if (p.hide) { p.hideT += dt; if (hit.a || p.hideT > 18) { if (p.hideT > 18) think("I can't breathe in here."); unhide(); } return; }
  if (p.busy || G.trans) return;
  let dx = (keys.right ? 1 : 0) - (keys.left ? 1 : 0), dy = (keys.down ? 1 : 0) - (keys.up ? 1 : 0); if (stick.on) { dx = stick.x; dy = stick.y; }
  const mv = Math.hypot(dx, dy) > .2, run = mv && (keys.run || stick.run) && !p.out;
  p.st = clamp(p.st + (run ? -dt / 4.2 : dt / (mv ? 6 : 3.5)), 0, 1); if (p.st <= 0) p.out = true; if (p.st > .4) p.out = false;
  const A = ITEMS[held()].arms;
  if (mv) {
    const l = Math.max(1, Math.hypot(dx, dy)), sp = (run ? 222 : p.out ? 105 : 140) * dt, nx = e.fx + dx / l * sp, ny = e.fy + dy / l * sp * .85;
    if (!blocked(nx, e.fy)) e.at(nx, e.fy); if (!blocked(e.fx, ny)) e.at(e.fx, ny);
    if (Math.abs(dx) > .15) e.flip = dx < 0; e.set(run ? 4 : 3); p.arm.s = A[0]; p.arm.set(run ? A[3] : A[2]);
    p.stepT -= dt * (run ? 1.6 : 1); if (p.stepT < 0) { p.stepT = .36; sfx('step'); }
    for (const d of Object.values(DOORS)) { if (d.room !== p.room) continue; const cx = Math.abs(e.fx - d.x - 39) < 32, sy = e.fy > d.y + 78 && e.fy < d.y + 168;
      const go = d.dir === 'Up' ? dy < -.4 && cx && e.fy < d.y + 146 : d.dir === 'Down' ? dy > .4 && cx && e.fy > d.y + 116 : d.dir === 'Right' ? dx > .4 && sy && e.fx > d.x - 6 : dx < -.4 && sy && e.fx < d.x + 40;
      if (go) { tryDoor(d); break; } }
    if (p.room === 'entry room' && dy > .4 && Math.abs(e.fx - 4322) < 40 && e.fy > ROOMS['entry room'].bot - 22) { if (G.dad && !G.waitHug) finish('left'); else if (!G.ev.front) { G.ev.front = 1; think('The front door is locked. Dad has the only key.'); } }
  } else { e.set(0); p.arm.s = A[0]; p.arm.set(A[1]); }
  for (const t of G.traps || []) { const d = dist(t.e.fx, t.e.fy, e.fx, e.fy); if (d > 46) t.armed = true; if (t.armed && !t.shut && t.room === p.room && d < 20) { snapTrap(t); rm(t.e); p.dead = true; e.hidden = true; G.why = 'You stepped in your own trap.'; learn('trap'); const b = add(286, 0, 0, 0, p.room, { chr: true }); b.at(e.fx, e.fy); b.set(0, () => setTimeoutG(1, gameOver)); return; } }
  // darkness
  if (!G.lit[p.room] && G.t > 14 && !G.waitHug) { G.darkT += dt; if (G.darkT > 11 && !G.mons.some(m => m.kind === 'spirit' && !m.dead)) { const r = ROOMS[p.room], x = e.fx > r.vx + r.vw / 2 ? r.vx + 50 : r.vx + r.vw - 50; monster({ kind: 'spirit', s: 443, room: p.room, x, y: clamp(e.fy, r.top + 30, r.bot - 20), walk: 1, idle: 1, speed: 92, hp: 99, kill: [443, 0], faces: 1, grab: 30, why: 'Something in the dark was already standing next to you.' }); sfx('scare'); toast('Turn on the light!'); learn('spirit'); } } else G.darkT = Math.max(0, G.darkT - dt * 4);
  if (hit.q) { G.sel = (G.sel + G.inv.length - 1) % G.inv.length; sfx('blip'); } if (hit.e) { G.sel = (G.sel + 1) % G.inv.length; sfx('blip'); }
  if (hit.s) useItem(); if (hit.a) { const n = G.near; if (n) n.fn(); }
}
function tryDoor(d) {
  if (d.lock && !G['un' + d.id]) { if (has('key')) { G['un' + d.id] = 1; sfx('ok'); toast('Unlocked'); const s = add(234, 0, d.x - 100, d.y - 30, d.room); s.z = 1e6; s.cb = () => rm(s); } else { if (!(G.lockT > 0)) { sfx('no'); toast('Locked. The keyhole is gold.'); G.lockT = 1.5; } return; } }
  travel(d);
}
function findNear() {
  const p = G.p, e = p.e; G.near = null; if (p.dead || p.hide || p.busy || G.trans || !G.started) return; let best = 1e9;
  const c = G.inter.filter(i => i.room === p.room && (!i.when || i.when()));
  for (const n of [[G.sis, talkSis, 'Sister'], [G.mom, talkMom, 'Mom']]) if (n[0].alive && !n[0].e.hidden && lineRoom(n[0])) c.push({ x: n[0].e.fx, y: n[0].e.fy, ly: n[0].e.fy - 60, label: has('doll') && n[2] === 'Sister' ? 'Give doll' : n[2], fn: n[1], r: 58, pri: 20 });
  if (G.waitHug && lineRoom(G.dad)) c.push({ x: G.dad.e.fx, y: G.dad.e.fy, ly: G.dad.e.fy - 60, label: 'Hug Dad', fn: hug, r: 75, pri: 40 });
  for (const i of c) { const d = dist(e.fx, e.fy, i.x, i.y); if (d < i.r && d - (i.pri || 0) < best) { best = d - (i.pri || 0); G.near = i; } }
}
function camera(k) {
  const r = ROOMS[G.room], p = G.p.e; let x = r.vw + 40 <= VW ? r.vx + r.vw / 2 : clamp(p.fx, r.vx - 20 + VW / 2, r.vx + r.vw + 20 - VW / 2), y = r.vh + 30 <= VH ? r.vy + r.vh / 2 : clamp(p.fy - 50, r.vy - 15 + VH / 2, r.vy + r.vh + 15 - VH / 2);
  G.cam.x += (x - G.cam.x) * k; G.cam.y += (y - G.cam.y) * k;
}

// ---------- update ----------
function update(dt) {
  if (G.toast && (G.toast.life -= dt) < 0) G.toast = null; G.fade += clamp(G.fadeTo - G.fade, -dt * 2, dt * 1.2);
  if (G.dlg) { const d = G.dlg, full = d.lines[d.i][1].length; const o = d.n; d.n = Math.min(full, d.n + dt * 42); if ((o / 3 | 0) !== (d.n / 3 | 0)) sfx('blip'); if (hit.a || hit.s || hit.menu) { if (d.n < full) d.n = full; else { d.i++; d.n = 0; if (d.i >= d.lines.length) { G.dlg = null; d.cb && d.cb(); } } } return; }
  if (G.menu) { if (hit.left || hit.right || hit.q || hit.e) { G.menu.tab ^= 1; sfx('blip'); } if (hit.menu || hit.a || hit.s) { G.menu = null; sfx('light'); } return; }
  if (hit.menu && G.started && !G.p.dead) { G.menu = { tab: 0 }; sfx('light'); return; }
  let n = 1; if (G.ff > 0) { n = 8; if (G.mons.some(m => !m.dead) || keys.left || keys.right || keys.up || keys.down) G.ff = 0; }
  for (let i = 0; i < n && !G.dlg; i++) { if (G.ff > 0) G.ff -= dt; tick(dt); for (const k in hit) hit[k] = false; }
}
function tick(dt) {
  if (G.trans) { const T = G.trans; T.t += dt; G.fade = clamp(T.t < .2 ? T.t / .2 : 2 - T.t / .2, 0, 1); if (T.t >= .2 && !T.sw) { T.sw = 1; G.p.room = G.room = T.to.room; G.p.e.room = T.to.room; G.p.e.at(T.to.px, T.to.py); G.darkT = 0; G.p.grace = .9; camera(1); } if (T.t > .4) { G.trans = null; G.fade = 0; } }
  if (G.started && !G.p.dead && !G.fin) { if (G.t < 60) G.t += dt / MIN; story(); }
  for (const t of (G.timers || []).slice()) if ((t.s -= dt) <= 0) { G.timers.splice(G.timers.indexOf(t), 1); t.fn(); }
  stepPlayer(dt); if (G.mode !== 'play') return;
  G.quack -= dt; G.lockT = (G.lockT || 0) - dt; G.flash = Math.max(0, G.flash - dt); G.shake = Math.max(0, G.shake - dt);
  if ((G.nextFlash -= dt) < 0) { G.nextFlash = rnd(14, 30); sfx('thunder'); if (G.p.room === 'kitchen') G.flash = .1; const w = G.props['Kitchen window'][0]; w.set(1, () => w.set(0)); }
  P.puddle.f = clamp(G.t / 32 * 6 | 0, 0, 6);
  if (!G.bucket || 1) { G.dripT = (G.dripT || 0) - dt; const d = P.drop; if (G.dripT < 0) { G.dripT = 1.8; d.y = 878; d.vy = 0; d.set(0); d.fall = true; } if (d.fall) { d.vy += 500 * dt; d.y += d.vy * dt; if (d.y > 1195) { d.y = 1195; d.fall = false; d.set(1); if (G.p.room === 'kitchen') sfx('drip'); } } d.z = 1150; d.hidden = !d.fall && d.done; }
  for (const n of G.npcs) { stepPath(n, dt); if (n.alive && !n.path && (n.safe || n.state === 'room') && lineRoom(n) && n.e.a === n.idle) { n.e.flip = (G.p.e.fx < n.e.fx) !== !!n.left; } }
  for (const m of G.mons) stepMon(m, dt);
  const c = P.cat; if (c.walk && !G.cat.gone) { const n = { e: c, left: true }; if (walkTo(n, c.walk[0], c.walk[1], 60, dt)) { const f = c.walk[2]; c.walk = null; f(); } }
  for (const r of G.props['Baby Rat']) if (!r.squish) { r.wander -= dt; if (r.wander < 0) { r.wander = rnd(1, 3); r.dest = Math.random() < .5 ? null : [r.home[0] + rnd(-90, 90), r.home[1] + rnd(-20, 30)]; } if (r.dest) { r.set(0); if (walkTo({ e: r }, r.dest[0], r.dest[1], 50, dt)) r.dest = null; } else r.set(2); }
  for (const e of G.ents) if (!e.gone) e.step(dt); G.ents = G.ents.filter(e => !e.gone); G.p.arm.step(dt); G.p.sn.step(dt);
  for (const q of G.parts) { q.life -= dt; q.vy += q.g * dt; q.x += q.vx * dt; q.y += q.vy * dt; if (q.y > q.fl) { q.y = q.fl; q.vx = q.vy = 0; } if (q.seed) for (const m of G.mons) if (!m.dead && m.room === G.p.room && Math.abs(m.e.fx - q.x) < 24 && Math.abs(m.e.fy - 50 - q.y) < 55) { m.stun = 1.5; q.life = 0; if (m.kind === 'dad') G.hurtDad = G.hurtDad || false; sfx('chop'); break; } }
  G.parts = G.parts.filter(q => q.life > 0); findNear(); camera(1 - Math.exp(-dt * 7));
}

// ---------- render ----------
function drawPlayer() {
  const p = G.p, e = p.e; if (e.hidden) return; if (p.grace > .6 && (performance.now() / 70 | 0) % 2) return; e.draw(); const fl = e.flip, x = Math.round(e.x), y = Math.round(e.y);
  if (!p.busy && e.a !== 8) { const a = p.arm; if (a.a !== undefined && S[a.s].a[a.a]) blit(a.s, a.a, e.f, x, y, fl); }
  if (p.snail) { const a = { 0: 8, 3: 9, 4: 12, 5: 10, 6: 11, 9: 14, 10: 15, 12: 8 }[e.a]; if (a) blit(779, a, e.f, x, y, fl); }
}
function renderPlay() {
  g.fillStyle = '#000'; g.fillRect(0, 0, W, H); const sh = G.shake > 0 ? G.shake * 14 : 0, cx = Math.round((G.cam.x - VW / 2) * Z) / Z + rnd(-sh, sh), cy = Math.round((G.cam.y - VH / 2) * Z) / Z + rnd(-sh, sh);
  const r = ROOMS[G.room], lit = G.lit[G.room]; g.save(); g.scale(Z, Z); g.translate(-cx, -cy);
  g.beginPath(); g.rect(r.vx, r.vy - 2, r.vw, r.vh + 40); g.clip();
  const list = G.ents.filter(e => e.room === G.room && !e.hidden && !e.gone).sort((a, b) => a.key() - b.key());
  for (const e of list) { if (e === G.p.e) drawPlayer(); else { if (e.front) { const near = Math.abs(G.p.e.fx - e.x - 39) < 70 && G.p.e.fy > e.y; g.globalAlpha = near ? .35 : .85; } e.draw(); g.globalAlpha = 1; } }
  for (const q of G.parts) { g.fillStyle = q.c; g.fillRect(q.x - q.r / 2, q.y - q.r / 2, q.r, q.r); }
  g.restore();
  // light
  dg.globalCompositeOperation = 'source-over'; dg.clearRect(0, 0, W, H); dg.fillStyle = lit ? 'rgba(12,6,30,.24)' : 'rgba(3,1,8,.94)'; dg.fillRect(0, 0, W, H); dg.globalCompositeOperation = 'destination-out';
  const glow = (x, y, rad, a) => { const X = (x - cx) * Z, Y = (y - cy) * Z, R = rad * Z, q = dg.createRadialGradient(X, Y, 0, X, Y, R); q.addColorStop(0, `rgba(0,0,0,${a})`); q.addColorStop(.55, `rgba(0,0,0,${a * .55})`); q.addColorStop(1, 'rgba(0,0,0,0)'); dg.fillStyle = q; dg.fillRect(X - R, Y - R, R * 2, R * 2); };
  glow(G.p.e.fx, G.p.e.fy - 45, lit ? 260 : 125, lit ? .9 : .86);
  if (G.room === 'bedroom') { glow(2852, 2020, 90, .7); if (P.tv.ch) glow(2755, 1990, 110, .7 + rnd(0, .12)); } if (G.room === 'kitchen') glow(5436, 985, 130, .5); if (G.room === 'dining room' && P.chand.a === 1) glow(5408, 1850, 190, .6 + rnd(0, .06)); if (G.room === 'basement') glow(3575, 2435, 100, .35);
  if (G.traps) for (const t of G.traps) if (!t.shut && t.room === G.room) glow(t.e.fx, t.e.fy, 34, .5);
  if (!lit && G.darkT > 5) { dg.globalCompositeOperation = 'source-over'; dg.fillStyle = `rgba(0,0,0,${clamp((G.darkT - 5) / 14, 0, .5)})`; dg.fillRect(0, 0, W, H); }
  g.drawImage(dark, 0, 0); if (G.flash > 0) { g.fillStyle = `rgba(255,250,240,${Math.min(.75, G.flash * 2.4)})`; g.fillRect(0, 0, W, H); }
  if (!lit) for (const m of G.mons) if (!m.dead && m.room === G.room) { g.fillStyle = '#ff3b3b'; const X = (m.e.fx - cx) * Z, Y = (m.e.fy - cy - (m.kind === 'rat' ? 42 : 88)) * Z; g.fillRect(X - 7, Y, 4, 4); g.fillRect(X + 5, Y, 4, 4); }
  // HUD
  const ex = (G.p.e.fx - cx) * Z, ey = (G.p.e.fy - cy) * Z;
  if (G.p.st < .99 && !G.p.hide && !G.p.dead) { g.fillStyle = '#26382c'; g.fillRect(ex - 36, ey + 10, 72, 6); g.fillStyle = G.p.out ? '#d65a5a' : '#7fd36b'; g.fillRect(ex - 36, ey + 10, 72 * G.p.st, 6); }
  const n = G.near; if (n && !G.dlg && !G.trans) { const X = clamp((n.x - cx) * Z, 90, W - 90), Y = clamp((Math.min(n.ly, n.y) - cy) * Z - 74, 70, H - 120), w = n.label.length * 12 + 50; g.fillStyle = 'rgba(0,0,0,.72)'; g.fillRect(X - w / 2, Y - 4, w, 30); blit(65, 3, 0, X - w / 2 + 2, Y - 8, 0, .8, .8); text(n.label, X - w / 2 + 40, Y + 2); }
  if (G.p.hide) text('Hiding. Press A to get out.', W / 2, 90, { al: 'c' });
  const mm = Math.min(60, G.t | 0), tm = mm === 60 ? '12:00 AM' : `11:${String(mm).padStart(2, '0')} PM`; text(tm, W - (touch ? 84 : 24), 20, { al: 'r', k: 1.5, c: mm >= 50 ? '#ff8a8a' : '#fff' });
  const k = held(); g.fillStyle = 'rgba(0,0,0,.6)'; const iy = 16; g.fillRect(16, iy, 62, 62); g.strokeStyle = '#fff'; g.lineWidth = 2; g.strokeRect(17, iy + 1, 60, 60); if (ITEMS[k].ic) icon(ITEMS[k].ic, 47, iy + 31, 46); text(ITEMS[k].n + (k === 'shotgun' ? ` (${G.shells})` : ''), 90, iy + 6); if (G.inv.length > 1) { for (let i = 0; i < G.inv.length; i++) { g.fillStyle = i === G.sel ? '#fff' : '#666'; g.fillRect(91 + i * 13, iy + 42, 8, 8); } }
  if (G.toast) { const a = Math.min(1, G.toast.life * 2), w = G.toast.t.length * 12 + 36; g.globalAlpha = a; g.fillStyle = 'rgba(0,0,0,.75)'; g.fillRect(W / 2 - w / 2, H - 66, w, 36); text(G.toast.t, W / 2, H - 58, { al: 'c' }); g.globalAlpha = 1; }
  if (G.t < 2.2 && G.started && !G.dlg && !touch && save.loops < 2) { g.fillStyle = 'rgba(0,0,0,.7)'; g.fillRect(0, H - 34, W, 34); text('ARROWS move  SHIFT run  A interact  S use item  Q/E switch  SPACE menu', W / 2, H - 27, { al: 'c', c: '#ddd' }); }
  if (G.fade > 0) { g.fillStyle = `rgba(0,0,0,${G.fade})`; g.fillRect(0, 0, W, H); }
  if (G.dlg) { const d = G.dlg, [who, t] = d.lines[d.i]; box(130, H - 158, 700, 128); let y = H - 144; if (who) { text(who, 152, y, { c: { Mom: '#f29ac0', Sister: '#ff6d7d', Tabby: '#6fd1c0', Frolly: '#b5dd54' }[who] || '#fff' }); y += 28; } let left = d.n | 0; for (const l of wrap(t, 54)) { text(l.slice(0, Math.max(0, left)), 152, y); left -= l.length + 1; y += 25; } if (d.n >= t.length && (performance.now() / 400 | 0) % 2) text('A', 800, H - 58, { c: '#999' }); }
  if (G.menu) menu();
}
function menu() {
  g.fillStyle = 'rgba(0,0,0,.7)'; g.fillRect(0, 0, W, H); box(90, 50, W - 180, H - 100); const m = G.menu;
  text('ITEMS', 130, 72, { c: m.tab ? '#666' : '#fff', k: 1.5 }); text('DIARY', 270, 72, { c: m.tab ? '#fff' : '#666', k: 1.5 }); text('left/right: page   A: close', W - 120, 78, { al: 'r', c: '#888' });
  if (!m.tab) {
    G.inv.slice(1).forEach((k, i) => { const x = 130 + (i % 2) * 350, y = 130 + (i / 2 | 0) * 68; icon(ITEMS[k].ic, x + 24, y + 20, 44); text(ITEMS[k].n, x + 62, y); wrap(ITEMS[k].d, 23).forEach((l, j) => text(l, x + 62, y + 20 + j * 18, { c: '#999', k: .9 })); });
    if (G.inv.length < 2) text('Nothing yet.', 130, 130, { c: '#999' }); const st = (n, v) => `${n}: ${v}`, s = G.sis, mo = G.mom;
    text([st('Sister', s.alive ? s.safe ? 'safe' : 'awake soon' : 'gone').replace('awake soon', s.state === 'sleep' ? 'asleep' : 'awake'), st('Mom', mo.alive ? mo.safe ? 'safe' : 'alive' : 'gone'), st('Cat', G.cat.alive ? G.ratDead ? 'safe' : 'alive' : 'gone')].join('    '), W / 2, H - 92, { al: 'c', c: '#6fd1c0' });
  } else { if (!save.diary.length) text('The pages are blank. For now.', 130, 130, { c: '#999' }); let y = 116; for (const k of save.diary.slice(-9)) for (const [j, l] of wrap(DIARY[k] || '', 54).entries()) { text((j ? '  ' : '- ') + l, 130, y, { c: '#ddd' }); y += j ? 21 : 21; } }
}
function renderTitle(t) {
  g.fillStyle = '#07050c'; g.fillRect(0, 0, W, H); g.save(); g.globalAlpha = .9; blit(542, 1, 0, 480 - 211, 190, 0, 1, 1); g.restore();
  g.fillStyle = '#7f93b355'; for (let i = 0; i < 90; i++) { const x = (i * 137 + t * 90) % W, y = (i * 211 + t * 640) % H; g.fillRect(x, y, 2, 12); }
  const fl = Math.sin(t * 23) * Math.sin(t * 1.7) > .93 ? .3 : 1; g.globalAlpha = fl; blit(252, 4, 0, 480 - 539, 175 - 231, 0, .56, .56); g.globalAlpha = .55 + .45 * Math.sin(t * 2.4); blit(254, save.loops ? 2 : 0, 0, 480 - 146, 320, 0); g.globalAlpha = 1;
  text(touch ? 'Tap to start' : 'Press any key', 480, 430, { al: 'c', c: '#aaa' }); text('Original game by Chris Rats & Isaac Nite', 480, 498, { al: 'c', c: '#777' });
  if (save.loops) text(`Nights: ${save.loops}   Endings: ${save.ends.length}/5`, 480, 20, { al: 'c', c: '#6fd1c0' });
}
function renderOver() {
  g.fillStyle = '#000'; g.fillRect(0, 0, W, H); blit(495, 0, (G.overT * 10 | 0) % 3, 0, 0); text(G.why || '', 480, 250, { al: 'c', c: '#ff8a8a' });
  wrap(G.tip, 56).forEach((l, i) => text(l, 480, 310 + i * 26, { al: 'c', c: '#bbb' })); if (G.overT > 1 && (G.overT * 2 | 0) % 2) text(touch ? 'Tap to wake up' : 'Press A to wake up', 480, 440, { al: 'c' });
}
function renderEnd() {
  const t = G.endT, E = ENDS[G.fin.k], good = G.fin.k !== 'none'; const q = g.createLinearGradient(0, 0, 0, H); q.addColorStop(0, good ? '#e8a06a' : '#2a2b3c'); q.addColorStop(1, good ? '#f7dfa8' : '#4a4358'); g.fillStyle = q; g.fillRect(0, 0, W, H);
  g.globalAlpha = .5; blit(728, 0, 0, 0, -120 - Math.min(40, t * 2)); g.globalAlpha = 1; blit(726, 0, (t | 0) % 2, 0, 90); blit(724, 0, 0, 0, 20); blit(722, 0, (t * 2 | 0) % 3, 0, 0);
  g.fillStyle = `rgba(0,0,0,${clamp(1 - t / 2, 0, 1)})`; g.fillRect(0, 0, W, H); if (t > 1.5) { g.fillStyle = 'rgba(10,5,15,.72)'; g.fillRect(90, 40, 780, 190); text('ENDING: ' + E[0], 480, 60, { al: 'c', k: 1.5 }); let n = (t - 2) * 34; wrap(E[1], 58).forEach((l, i) => { text(l.slice(0, clamp(n, 0, 99)), 480 - l.length * 6, 104 + i * 25, { c: '#ddd' }); n -= l.length; }); }
  if (t > 5) { g.fillStyle = 'rgba(10,5,15,.72)'; g.fillRect(0, 478, W, 62); text('A game by Chris Rats & Isaac Nite', 480, 486, { al: 'c' }); text(`Endings ${save.ends.length}/5      ${touch ? 'Tap' : 'Press A'} to go again`, 480, 512, { al: 'c', c: '#eee' }); }
}

// ---------- input ----------
const MAP = { ArrowLeft: 'left', ArrowRight: 'right', ArrowUp: 'up', ArrowDown: 'down', ShiftLeft: 'run', ShiftRight: 'run', KeyA: 'a', KeyS: 's', KeyQ: 'q', KeyE: 'e', Space: 'menu', Escape: 'menu', Enter: 'a', Tab: 'e', KeyZ: 'a', KeyX: 's' };
const stick = { on: false, x: 0, y: 0, run: false }; let touch = false, anyKey = false;
addEventListener('keydown', e => { const k = MAP[e.code]; if (e.code === 'KeyM' && !e.repeat) { au.mute = !au.mute; if (au.out) au.out.gain.value = au.mute ? 0 : .55; } if (k) e.preventDefault(); if (e.repeat) return; audio(); anyKey = true; if (k) { keys[k] = true; hit[k] = true; } });
addEventListener('keyup', e => { const k = MAP[e.code]; if (k) keys[k] = false; });
addEventListener('blur', () => { for (const k in keys) keys[k] = false; if (G && G.mode === 'play' && G.started && !G.dlg && !G.p.dead && !G.fin) G.menu = G.menu || { tab: 0 }; });
cv.addEventListener('pointerdown', e => { audio(); cv.focus(); anyKey = true; if (e.pointerType === 'touch') setTouch(); if (G && (G.dlg || G.menu || G.mode !== 'play')) hit.a = true; });
function setTouch() { if (touch) return; touch = true; document.getElementById('touch').classList.add('on'); }
function bindTouch() {
  const $ = i => document.getElementById(i), st = $('stick'), nub = $('nub'); st.style.backgroundImage = `url(${D.img.joyO})`; nub.style.backgroundImage = `url(${D.img.joyI})`;
  const mv = e => { const r = st.getBoundingClientRect(); let x = (e.clientX - r.left - 66) / 48, y = (e.clientY - r.top - 66) / 48; const l = Math.max(1, Math.hypot(x, y)); x /= l; y /= l; stick.on = true; stick.x = x; stick.y = y; nub.style.transform = `translate(${x * 40}px,${y * 40}px)`; };
  st.onpointerdown = e => { st.setPointerCapture(e.pointerId); audio(); mv(e); }; st.onpointermove = e => { if (stick.on) mv(e); }; st.onpointerup = st.onpointercancel = () => { stick.on = false; stick.x = stick.y = 0; nub.style.transform = ''; };
  const b = (i, k) => { const el = $(i); el.onpointerdown = e => { e.preventDefault(); audio(); anyKey = true; if (k === 'run') { stick.run = !stick.run; el.classList.toggle('h', stick.run); } else { hit[k] = true; el.classList.add('h'); } }; el.onpointerup = el.onpointercancel = () => k !== 'run' && el.classList.remove('h'); };
  b('bA', 'a'); b('bS', 's'); b('bR', 'run'); b('bQ', 'e'); b('bM', 'menu'); if (matchMedia('(pointer:coarse)').matches) setTouch();
}
let padPrev = {};
function pad() {
  const q = navigator.getGamepads && [...navigator.getGamepads()].find(Boolean); if (!q) return; const b = i => q.buttons[i] && q.buttons[i].pressed, st = { a: b(0), s: b(1), run: b(2) || b(7), q: b(4), e: b(5), menu: b(9), left: b(14) || q.axes[0] < -.4, right: b(15) || q.axes[0] > .4, up: b(12) || q.axes[1] < -.4, down: b(13) || q.axes[1] > .4 };
  for (const k in st) { if (!!st[k] !== !!padPrev[k]) { keys[k] = !!st[k]; if (st[k]) { hit[k] = true; anyKey = true; audio(); } } } padPrev = st;
}
function size() { const k = Math.min(innerWidth / W, innerHeight / H); cv.style.width = W * k + 'px'; cv.style.height = H * k + 'px'; }
addEventListener('resize', size);

// ---------- main loop ----------
let last = 0, acc = 0, titleT = 0;
function frame(now) {
  const dt = Math.min(.1, (now - last) / 1000 || 0); last = now; acc += dt; pad();
  while (acc >= 1 / 60) { acc -= 1 / 60; step(1 / 60); } render(); requestAnimationFrame(frame);
}
function step(dt) {
  music(dt);
  if (G.mode === 'title') { titleT += dt; if (anyKey && titleT > .3) { sfx('ok'); newGame(); } }
  else if (G.mode === 'over') { G.overT += dt; if (G.overT > 1 && hit.a) newGame(); }
  else if (G.mode === 'end') { G.endT += dt; if (G.endT > 5 && hit.a) { G = { mode: 'title' }; titleT = 0; anyKey = false; } }
  else update(dt);
  anyKey = false; for (const k in hit) hit[k] = false;
}
function render() { g.imageSmoothingEnabled = false; if (G.mode === 'title') renderTitle(titleT); else if (G.mode === 'over') renderOver(); else if (G.mode === 'end') renderEnd(); else renderPlay(); }
G = { mode: 'title' }; size();
Promise.all(Object.entries(D.img).map(([k, u]) => new Promise(r => { const i = new Image(); i.onload = i.onerror = r; i.src = u; IMG[k] = i; }))).then(() => { bindTouch(); window.HOUSE = { get G() { return G; }, P, step, render, keys, hit, newGame, save, ROOMS, DOORS, blocked, held: () => held() }; requestAnimationFrame(frame); });
})();
