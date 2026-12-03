// Painted canvas textures for the Laika sets. Blender loads them from data/tex/<name>.png (exported by blender/export.mjs).
const C = (w, h, draw) => { const c = document.createElement('canvas'); c.width = w; c.height = h; draw(c.getContext('2d'), w, h); return c; };
let seed = 7; const rnd = () => (seed = (seed * 16807) % 2147483647) / 2147483647;
const INK = '#2b1f1c';
// aged board with stencil text: lines = [[text, px, colour]], auto-fit to width
const board = (w, h, bg, edge, lines, opt = {}) => C(w, h, (g) => {
  g.fillStyle = bg; g.fillRect(0, 0, w, h);
  for (let i = 0; i < 260; i++) { g.fillStyle = `rgba(60,40,30,${0.02 + rnd() * 0.05})`; g.fillRect(rnd() * w, rnd() * h, 2 + rnd() * 30, 1 + rnd() * 4); }   // grime
  g.strokeStyle = edge; g.lineWidth = h * 0.06; g.strokeRect(h * 0.05, h * 0.05, w - h * 0.1, h - h * 0.1);
  g.textAlign = 'center'; g.textBaseline = 'middle';
  const tot = lines.reduce((a, l) => a + l[1] * 1.15, 0); let y = h / 2 - tot / 2;
  for (const [t, px, col, font] of lines) { let s = px; g.font = `${font || 'bold'} ${s}px "Arial Black", Impact, sans-serif`;
    while (g.measureText(t).width > w * 0.86 && s > 8) { s -= 2; g.font = `${font || 'bold'} ${s}px "Arial Black", Impact, sans-serif`; }
    y += px * 0.575; g.fillStyle = col; g.fillText(t, w / 2, y); y += px * 0.575; }
  for (let i = 0; i < 40; i++) { g.fillStyle = `rgba(255,255,255,${rnd() * 0.08})`; g.fillRect(rnd() * w, rnd() * h, rnd() * 60, 2); }               // scuffs
  for (const [x, y] of [[0.04, 0.12], [0.96, 0.12], [0.04, 0.88], [0.96, 0.88]]) { g.fillStyle = '#6b6258'; g.beginPath(); g.arc(x * w, y * h, h * 0.03, 0, 7); g.fill(); }
  if (opt.rust) for (let i = 0; i < 18; i++) { g.fillStyle = `rgba(150,70,30,${0.1 + rnd() * 0.2})`; g.beginPath(); g.arc(rnd() * w, h * (rnd() < 0.5 ? 0.92 : 0.08), 4 + rnd() * 18, 0, 7); g.fill(); }
});
export const TEXTURES = {
  nov3: () => C(400, 500, (g, w, h) => { g.fillStyle = '#f4efe2'; g.fillRect(0, 0, w, h); g.fillStyle = '#c63a2f'; g.fillRect(0, 0, w, 120);
    g.fillStyle = '#fff'; g.font = 'bold 70px "Arial Black", Impact, sans-serif'; g.textAlign = 'center'; g.fillText('НОЯБРЬ', w / 2, 90);
    g.fillStyle = '#2b1f1c'; g.font = 'bold 300px "Arial Black", Impact, sans-serif'; g.fillText('3', w / 2, 420); }),
  counter: () => board(1024, 420, '#1c2040', '#ffd84a', [['ORBIT Nº', 110, '#ffd84a'], ['2,570', 200, '#f4f6fa']]),
  chart: () => C(1280, 720, (g, w, h) => { g.fillStyle = '#f4f6fa'; g.fillRect(0, 0, w, h); g.fillStyle = '#1f3a6b'; g.fillRect(0, 0, w, 90);
    g.fillStyle = '#fff'; g.font = 'bold 48px Arial, sans-serif'; g.fillText('SPUTNIK-2 · CABIN TEMPERATURE', 40, 62);
    g.strokeStyle = '#2b1f1c'; g.lineWidth = 4; g.beginPath(); g.moveTo(140, 140); g.lineTo(140, 620); g.lineTo(1200, 620); g.stroke();
    g.font = '28px Arial, sans-serif'; g.fillStyle = '#2b1f1c'; for (let k = 0; k <= 7; k++) { g.fillText(k + ' h', 140 + k * 140 - 14, 660); }
    for (let k = 0; k <= 4; k++) { g.fillText((15 + k * 7) + '°C', 40, 620 - k * 110 + 8); g.strokeStyle = 'rgba(0,0,0,0.12)'; g.lineWidth = 2; g.beginPath(); g.moveTo(140, 620 - k * 110); g.lineTo(1200, 620 - k * 110); g.stroke(); }
    g.strokeStyle = '#d0302a'; g.lineWidth = 10; g.beginPath(); g.moveTo(140, 560); [[280, 540], [420, 470], [560, 360], [700, 220], [840, 150]].forEach(([x, y]) => g.lineTo(x, y)); g.stroke();
    g.fillStyle = '#d0302a'; g.beginPath(); g.arc(840, 150, 16, 0, 7); g.fill();
    g.setLineDash([14, 10]); g.strokeStyle = '#2b1f1c'; g.lineWidth = 4; g.beginPath(); g.moveTo(840, 150); g.lineTo(840, 620); g.stroke(); g.setLineDash([]);
    g.fillStyle = '#d0302a'; g.font = 'bold 64px "Arial Black", Impact, sans-serif'; g.fillText('~5 H', 870, 260);
    g.fillStyle = '#7d8590'; g.font = 'italic 26px Arial'; g.fillText('telemetry, declassified', 900, 700); }),
  banner_wsc: () => board(2048, 300, '#1f3a6b', '#e0b04a', [['WORLD SPACE CONGRESS · HOUSTON 2002', 150, '#f4f6fa']]),
  sign_exit: () => C(256, 128, (g, w, h) => { g.fillStyle = '#1f8a4a'; g.fillRect(0, 0, w, h); g.fillStyle = '#fff'; g.font = 'bold 72px Arial'; g.textAlign = 'center'; g.fillText('EXIT', w / 2, 92); }),
  carpet: () => C(512, 512, (g, w, h) => { g.fillStyle = '#245a66'; g.fillRect(0, 0, w, h); g.fillStyle = '#2f6f7a'; for (let y = 0; y < h; y += 64) for (let x = 0; x < w; x += 64) { g.beginPath(); g.moveTo(x + 32, y + 6); g.lineTo(x + 58, y + 32); g.lineTo(x + 32, y + 58); g.lineTo(x + 6, y + 32); g.fill(); }
    g.fillStyle = '#e0b04a'; for (let y = 0; y < h; y += 64) for (let x = 0; x < w; x += 64) { g.beginPath(); g.arc(x + 32, y + 32, 5, 0, 7); g.fill(); } }),
  asphalt: () => C(1024, 1024, (g, w, h) => { g.fillStyle = '#4a4a4f'; g.fillRect(0, 0, w, h); for (let i = 0; i < 9000; i++) { const v = 50 + rnd() * 60; g.fillStyle = `rgb(${v},${v},${v + 4})`; g.fillRect(rnd() * w, rnd() * h, 2, 2); }
    for (let i = 0; i < 40; i++) { g.fillStyle = `rgba(${90 + rnd() * 30},${90 + rnd() * 30},${95 + rnd() * 30},0.25)`; g.beginPath(); g.ellipse(rnd() * w, rnd() * h, 40 + rnd() * 120, 20 + rnd() * 60, rnd() * 3, 0, 7); g.fill(); }   // sun-bleached patches
    g.fillStyle = '#f4f1e6'; for (let k = 0; k < 5; k++) g.fillRect(100 + k * 200, 80, 14, 420);
    g.fillStyle = '#f2c94a'; for (let k = 0; k < 10; k++) g.fillRect(40 + k * 100, 620, 60, 14);
    for (let i = 0; i < 300; i++) { g.fillStyle = `rgba(30,30,35,${0.3 + rnd() * 0.4})`; g.fillRect(rnd() * w, rnd() * h, 6, 6); }   // dark gravel chips
    for (let i = 0; i < 14; i++) { g.fillStyle = `rgba(20,20,25,${0.25 + rnd() * 0.35})`; g.beginPath(); g.ellipse(rnd() * w, rnd() * h, 25 + rnd() * 70, 12 + rnd() * 35, rnd() * 3, 0, 7); g.fill(); }   // oil stains
    for (let i = 0; i < 60; i++) { g.fillStyle = `rgba(${200 + rnd() * 40},${200 + rnd() * 40},${200 + rnd() * 40},0.7)`; g.beginPath(); g.arc(rnd() * w, rnd() * h, 3 + rnd() * 4, 0, 7); g.fill(); }   // old chewing gum
    g.strokeStyle = 'rgba(15,15,18,0.35)'; g.lineWidth = 22; for (let i = 0; i < 3; i++) { g.beginPath(); const x0 = rnd() * w, y0 = rnd() * h; g.moveTo(x0, y0); g.quadraticCurveTo(x0 + 200, y0 + (rnd() - 0.5) * 200, x0 + 400, y0 + (rnd() - 0.5) * 300); g.stroke(); }   // tyre skid marks
    g.fillStyle = '#3a3a3e'; g.beginPath(); g.arc(820, 860, 60, 0, 7); g.fill(); g.strokeStyle = '#2a2a2e'; g.lineWidth = 6; g.stroke(); for (let k = -3; k <= 3; k++) { g.beginPath(); g.moveTo(770, 860 + k * 14); g.lineTo(870, 860 + k * 14); g.stroke(); }   // manhole
    g.strokeStyle = '#2a2a2e'; g.lineWidth = 3; for (let i = 0; i < 16; i++) { let x = rnd() * w, y = rnd() * h; g.beginPath(); g.moveTo(x, y); for (let j = 0; j < 6; j++) { x += (rnd() - 0.5) * 60; y += (rnd() - 0.5) * 60; g.lineTo(x, y); } g.stroke(); } }),
  sign_free: () => board(1024, 400, '#2f6fb0', '#f4f1e6', [['FREE', 150, '#f4f1e6'], ['PARKING', 120, '#f2c94a']]),
  sign_temp: () => C(512, 900, (g, w, h) => { g.fillStyle = '#2b2a2e'; g.fillRect(0, 0, w, h); g.fillStyle = '#ff5a3a'; g.font = 'bold 190px "Arial Black", Impact, sans-serif'; g.textAlign = 'center'; g.fillText('110°', w / 2, 300);
    g.fillStyle = '#ffd84a'; g.font = 'bold 120px "Arial Black", Impact, sans-serif'; g.fillText('F', w / 2, 450); g.fillStyle = '#ff5a3a'; g.font = 'bold 70px Arial'; g.fillText('JULY 14', w / 2, 600); g.fillText('12:00', w / 2, 700); }),
  sign_icecream: () => board(1024, 300, '#f2a6c4', '#fff', [['ICE CREAM', 140, '#c63a2f']]),
  sign_shop: () => board(2048, 300, '#c63a2f', '#f4f1e6', [['SUPERMARKET', 170, '#f4f1e6']]),
  stencil_sp2: () => board(1024, 260, '#d9dde4', '#c63a2f', [['СПУТНИК-2', 150, '#c63a2f']]),
  earth: () => C(2048, 1024, (g, w, h) => { const gr = g.createLinearGradient(0, 0, 0, h); gr.addColorStop(0, '#2a6fc0'); gr.addColorStop(0.5, '#1f5fb0'); gr.addColorStop(1, '#2a6fc0'); g.fillStyle = gr; g.fillRect(0, 0, w, h);
    const land = [[340, 300, 230, 150, '#5aa04a'], [420, 600, 110, 220, '#6aa84f'], [1000, 280, 180, 120, '#7aa84a'], [1060, 520, 160, 230, '#c9a86a'], [1450, 260, 380, 150, '#5f9a48'], [1600, 640, 120, 80, '#c9a86a'], [1150, 220, 260, 70, '#7ab05a']];
    for (const [x, y, rx, ry, c] of land) { g.fillStyle = c; for (let k = 0; k < 7; k++) { g.beginPath(); g.ellipse(x + (rnd() - 0.5) * rx, y + (rnd() - 0.5) * ry, rx * (0.4 + rnd() * 0.5), ry * (0.4 + rnd() * 0.5), rnd() * 3, 0, 7); g.fill(); } }
    g.fillStyle = '#f4f8ff'; g.fillRect(0, 0, w, 70); g.fillRect(0, h - 80, w, 80);
    g.fillStyle = 'rgba(255,255,255,0.08)'; for (let i = 0; i < 400; i++) g.fillRect(rnd() * w, rnd() * h, 2 + rnd() * 6, 2); }),
  clouds: () => C(2048, 1024, (g, w, h) => { g.clearRect(0, 0, w, h);
    for (let i = 0; i < 140; i++) { const x = rnd() * w, y = 120 + rnd() * (h - 240), n = 3 + Math.floor(rnd() * 5); g.fillStyle = 'rgba(255,255,255,0.85)';
      for (let k = 0; k < n; k++) { g.beginPath(); g.ellipse(x + k * 22, y + (rnd() - 0.5) * 12, 18 + rnd() * 26, 10 + rnd() * 12, 0, 0, 7); g.fill(); } } }),
  space: () => C(1024, 1024, (g, w, h) => { const gr = g.createLinearGradient(0, 0, 0, h); gr.addColorStop(0, '#0a1030'); gr.addColorStop(1, '#1a2458'); g.fillStyle = gr; g.fillRect(0, 0, w, h);
    for (let i = 0; i < 700; i++) { const r = rnd(); g.fillStyle = `rgba(${r < 0.2 ? '255,230,200' : r < 0.4 ? '200,220,255' : '255,255,255'},${0.4 + rnd() * 0.6})`; const s = rnd() < 0.08 ? 3 : rnd() < 0.3 ? 2 : 1; g.fillRect(rnd() * w, rnd() * h, s, s); }
    for (let i = 0; i < 6; i++) { g.fillStyle = 'rgba(140,110,220,0.06)'; g.beginPath(); g.ellipse(rnd() * w, rnd() * h, 200, 80, rnd() * 3, 0, 7); g.fill(); } }),
  quilt: () => C(256, 256, (g, w, h) => { g.fillStyle = '#d9cfa8'; g.fillRect(0, 0, w, h); g.strokeStyle = '#a89a70'; g.lineWidth = 4;
    for (let k = -1; k < 5; k++) { g.beginPath(); g.moveTo(k * 64, 0); g.lineTo(k * 64 + 128, h); g.stroke(); g.beginPath(); g.moveTo(k * 64 + 128, 0); g.lineTo(k * 64, h); g.stroke(); }
    g.fillStyle = '#8a7c58'; for (let y = 0; y < h; y += 64) for (let x = 0; x < w; x += 64) { g.beginPath(); g.arc(x, y, 4, 0, 7); g.fill(); } }),
  dials: () => C(1024, 384, (g, w, h) => { g.fillStyle = '#3c3f46'; g.fillRect(0, 0, w, h);
    const dial = (x, y, r, a, lab) => { g.fillStyle = '#f4efe2'; g.beginPath(); g.arc(x, y, r, 0, 7); g.fill(); g.strokeStyle = '#2b1f1c'; g.lineWidth = 6; g.stroke();
      g.strokeStyle = '#c63a2f'; g.lineWidth = 10; g.beginPath(); g.arc(x, y, r * 0.8, -0.4, 0.3); g.stroke();
      g.strokeStyle = '#2b1f1c'; g.lineWidth = 5; g.beginPath(); g.moveTo(x, y); g.lineTo(x + Math.cos(a) * r * 0.8, y + Math.sin(a) * r * 0.8); g.stroke();
      g.fillStyle = '#f4efe2'; g.font = 'bold 28px sans-serif'; g.textAlign = 'center'; g.fillText(lab, x, y + r + 40); };
    dial(150, 160, 95, -0.2, 'ТЕМП'); dial(400, 160, 95, -2.0, 'O₂'); dial(650, 160, 95, -1.0, 'ДАВЛ');
    g.fillStyle = '#2b1f1c'; g.fillRect(810, 60, 170, 240); for (let k = 0; k < 6; k++) { g.fillStyle = ['#ff4a3a', '#ffd84a', '#5ad06a'][k % 3]; g.beginPath(); g.arc(855 + (k % 2) * 80, 110 + Math.floor(k / 2) * 70, 18, 0, 7); g.fill(); } }),
  floral: () => C(512, 512, (g, w, h) => { g.fillStyle = '#cfe0c4'; g.fillRect(0, 0, w, h); g.fillStyle = '#b8cfae'; for (let x = 0; x < w; x += 64) g.fillRect(x, 0, 22, h);
    for (let y = 0; y < 4; y++) for (let x = 0; x < 4; x++) { const cx = x * 128 + 64 + (y % 2) * 32, cy = y * 128 + 64; for (let k = 0; k < 5; k++) { g.fillStyle = '#e79a8a'; g.beginPath(); g.ellipse(cx + Math.cos(k * 1.256) * 14, cy + Math.sin(k * 1.256) * 14, 11, 8, k * 1.256, 0, 7); g.fill(); }
      g.fillStyle = '#f2c94a'; g.beginPath(); g.arc(cx, cy, 7, 0, 7); g.fill(); g.strokeStyle = '#6f9a5a'; g.lineWidth = 4; g.beginPath(); g.moveTo(cx, cy + 18); g.quadraticCurveTo(cx + 20, cy + 40, cx + 6, cy + 60); g.stroke(); } }),
  planks: () => C(512, 512, (g, w, h) => { for (let x = 0; x < w; x += 64) { g.fillStyle = ['#a8743f', '#9b6a3e', '#b07c44', '#8f5f36'][(x / 64) % 4]; g.fillRect(x, 0, 64, h);
      g.strokeStyle = '#5a3a20'; g.lineWidth = 3; g.strokeRect(x, 0, 64, h); const cut = rnd() * h; g.beginPath(); g.moveTo(x, cut); g.lineTo(x + 64, cut); g.stroke();
      for (let i = 0; i < 6; i++) { g.strokeStyle = 'rgba(80,50,25,0.25)'; g.lineWidth = 1.5; g.beginPath(); const yy = rnd() * h; g.moveTo(x + 6, yy); g.quadraticCurveTo(x + 32, yy + 20, x + 58, yy); g.stroke(); } } }),
  drawing: () => C(512, 400, (g, w, h) => { g.fillStyle = '#fbf8ee'; g.fillRect(0, 0, w, h); g.lineCap = 'round';
    g.strokeStyle = '#2f6fb0'; g.lineWidth = 10; g.beginPath(); g.moveTo(330, 330); g.lineTo(330, 140); g.lineTo(370, 60); g.lineTo(410, 140); g.lineTo(410, 330); g.stroke();   // crayon rocket
    g.strokeStyle = '#f08a2a'; g.beginPath(); g.moveTo(345, 345); g.lineTo(370, 390); g.lineTo(395, 345); g.stroke();
    g.strokeStyle = '#b9773f'; g.lineWidth = 9; g.beginPath(); g.arc(150, 230, 60, 0, 7); g.stroke(); g.beginPath(); g.moveTo(110, 185); g.lineTo(100, 120); g.lineTo(140, 175); g.stroke(); g.beginPath(); g.moveTo(190, 185); g.lineTo(200, 120); g.lineTo(160, 175); g.stroke();
    g.fillStyle = '#2b1f1c'; for (const x of [130, 170]) { g.beginPath(); g.arc(x, 220, 7, 0, 7); g.fill(); } g.strokeStyle = '#c63a2f'; g.lineWidth = 6; g.beginPath(); g.arc(150, 245, 22, 0.2, Math.PI - 0.2); g.stroke();
    g.fillStyle = '#c63a2f'; g.font = 'bold 70px "Comic Sans MS", cursive'; g.fillText('LAIKA', 40, 90); g.fillStyle = '#f2c94a'; g.font = '70px sans-serif'; g.fillText('★', 260, 90); }),
  snowroad: () => C(1024, 1024, (g, w, h) => { g.fillStyle = '#8f8a86'; g.fillRect(0, 0, w, h);
    for (let y = 0; y < h; y += 40) for (let x = (y / 40 % 2) * 22; x < w; x += 44) { const v = 120 + rnd() * 40; g.fillStyle = `rgb(${v},${v - 6},${v - 10})`; g.beginPath(); g.ellipse(x + 20, y + 20, 19, 17, 0, 0, 7); g.fill(); }
    for (let i = 0; i < 90; i++) { g.fillStyle = `rgba(245,248,255,${0.5 + rnd() * 0.5})`; g.beginPath(); g.ellipse(rnd() * w, rnd() * h, 20 + rnd() * 110, 10 + rnd() * 50, rnd() * 3, 0, 7); g.fill(); }
    g.strokeStyle = 'rgba(90,85,80,0.35)'; g.lineWidth = 14; for (const y of [380, 430, 600, 650]) { g.beginPath(); g.moveTo(0, y); g.lineTo(w, y + (rnd() - 0.5) * 10); g.stroke(); } }),
  snow: () => C(1024, 1024, (g, w, h) => { g.fillStyle = '#eef3fb'; g.fillRect(0, 0, w, h);
    for (let i = 0; i < 60; i++) { g.fillStyle = `rgba(185,202,228,${0.15 + rnd() * 0.25})`; g.beginPath(); g.ellipse(rnd() * w, rnd() * h, 30 + rnd() * 120, 8 + rnd() * 30, rnd() * 0.4, 0, 7); g.fill(); }   // blue drift shadows
    for (let i = 0; i < 1800; i++) { g.fillStyle = rnd() < 0.5 ? 'rgba(200,214,235,0.6)' : 'rgba(255,255,255,0.95)'; g.fillRect(rnd() * w, rnd() * h, 3, 3); }
    for (let i = 0; i < 260; i++) { g.fillStyle = `rgba(${110 + rnd() * 40},${90 + rnd() * 30},70,${0.35 + rnd() * 0.4})`; g.beginPath(); g.arc(rnd() * w, rnd() * h, 1.5 + rnd() * 2.5, 0, 7); g.fill(); }   // sand / grit
    const boot = (x, y, a) => { g.save(); g.translate(x, y); g.rotate(a); g.fillStyle = 'rgba(150,170,200,0.55)'; g.beginPath(); g.ellipse(0, 0, 13, 30, 0, 0, 7); g.fill(); g.beginPath(); g.ellipse(0, 40, 11, 13, 0, 0, 7); g.fill();
      g.strokeStyle = 'rgba(120,140,175,0.5)'; g.lineWidth = 2; for (let k = -2; k <= 2; k++) { g.beginPath(); g.moveTo(-10, k * 9); g.lineTo(10, k * 9); g.stroke(); } g.restore(); };
    for (let t = 0; t < 5; t++) { let x = rnd() * w, y = -60; const dx = (rnd() - 0.5) * 0.6; for (let k = 0; y < h + 60; k++) { boot(x + (k % 2 ? 22 : -22), y, dx); x += dx * 90; y += 95; } }   // boot trails
    const paw = (x, y) => { g.fillStyle = 'rgba(140,160,195,0.6)'; g.beginPath(); g.ellipse(x, y, 7, 6, 0, 0, 7); g.fill(); for (const [px, py] of [[-7, -9], [-2, -12], [3, -12], [8, -9]]) { g.beginPath(); g.arc(x + px, y + py, 2.6, 0, 7); g.fill(); } };
    for (let t = 0; t < 3; t++) { let x = rnd() * w, y = rnd() * h; const a = rnd() * 6.28; for (let k = 0; k < 14; k++) { paw(x + Math.cos(a + 1.57) * (k % 2 ? 9 : -9), y); x += Math.cos(a) * 34; y += Math.sin(a) * 34; } }   // a dog's paw trail
    for (let i = 0; i < 10; i++) { g.fillStyle = `rgba(150,140,120,${0.15 + rnd() * 0.2})`; g.beginPath(); g.ellipse(rnd() * w, rnd() < 0.5 ? h * 0.04 : h * 0.96, 60 + rnd() * 160, 14 + rnd() * 20, 0, 0, 7); g.fill(); }   // grey slush at the edges
    for (let i = 0; i < 14; i++) { g.fillStyle = ['#f1ecdf', '#c63a2f', '#c98a3e', '#5a5652'][i % 4]; g.save(); g.translate(rnd() * w, rnd() * h); g.rotate(rnd() * 6); g.fillRect(-6, -2, 12 + rnd() * 10, 4); g.restore(); } }),   // butts, wrappers, twigs
  stucco: () => C(512, 512, (g, w, h) => { g.fillStyle = '#ffffff'; g.fillRect(0, 0, w, h); for (let i = 0; i < 1500; i++) { g.fillStyle = `rgba(0,0,0,${rnd() * 0.05})`; g.fillRect(rnd() * w, rnd() * h, 3, 3); }
    g.strokeStyle = 'rgba(0,0,0,0.08)'; g.lineWidth = 3; for (let y = 0; y < h; y += 64) { g.beginPath(); g.moveTo(0, y); g.lineTo(w, y); g.stroke(); } }),
  sign_bread: () => board(1024, 300, '#2f5a3a', '#e0b04a', [['ХЛЕБ · BREAD', 140, '#f6e7b8']]),
  sign_news: () => board(1024, 260, '#c63a2f', '#f0c75a', [['ГАЗЕТЫ · NEWSPAPERS', 110, '#fff6dc']]),
  poster_strays: () => board(640, 900, '#f2e6c4', '#c63a2f', [['WANTED:', 90, '#c63a2f'], ['ONE DOG.', 100, '#2b1f1c'], ['MUST BE', 70, '#2b1f1c'], ['SMALL,', 70, '#2b1f1c'], ['CALM,', 70, '#2b1f1c'], ['FREE.', 90, '#c63a2f'], ['— SPACE DEPT.', 46, '#2b1f1c']]),
  corrugated: () => C(512, 512, (g, w, h) => { for (let x = 0; x < w; x += 16) { const gr = g.createLinearGradient(x, 0, x + 16, 0); gr.addColorStop(0, '#7f8f8a'); gr.addColorStop(0.5, '#a9b7b0'); gr.addColorStop(1, '#6f7d78'); g.fillStyle = gr; g.fillRect(x, 0, 16, h); }
    for (let i = 0; i < 40; i++) { g.fillStyle = `rgba(150,80,40,${0.1 + rnd() * 0.2})`; g.fillRect(rnd() * w, rnd() * h, 4 + rnd() * 20, 20 + rnd() * 120); }
    g.fillStyle = '#5a5f5c'; for (let y = 0; y < h; y += 128) for (let x = 8; x < w; x += 32) { g.beginPath(); g.arc(x, y + 6, 3, 0, 7); g.fill(); } }),
  blueprint: () => C(1024, 720, (g, w, h) => { g.fillStyle = '#1f4f9a'; g.fillRect(0, 0, w, h); g.strokeStyle = 'rgba(255,255,255,0.15)'; g.lineWidth = 1;
    for (let x = 0; x < w; x += 32) { g.beginPath(); g.moveTo(x, 0); g.lineTo(x, h); g.stroke(); } for (let y = 0; y < h; y += 32) { g.beginPath(); g.moveTo(0, y); g.lineTo(w, y); g.stroke(); }
    g.strokeStyle = '#eaf2ff'; g.lineWidth = 5; g.beginPath(); g.moveTo(260, 620); g.lineTo(260, 300); g.lineTo(330, 140); g.lineTo(400, 300); g.lineTo(400, 620); g.closePath(); g.stroke();   // capsule
    g.beginPath(); g.arc(330, 450, 50, 0, 7); g.stroke(); g.font = 'bold 26px sans-serif'; g.fillStyle = '#eaf2ff'; g.fillText('DOG', 300, 458);
    g.lineWidth = 8; for (const y of [560, 420, 280]) { g.beginPath(); g.moveTo(520, y); g.lineTo(520, y - 110); g.stroke(); g.beginPath(); g.moveTo(500, y - 85); g.lineTo(520, y - 115); g.lineTo(540, y - 85); g.stroke(); }  // UP arrows
    g.font = 'bold 44px "Arial Black", Impact, sans-serif'; g.fillText('UP', 560, 330);
    g.setLineDash([16, 12]); g.lineWidth = 6; g.strokeRect(650, 380, 320, 220); g.setLineDash([]);
    g.font = 'bold 40px "Arial Black", Impact, sans-serif'; g.fillText('WAY BACK:', 680, 470); g.font = 'bold 90px "Arial Black", Impact, sans-serif'; g.fillStyle = '#ffd84a'; g.fillText('???', 720, 575);
    g.fillStyle = '#eaf2ff'; g.font = 'bold 34px sans-serif'; g.fillText('ОБЪЕКТ ПС-2 · SHEET 1 OF 1', 40, 60); g.strokeStyle = '#eaf2ff'; g.lineWidth = 3; g.strokeRect(20, 20, w - 40, h - 40); }),
  plaid: () => C(256, 256, (g, w, h) => { g.fillStyle = '#b7322e'; g.fillRect(0, 0, w, h); g.fillStyle = 'rgba(30,40,80,0.55)'; for (let k = 0; k < 4; k++) { g.fillRect(k * 64 + 10, 0, 22, h); g.fillRect(0, k * 64 + 10, w, 22); }
    g.fillStyle = 'rgba(240,200,80,0.6)'; for (let k = 0; k < 4; k++) { g.fillRect(k * 64 + 44, 0, 5, h); g.fillRect(0, k * 64 + 44, w, 5); } }),
  drum: () => C(512, 256, (g, w, h) => { g.fillStyle = '#d9dde2'; g.fillRect(0, 0, w, h); g.fillStyle = '#7d8590'; for (let y = 18; y < h; y += 24) for (let x = 10 + (y % 48 ? 12 : 0); x < w; x += 24) { g.beginPath(); g.arc(x, y, 5, 0, 7); g.fill(); }
 }),
  laundry: () => board(640, 300, '#f4efe2', '#2b1f1c', [['TYPE:', 90, '#2b1f1c'], ['LAUNDRY', 110, '#c63a2f']]),
  banner_plan: () => board(2048, 300, '#c63a2f', '#f2c94a', [['5-YEAR PLAN  →  4 WEEKS!', 150, '#f6e7b8']]),
  poster_nodogs: () => board(600, 800, '#f4efe2', '#c63a2f', [['ВНИМАНИЕ!', 84, '#c63a2f'], ['NO DOGS', 96, INK], ['IN THE', 70, INK], ['WORKSHOP', 76, INK]], { rust: true }),
  poster_faster: () => board(600, 800, '#e8b83a', INK, [['WORK', 120, INK], ['FASTER,', 104, '#c63a2f'], ['COMRADE!', 90, INK]]),
  sign_deadline: () => board(1024, 360, '#f2c94a', '#2b1f1c', [['DEADLINE:', 110, '#2b1f1c'], ['YESTERDAY', 120, '#c63a2f']], { rust: true }),
  chalk: () => C(1024, 600, (g, w, h) => { g.fillStyle = '#2f4a3a'; g.fillRect(0, 0, w, h); g.strokeStyle = '#8a5a34'; g.lineWidth = 24; g.strokeRect(0, 0, w, h);
    g.fillStyle = 'rgba(240,240,230,0.9)'; g.font = '44px "Comic Sans MS", cursive'; g.fillText('4 weeks = 28 days', 60, 110); g.fillText('28 days - sleep = 28 days', 60, 190);
    g.fillText('rocket ✓   dog ✓   return ?', 60, 290); g.font = '90px "Comic Sans MS", cursive'; g.fillStyle = 'rgba(255,220,120,0.95)'; g.fillText('∫ panic dt', 420, 470);
    for (let i = 0; i < 80; i++) { g.fillStyle = `rgba(255,255,255,${rnd() * 0.06})`; g.fillRect(rnd() * w, rnd() * h, rnd() * 80, 3); } }),
  damask: () => C(512, 512, (g, w, h) => { g.fillStyle = '#9e2b2b'; g.fillRect(0, 0, w, h);
    for (let y = 0; y < 4; y++) for (let x = 0; x < 4; x++) { const cx = x * 128 + (y % 2) * 64 + 32, cy = y * 128 + 64; g.fillStyle = '#b8403a';
      g.beginPath(); g.ellipse(cx, cy, 22, 40, 0, 0, 7); g.fill(); for (const s of [-1, 1]) { g.beginPath(); g.ellipse(cx + s * 26, cy + 10, 14, 24, s * 0.6, 0, 7); g.fill(); }
      g.fillStyle = '#d8a548'; g.beginPath(); g.arc(cx, cy - 46, 6, 0, 7); g.fill(); }
    for (let i = 0; i < 600; i++) { g.fillStyle = `rgba(60,10,10,${rnd() * 0.08})`; g.fillRect(rnd() * w, rnd() * h, 3, 3); } }),
  parquet: () => C(512, 512, (g, w, h) => { const cols = ['#8a5a34', '#9b6a3e', '#7b4e2c', '#a8743f'];
    for (let y = 0; y < 8; y++) for (let x = 0; x < 8; x++) { const vert = (x + y) % 2; g.fillStyle = cols[(x * 3 + y * 5) % 4];
      g.fillRect(x * 64, y * 64, 64, 64); g.strokeStyle = '#4e3018'; g.lineWidth = 2;
      for (let k = 0; k < 4; k++) { g.beginPath(); if (vert) { g.moveTo(x * 64 + k * 16, y * 64); g.lineTo(x * 64 + k * 16, y * 64 + 64); } else { g.moveTo(x * 64, y * 64 + k * 16); g.lineTo(x * 64 + 64, y * 64 + k * 16); } g.stroke(); }
      g.strokeRect(x * 64, y * 64, 64, 64); }
    for (let i = 0; i < 300; i++) { g.fillStyle = `rgba(255,230,190,${rnd() * 0.08})`; g.fillRect(rnd() * w, rnd() * h, rnd() * 30, 1); } }),
  rug: () => C(1024, 640, (g, w, h) => { g.fillStyle = '#8f1f2a'; g.fillRect(0, 0, w, h); g.strokeStyle = '#e0b04a'; g.lineWidth = 18; g.strokeRect(30, 30, w - 60, h - 60);
    g.strokeStyle = '#1f3a6b'; g.lineWidth = 30; g.strokeRect(70, 70, w - 140, h - 140);
    g.fillStyle = '#e0b04a'; g.beginPath(); g.ellipse(w / 2, h / 2, 200, 130, 0, 0, 7); g.fill(); g.fillStyle = '#1f3a6b'; g.beginPath(); g.ellipse(w / 2, h / 2, 150, 90, 0, 0, 7); g.fill();
    g.fillStyle = '#e0b04a'; g.font = 'bold 120px sans-serif'; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillText('★', w / 2, h / 2 + 6);
    for (let i = 0; i < 40; i++) { g.fillStyle = '#e0b04a'; g.fillRect(110 + i * 20.5, 100, 8, 8); g.fillRect(110 + i * 20.5, h - 108, 8, 8); } }),
  calendar: () => C(512, 640, (g, w, h) => { g.fillStyle = '#f4efe2'; g.fillRect(0, 0, w, h); g.fillStyle = '#c63a2f'; g.fillRect(0, 0, w, 130);
    g.fillStyle = '#fff'; g.font = 'bold 84px "Arial Black", Impact, sans-serif'; g.textAlign = 'center'; g.fillText('НОЯБРЬ', w / 2, 98);
    g.fillStyle = '#2b1f1c'; g.font = 'bold 34px sans-serif'; for (let d = 1; d <= 30; d++) { const c = (d + 3) % 7, r = Math.floor((d + 3) / 7); g.fillText(String(d), 50 + c * 69, 200 + r * 82); }
    g.strokeStyle = '#c63a2f'; g.lineWidth = 10; g.beginPath(); g.ellipse(50 + 3 * 69, 188 + 1 * 82, 46, 38, 0.2, 0, 7); g.stroke();
    g.fillStyle = '#c63a2f'; g.font = 'bold 54px "Arial Black", Impact, sans-serif'; g.fillText('★ 40 ★', w / 2, 600); }),
  skyline: () => C(1024, 512, (g, w, h) => { const gr = g.createLinearGradient(0, 0, 0, h); gr.addColorStop(0, '#2a3f7a'); gr.addColorStop(0.7, '#6f7fb8'); gr.addColorStop(1, '#c9a0a8');
    g.fillStyle = gr; g.fillRect(0, 0, w, h); g.fillStyle = '#e8ecf6'; for (let i = 0; i < 300; i++) g.fillRect(rnd() * w, rnd() * h * 0.8, 2, 2);  // snow
    g.fillStyle = '#3a2a3a'; g.fillRect(0, h * 0.78, w, h);
    for (const [x, tw, th] of [[120, 70, 260], [380, 90, 330], [640, 70, 280], [880, 80, 240]]) { g.fillStyle = '#4a2f36'; g.fillRect(x - tw / 2, h - th, tw, th);
      g.beginPath(); g.moveTo(x - tw / 2 - 8, h - th); g.lineTo(x, h - th - 120); g.lineTo(x + tw / 2 + 8, h - th); g.fill();
      g.fillStyle = '#ff4a3a'; g.font = 'bold 50px sans-serif'; g.textAlign = 'center'; g.fillText('★', x, h - th - 120);
      g.fillStyle = '#ffd98a'; for (let k = 0; k < 4; k++) g.fillRect(x - 10, h - th + 40 + k * 50, 20, 26); }
    g.fillStyle = '#f2eef8'; g.fillRect(0, h * 0.95, w, h); }),
  worldmap: () => C(1024, 640, (g, w, h) => { g.fillStyle = '#e9dfc4'; g.fillRect(0, 0, w, h); g.fillStyle = '#9cc0c9'; g.fillRect(30, 30, w - 60, h - 60);
    g.fillStyle = '#d9c48a'; for (const [x, y, rx, ry] of [[250, 230, 120, 90], [300, 430, 60, 110], [560, 220, 90, 80], [600, 380, 70, 100], [780, 220, 170, 90], [860, 470, 60, 40]]) { g.beginPath(); g.ellipse(x, y, rx, ry, 0.3, 0, 7); g.fill(); }
    g.fillStyle = '#c63a2f'; g.beginPath(); g.ellipse(760, 200, 190, 80, 0.05, 0, 7); g.fill();
    g.strokeStyle = '#7a6a4a'; g.lineWidth = 2; for (let k = 1; k < 8; k++) { g.beginPath(); g.moveTo(30 + k * (w - 60) / 8, 30); g.lineTo(30 + k * (w - 60) / 8, h - 30); g.stroke(); }
    g.strokeStyle = '#5a4022'; g.lineWidth = 16; g.strokeRect(8, 8, w - 16, h - 16); }),
  rockettoy: () => C(256, 256, (g, w, h) => { g.fillStyle = '#e9e6dc'; g.fillRect(0, 0, w, h); g.fillStyle = '#c63a2f'; g.fillRect(0, 100, w, 40); }),
  sky: () => C(256, 1024, (g, w, h) => { const gr = g.createLinearGradient(0, 0, 0, h);
    gr.addColorStop(0, '#132a6b'); gr.addColorStop(0.45, '#2f55b0'); gr.addColorStop(0.72, '#6d7fd0'); gr.addColorStop(0.86, '#d98a8a'); gr.addColorStop(0.95, '#ffb27a'); gr.addColorStop(1, '#ffd49a');
    g.fillStyle = gr; g.fillRect(0, 0, w, h);
    for (let i = 0; i < 220; i++) { const y = rnd() * h * 0.6, a = 1 - y / (h * 0.6); g.fillStyle = `rgba(255,255,255,${0.35 + 0.65 * a * rnd()})`; g.fillRect(rnd() * w, y, rnd() < 0.15 ? 2 : 1, rnd() < 0.15 ? 2 : 1); } }),
  concrete: () => C(1024, 1024, (g, w, h) => {
    g.fillStyle = '#a7a298'; g.fillRect(0, 0, w, h);
    for (let i = 0; i < 4000; i++) { const v = 140 + rnd() * 50; g.fillStyle = `rgba(${v},${v - 4},${v - 12},0.25)`; g.fillRect(rnd() * w, rnd() * h, 2 + rnd() * 6, 2 + rnd() * 6); }
    for (let i = 0; i < 30; i++) { g.fillStyle = `rgba(70,60,50,${0.05 + rnd() * 0.12})`; g.beginPath(); g.ellipse(rnd() * w, rnd() * h, 20 + rnd() * 90, 10 + rnd() * 50, rnd() * 3, 0, 7); g.fill(); }  // oil stains
    g.strokeStyle = '#6e685f'; g.lineWidth = 6; for (let k = 0; k <= 4; k++) { g.beginPath(); g.moveTo(k * w / 4, 0); g.lineTo(k * w / 4, h); g.stroke(); g.beginPath(); g.moveTo(0, k * h / 4); g.lineTo(w, k * h / 4); g.stroke(); }
    g.strokeStyle = '#5a544c'; g.lineWidth = 2; for (let i = 0; i < 14; i++) { let x = rnd() * w, y = rnd() * h; g.beginPath(); g.moveTo(x, y); for (let j = 0; j < 6; j++) { x += (rnd() - 0.5) * 50; y += (rnd() - 0.3) * 40; g.lineTo(x, y); } g.stroke(); }  // cracks
    g.fillStyle = 'rgba(230,200,60,0.85)'; for (let k = 0; k < 8; k++) g.fillRect(k * 128 + 10, h * 0.5 - 12, 70, 24);                          // painted safety dashes
  }),
  steppe: () => C(1024, 1024, (g, w, h) => {
    g.fillStyle = '#b39a62'; g.fillRect(0, 0, w, h);
    for (let i = 0; i < 2600; i++) { const x = rnd() * w, y = rnd() * h, l = 6 + rnd() * 16, a = -1.2 - rnd() * 0.7; g.strokeStyle = ['#8f7a45', '#c9b27a', '#7d8a4a', '#a58b52'][i % 4]; g.lineWidth = 2;
      g.beginPath(); g.moveTo(x, y); g.lineTo(x + Math.cos(a) * l, y + Math.sin(a) * l); g.stroke(); }
    for (let i = 0; i < 60; i++) { g.fillStyle = `rgba(110,90,60,${0.15 + rnd() * 0.2})`; g.beginPath(); g.ellipse(rnd() * w, rnd() * h, 4 + rnd() * 10, 2 + rnd() * 5, 0, 0, 7); g.fill(); }  // pebbles
  }),
  horizon: () => C(64, 512, (g, w, h) => { const gr = g.createLinearGradient(0, 0, 0, h);
    gr.addColorStop(0, 'rgba(255,150,80,0)'); gr.addColorStop(0.55, 'rgba(255,160,90,0.55)'); gr.addColorStop(0.85, 'rgba(255,205,130,0.95)'); gr.addColorStop(1, 'rgba(255,220,150,1)');
    g.fillStyle = gr; g.fillRect(0, 0, w, h); }),
  rocket: () => C(1024, 1024, (g, w, h) => {
    g.fillStyle = '#ece8dc'; g.fillRect(0, 0, w, h);
    g.strokeStyle = '#a9a396'; g.lineWidth = 3; for (let k = 0; k < 16; k++) { g.beginPath(); g.moveTo(k * w / 16, 0); g.lineTo(k * w / 16, h); g.stroke(); }
    for (let k = 0; k < 10; k++) { g.beginPath(); g.moveTo(0, k * h / 10); g.lineTo(w, k * h / 10); g.stroke(); }
    for (let i = 0; i < 900; i++) { g.fillStyle = '#8f897c'; g.fillRect(rnd() * w, rnd() * h, 2, 2); }                                              // rivets
    g.fillStyle = '#c63a2f'; g.fillRect(0, h * 0.18, w, h * 0.035); g.fillRect(0, h * 0.78, w, h * 0.035);
    g.fillStyle = '#3c3f46'; g.fillRect(0, h * 0.4, w, h * 0.06);
    g.save(); g.translate(w * 0.25, h * 0.6); g.rotate(-Math.PI / 2); g.fillStyle = '#c63a2f'; g.font = 'bold 120px "Arial Black", Impact, sans-serif'; g.textAlign = 'center'; g.fillText('СССР', 0, 40); g.restore();
    for (let i = 0; i < 40; i++) { g.fillStyle = `rgba(90,80,70,${rnd() * 0.12})`; g.fillRect(rnd() * w, rnd() * h, 3 + rnd() * 8, 20 + rnd() * 80); }        // streaks
  }),
  sign_smoke: () => board(1024, 360, '#e8d9a0', '#c63a2f', [['НЕ КУРИТЬ!', 120, '#c63a2f'], ['NO SMOKING. ESPECIALLY TODAY.', 70, INK]], { rust: true }),
  sign_days: () => board(1024, 400, '#2f5a3a', '#e8d9a0', [['DAYS SINCE LAST', 70, '#e8d9a0'], ['EXPLOSION:', 70, '#e8d9a0'], ['0', 150, '#ffcf4a']], { rust: true }),
  sign_pad: () => board(1024, 300, '#3a4a6a', '#e8e2d0', [['PAD 1 · TYURATAM', 110, '#f3efe4']]),
  poster40: () => board(768, 1024, '#c63a2f', '#f0c75a', [['★', 220, '#f0c75a'], ['40', 260, '#f8f1dc'], ['YEARS OF', 90, '#f8f1dc'], ['REVOLUTION', 90, '#f8f1dc'], ['1917 – 1957', 80, '#f0c75a']]),
};

