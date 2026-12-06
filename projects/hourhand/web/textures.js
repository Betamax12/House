// Painted canvas textures for the Hour Hand sets. Blender loads them from data/tex/<name>.png (exported by blender/export.mjs).
// Brand-neutral: no real logos.
const C = (w, h, draw) => { const c = document.createElement('canvas'); c.width = w; c.height = h; draw(c.getContext('2d'), w, h); return c; };
let seed = 9113; const rnd = () => (seed = (seed * 16807) % 2147483647) / 2147483647;
const INK = '#2b1f1c', RED = '#d23a32', CREAM = '#f4efe2', NAVY = '#1c2a55', TEAL = '#2f8f8a', GOLD = '#e8b83a', BLUE = '#2f7dc0';
const FONT = (px, w = 'bold') => `${w} ${px}px "Arial Black", Impact, sans-serif`;
const HAND = (px) => `bold ${px}px "Comic Sans MS", "Arial Rounded MT Bold", Arial, sans-serif`;
const fit = (g, t, px, maxw, f = FONT) => { let s = px; g.font = f(s); while (g.measureText(t).width > maxw && s > 8) { s -= 2; g.font = f(s); } return s; };
const grime = (g, w, h, n = 220, a = 0.05) => { for (let i = 0; i < n; i++) { g.fillStyle = `rgba(60,40,30,${0.01 + rnd() * a})`; g.fillRect(rnd() * w, rnd() * h, 2 + rnd() * 30, 1 + rnd() * 4); } };
const board = (w, h, bg, edge, lines, opt = {}) => C(w, h, (g) => {
  g.fillStyle = bg; g.fillRect(0, 0, w, h); if (!opt.clean) grime(g, w, h);
  if (edge) { g.strokeStyle = edge; g.lineWidth = Math.min(w, h) * 0.06; g.strokeRect(h * 0.05, h * 0.05, w - h * 0.1, h - h * 0.1); }
  g.textAlign = 'center'; g.textBaseline = 'middle';
  const tot = lines.reduce((a, l) => a + l[1] * 1.15, 0); let y = h / 2 - tot / 2;
  for (const [t, px, col, f] of lines) { fit(g, t, px, w * 0.86, f || FONT); y += px * 0.575; g.fillStyle = col; g.fillText(t, w / 2, y); y += px * 0.575; }
});
const star = (g, x, y, r, col) => { g.fillStyle = col; g.beginPath(); for (let k = 0; k < 10; k++) { const a = -Math.PI / 2 + k * Math.PI / 5, rr = k % 2 ? r * 0.45 : r; g.lineTo(x + Math.cos(a) * rr, y + Math.sin(a) * rr); } g.closePath(); g.fill(); };
const heart = (g, x, y, r, col) => { g.fillStyle = col; g.beginPath(); g.moveTo(x, y + r * 0.9); g.bezierCurveTo(x - r * 1.6, y - r * 0.2, x - r * 0.6, y - r * 1.3, x, y - r * 0.4); g.bezierCurveTo(x + r * 0.6, y - r * 1.3, x + r * 1.6, y - r * 0.2, x, y + r * 0.9); g.fill(); };
const clockFace = (W, ring = INK) => C(W, W, (g, w, h) => {
  const c = w / 2; g.fillStyle = '#fbf8f0'; g.beginPath(); g.arc(c, c, c - 2, 0, 7); g.fill();
  g.strokeStyle = ring; g.lineWidth = W * 0.012; for (let k = 0; k < 60; k++) { const a = k * Math.PI / 30, r0 = k % 5 ? c * 0.9 : c * 0.84; g.beginPath(); g.moveTo(c + Math.cos(a) * r0, c + Math.sin(a) * r0); g.lineTo(c + Math.cos(a) * c * 0.95, c + Math.sin(a) * c * 0.95); g.stroke(); }
  g.fillStyle = INK; g.font = FONT(W * 0.12); g.textAlign = 'center'; g.textBaseline = 'middle';
  for (let k = 1; k <= 12; k++) { const a = k * Math.PI / 6 - Math.PI / 2; g.fillText(String(k), c + Math.cos(a) * c * 0.7, c + Math.sin(a) * c * 0.7 + W * 0.005); }
});
// the diary spread: left page = old entries, right page = tonight, written word by word (n = 0..3)
const PAGE_W = 1024, PAGE_H = 640;
const diary = (n, mode = '') => C(PAGE_W, PAGE_H, (g, w, h) => {
  g.fillStyle = '#fbf6e6'; g.fillRect(0, 0, w, h);
  const sh = g.createLinearGradient(w / 2 - 60, 0, w / 2 + 60, 0); sh.addColorStop(0, 'rgba(0,0,0,0)'); sh.addColorStop(0.5, 'rgba(90,60,30,0.28)'); sh.addColorStop(1, 'rgba(0,0,0,0)'); g.fillStyle = sh; g.fillRect(w / 2 - 60, 0, 120, h);
  g.strokeStyle = '#a8c4e0'; g.lineWidth = 2; for (let y = 130; y < h - 30; y += 60) { g.beginPath(); g.moveTo(40, y); g.lineTo(w / 2 - 40, y); g.moveTo(w / 2 + 40, y); g.lineTo(w - 40, y); g.stroke(); }
  g.strokeStyle = '#e8a0a0'; g.beginPath(); g.moveTo(90, 40); g.lineTo(90, h - 20); g.moveTo(w / 2 + 90, 40); g.lineTo(w / 2 + 90, h - 20); g.stroke();
  g.textBaseline = 'alphabetic'; g.textAlign = 'left';
  g.fillStyle = '#5a6a8a'; g.font = HAND(34);
  const old = ['Mar 3', 'Mar 4', 'Mar 5', 'Mar 6', 'Mar 7'];
  old.forEach((d, k) => { g.fillStyle = '#7a8aa8'; g.font = HAND(24); g.fillText(d, 100, 118 + k * 120); g.fillStyle = '#3a4a6a'; g.font = HAND(36); g.fillText('Nothing happened today.', 100, 172 + k * 120 - 54 + 54); });
  g.fillStyle = '#7a8aa8'; g.font = HAND(28); g.fillText('Mar 8', w / 2 + 100, 112);
  const words = ['Nothing', ' happened', ' today.']; let x = w / 2 + 100; const y = 232;
  g.font = HAND(54);
  for (let k = 0; k < Math.min(n, 3); k++) { g.fillStyle = mode === 'lie' && k === 0 ? RED : '#1c2a55'; g.fillText(words[k], x, y); x += g.measureText(words[k]).width; }
  if (mode === 'lie') { g.fillStyle = RED; g.font = FONT(90); g.fillText('?', w / 2 + 330, 190); }
  if (mode === 'fixed') { g.fillStyle = '#2f9a4a'; g.font = HAND(46); g.fillText('Something', w / 2 + 110, 170); }
});
// the tally poster: 1,095 marks; icons version turns marks into tiny somethings
const TALLY_N = 84;
const tally = (frac, icons = 0) => C(1024, 600, (g, w, h) => {
  g.fillStyle = '#f6f0dc'; g.fillRect(0, 0, w, h); grime(g, w, h, 120, 0.04);
  g.strokeStyle = '#c8b890'; g.lineWidth = 10; g.strokeRect(5, 5, w - 10, h - 10);
  g.fillStyle = INK; g.font = FONT(44); g.textAlign = 'left'; g.textBaseline = 'middle'; g.fillText('NIGHTS', 40, 52);
  const cols = 12, cw = 78, rh = 70, ox = 40, oy = 100;
  const doodles = [(x, y) => star(g, x, y, 22, GOLD), (x, y) => heart(g, x, y, 18, RED),
    (x, y) => { g.fillStyle = '#e8a43a'; g.fillRect(x - 24, y - 8, 48, 22); g.fillStyle = RED; g.fillRect(x - 24, y - 14, 48, 8); },
    (x, y) => { g.fillStyle = '#2f9a4a'; g.fillRect(x - 26, y - 14, 52, 28); g.fillStyle = INK; g.beginPath(); g.arc(x - 14, y + 16, 7, 0, 7); g.arc(x + 14, y + 16, 7, 0, 7); g.fill(); },
    (x, y) => { g.fillStyle = BLUE; g.fillRect(x - 12, y - 22, 24, 44); g.fillStyle = '#cfe6f6'; g.fillRect(x - 8, y - 16, 16, 28); },
    (x, y) => { g.fillStyle = GOLD; g.beginPath(); g.arc(x, y, 18, 0, 7); g.fill(); g.fillStyle = '#a87a1a'; g.font = FONT(20); g.textAlign = 'center'; g.fillText('$', x, y + 1); g.textAlign = 'left'; }];
  const nShow = Math.round(TALLY_N * frac);
  for (let i = 0; i < nShow; i++) {
    const cx = ox + (i % cols) * cw + 36, cy = oy + Math.floor(i / cols) * rh + 30;
    if (i < icons * TALLY_N / 3) { doodles[i % doodles.length](cx, cy); continue; }
    g.strokeStyle = '#3a4a6a'; g.lineWidth = 5; g.lineCap = 'round';
    for (let k = 0; k < 4; k++) { g.beginPath(); g.moveTo(cx - 24 + k * 13, cy - 22); g.lineTo(cx - 24 + k * 13 + 2, cy + 22); g.stroke(); }
    g.beginPath(); g.moveTo(cx - 32, cy + 14); g.lineTo(cx + 26, cy - 14); g.stroke();
  }
  if (frac >= 1) { g.save(); g.translate(w - 210, 60); g.rotate(-0.08); g.fillStyle = icons ? '#2f9a4a' : RED; g.font = FONT(64); g.textAlign = 'center'; g.fillText('1,095', 0, 0); g.restore(); }
});
const winNight = () => C(512, 420, (g, w, h) => {
  const gr = g.createLinearGradient(0, 0, 0, h); gr.addColorStop(0, '#0c1238'); gr.addColorStop(1, '#2a2a6a'); g.fillStyle = gr; g.fillRect(0, 0, w, h);
  for (let k = 0; k < 90; k++) { g.fillStyle = `rgba(255,255,240,${0.4 + rnd() * 0.6})`; g.fillRect(rnd() * w, rnd() * h * 0.6, 2, 2); }
  g.fillStyle = '#fff6d0'; g.beginPath(); g.arc(380, 90, 40, 0, 7); g.fill();
  for (let k = 0; k < 8; k++) { const bw = 40 + rnd() * 50, bh = 80 + rnd() * 170, x = k * 66; g.fillStyle = '#1a1e3a'; g.fillRect(x, h - bh, bw, bh); for (let j = 0; j < 12; j++) if (rnd() > 0.5) { g.fillStyle = '#f2c96a'; g.fillRect(x + 6 + (j % 3) * 12, h - bh + 10 + Math.floor(j / 3) * 20, 7, 10); } }
});
const winDay = () => C(512, 420, (g, w, h) => {
  g.fillStyle = '#8cd0f6'; g.fillRect(0, 0, w, h); g.fillStyle = '#fff3a0'; g.beginPath(); g.arc(90, 80, 44, 0, 7); g.fill();
  g.fillStyle = '#ffffff'; for (const [x, y] of [[300, 80], [420, 130]]) { g.beginPath(); g.arc(x, y, 30, 0, 7); g.arc(x + 34, y - 10, 36, 0, 7); g.arc(x + 70, y, 28, 0, 7); g.fill(); }
  for (let k = 0; k < 8; k++) { const bw = 40 + rnd() * 50, bh = 80 + rnd() * 170, x = k * 66; g.fillStyle = ['#d8a07a', '#a8b8c8', '#e8d2a0'][k % 3]; g.fillRect(x, h - bh, bw, bh); for (let j = 0; j < 12; j++) { g.fillStyle = '#5a7a9a'; g.fillRect(x + 6 + (j % 3) * 12, h - bh + 10 + Math.floor(j / 3) * 20, 7, 10); } }
});
const wallpaper = (bg, dot) => C(512, 512, (g, w, h) => { g.fillStyle = bg; g.fillRect(0, 0, w, h); for (let y = 16; y < h; y += 64) for (let x = (y / 64) % 2 ? 48 : 16; x < w; x += 64) { g.fillStyle = dot; g.beginPath(); g.arc(x, y, 6, 0, 7); g.fill(); } grime(g, w, h, 60, 0.025); });
const wood = (a, b) => C(512, 512, (g, w, h) => { g.fillStyle = a; g.fillRect(0, 0, w, h); for (let y = 0; y < h; y += 64) { g.fillStyle = b; g.fillRect(0, y, w, 3); for (let k = 0; k < 6; k++) { g.fillStyle = 'rgba(80,50,20,0.12)'; g.fillRect(rnd() * w, y + 8 + rnd() * 48, 40 + rnd() * 120, 2); } g.fillRect(((y / 64) % 2) * 256 + 128, y, 3, 64); } });
const backdrop = (sky, ground, draw) => C(768, 1024, (g, w, h) => { const gr = g.createLinearGradient(0, 0, 0, h); gr.addColorStop(0, sky[0]); gr.addColorStop(1, sky[1]); g.fillStyle = gr; g.fillRect(0, 0, w, h); g.fillStyle = ground; g.fillRect(0, h * 0.78, w, h * 0.22); draw(g, w, h); });

