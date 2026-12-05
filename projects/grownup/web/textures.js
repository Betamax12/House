// Painted canvas textures for the Grown Up sets. Blender loads them from data/tex/<name>.png (exported by blender/export.mjs).
// Brand-neutral: no real logos.
const C = (w, h, draw) => { const c = document.createElement('canvas'); c.width = w; c.height = h; draw(c.getContext('2d'), w, h); return c; };
let seed = 2034; const rnd = () => (seed = (seed * 16807) % 2147483647) / 2147483647;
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
const star = (g, x, y, r, col = '#f7c933') => { g.fillStyle = col; g.beginPath(); for (let k = 0; k < 10; k++) { const a = -Math.PI / 2 + k * Math.PI / 5, rr = k % 2 ? r * 0.45 : r; g.lineTo(x + Math.cos(a) * rr, y + Math.sin(a) * rr); } g.closePath(); g.fill(); g.strokeStyle = INK; g.lineWidth = r * 0.12; g.stroke(); };
const face = (g, x, y, r, mood = 1) => { g.fillStyle = '#fff'; g.beginPath(); g.arc(x, y, r, 0, 7); g.fill(); g.strokeStyle = INK; g.lineWidth = r * 0.1; g.stroke();
  g.fillStyle = INK; for (const s of [-1, 1]) { g.beginPath(); g.ellipse(x + s * r * 0.32, y - r * 0.15, r * 0.1, r * 0.16, 0, 0, 7); g.fill(); }
  g.lineWidth = r * 0.1; g.beginPath(); if (mood > 0) g.arc(x, y + r * 0.1, r * 0.45, 0.3, 2.8); else g.arc(x, y + r * 0.6, r * 0.4, 3.5, 5.9); g.stroke(); };