// front pages: masthead, giant headline, a smiling-dog cartoon, columns
const front = (head) => C(640, 860, (g, w, h) => { g.fillStyle = '#f3eedf'; g.fillRect(0, 0, w, h);
  g.fillStyle = '#c63a2f'; g.font = 'bold 110px "Times New Roman", serif'; g.textAlign = 'center'; g.fillText('ПРАВДА', w / 2, 110);
  g.fillStyle = '#2b1f1c'; g.fillRect(30, 130, w - 60, 6); g.font = 'bold 22px serif'; g.fillText('No. 307 · 4 NOVEMBER 1957 · 20 KOPECKS', w / 2, 168);
  let s = 96; g.font = `900 ${s}px "Arial Black", Impact, sans-serif`; const words = head.split(' '); const lines = []; let cur = '';
  for (const wd of words) { const t = cur ? cur + ' ' + wd : wd; g.font = `900 ${s}px "Arial Black", Impact, sans-serif`; if (g.measureText(t).width > w - 70 && cur) { lines.push(cur); cur = wd; } else cur = t; } lines.push(cur);
  lines.forEach((l, i) => g.fillText(l, w / 2, 270 + i * 100));
  const y0 = 270 + lines.length * 100 - 30; g.fillStyle = '#e6dcc4'; g.fillRect(60, y0, 260, 230); g.strokeStyle = '#2b1f1c'; g.lineWidth = 4; g.strokeRect(60, y0, 260, 230);
  g.fillStyle = '#fff'; g.beginPath(); g.arc(190, y0 + 110, 70, 0, 7); g.fill(); g.stroke();             // smiling dog cartoon
  g.fillStyle = '#b9773f'; g.beginPath(); g.arc(160, y0 + 95, 26, 0, 7); g.fill(); g.fillStyle = '#2b1f1c'; for (const x of [165, 215]) { g.beginPath(); g.ellipse(x, y0 + 100, 6, 9, 0, 0, 7); g.fill(); }
  g.lineWidth = 6; g.beginPath(); g.arc(190, y0 + 125, 30, 0.2, Math.PI - 0.2); g.stroke(); for (const s2 of [-1, 1]) { g.beginPath(); g.moveTo(190 + s2 * 40, y0 + 50); g.lineTo(190 + s2 * 66, y0 + 4); g.lineTo(190 + s2 * 72, y0 + 62); g.fill(); }
  g.fillStyle = '#8a8478'; for (let c = 0; c < 2; c++) for (let i = 0; i < 26; i++) g.fillRect(c ? 350 : 60, y0 + (c ? 0 : 250) + i * 14, c ? 230 : 260, 6);
});
TEXTURES.paper_great = () => front('LAIKA: DOING GREAT!');
TEXTURES.paper_calm = () => front('LAIKA IS CALM!');
TEXTURES.paper_eating = () => front('LAIKA IS EATING!');