export const TEXTURES = {
  // ---------- apartment ----------
  awall: () => wallpaper('#e9dcc4', '#d8c6a4'),
  afloor: () => wood('#c48a55', '#8a5a34'),
  rug: () => C(512, 320, (g, w, h) => { g.fillStyle = '#c0504a'; g.fillRect(0, 0, w, h); g.strokeStyle = '#f2c96a'; g.lineWidth = 14; g.strokeRect(24, 24, w - 48, h - 48); g.strokeStyle = '#2f5a8a'; g.lineWidth = 8; g.strokeRect(54, 54, w - 108, h - 108); }),
  page0: () => diary(0), page1: () => diary(1), page2: () => diary(2), page3: () => diary(3), pagelie: () => diary(3, 'lie'), pagefix: () => diary(3, 'fixed'),
  tally1: () => tally(0.3), tally2: () => tally(0.6), tally3: () => tally(1.0),
  icons1: () => tally(1.0, 1), icons2: () => tally(1.0, 2), icons3: () => tally(1.0, 3),
  winnight: winNight, winday: winDay,
  aclock: () => clockFace(256),
  oldstuff: () => board(400, 160, '#c8a06a', null, [['OLD STUFF', 70, INK, HAND]], { clean: false }),
  b2: () => board(256, 256, '#e8506a', null, [['2', 200, '#ffffff']], { clean: true }),
  b7: () => board(256, 256, '#e8506a', null, [['7', 200, '#ffffff']], { clean: true }),
  frame1: () => C(256, 320, (g, w, h) => { g.fillStyle = '#9fd0e8'; g.fillRect(0, 0, w, h); g.fillStyle = '#4f9a4a'; g.beginPath(); g.moveTo(0, h); g.lineTo(80, 150); g.lineTo(160, 220); g.lineTo(220, 120); g.lineTo(w, 200); g.lineTo(w, h); g.fill(); g.fillStyle = '#fff3a0'; g.beginPath(); g.arc(190, 60, 26, 0, 7); g.fill(); }),
  // ---------- loop turntable ----------
  lwall: () => C(512, 512, (g, w, h) => { g.fillStyle = '#5a6a8a'; g.fillRect(0, 0, w, h); for (let k = 0; k < 40; k++) { g.fillStyle = 'rgba(255,255,255,0.06)'; g.fillRect(rnd() * w, rnd() * h, 60, 60); } }),
  calpage: () => C(320, 400, (g, w, h) => { g.fillStyle = '#fbf8f0'; g.fillRect(0, 0, w, h); g.fillStyle = RED; g.fillRect(0, 0, w, 90); g.fillStyle = '#fff'; g.font = FONT(54); g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillText('SAME', w / 2, 48); g.fillStyle = INK; g.font = FONT(150); g.fillText('DAY', w / 2, 250); }),
  city: () => C(1024, 256, (g, w, h) => { g.fillStyle = '#a8d4ee'; g.fillRect(0, 0, w, h); for (let x = 0; x < w; x += 70) { const bh = 60 + rnd() * 150; g.fillStyle = ['#d8a07a', '#a8b8c8', '#e8d2a0', '#c87a6a'][Math.floor(rnd() * 4)]; g.fillRect(x, h - bh, 62, bh); g.fillStyle = '#5a7a9a'; for (let j = 0; j < 8; j++) g.fillRect(x + 8 + (j % 3) * 16, h - bh + 12 + Math.floor(j / 3) * 26, 9, 12); } }),
  pm7: () => board(400, 180, '#1a1e2a', null, [['7:00 PM', 110, '#ff5a4a']], { clean: true }),
  sheet: () => C(320, 220, (g, w, h) => { g.fillStyle = '#eef4fa'; g.fillRect(0, 0, w, h); g.strokeStyle = '#9ab0c8'; g.lineWidth = 2; for (let y = 20; y < h; y += 22) { g.beginPath(); g.moveTo(0, y); g.lineTo(w, y); g.stroke(); } for (let x = 60; x < w; x += 64) { g.beginPath(); g.moveTo(x, 0); g.lineTo(x, h); g.stroke(); } g.fillStyle = '#2f9a4a'; g.fillRect(0, 0, w, 18); }),
  // ---------- phone feed ----------
  pwall: () => C(512, 512, (g, w, h) => { g.fillStyle = '#3a2a5a'; g.fillRect(0, 0, w, h); for (let k = 0; k < 40; k++) heart(g, rnd() * w, rnd() * h, 6 + rnd() * 10, `rgba(255,120,160,${0.15 + rnd() * 0.25})`); for (let k = 0; k < 30; k++) star(g, rnd() * w, rnd() * h, 6 + rnd() * 8, `rgba(255,220,120,${0.15 + rnd() * 0.2})`); }),
  wedding: () => backdrop(['#ffe8f0', '#ffd0e0'], '#e8f0d8', (g, w, h) => {
    g.strokeStyle = '#f6f1e6'; g.lineWidth = 40; g.beginPath(); g.arc(w / 2, h * 0.62, 280, Math.PI, 0); g.stroke();
    for (let k = 0; k < 40; k++) { const a = Math.PI + k / 39 * Math.PI; for (const c of ['#e8506a', '#f6f1e6', '#f2a7b8']) { g.fillStyle = c; g.beginPath(); g.arc(w / 2 + Math.cos(a) * 280 + (rnd() - 0.5) * 40, h * 0.62 + Math.sin(a) * 280 + (rnd() - 0.5) * 40, 14, 0, 7); g.fill(); } }
    for (let k = 0; k < 30; k++) heart(g, rnd() * w, rnd() * h * 0.5, 10, 'rgba(232,80,106,0.5)');
    g.fillStyle = '#e8506a'; g.font = FONT(64); g.textAlign = 'center'; g.fillText('JUST MARRIED', w / 2, 120); }),
  paris: () => backdrop(['#8ccaf0', '#d8eefa'], '#c8b890', (g, w, h) => {
    g.strokeStyle = '#6a5a6a'; g.lineCap = 'round'; const bx = w / 2, by = h * 0.8;
    g.lineWidth = 16; g.beginPath(); g.moveTo(bx - 220, by); g.quadraticCurveTo(bx - 60, by - 300, bx - 14, by - 680); g.moveTo(bx + 220, by); g.quadraticCurveTo(bx + 60, by - 300, bx + 14, by - 680); g.stroke();
    g.lineWidth = 6; for (let k = 1; k < 16; k++) { const y = by - k * 42, s = 220 * Math.pow(1 - k / 16, 1.6) + 14; g.beginPath(); g.moveTo(bx - s, y); g.lineTo(bx + s, y - 20); g.moveTo(bx + s, y); g.lineTo(bx - s, y - 20); g.stroke(); }
    g.lineWidth = 14; for (const y of [by - 230, by - 450]) { const s = 220 * Math.pow(1 - (by - y) / 672, 1.6) + 20; g.beginPath(); g.moveTo(bx - s, y); g.lineTo(bx + s, y); g.stroke(); }
    g.fillStyle = '#ffffff'; for (const [x, y] of [[140, 160], [600, 240]]) { g.beginPath(); g.arc(x, y, 30, 0, 7); g.arc(x + 34, y - 10, 36, 0, 7); g.arc(x + 70, y, 28, 0, 7); g.fill(); }
    g.fillStyle = BLUE; g.font = FONT(64); g.textAlign = 'center'; g.fillText('BONJOUR!', w / 2, 110); }),
  puproom: () => backdrop(['#f6e2b8', '#f2d8a0'], '#b88a5a', (g, w, h) => {
    g.fillStyle = '#9fd0e8'; g.fillRect(80, 220, 220, 260); g.strokeStyle = '#ffffff'; g.lineWidth = 14; g.strokeRect(80, 220, 220, 260);
    g.fillStyle = '#c87a3a'; g.font = FONT(56); g.textAlign = 'center'; g.fillText('NEW PUPPY!', w / 2, 110); for (let k = 0; k < 6; k++) { g.fillStyle = '#e2b06a'; g.beginPath(); g.arc(470 + k * 40, 300 + (k % 2) * 30, 12, 0, 7); g.fill(); } }),
  statusbar: () => C(512, 64, (g, w, h) => { g.fillStyle = '#111'; g.fillRect(0, 0, w, h); g.fillStyle = '#fff'; g.font = FONT(36); g.textBaseline = 'middle'; g.fillText('9:41', 24, 34); g.fillRect(w - 80, 22, 50, 22); g.fillRect(w - 28, 28, 5, 10); }),
  likebar: () => C(512, 96, (g, w, h) => { g.fillStyle = 'rgba(255,255,255,0.92)'; g.fillRect(0, 0, w, h); heart(g, 50, 46, 22, RED); g.fillStyle = INK; g.font = FONT(40); g.textBaseline = 'middle'; g.fillText('2,481', 90, 48); g.fillStyle = '#8a8f96'; g.font = HAND(30); g.fillText('likes', 260, 50); }),
  // ---------- office ----------
  owall: () => C(512, 512, (g, w, h) => { g.fillStyle = '#c8d2d8'; g.fillRect(0, 0, w, h); g.fillStyle = '#b8c2c8'; for (let x = 0; x < w; x += 128) g.fillRect(x, 0, 4, h); grime(g, w, h, 80, 0.03); }),
  ofloor: () => C(256, 256, (g, w, h) => { g.fillStyle = '#7a8a9a'; g.fillRect(0, 0, w, h); for (let i = 0; i < 900; i++) { g.fillStyle = ['#6a7a8a', '#8a9aaa', '#5a6a7a'][i % 3]; g.fillRect(rnd() * w, rnd() * h, 2, 2); } g.strokeStyle = '#6a7888'; g.lineWidth = 2; g.strokeRect(0, 0, w, h); }),
  sunwin: () => C(512, 512, (g, w, h) => { g.fillStyle = '#aee0fa'; g.fillRect(0, 0, w, h); const gr = g.createRadialGradient(150, 130, 10, 150, 130, 260); gr.addColorStop(0, '#fffbe0'); gr.addColorStop(0.3, '#fff3a0'); gr.addColorStop(1, 'rgba(255,243,160,0)'); g.fillStyle = gr; g.fillRect(0, 0, w, h);
    g.fillStyle = '#4f9a4a'; g.beginPath(); g.moveTo(0, h); g.quadraticCurveTo(150, 330, 300, 420); g.quadraticCurveTo(420, 360, w, 400); g.lineTo(w, h); g.fill(); }),
  monitor: () => C(320, 200, (g, w, h) => { g.fillStyle = '#1c2a3a'; g.fillRect(0, 0, w, h); g.fillStyle = '#eef4fa'; g.fillRect(14, 14, w - 28, h - 28); g.fillStyle = '#9ab0c8'; for (let y = 30; y < h - 20; y += 18) g.fillRect(24, y, 80 + rnd() * 180, 8); }),
  promoted: () => board(400, 140, '#2f9a4a', '#f2c230', [['WINDOW SEAT!', 64, '#ffffff']], { clean: true }),
  // ---------- clock stage ----------
  cwall: () => C(512, 512, (g, w, h) => { g.fillStyle = '#2a3a6a'; g.fillRect(0, 0, w, h); for (let k = 0; k < 60; k++) { g.strokeStyle = 'rgba(255,255,255,0.06)'; g.lineWidth = 2; g.beginPath(); g.arc(rnd() * w, rnd() * h, 20 + rnd() * 60, 0, 7); g.stroke(); } }),
  bigclock: () => clockFace(1024, NAVY),
  change: () => board(512, 160, RED, '#ffffff', [['CHANGE', 100, '#ffffff']], { clean: true }),
  progress: () => board(512, 160, '#8a8f96', '#6a6f76', [['progress', 84, '#5a5f66', HAND]], { clean: false }),
  // ---------- then / now gallery ----------
  gold: () => C(512, 512, (g, w, h) => { g.fillStyle = '#9a9ea4'; g.fillRect(0, 0, w, h); for (let k = 0; k < 140; k++) { g.strokeStyle = 'rgba(70,76,86,0.25)'; g.lineWidth = 2; const x = rnd() * w, y = rnd() * h; g.beginPath(); g.moveTo(x, y); g.lineTo(x - 8, y + 40); g.stroke(); } }),
  gnew: () => C(512, 512, (g, w, h) => { g.fillStyle = '#f6c86a'; g.fillRect(0, 0, w, h); for (let k = 0; k < 18; k++) star(g, rnd() * w, rnd() * h, 10 + rnd() * 14, 'rgba(255,255,255,0.35)'); }),
  gfloorold: () => C(256, 256, (g, w, h) => { g.fillStyle = '#7a7e84'; g.fillRect(0, 0, w, h); g.strokeStyle = '#6a6e74'; g.lineWidth = 3; g.strokeRect(0, 0, w, h); for (let i = 0; i < 300; i++) { g.fillStyle = '#6a6e74'; g.fillRect(rnd() * w, rnd() * h, 3, 3); } }),
  gfloornew: () => wood('#d89a5a', '#a86a3a'),
  then: () => board(900, 220, '#5a5f66', '#ffffff', [['3 YEARS AGO', 130, '#ffffff']], { clean: true }),
  now: () => board(900, 220, '#2f9a4a', '#f2c230', [['NOW', 160, '#ffffff']], { clean: true }),
  busside: () => C(1024, 512, (g, w, h) => { g.fillStyle = '#e8b83a'; g.fillRect(0, 0, w, h); g.fillStyle = '#2f6b4f'; g.fillRect(0, 380, w, 40);
    g.fillStyle = '#9fd0e8'; for (let x = 40; x < w - 160; x += 170) { g.fillRect(x, 70, 140, 170); g.strokeStyle = INK; g.lineWidth = 8; g.strokeRect(x, 70, 140, 170); }
    g.fillStyle = '#9fd0e8'; g.fillRect(w - 140, 70, 100, 300); g.strokeRect(w - 140, 70, 100, 300); g.fillStyle = INK; g.font = FONT(52); g.fillText('ROUTE 27', 60, 320); }),
  stopsign: () => board(256, 256, BLUE, '#ffffff', [['BUS', 90, '#ffffff'], ['STOP', 70, '#ffffff']], { clean: true }),
  bank: () => board(320, 520, '#1c2a55', '#e8b83a', [['☎', 120, '#e8b83a'], ['BANK', 80, '#ffffff'], ['calling...', 44, '#9fd0e8', HAND]], { clean: true }),
  ringing: () => board(320, 520, '#2b1f1c', RED, [['☎', 140, RED], ['RING!', 80, '#ffffff']], { clean: true }),
  zero: () => board(400, 220, '#5a5f66', null, [['$0', 170, '#ffffff']], { clean: true }),
  c4: () => board(600, 220, '#2f9a4a', '#f2c230', [['$4', 160, '#ffffff']], { clean: true }),
  c120: () => board(600, 220, '#2f9a4a', '#f2c230', [['$120', 160, '#ffffff']], { clean: true }),
  c730: () => board(600, 220, '#2f9a4a', '#f2c230', [['$730', 160, '#ffffff']], { clean: true }),
  c1460: () => board(600, 220, '#2f9a4a', '#f2c230', [['$1,460', 150, '#ffffff']], { clean: true }),
  c2920: () => board(600, 220, '#2f9a4a', '#f2c230', [['$2,920', 150, '#ffffff']], { clean: true }),
  c4380: () => board(600, 220, '#2f9a4a', '#f2c230', [['$4,380', 150, '#ffffff']], { clean: true }),
  perday: () => board(400, 140, '#fbf8f0', null, [['+$4 / day', 80, '#2f9a4a', HAND]], { clean: true }),
};
