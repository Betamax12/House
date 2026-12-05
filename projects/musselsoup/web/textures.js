// Painted canvas textures for the Mussel Soup sets. Blender loads them from data/tex/<name>.png (exported by blender/export.mjs).
// Brand-neutral: no real logos.
const C = (w, h, draw) => { const c = document.createElement('canvas'); c.width = w; c.height = h; draw(c.getContext('2d'), w, h); return c; };
let seed = 4417; const rnd = () => (seed = (seed * 16807) % 2147483647) / 2147483647;
const INK = '#2b1f1c', RED = '#d23a32', CREAM = '#f4efe2', NAVY = '#1c2a55', TEAL = '#2f8f8a', GREEN = '#2f9a4a';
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
const skull = (g, x, y, r, col = INK) => {
  g.fillStyle = col; g.beginPath(); g.arc(x, y, r, Math.PI, 0); g.lineTo(x + r * 0.7, y + r * 0.8); g.lineTo(x - r * 0.7, y + r * 0.8); g.closePath(); g.fill();
  g.fillStyle = '#fff'; for (const s of [-1, 1]) { g.beginPath(); g.arc(x + s * r * 0.38, y + r * 0.05, r * 0.22, 0, 7); g.fill(); }
  g.fillRect(x - r * 0.08, y + r * 0.35, r * 0.16, r * 0.2);
  g.strokeStyle = col; g.lineWidth = r * 0.22; g.lineCap = 'round';
  g.beginPath(); g.moveTo(x - r * 1.3, y + r * 1.0); g.lineTo(x + r * 1.3, y + r * 1.7); g.moveTo(x + r * 1.3, y + r * 1.0); g.lineTo(x - r * 1.3, y + r * 1.7); g.stroke();
};
const water = (base, hi, lo) => C(512, 512, (g, w, h) => {
  g.fillStyle = base; g.fillRect(0, 0, w, h);
  for (let i = 0; i < 260; i++) { const x = rnd() * w, y = rnd() * h, l = 20 + rnd() * 60; g.strokeStyle = rnd() > 0.45 ? hi : lo; g.lineWidth = 3 + rnd() * 3; g.lineCap = 'round';
    g.beginPath(); g.moveTo(x, y); g.quadraticCurveTo(x + l / 2, y - 6, x + l, y); g.stroke(); }
});
const facade = (wall, shutter, door) => C(512, 512, (g, w, h) => {
  g.fillStyle = wall; g.fillRect(0, 0, w, h); grime(g, w, h, 160, 0.05);
  for (let r = 0; r < 2; r++) for (let c = 0; c < 2; c++) {
    const x = 70 + c * 230, y = 60 + r * 200;
    g.fillStyle = '#3a4a6a'; g.fillRect(x, y, 140, 120); g.strokeStyle = '#f6f1e6'; g.lineWidth = 10; g.strokeRect(x, y, 140, 120);
    g.fillStyle = '#f6f1e6'; g.fillRect(x + 66, y, 8, 120);
    g.fillStyle = shutter; g.fillRect(x - 46, y - 4, 40, 128); g.fillRect(x + 146, y - 4, 40, 128);
    g.strokeStyle = 'rgba(0,0,0,0.25)'; g.lineWidth = 3; for (let k = 0; k < 7; k++) { g.beginPath(); g.moveTo(x - 46, y + 10 + k * 17); g.lineTo(x - 6, y + 10 + k * 17); g.moveTo(x + 146, y + 10 + k * 17); g.lineTo(x + 186, y + 10 + k * 17); g.stroke(); }
    g.fillStyle = '#e8506a'; for (let k = 0; k < 5; k++) { g.beginPath(); g.arc(x + 16 + k * 27, y + 128, 10, 0, 7); g.fill(); }
    g.fillStyle = '#3f8a3e'; g.fillRect(x, y + 132, 140, 10);
  }
  g.fillStyle = door; g.fillRect(200, 420, 110, 92); g.fillStyle = 'rgba(0,0,0,0.2)'; g.fillRect(250, 420, 6, 92);
});