// countdown page: red strip "DAYS TILL I'M A GROWN-UP!", big number, "DAYS LEFT"
const page = (num) => C(600, 760, (g, w, h) => {
  g.fillStyle = '#fbf8ef'; g.fillRect(0, 0, w, h); grime(g, w, h, 40, 0.03);
  g.fillStyle = RED; g.fillRect(0, 0, w, 150); g.fillStyle = '#fff'; g.textAlign = 'center'; g.textBaseline = 'middle'; fit(g, "TILL I'M A GROWN-UP!", 60, w * 0.88, HAND); g.fillText("TILL I'M A GROWN-UP!", w / 2, 82);
  for (let k = 0; k < 6; k++) { g.fillStyle = '#d8d0bc'; g.beginPath(); g.arc(70 + k * 92, 22, 12, 0, 7); g.fill(); }
  const free = num === '0';
  g.fillStyle = free ? GREEN : NAVY; fit(g, num, num.length > 3 ? 230 : 330, w * 0.86); g.fillText(num, w / 2, 400);
  g.fillStyle = free ? RED : INK; fit(g, free ? 'FREE!!!' : 'DAYS LEFT', 90, w * 0.8, HAND); g.fillText(free ? 'FREE!!!' : 'DAYS LEFT', w / 2, 640);
  if (free) for (let k = 0; k < 8; k++) star(g, 60 + (k % 4) * 160, k < 4 ? 210 : 560, 26, ['#f7c933', '#e8506a', '#3aa0d0'][k % 3]);
});
const NUMS = ['3652', '3651', '3650', '3649', '3648', '3500', '3001', '2500', '2001', '1500', '1001', '500', '101', '30', '2', '1', '0', '2914', '2913'];
const city = (night) => C(1024, 768, (g, w, h) => {
  const gr = g.createLinearGradient(0, 0, 0, h); if (night) { gr.addColorStop(0, '#141c4a'); gr.addColorStop(1, '#3a2f7a'); } else { gr.addColorStop(0, '#7cc8f6'); gr.addColorStop(1, '#d8f0fb'); }
  g.fillStyle = gr; g.fillRect(0, 0, w, h);
  if (night) { for (let k = 0; k < 90; k++) { g.fillStyle = 'rgba(255,255,240,0.85)'; g.fillRect(rnd() * w, rnd() * h * 0.4, 2, 2); } g.fillStyle = '#fff6d0'; g.beginPath(); g.arc(800, 120, 50, 0, 7); g.fill(); }
  else { g.fillStyle = '#fff6c0'; g.beginPath(); g.arc(820, 130, 60, 0, 7); g.fill(); for (let k = 0; k < 3; k++) { g.fillStyle = 'rgba(255,255,255,0.9)'; for (let j = 0; j < 4; j++) { g.beginPath(); g.arc(120 + k * 300 + j * 34, 110 + (k % 2) * 50 + (j % 2) * 10, 30, 0, 7); g.fill(); } } }
  for (let k = 0; k < 14; k++) { const x = k * 76 - 10, bh = 220 + rnd() * 320; g.fillStyle = night ? ['#1e1c48', '#26245a', '#1a1840'][k % 3] : ['#8a9ab8', '#a8b4c8', '#7a8aa8'][k % 3]; g.fillRect(x, h - bh, 70, bh);
    for (let j = 0; j < 40; j++) { const lit = night ? rnd() > 0.45 : rnd() > 0.2; g.fillStyle = night ? (lit ? '#ffd98a' : '#2e2c66') : (lit ? '#d8eefa' : '#6a7a98'); g.fillRect(x + 8 + (j % 3) * 20, h - bh + 16 + Math.floor(j / 3) * 26, 12, 14); } }
});
export const TEXTURES = {
  // ---------------- bedroom ----------------
  bwall: () => C(512, 512, (g, w, h) => { g.fillStyle = '#9fd0f0'; g.fillRect(0, 0, w, h);
    for (let k = 0; k < 8; k++) { const x = (k % 4) * 128 + (Math.floor(k / 4) % 2) * 64 + 30, y = Math.floor(k / 4) * 256 + 70; g.fillStyle = 'rgba(255,255,255,0.75)'; for (let j = 0; j < 3; j++) { g.beginPath(); g.arc(x + j * 22, y + (j % 2) * 6, 18, 0, 7); g.fill(); } }
    for (let k = 0; k < 6; k++) star(g, 40 + rnd() * 440, 40 + rnd() * 430, 10, 'rgba(247,201,51,0.8)'); }),
  bfloor: () => C(512, 512, (g, w, h) => { for (let i = 0; i < 8; i++) { g.fillStyle = i % 2 ? '#c98a4a' : '#d49a58'; g.fillRect(0, i * 64, w, 64); g.fillStyle = 'rgba(60,30,10,0.4)'; g.fillRect(0, i * 64, w, 3); g.fillRect(((i * 197) % 400) + 40, i * 64, 3, 64); } grime(g, w, h, 200, 0.05); }),
  rug_b: () => C(512, 512, (g, w, h) => { g.clearRect(0, 0, w, h); for (let k = 0; k < 6; k++) { g.fillStyle = ['#f2c230', '#e8506a', '#3a7ad0', '#7ac04a', '#f4efe2', '#e8506a'][k]; g.beginPath(); g.arc(256, 256, 250 - k * 40, 0, 7); g.fill(); } }),
  list: () => C(600, 800, (g, w, h) => { g.fillStyle = '#fffdf2'; g.fillRect(0, 0, w, h); g.strokeStyle = '#9ab0d8'; g.lineWidth = 3; for (let y = 170; y < h; y += 70) { g.beginPath(); g.moveTo(20, y); g.lineTo(w - 20, y); g.stroke(); }
    g.strokeStyle = '#e8506a'; g.beginPath(); g.moveTo(80, 0); g.lineTo(80, h); g.stroke();
    g.fillStyle = RED; g.textAlign = 'center'; g.textBaseline = 'middle'; fit(g, "WHEN I'M A GROWN-UP:", 64, w * 0.9, HAND); g.fillText("WHEN I'M A GROWN-UP:", w / 2, 90);
    g.textAlign = 'left'; g.fillStyle = NAVY; const L = ['ICE CREAM', 'FOR DINNER!', 'NO HOMEWORK', 'EVER!', 'NO BEDTIME!!'];
    const Y = [220, 290, 420, 490, 620]; L.forEach((t, i) => { g.font = HAND(58); g.fillText(t, 110, Y[i]); });
    g.fillStyle = '#3aa05a'; g.font = HAND(40); g.fillText('- MILO, AGE 8', 280, 745); }),
  check: () => C(256, 256, (g, w, h) => { g.clearRect(0, 0, w, h); g.strokeStyle = '#2f9a4a'; g.lineWidth = 46; g.lineCap = 'round'; g.lineJoin = 'round'; g.beginPath(); g.moveTo(40, 140); g.lineTo(100, 200); g.lineTo(220, 50); g.stroke(); }),
  ...Object.fromEntries(NUMS.map((n) => ['cal_' + n, () => page(n)])),
  xmark: () => C(256, 256, (g, w, h) => { g.clearRect(0, 0, w, h); g.strokeStyle = RED; g.lineWidth = 34; g.lineCap = 'round'; g.beginPath(); g.moveTo(30, 40); g.lineTo(226, 216); g.moveTo(222, 36); g.lineTo(34, 222); g.stroke(); }),
  daysky: () => city(false), nightsky: () => C(512, 512, (g, w, h) => { const gr = g.createLinearGradient(0, 0, 0, h); gr.addColorStop(0, '#101848'); gr.addColorStop(1, '#3a3a8a'); g.fillStyle = gr; g.fillRect(0, 0, w, h);
    for (let k = 0; k < 80; k++) { g.fillStyle = 'rgba(255,255,240,0.9)'; g.fillRect(rnd() * w, rnd() * h * 0.8, 3, 3); } g.fillStyle = '#fff6d0'; g.beginPath(); g.arc(360, 130, 60, 0, 7); g.fill(); g.fillStyle = '#101848'; g.beginPath(); g.arc(385, 115, 52, 0, 7); g.fill();
    for (let k = 0; k < 8; k++) { g.fillStyle = '#1a1a50'; const bh = 60 + rnd() * 120; g.fillRect(k * 64, h - bh, 60, bh); } }),
  dayview: () => C(512, 512, (g, w, h) => { const gr = g.createLinearGradient(0, 0, 0, h); gr.addColorStop(0, '#7cc8f6'); gr.addColorStop(1, '#d8f0fb'); g.fillStyle = gr; g.fillRect(0, 0, w, h);
    g.fillStyle = '#fff6c0'; g.beginPath(); g.arc(380, 110, 50, 0, 7); g.fill(); g.fillStyle = '#8fc47a'; g.fillRect(0, 380, w, h); for (let k = 0; k < 4; k++) { g.fillStyle = '#4f9a4a'; g.beginPath(); g.arc(60 + k * 130, 360, 60, 0, 7); g.fill(); } }),
  rocket: () => C(400, 560, (g, w, h) => { g.fillStyle = '#1c2a6a'; g.fillRect(0, 0, w, h); for (let k = 0; k < 40; k++) { g.fillStyle = '#fff'; g.fillRect(rnd() * w, rnd() * h, 3, 3); }
    g.fillStyle = '#f4efe2'; g.beginPath(); g.ellipse(200, 250, 60, 150, 0, 0, 7); g.fill(); g.fillStyle = RED; g.beginPath(); g.moveTo(140, 330); g.lineTo(100, 420); g.lineTo(150, 390); g.fill(); g.beginPath(); g.moveTo(260, 330); g.lineTo(300, 420); g.lineTo(250, 390); g.fill();
    g.fillStyle = '#7ac8ff'; g.beginPath(); g.arc(200, 220, 30, 0, 7); g.fill(); g.fillStyle = '#ffb43a'; g.beginPath(); g.moveTo(170, 400); g.lineTo(200, 500); g.lineTo(230, 400); g.fill();
    g.fillStyle = '#f2c230'; g.font = FONT(44); g.textAlign = 'center'; g.fillText('TO THE MOON', 200, 60); }),
  quilt: () => C(512, 512, (g, w, h) => { for (let y = 0; y < 4; y++) for (let x = 0; x < 4; x++) { g.fillStyle = ['#3a7ad0', '#f2c230', '#e8506a', '#7ac04a'][(x + y * 3) % 4]; g.fillRect(x * 128, y * 128, 128, 128);
      g.strokeStyle = 'rgba(255,255,255,0.7)'; g.setLineDash([8, 8]); g.lineWidth = 4; g.strokeRect(x * 128 + 8, y * 128 + 8, 112, 112); g.setLineDash([]); } }),
  hw: () => C(256, 330, (g, w, h) => { g.fillStyle = '#fbf8f0'; g.fillRect(0, 0, w, h); g.strokeStyle = '#9ab0d8'; g.lineWidth = 3; for (let y = 60; y < h; y += 30) { g.beginPath(); g.moveTo(10, y); g.lineTo(w - 10, y); g.stroke(); }
    g.fillStyle = INK; g.font = HAND(30); g.fillText('MATH', 20, 40); g.fillText('2+2=', 30, 115); g.fillText('7x8=', 30, 175); g.fillStyle = RED; g.fillText('??', 130, 175); }),
  pennant: () => C(512, 200, (g, w, h) => { g.clearRect(0, 0, w, h); g.fillStyle = '#e8506a'; g.beginPath(); g.moveTo(0, 0); g.lineTo(w, h / 2); g.lineTo(0, h); g.fill(); g.fillStyle = '#fff'; g.font = FONT(64); g.textBaseline = 'middle'; g.fillText('GO MILO!', 30, h / 2); }),
  // ---------------- apartment ----------------
  awall: () => C(512, 512, (g, w, h) => { g.fillStyle = '#b8c4d4'; g.fillRect(0, 0, w, h); grime(g, w, h, 260, 0.05); for (let k = 0; k < 6; k++) { g.fillStyle = 'rgba(120,100,80,0.12)'; g.beginPath(); g.ellipse(rnd() * w, rnd() * h, 30 + rnd() * 40, 14 + rnd() * 20, 0, 0, 7); g.fill(); } }),
  afloor: () => C(512, 512, (g, w, h) => { for (let i = 0; i < 6; i++) { g.fillStyle = i % 2 ? '#9a8a7a' : '#a89888'; g.fillRect(0, i * 86, w, 86); g.fillStyle = 'rgba(40,30,20,0.35)'; g.fillRect(0, i * 86, w, 3); } grime(g, w, h, 300, 0.06); }),
  citynight: () => city(true), cityday: () => city(false),
  boxlbl: () => board(400, 200, '#c8a070', null, [["MILO'S", 70, INK, HAND], ['STUFF', 70, INK, HAND]], { clean: true }),
  tv: () => C(512, 300, (g, w, h) => { g.fillStyle = '#3aa0d0'; g.fillRect(0, 0, w, h); g.fillStyle = '#7ac04a'; g.fillRect(0, 200, w, 100); face(g, 180, 150, 60, 1); face(g, 340, 150, 60, 1); g.fillStyle = '#fff'; g.font = FONT(30); g.fillText('CARTOONS', 20, 40); }),
  envelope: () => C(400, 240, (g, w, h) => { g.fillStyle = '#f6f0dc'; g.fillRect(0, 0, w, h); g.strokeStyle = '#b8a880'; g.lineWidth = 6; g.beginPath(); g.moveTo(0, 0); g.lineTo(w / 2, h / 2); g.lineTo(w, 0); g.stroke();
    g.fillStyle = RED; g.font = FONT(44); g.textAlign = 'center'; g.fillText('$340', w / 2, 170); g.font = FONT(26); g.fillText('ELECTRIC - DUE NOW', w / 2, 215); }),
  bigbill: () => C(300, 800, (g, w, h) => { g.fillStyle = '#fbf6e8'; g.fillRect(0, 0, w, h); g.fillStyle = INK; g.font = FONT(36); g.textAlign = 'center'; g.fillText('ELECTRIC', w / 2, 60);
    for (let k = 0; k < 16; k++) { g.fillStyle = 'rgba(40,40,40,0.5)'; g.fillRect(30, 100 + k * 36, 160, 10); g.fillRect(220, 100 + k * 36, 50, 10); } g.fillStyle = RED; g.font = FONT(70); g.fillText('$340', w / 2, 740); }),
  clockface: () => C(256, 256, (g, w, h) => { g.fillStyle = '#fbf8f0'; g.beginPath(); g.arc(128, 128, 124, 0, 7); g.fill(); g.fillStyle = INK; g.font = FONT(30); g.textAlign = 'center'; g.textBaseline = 'middle';
    for (let k = 1; k <= 12; k++) { const a = k * Math.PI / 6 - Math.PI / 2; g.fillText(String(k), 128 + Math.cos(a) * 96, 128 + Math.sin(a) * 96); } }),
  pizza: () => board(300, 300, '#f6f0e4', '#d23a32', [['HOT', 70, RED], ['PIZZA', 60, RED]], { clean: true }),
  // ---------------- office ----------------
  owall: () => C(512, 512, (g, w, h) => { g.fillStyle = '#e4dcc8'; g.fillRect(0, 0, w, h); for (let x = 0; x < w; x += 128) { g.fillStyle = 'rgba(120,100,70,0.08)'; g.fillRect(x, 0, 6, h); } grime(g, w, h, 160, 0.04); }),
  carpet: () => C(512, 512, (g, w, h) => { g.fillStyle = '#5a6478'; g.fillRect(0, 0, w, h); for (let i = 0; i < 4000; i++) { g.fillStyle = `rgba(${rnd() > 0.5 ? '255,255,255' : '20,20,40'},0.12)`; g.fillRect(rnd() * w, rnd() * h, 2, 2); }
    g.strokeStyle = 'rgba(30,30,50,0.25)'; g.lineWidth = 3; for (let k = 0; k <= 4; k++) { g.beginPath(); g.moveTo(k * 128, 0); g.lineTo(k * 128, h); g.moveTo(0, k * 128); g.lineTo(w, k * 128); g.stroke(); } }),
  cubefab: () => C(256, 256, (g, w, h) => { g.fillStyle = '#8a96aa'; g.fillRect(0, 0, w, h); for (let i = 0; i < 1500; i++) { g.fillStyle = `rgba(${rnd() > 0.5 ? '255,255,255' : '20,20,40'},0.1)`; g.fillRect(rnd() * w, rnd() * h, 2, 2); } }),
  xl: () => C(512, 320, (g, w, h) => { g.fillStyle = '#fff'; g.fillRect(0, 0, w, h); g.fillStyle = '#2f8a4a'; g.fillRect(0, 0, w, 30); g.strokeStyle = '#c8d0d8'; g.lineWidth = 2;
    for (let x = 0; x < w; x += 64) { g.beginPath(); g.moveTo(x, 30); g.lineTo(x, h); g.stroke(); } for (let y = 30; y < h; y += 22) { g.beginPath(); g.moveTo(0, y); g.lineTo(w, y); g.stroke(); }
    for (let k = 0; k < 60; k++) { g.fillStyle = 'rgba(40,40,60,0.6)'; g.fillRect(6 + (k % 8) * 64, 38 + Math.floor(k / 8) * 22, 20 + rnd() * 30, 8); } }),
  rules: () => C(500, 700, (g, w, h) => { g.fillStyle = '#fffdf6'; g.fillRect(0, 0, w, h); g.fillStyle = RED; g.font = FONT(50); g.textAlign = 'center'; g.fillText('OFFICE RULES', w / 2, 70);
    g.textAlign = 'left'; g.fillStyle = INK; const R_ = ['1. BE ON TIME', '2. NO SNACKS', '3. NO PERSONAL CALLS', '4. LUNCH: 22 MIN', '5. NO NAPS', '6. SMILE', '...', '47. NO FUN'];
    R_.forEach((t, i) => { g.font = FONT(i === 7 ? 40 : 30); g.fillStyle = i === 7 ? RED : INK; g.fillText(t, 40, 150 + i * 66); }); }),
  chart: () => C(600, 450, (g, w, h) => { g.fillStyle = '#fbf8f0'; g.fillRect(0, 0, w, h); g.fillStyle = NAVY; g.font = FONT(36); g.textAlign = 'center'; g.fillText('EMPLOYEE OF THE MONTH', w / 2, 55);
    g.fillStyle = '#cfd6e0'; g.fillRect(40, 90, 200, 240); face(g, 140, 200, 70, 1); g.fillStyle = '#3a2a22'; g.beginPath(); g.arc(140, 268, 20, 0.2, 2.9); g.fill();
    g.fillStyle = INK; g.font = FONT(32); g.fillText('THE BOSS', 140, 380); for (let k = 0; k < 8; k++) star(g, 300 + (k % 4) * 70, 140 + Math.floor(k / 4) * 90, 28); g.font = FONT(26); g.fillText('(AGAIN)', 440, 380); }),
  teamwork: () => board(500, 360, '#2f5aa0', '#f2c230', [['TEAMWORK', 80, '#fff'], ['MAKES THE', 40, '#f2c230'], ['DREAM WORK', 56, '#fff']]),
  bossdoor: () => board(400, 140, '#f2c230', INK, [['THE BOSS', 70, INK]], { clean: true }),
  streetview: () => C(1024, 768, (g, w, h) => { g.fillStyle = '#8a7a6a'; g.fillRect(0, 0, w, h); g.fillStyle = '#5a5a62'; g.fillRect(0, 300, w, 260); g.fillStyle = '#f2f0e8'; for (let x = 0; x < w; x += 120) g.fillRect(x, 425, 70, 10);
    g.fillStyle = '#b8b0a4'; g.fillRect(0, 560, w, 208); g.fillRect(0, 200, w, 100); g.fillStyle = '#a0463a'; for (let y = 0; y < 200; y += 20) for (let x = 0; x < w; x += 60) g.fillRect(x + (y / 20 % 2) * 30, y, 56, 17);
    g.fillStyle = '#f2b733'; g.beginPath(); g.arc(520, 640, 26, 0, 7); g.fill(); g.fillStyle = '#fff'; g.beginPath(); g.arc(560, 610, 10, 0, 7); g.fill(); for (let k = 0; k < 4; k++) { g.fillStyle = ['#e8506a', '#3a7ad0', '#7ac04a', '#f2c230'][k]; g.fillRect(80 + k * 240, 330, 140, 70); } }),
  wclock: () => C(256, 256, (g, w, h) => { g.fillStyle = '#fbf8f0'; g.beginPath(); g.arc(128, 128, 124, 0, 7); g.fill(); g.strokeStyle = INK; g.lineWidth = 6;
    for (let k = 0; k < 12; k++) { const a = k * Math.PI / 6; g.beginPath(); g.moveTo(128 + Math.cos(a) * 100, 128 + Math.sin(a) * 100); g.lineTo(128 + Math.cos(a) * 116, 128 + Math.sin(a) * 116); g.stroke(); }
    g.fillStyle = RED; g.font = FONT(26); g.textAlign = 'center'; g.fillText('PM', 128, 180); }),
  bars: () => C(512, 512, (g, w, h) => { g.clearRect(0, 0, w, h); for (let y = 0; y < h; y += 64) { g.fillStyle = 'rgba(20,20,40,0.5)'; g.fillRect(0, y, w, 30); } }),
  // ---------------- concept stage ----------------
  stage: () => C(1024, 1024, (g, w, h) => { g.fillStyle = '#3a2f6a'; g.fillRect(0, 0, w, h); for (let k = 0; k < 9; k++) { g.strokeStyle = k % 2 ? 'rgba(255,220,120,0.35)' : 'rgba(120,200,255,0.25)'; g.lineWidth = 10; g.beginPath(); g.arc(512, 512, 60 + k * 52, 0, 7); g.stroke(); } }),
  csky: () => C(1024, 512, (g, w, h) => { const gr = g.createLinearGradient(0, 0, 0, h); gr.addColorStop(0, '#6ab8f0'); gr.addColorStop(1, '#f6d8a8'); g.fillStyle = gr; g.fillRect(0, 0, w, h);
    for (let k = 0; k < 6; k++) { g.fillStyle = 'rgba(255,255,255,0.85)'; const x = 80 + k * 170, y = 80 + (k % 2) * 70; for (let j = 0; j < 4; j++) { g.beginPath(); g.arc(x + j * 30, y + (j % 2) * 10, 28, 0, 7); g.fill(); } } }),
  cnight: () => C(1024, 512, (g, w, h) => { const gr = g.createLinearGradient(0, 0, 0, h); gr.addColorStop(0, '#0e1440'); gr.addColorStop(1, '#3a2f7a'); g.fillStyle = gr; g.fillRect(0, 0, w, h);
    for (let k = 0; k < 200; k++) { g.fillStyle = `rgba(255,255,240,${0.4 + rnd() * 0.6})`; const s = rnd() * 3 + 1; g.fillRect(rnd() * w, rnd() * h * 0.85, s, s); } }),
  summer: () => board(900, 260, '#f2c230', '#e8506a', [['12 WEEKS', 120, '#e8506a'], ['OF SUMMER!', 80, NAVY]]),
  rent: () => C(400, 260, (g, w, h) => { g.fillStyle = '#f6f0dc'; g.fillRect(0, 0, w, h); g.strokeStyle = '#b8a880'; g.lineWidth = 6; g.beginPath(); g.moveTo(0, 0); g.lineTo(w / 2, h / 2); g.lineTo(w, 0); g.stroke();
    g.fillStyle = RED; g.font = FONT(90); g.textAlign = 'center'; g.fillText('RENT', w / 2, 200); }),
  sand: () => C(512, 512, (g, w, h) => { g.fillStyle = '#f2d89a'; g.fillRect(0, 0, w, h); for (let i = 0; i < 3000; i++) { g.fillStyle = `rgba(${rnd() > 0.5 ? '255,255,240' : '180,140,80'},0.25)`; g.fillRect(rnd() * w, rnd() * h, 2, 2); } }),
  ocean: () => C(512, 256, (g, w, h) => { g.fillStyle = '#3aa0d0'; g.fillRect(0, 0, w, h); for (let y = 20; y < h; y += 40) { g.strokeStyle = 'rgba(255,255,255,0.6)'; g.lineWidth = 6; g.beginPath(); for (let x = 0; x <= w; x += 16) g.lineTo(x, y + 8 * Math.sin(x * 0.05 + y)); g.stroke(); } }),
  // ---------------- street ----------------
  brick: () => C(512, 512, (g, w, h) => { g.fillStyle = '#c9bfb0'; g.fillRect(0, 0, w, h); for (let y = 0; y < h; y += 32) for (let x = -64; x < w; x += 64) { g.fillStyle = ['#b0503a', '#a0463a', '#bc5c44'][Math.floor(rnd() * 3)]; g.fillRect(x + ((y / 32) % 2) * 32 + 3, y + 3, 58, 26); } grime(g, w, h, 200, 0.06); }),
  pave: () => C(512, 512, (g, w, h) => { g.fillStyle = '#c4c0b8'; g.fillRect(0, 0, w, h); g.strokeStyle = 'rgba(80,80,80,0.35)'; g.lineWidth = 4; for (let k = 0; k <= 4; k++) { g.beginPath(); g.moveTo(k * 128, 0); g.lineTo(k * 128, h); g.moveTo(0, k * 128); g.lineTo(w, k * 128); g.stroke(); } grime(g, w, h, 300, 0.05); }),
  road: () => C(512, 512, (g, w, h) => { g.fillStyle = '#4a4a52'; g.fillRect(0, 0, w, h); for (let i = 0; i < 3000; i++) { g.fillStyle = `rgba(${rnd() > 0.5 ? '255,255,255' : '0,0,0'},0.08)`; g.fillRect(rnd() * w, rnd() * h, 3, 3); }
    g.fillStyle = '#f2f0e8'; for (let x = 0; x < w; x += 128) g.fillRect(x + 20, 246, 80, 20); }),
  chalk: () => C(512, 512, (g, w, h) => { g.clearRect(0, 0, w, h); g.strokeStyle = 'rgba(255,255,255,0.9)'; g.lineWidth = 14; for (const r of [200, 130, 60]) { g.beginPath(); g.arc(256, 256, r, 0, 7); g.stroke(); }
    g.fillStyle = 'rgba(255,240,120,0.95)'; g.beginPath(); g.arc(256, 256, 30, 0, 7); g.fill(); g.fillStyle = 'rgba(255,255,255,0.9)'; g.font = HAND(40); g.fillText('GOAL!', 330, 470); }),
  facade: () => C(512, 512, (g, w, h) => { g.fillStyle = '#d8cfc0'; g.fillRect(0, 0, w, h); for (let y = 0; y < 4; y++) for (let x = 0; x < 4; x++) { g.fillStyle = '#5a6a8a'; g.fillRect(x * 128 + 24, y * 128 + 20, 80, 90); g.fillStyle = 'rgba(255,255,255,0.35)'; g.fillRect(x * 128 + 28, y * 128 + 24, 30, 80); g.fillStyle = '#b8ae9c'; g.fillRect(x * 128 + 18, y * 128 + 108, 92, 10); } }),
  shop: () => board(800, 200, '#2f8f6a', '#f6f3ee', [['CORNER SHOP', 110, '#f6f3ee']]),
  awning: () => C(256, 256, (g, w, h) => { for (let k = 0; k < 8; k++) { g.fillStyle = k % 2 ? '#f6f3ee' : '#e8506a'; g.fillRect(k * 32, 0, 32, h); } }),
  // ---------------- shared FX pool textures ----------------
  coin: () => C(128, 128, (g, w, h) => { g.fillStyle = '#d9a32e'; g.fillRect(0, 0, w, h); g.fillStyle = '#b8862a'; g.textAlign = 'center'; g.textBaseline = 'middle'; g.font = FONT(70); g.fillText('$', 64, 68); }),
  bill: () => C(256, 120, (g, w, h) => { g.fillStyle = '#f6f0dc'; g.fillRect(0, 0, w, h); g.strokeStyle = '#b8a880'; g.lineWidth = 6; g.strokeRect(6, 6, w - 12, h - 12); g.fillStyle = RED; g.font = FONT(40); g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillText('BILL', w / 2, h / 2); }),
  tag: () => C(256, 110, (g, w, h) => { g.fillStyle = '#fff'; g.fillRect(0, 0, w, h); g.fillStyle = INK; g.font = FONT(50); g.textAlign = 'center'; g.fillText('ZZZ', w / 2, 75); }),
  zz: () => C(256, 256, (g, w, h) => { g.clearRect(0, 0, w, h); g.fillStyle = '#fff'; g.strokeStyle = NAVY; g.lineWidth = 10; g.font = FONT(200); g.textAlign = 'center'; g.textBaseline = 'middle'; g.strokeText('Z', 128, 135); g.fillText('Z', 128, 135); }),
};