export const TEXTURES = {
  // ---------- harbor ----------
  seablue: () => water('#2f8fc0', '#7cc8ee', '#1f6f9a'),
  seared: () => water('#b2452e', '#e27a52', '#7a2a1e'),
  deck: () => C(512, 512, (g, w, h) => { for (let k = 0; k < 8; k++) { g.fillStyle = ['#b07a45', '#a06a3a', '#bf8a50'][k % 3]; g.fillRect(0, k * 64, w, 62); g.fillStyle = '#5a3a22'; g.fillRect(0, k * 64 + 62, w, 2);
    for (let j = 0; j < 6; j++) { g.strokeStyle = 'rgba(80,50,30,0.35)'; g.lineWidth = 2; g.beginPath(); const y = k * 64 + 10 + rnd() * 44; g.moveTo(rnd() * w, y); g.lineTo(rnd() * w, y + 2); g.stroke(); }
    g.fillStyle = '#3a2a1e'; for (const x of [40, 470]) { g.beginPath(); g.arc(x, k * 64 + 31, 4, 0, 7); g.fill(); } } }),
  quay: () => C(512, 512, (g, w, h) => { g.fillStyle = '#b9ad98'; g.fillRect(0, 0, w, h); for (let y = 0; y < h; y += 48) for (let x = (y / 48) % 2 ? -32 : 0; x < w; x += 64) {
    g.fillStyle = ['#cfc3ac', '#c2b59c', '#d8ccb6'][Math.floor(rnd() * 3)]; g.beginPath(); g.roundRect(x + 3, y + 3, 58, 42, 10); g.fill(); } grime(g, w, h, 120, 0.06); }),
  sky: () => C(1024, 512, (g, w, h) => { const gr = g.createLinearGradient(0, 0, 0, h); gr.addColorStop(0, '#6fb8ee'); gr.addColorStop(0.7, '#cbe8f8'); gr.addColorStop(1, '#f6e6c8'); g.fillStyle = gr; g.fillRect(0, 0, w, h);
    for (let k = 0; k < 5; k++) { g.fillStyle = 'rgba(255,255,255,0.92)'; const cx = 80 + k * 210, cy = 90 + (k % 2) * 60; for (let j = 0; j < 5; j++) { g.beginPath(); g.arc(cx + j * 26, cy + (j % 2 ? -12 : 6), 30, 0, 7); g.fill(); } }
    g.fillStyle = '#8aa6a0'; g.beginPath(); g.moveTo(0, h); for (let x = 0; x <= w; x += 32) g.lineTo(x, h - 70 - 40 * Math.sin(x * 0.008) - 20 * Math.sin(x * 0.03)); g.lineTo(w, h); g.fill(); }),
  fac1: () => facade('#f2d27a', '#2f8f8a', '#7a3a2a'), fac2: () => facade('#e89a7a', '#2f5aa0', '#2f6a4a'),
  fac3: () => facade('#9fd0c8', '#d23a32', '#5a3a6a'), fac4: () => facade('#f4efe2', '#2f8f4f', '#a06a3a'),
  roof: () => C(256, 256, (g, w, h) => { g.fillStyle = '#c4532e'; g.fillRect(0, 0, w, h); for (let y = 0; y < h; y += 32) for (let x = (y / 32) % 2 ? -16 : 0; x < w; x += 32) { g.fillStyle = rnd() > 0.5 ? '#d8643a' : '#b44a28'; g.beginPath(); g.arc(x + 16, y + 26, 15, Math.PI, 0); g.fill(); } }),
  fishsign: () => board(512, 160, '#2f5aa0', '#f2c230', [['FRESH FISH', 80, '#fff']]),
  net: () => C(256, 256, (g, w, h) => { g.clearRect(0, 0, w, h); g.strokeStyle = '#d8c8a0'; g.lineWidth = 4; for (let k = -8; k < 16; k++) { g.beginPath(); g.moveTo(k * 24, 0); g.lineTo(k * 24 + 256, 256); g.moveTo(k * 24 + 256, 0); g.lineTo(k * 24, 256); g.stroke(); } }),
  warn: () => C(600, 420, (g, w, h) => { g.fillStyle = '#f6f1e6'; g.fillRect(0, 0, w, h); g.strokeStyle = RED; g.lineWidth = 26; g.strokeRect(16, 16, w - 32, h - 32);
    g.fillStyle = RED; g.textAlign = 'center'; g.textBaseline = 'middle'; fit(g, 'RED TIDE!', 110, w * 0.8); g.fillText('RED TIDE!', w / 2, 120); g.fillStyle = INK; fit(g, 'NO SHELLFISH', 70, w * 0.8); g.fillText('NO SHELLFISH', w / 2, 250); skull(g, w / 2, 320, 36, INK); }),
  // ---------- kitchen ----------
  kwall: () => C(512, 512, (g, w, h) => { g.fillStyle = '#f2e2c4'; g.fillRect(0, 0, w, h); grime(g, w, h, 100, 0.04);
    for (let y = 300; y < h; y += 34) for (let x = 0; x < w; x += 34) { g.fillStyle = ((x + y) / 34) % 2 ? '#3a7ac0' : '#f6f1e6'; g.fillRect(x + 1, y + 1, 32, 32); }
    g.fillStyle = '#2f5aa0'; g.fillRect(0, 292, w, 8); }),
  kfloor: () => C(256, 256, (g, w, h) => { for (let y = 0; y < h; y += 64) for (let x = 0; x < w; x += 64) { g.fillStyle = ['#c46a3e', '#b45a32', '#d07a48'][Math.floor(rnd() * 3)]; g.fillRect(x + 2, y + 2, 60, 60); } }),
  cloth: () => C(256, 256, (g, w, h) => { g.fillStyle = '#f6f1e6'; g.fillRect(0, 0, w, h); g.fillStyle = 'rgba(210,58,50,0.75)'; for (let k = 0; k < 8; k++) { g.fillRect(k * 32, 0, 16, h); g.fillRect(0, k * 32, w, 16); } }),
  redbay: () => C(512, 384, (g, w, h) => { const gr = g.createLinearGradient(0, 0, 0, h * 0.5); gr.addColorStop(0, '#7cc0ee'); gr.addColorStop(1, '#f2dcc0'); g.fillStyle = gr; g.fillRect(0, 0, w, h * 0.5);
    g.fillStyle = '#b2452e'; g.fillRect(0, h * 0.5, w, h * 0.5); g.strokeStyle = '#e27a52'; g.lineWidth = 4; for (let k = 0; k < 30; k++) { const x = rnd() * w, y = h * 0.55 + rnd() * h * 0.4; g.beginPath(); g.moveTo(x, y); g.lineTo(x + 30, y); g.stroke(); }
    g.fillStyle = '#f6f1e6'; g.beginPath(); g.moveTo(300, 200); g.lineTo(380, 200); g.lineTo(365, 220); g.lineTo(312, 220); g.fill(); g.fillStyle = INK; g.fillRect(338, 160, 4, 40); }),
  clockface: () => C(256, 256, (g, w, h) => { g.fillStyle = '#fbf8f0'; g.beginPath(); g.arc(128, 128, 124, 0, 7); g.fill(); g.fillStyle = INK; g.font = FONT(30); g.textAlign = 'center'; g.textBaseline = 'middle';
    for (let k = 1; k <= 12; k++) { const a = k * Math.PI / 6 - Math.PI / 2; g.fillText(String(k), 128 + Math.cos(a) * 96, 128 + Math.sin(a) * 96); } }),
  festival: () => board(360, 500, '#f2c230', RED, [['MUSSEL', 70, RED], ['FESTA', 80, NAVY], ['SUNDAY', 40, INK, HAND]]),
  // ---------- micro stage ----------
  deepsea: () => C(1024, 1024, (g, w, h) => { const gr = g.createLinearGradient(0, 0, 0, h); gr.addColorStop(0, '#3a8aa8'); gr.addColorStop(1, '#0f3a5a'); g.fillStyle = gr; g.fillRect(0, 0, w, h);
    for (let k = 0; k < 7; k++) { g.fillStyle = 'rgba(255,255,230,0.07)'; const x = 80 + k * 140; g.beginPath(); g.moveTo(x, 0); g.lineTo(x + 70, 0); g.lineTo(x + 220, h); g.lineTo(x + 120, h); g.fill(); }
    g.fillStyle = 'rgba(178,69,46,0.25)'; g.fillRect(0, 0, w, 140); }),
  sand: () => C(256, 256, (g, w, h) => { g.fillStyle = '#d8c090'; g.fillRect(0, 0, w, h); for (let i = 0; i < 900; i++) { g.fillStyle = rnd() > 0.5 ? '#c8ae7a' : '#e8d4a8'; g.fillRect(rnd() * w, rnd() * h, 3, 3); } }),
  saxi: () => board(800, 200, '#b2452e', '#f6f1e6', [['SAXITOXIN', 110, '#fff']], { clean: true }),
  cyan: () => C(256, 256, (g, w, h) => { g.fillStyle = '#f6f1e6'; g.fillRect(0, 0, w, h); skull(g, 128, 90, 44, INK); g.fillStyle = INK; g.textAlign = 'center'; fit(g, 'CYANIDE', 60, w * 0.9); g.fillText('CYANIDE', 128, 230); }),
  x1000: () => board(600, 300, '#fbf8f0', RED, [['×1000', 170, RED], ['DEADLIER', 60, INK]], { clean: true }),
  ricesign: () => board(700, 260, '#fbf8f0', NAVY, [['DEADLY DOSE <', 80, RED], ['1 GRAIN OF RICE', 74, NAVY]], { clean: true }),
  dial: () => C(256, 256, (g, w, h) => { g.fillStyle = '#fbf8f0'; g.beginPath(); g.arc(128, 128, 124, 0, 7); g.fill(); g.strokeStyle = INK; g.lineWidth = 4;
    for (let k = 0; k < 20; k++) { const a = Math.PI * 0.8 + k * Math.PI * 1.4 / 19; g.beginPath(); g.moveTo(128 + Math.cos(a) * 100, 128 + Math.sin(a) * 100); g.lineTo(128 + Math.cos(a) * 116, 128 + Math.sin(a) * 116); g.stroke(); }
    g.fillStyle = INK; g.font = FONT(34); g.textAlign = 'center'; g.fillText('0.001 g', 128, 200); }),
  jug: () => board(256, 256, '#7cc8ee', NAVY, [['50 L', 110, NAVY]], { clean: true }),
  filter: () => board(800, 220, '#fbf8f0', '#2f5aa0', [['50 LITERS A DAY', 96, '#2f5aa0']], { clean: true }),
  half: () => board(700, 240, '#fbf8f0', RED, [['HALF THE POISON', 80, RED], ['→ INTO THE BROTH', 70, INK]], { clean: true }),
  noeffect: () => board(500, 220, '#fbf8f0', GREEN, [['MUSSEL:', 70, GREEN], ['"I FEEL FINE"', 74, INK, HAND]], { clean: true }),
  // ---------- hangar ----------
  tarmac: () => C(512, 512, (g, w, h) => { g.fillStyle = '#3a3d44'; g.fillRect(0, 0, w, h); for (let i = 0; i < 1400; i++) { g.fillStyle = rnd() > 0.5 ? '#454852' : '#30333a'; g.fillRect(rnd() * w, rnd() * h, 3, 3); }
    g.fillStyle = '#f2c230'; for (let x = 0; x < w; x += 128) g.fillRect(x, 248, 80, 16); }),
  hwallm: () => C(256, 256, (g, w, h) => { g.fillStyle = '#5a6470'; g.fillRect(0, 0, w, h); for (let x = 0; x < w; x += 16) { g.fillStyle = x % 32 ? '#6a7480' : '#4a5460'; g.fillRect(x, 0, 8, h); } }),
  topsecret: () => C(800, 260, (g, w, h) => { g.fillStyle = '#f6f1e6'; g.fillRect(0, 0, w, h); g.save(); g.translate(w / 2, h / 2); g.rotate(-0.05); g.strokeStyle = RED; g.lineWidth = 16; g.strokeRect(-360, -100, 720, 200);
    g.fillStyle = RED; g.textAlign = 'center'; g.textBaseline = 'middle'; fit(g, 'TOP SECRET', 140, 660); g.fillText('TOP SECRET', 0, 6); g.restore(); }),
  starsky: () => C(1024, 512, (g, w, h) => { const gr = g.createLinearGradient(0, 0, 0, h); gr.addColorStop(0, '#0c1238'); gr.addColorStop(1, '#2a2a6a'); g.fillStyle = gr; g.fillRect(0, 0, w, h);
    for (let k = 0; k < 220; k++) { g.fillStyle = `rgba(255,255,240,${0.4 + rnd() * 0.6})`; g.fillRect(rnd() * w, rnd() * h * 0.85, 2, 2); } g.fillStyle = '#fff6d0'; g.beginPath(); g.arc(820, 110, 44, 0, 7); g.fill(); }),
  y1960: () => board(400, 160, '#28324f', '#e5c158', [['1960', 100, '#e5c158']], { clean: true }),
  // ---------- hospital ----------
  hwall: () => C(512, 512, (g, w, h) => { g.fillStyle = '#cfeee0'; g.fillRect(0, 0, w, h); grime(g, w, h, 60, 0.03); g.fillStyle = '#7ac0a8'; g.fillRect(0, 330, w, 14); g.fillStyle = '#e4f6ee'; g.fillRect(0, 344, w, h - 344); }),
  hfloor: () => C(256, 256, (g, w, h) => { g.fillStyle = '#e8e4da'; g.fillRect(0, 0, w, h); for (let i = 0; i < 600; i++) { g.fillStyle = ['#c8c0b0', '#b8d0c8', '#d8b8b0'][i % 3]; g.fillRect(rnd() * w, rnd() * h, 3, 3); }
    g.strokeStyle = '#d0cabe'; g.lineWidth = 2; g.strokeRect(0, 0, w, h); }),
  ecg: () => C(512, 256, (g, w, h) => { g.fillStyle = '#0c1a14'; g.fillRect(0, 0, w, h); g.strokeStyle = '#1f3a2e'; g.lineWidth = 1; for (let x = 0; x < w; x += 32) { g.beginPath(); g.moveTo(x, 0); g.lineTo(x, h); g.stroke(); }
    g.strokeStyle = '#4af08a'; g.lineWidth = 6; g.beginPath(); g.moveTo(0, 150); for (let x = 0; x < w; x += 128) { g.lineTo(x + 40, 150); g.lineTo(x + 52, 60); g.lineTo(x + 64, 210); g.lineTo(x + 76, 150); g.lineTo(x + 128, 150); } g.stroke();
    g.fillStyle = '#4af08a'; g.font = FONT(40); g.fillText('♥ 72', 360, 50); }),
  hday: () => C(512, 512, (g, w, h) => { g.fillStyle = '#8cd0f6'; g.fillRect(0, 0, w, h); g.fillStyle = '#fff3a0'; g.beginPath(); g.arc(380, 120, 60, 0, 7); g.fill(); g.fillStyle = '#b2452e'; g.fillRect(0, 380, w, 132); g.fillStyle = '#f2d27a'; g.fillRect(40, 300, 120, 80); g.fillRect(300, 290, 140, 90); }),
  hdusk: () => C(512, 512, (g, w, h) => { const gr = g.createLinearGradient(0, 0, 0, h); gr.addColorStop(0, '#5a3a8a'); gr.addColorStop(1, '#f2905a'); g.fillStyle = gr; g.fillRect(0, 0, w, h); g.fillStyle = '#ffcf6a'; g.beginPath(); g.arc(250, 380, 70, 0, 7); g.fill(); g.fillStyle = '#7a2a1e'; g.fillRect(0, 380, w, 132); }),
  hnight: () => C(512, 512, (g, w, h) => { g.fillStyle = '#121a48'; g.fillRect(0, 0, w, h); for (let k = 0; k < 60; k++) { g.fillStyle = 'rgba(255,255,240,0.9)'; g.fillRect(rnd() * w, rnd() * 360, 3, 3); } g.fillStyle = '#fff6d0'; g.beginPath(); g.arc(140, 110, 46, 0, 7); g.fill(); g.fillStyle = '#2a1a3a'; g.fillRect(0, 380, w, 132); }),
  antidote: () => board(500, 160, '#fbf8f0', RED, [['ANTIDOTE', 90, RED]], { clean: true }),
  empty: () => board(400, 140, '#fbf8f0', null, [['(EMPTY)', 70, INK, HAND]], { clean: true }),
  chart: () => C(256, 340, (g, w, h) => { g.fillStyle = '#fbf8f0'; g.fillRect(0, 0, w, h); g.fillStyle = INK; g.font = FONT(30); g.fillText('DARIO', 20, 50); g.strokeStyle = '#9ab0d8'; g.lineWidth = 3; for (let k = 0; k < 8; k++) { g.beginPath(); g.moveTo(20, 90 + k * 30); g.lineTo(236, 90 + k * 30); g.stroke(); }
    g.strokeStyle = RED; g.lineWidth = 5; g.beginPath(); g.moveTo(20, 300); for (let k = 0; k < 8; k++) g.lineTo(20 + k * 30, 120 + 160 * Math.abs(Math.sin(k))); g.stroke(); }),
  // ---------- fx ----------
  coin: () => C(128, 128, (g, w, h) => { g.fillStyle = '#c8cdd4'; g.fillRect(0, 0, w, h); g.fillStyle = '#8a9099'; g.textAlign = 'center'; g.textBaseline = 'middle'; g.font = FONT(56); g.fillText('$1', 64, 68); }),
  bill: () => C(256, 120, (g, w, h) => { g.fillStyle = '#f6f0dc'; g.fillRect(0, 0, w, h); g.strokeStyle = '#b8a880'; g.lineWidth = 6; g.strokeRect(6, 6, w - 12, h - 12); }),
  tag: () => C(256, 110, (g, w, h) => { g.fillStyle = '#fff'; g.fillRect(0, 0, w, h); g.fillStyle = RED; g.font = FONT(60); g.textAlign = 'center'; g.fillText('!!', w / 2, 80); }),
  zz: () => C(256, 256, (g, w, h) => { g.clearRect(0, 0, w, h); g.fillStyle = '#fff'; g.strokeStyle = NAVY; g.lineWidth = 10; g.font = FONT(200); g.textAlign = 'center'; g.textBaseline = 'middle'; g.strokeText('Z', 128, 135); g.fillText('Z', 128, 135); }),
};
