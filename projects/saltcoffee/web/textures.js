// Painted canvas textures for the Salt Coffee sets. Blender loads them from data/tex/<name>.png (exported by blender/export.mjs).
// Brand-neutral: no real logos.
const C = (w, h, draw) => { const c = document.createElement('canvas'); c.width = w; c.height = h; draw(c.getContext('2d'), w, h); return c; };
let seed = 1997; const rnd = () => (seed = (seed * 16807) % 2147483647) / 2147483647;
const INK = '#2b1f1c', RED = '#c62f2f', CREAM = '#f4efe2', GOLD = '#e0a01a', NAVY = '#1c2a55', TEAL = '#2f8f8a';
const FONT = (px, w = 'bold') => `${w} ${px}px "Arial Black", Impact, sans-serif`;
const HAND = (px) => `bold ${px}px "Comic Sans MS", "Arial Rounded MT Bold", Arial, sans-serif`;
const fit = (g, t, px, maxw, f = FONT) => { let s = px; g.font = f(s); while (g.measureText(t).width > maxw && s > 8) { s -= 2; g.font = f(s); } return s; };
const grime = (g, w, h, n = 220, a = 0.05) => { for (let i = 0; i < n; i++) { g.fillStyle = `rgba(60,40,30,${0.01 + rnd() * a})`; g.fillRect(rnd() * w, rnd() * h, 2 + rnd() * 30, 1 + rnd() * 4); } };
const board = (w, h, bg, edge, lines, opt = {}) => C(w, h, (g) => {
  g.fillStyle = bg; g.fillRect(0, 0, w, h); if (!opt.clean) grime(g, w, h);
  if (edge) { g.strokeStyle = edge; g.lineWidth = Math.min(w, h) * 0.06; g.strokeRect(h * 0.05, h * 0.05, w - h * 0.1, h - h * 0.1); }
  g.textAlign = 'center'; g.textBaseline = 'middle';
  const tot = lines.reduce((a, l) => a + l[1] * 1.15, 0); let y = h / 2 - tot / 2;
  for (const [t, px, col] of lines) { fit(g, t, px, w * 0.86); y += px * 0.575; g.fillStyle = col; g.fillText(t, w / 2, y); y += px * 0.575; }
});
// little drawn faces (no emoji fonts in the headless browser)
const laughFace = (g, x, y, r) => {
  g.fillStyle = '#ffd23a'; g.beginPath(); g.arc(x, y, r, 0, 7); g.fill(); g.strokeStyle = INK; g.lineWidth = r * 0.12; g.stroke();
  g.lineWidth = r * 0.14; for (const s of [-1, 1]) { g.beginPath(); g.moveTo(x + s * r * 0.55, y - r * 0.4); g.lineTo(x + s * r * 0.25, y - r * 0.25); g.lineTo(x + s * r * 0.55, y - r * 0.1); g.stroke(); }
  g.fillStyle = INK; g.beginPath(); g.moveTo(x - r * 0.55, y + r * 0.1); g.quadraticCurveTo(x, y + r * 0.95, x + r * 0.55, y + r * 0.1); g.closePath(); g.fill();
  g.fillStyle = '#7ac8ff'; for (const s of [-1, 1]) { g.beginPath(); g.ellipse(x + s * r * 0.85, y - r * 0.05, r * 0.14, r * 0.24, 0, 0, 7); g.fill(); }
};
const heart = (g, x, y, r, col = '#e8506a') => { g.fillStyle = col; g.beginPath(); g.moveTo(x, y + r * 0.9); g.bezierCurveTo(x - r * 1.4, y - r * 0.1, x - r * 0.6, y - r * 1.1, x, y - r * 0.35); g.bezierCurveTo(x + r * 0.6, y - r * 1.1, x + r * 1.4, y - r * 0.1, x, y + r * 0.9); g.fill(); g.strokeStyle = INK; g.lineWidth = r * 0.12; g.stroke(); };
const mugIcon = (g, x, y, r) => { g.fillStyle = '#3f7fc4'; g.fillRect(x - r * 0.6, y - r * 0.6, r * 1.2, r * 1.3); g.strokeStyle = INK; g.lineWidth = r * 0.12; g.strokeRect(x - r * 0.6, y - r * 0.6, r * 1.2, r * 1.3);
  g.beginPath(); g.arc(x + r * 0.75, y + 0.05 * r, r * 0.3, -1.4, 1.4); g.stroke(); g.fillStyle = '#6b3f22'; g.fillRect(x - r * 0.52, y - r * 0.55, r * 1.04, r * 0.2); };
// chat bubble: rounded white card with sender, text lines and reactions
const bubble = (who, lines, react, tint = '#ffffff') => C(720, 540, (g, w, h) => {
  g.fillStyle = tint; g.beginPath(); g.roundRect(10, 10, w - 20, h - 20, 60); g.fill(); g.strokeStyle = INK; g.lineWidth = 14; g.stroke();
  g.fillStyle = TEAL; g.font = FONT(40); g.textAlign = 'left'; g.textBaseline = 'middle'; g.fillText(who, 60, 70);
  g.fillStyle = INK; lines.forEach((t, i) => { fit(g, t, 66, w - 110); g.fillText(t, 55, 160 + i * 84); });
  react(g, w, h);
});
// calendar page: month strip, big label, number
const cal = (big, sub, col) => C(600, 800, (g, w, h) => {
  g.fillStyle = '#fbf8ef'; g.fillRect(0, 0, w, h); grime(g, w, h, 40, 0.03);
  g.fillStyle = RED; g.fillRect(0, 0, w, 150); g.fillStyle = '#fff'; g.textAlign = 'center'; g.textBaseline = 'middle'; fit(g, sub, 90, w * 0.85); g.fillText(sub, w / 2, 80);
  for (let k = 0; k < 6; k++) { g.fillStyle = '#d8d0bc'; g.beginPath(); g.arc(70 + k * 92, 22, 12, 0, 7); g.fill(); }
  g.fillStyle = col; fit(g, big, 330, w * 0.86); g.fillText(big, w / 2, 480);
  g.strokeStyle = 'rgba(43,31,28,0.15)'; g.lineWidth = 4; g.strokeRect(20, 170, w - 40, h - 190);
});
const hoop = (word, cross) => C(512, 512, (g, w, h) => {
  g.clearRect(0, 0, w, h); g.fillStyle = '#f6efe0'; g.beginPath(); g.arc(256, 256, 236, 0, 7); g.fill();
  g.strokeStyle = '#b07a45'; g.lineWidth = 26; g.stroke(); g.strokeStyle = '#8a5a34'; g.lineWidth = 6; g.beginPath(); g.arc(256, 256, 222, 0, 7); g.stroke();
  g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillStyle = '#c0485a'; g.font = HAND(76); g.fillText('HOME', 256, 160);
  g.fillStyle = cross ? '#2f6fb0' : '#c0485a'; g.font = HAND(cross ? 92 : 84); g.fillText(word, 256, 262); g.fillStyle = '#c0485a'; g.font = HAND(76); g.fillText('HOME', 256, 362);
  if (cross) { g.strokeStyle = '#c0485a'; g.lineWidth = 8; g.font = HAND(42); g.fillStyle = '#c0485a'; g.fillText('SWEET', 256, 205); g.beginPath(); g.moveTo(186, 205); g.lineTo(326, 205); g.stroke(); }
  for (let k = 0; k < 10; k++) { const a = k * 0.63; g.fillStyle = ['#e8506a', '#3aa05a', '#f2c230'][k % 3]; g.beginPath(); g.arc(256 + Math.cos(a) * 190, 256 + Math.sin(a) * 190, 12, 0, 7); g.fill(); }
});
export const TEXTURES = {
  // ---------------- kitchen ----------------
  tiles: () => C(512, 512, (g, w, h) => { for (let y = 0; y < 8; y++) for (let x = 0; x < 8; x++) { g.fillStyle = (x + y) % 2 ? '#f3ead6' : '#5fa8a0'; g.fillRect(x * 64, y * 64, 64, 64); }
    g.strokeStyle = 'rgba(60,50,40,0.25)'; g.lineWidth = 2; for (let k = 0; k <= 8; k++) { g.beginPath(); g.moveTo(k * 64, 0); g.lineTo(k * 64, h); g.moveTo(0, k * 64); g.lineTo(w, k * 64); g.stroke(); } grime(g, w, h, 300, 0.04); }),
  kwall: () => C(512, 512, (g, w, h) => { g.fillStyle = '#f6d98a'; g.fillRect(0, 0, w, h); for (let y = 0; y < 8; y++) for (let x = 0; x < 8; x++) if ((x + y) % 2 === 0) { const cx = x * 64 + 32, cy = y * 64 + 32;
      g.fillStyle = 'rgba(200,110,60,0.22)'; g.fillRect(cx - 9, cy - 8, 18, 18); g.strokeStyle = 'rgba(200,110,60,0.22)'; g.lineWidth = 3; g.beginPath(); g.arc(cx + 11, cy + 1, 6, -1.4, 1.4); g.stroke(); }
    g.fillStyle = 'rgba(255,255,255,0.12)'; for (let x = 0; x < w; x += 32) g.fillRect(x, 0, 10, h); }),
  backsplash: () => C(512, 256, (g, w, h) => { g.fillStyle = '#f4f6f4'; g.fillRect(0, 0, w, h); g.strokeStyle = '#b8c4c0'; g.lineWidth = 4;
    for (let r = 0; r < 8; r++) { g.beginPath(); g.moveTo(0, r * 32); g.lineTo(w, r * 32); g.stroke(); for (let c = 0; c < 9; c++) { const x = c * 64 + (r % 2) * 32; g.beginPath(); g.moveTo(x, r * 32); g.lineTo(x, r * 32 + 32); g.stroke(); } } }),
  wood: () => C(512, 512, (g, w, h) => { g.fillStyle = '#a06a3a'; g.fillRect(0, 0, w, h); for (let i = 0; i < 80; i++) { g.strokeStyle = `rgba(60,30,10,${0.08 + rnd() * 0.12})`; g.lineWidth = 1 + rnd() * 3; g.beginPath(); const y = rnd() * h; g.moveTo(0, y); g.bezierCurveTo(w * 0.3, y + rnd() * 20 - 10, w * 0.6, y + rnd() * 20 - 10, w, y + rnd() * 10 - 5); g.stroke(); } }),
  rug_k: () => C(512, 512, (g, w, h) => { g.fillStyle = '#c8504a'; g.fillRect(0, 0, w, h); g.strokeStyle = '#f2c230'; g.lineWidth = 16; g.strokeRect(24, 24, w - 48, h - 48); g.strokeStyle = '#f4efe2'; g.lineWidth = 6; g.strokeRect(54, 54, w - 108, h - 108);
    for (let k = 0; k < 6; k++) { g.fillStyle = k % 2 ? '#f4efe2' : '#2f8f8a'; g.beginPath(); g.moveTo(256, 120 + k * 10); g.lineTo(392 - k * 10, 256); g.lineTo(256, 392 - k * 10); g.lineTo(120 + k * 10, 256); g.closePath(); g.fill(); } }),
  garden: () => C(1024, 768, (g, w, h) => { const gr = g.createLinearGradient(0, 0, 0, h); gr.addColorStop(0, '#7cc8f6'); gr.addColorStop(0.7, '#d8f0fb'); g.fillStyle = gr; g.fillRect(0, 0, w, h);
    g.fillStyle = '#fff6c0'; g.beginPath(); g.arc(780, 150, 70, 0, 7); g.fill();
    for (let k = 0; k < 4; k++) { g.fillStyle = 'rgba(255,255,255,0.9)'; const x = 100 + k * 260, y = 90 + (k % 2) * 60; for (let j = 0; j < 4; j++) { g.beginPath(); g.arc(x + j * 34, y + (j % 2) * 10, 32, 0, 7); g.fill(); } }
    g.fillStyle = '#8fc47a'; g.fillRect(0, 520, w, h); for (let k = 0; k < 7; k++) { const x = 60 + k * 150; g.fillStyle = '#6a4a2a'; g.fillRect(x - 10, 400, 20, 140); g.fillStyle = ['#4f9a4a', '#5fae52', '#3f8a3e'][k % 3]; g.beginPath(); g.arc(x, 380, 70, 0, 7); g.fill(); g.beginPath(); g.arc(x - 40, 420, 50, 0, 7); g.arc(x + 40, 420, 50, 0, 7); g.fill(); }
    g.fillStyle = '#f6f3ec'; for (let x = 0; x < w; x += 46) { g.fillRect(x, 540, 30, 140); g.beginPath(); g.moveTo(x, 540); g.lineTo(x + 15, 515); g.lineTo(x + 30, 540); g.fill(); } g.fillRect(0, 575, w, 16); g.fillRect(0, 640, w, 16);
    for (let k = 0; k < 40; k++) { g.fillStyle = ['#e8506a', '#f2c230', '#f4efe2'][k % 3]; g.beginPath(); g.arc(rnd() * w, 700 + rnd() * 60, 8, 0, 7); g.fill(); } }),
  cal_mon: () => cal('MON', 'MONDAY', RED), cal_d1: () => cal('1', 'DAY', NAVY), cal_d2: () => cal('2', 'DAY', NAVY), cal_d5: () => cal('5', 'DAY', NAVY),
  cal_d30: () => C(600, 800, (g, w, h) => { g.drawImage(cal('30', 'DAY', NAVY), 0, 0); g.strokeStyle = RED; g.lineWidth = 16; g.beginPath(); g.ellipse(300, 480, 230, 190, -0.1, 0, 7); g.stroke(); }),
  lbl_sugar: () => board(512, 256, '#fff3f6', '#e86a8a', [['SUGAR', 150, '#c0485a']], { clean: true }),
  lbl_flour: () => board(256, 256, CREAM, null, [['FLOUR', 70, INK]], { clean: true }),
  lbl_rice: () => board(256, 256, CREAM, null, [['RICE', 80, INK]], { clean: true }),
  lbl_salt: () => board(256, 256, '#e6f2fb', null, [['SALT', 90, '#2f5aa0']], { clean: true }),
  hoop_sweet: () => hoop('SWEET', false), hoop_salty: () => hoop('SALTY', true),
  fridge_art: () => C(400, 512, (g, w, h) => { g.fillStyle = '#fffdf6'; g.fillRect(0, 0, w, h); g.lineWidth = 8; g.strokeStyle = '#3a7ad0';
    g.beginPath(); g.arc(200, 190, 80, 0, 7); g.stroke(); g.fillStyle = '#3a7ad0'; g.fillRect(185, 270, 30, 150); g.beginPath(); g.moveTo(200, 300); g.lineTo(110, 250); g.moveTo(200, 300); g.lineTo(290, 250); g.stroke();
    g.fillStyle = INK; g.beginPath(); g.arc(170, 180, 9, 0, 7); g.arc(230, 180, 9, 0, 7); g.fill(); g.strokeStyle = INK; g.lineWidth = 6; g.beginPath(); g.arc(200, 205, 35, 0.3, 2.8); g.stroke();
    mugIcon(g, 310, 250, 34); g.fillStyle = '#e8506a'; g.font = HAND(46); g.textAlign = 'center'; g.fillText('GRANDPA', 200, 480); }),
  cereal: () => C(256, 384, (g, w, h) => { g.fillStyle = '#f2c230'; g.fillRect(0, 0, w, h); g.fillStyle = RED; g.font = FONT(56); g.textAlign = 'center'; g.fillText('CRUNCH', 128, 80); g.fillText('O\'S', 128, 140);
    g.fillStyle = '#fff'; g.beginPath(); g.arc(128, 270, 80, 0, 7); g.fill(); for (let k = 0; k < 9; k++) { g.strokeStyle = '#e0a01a'; g.lineWidth = 12; g.beginPath(); g.arc(90 + (k % 3) * 38, 235 + Math.floor(k / 3) * 34, 13, 0, 7); g.stroke(); } }),
  news: () => C(384, 512, (g, w, h) => { g.fillStyle = '#ecebe4'; g.fillRect(0, 0, w, h); g.fillStyle = INK; g.font = FONT(48); g.textAlign = 'center'; g.fillText('MORNING', 192, 60); g.fillText('NEWS', 192, 110);
    for (let k = 0; k < 14; k++) { g.fillStyle = 'rgba(40,40,40,0.5)'; g.fillRect(24 + (k % 2) * 180, 150 + Math.floor(k / 2) * 46, 150, 10); g.fillRect(24 + (k % 2) * 180, 170 + Math.floor(k / 2) * 46, 120, 10); } }),
  plate_toast: () => C(256, 256, (g, w, h) => { g.clearRect(0, 0, w, h); g.fillStyle = '#f6f3ec'; g.beginPath(); g.arc(128, 128, 124, 0, 7); g.fill(); g.strokeStyle = '#7ab0d8'; g.lineWidth = 8; g.beginPath(); g.arc(128, 128, 104, 0, 7); g.stroke();
    for (const [x, y, a] of [[100, 110, -0.3], [150, 150, 0.4]]) { g.save(); g.translate(x, y); g.rotate(a); g.fillStyle = '#c98a3a'; g.beginPath(); g.roundRect(-44, -40, 88, 80, 18); g.fill(); g.fillStyle = '#f2d090'; g.beginPath(); g.roundRect(-34, -30, 68, 60, 12); g.fill(); g.restore(); } }),
  chat1: () => bubble('LEO', ['Day 1 of', "Grandpa's salty", 'coffee'], (g, w, h) => { for (let k = 0; k < 3; k++) laughFace(g, 120 + k * 92, 448, 36); g.fillStyle = INK; g.font = FONT(44); g.textAlign = 'left'; g.fillText('x12', 400, 452); }),
  chat2: () => bubble('LEO', ['Day 1 of', 'OUR salty', 'coffee'], (g, w, h) => { mugIcon(g, 120, 448, 38); for (let k = 0; k < 4; k++) heart(g, 230 + k * 80, 448, 30); }, '#fff8e6'),
  chat_react: () => C(256, 256, (g) => { g.clearRect(0, 0, 256, 256); laughFace(g, 128, 128, 118); }),
  heart_t: () => C(256, 256, (g) => { g.clearRect(0, 0, 256, 256); heart(g, 128, 140, 100); }),
  // ---------------- inside the mouth ----------------
  tongue: () => C(1024, 1024, (g, w, h) => { g.fillStyle = '#e8788a'; g.fillRect(0, 0, w, h);
    for (let i = 0; i < 2600; i++) { const x = rnd() * w, y = rnd() * h, r = 3 + rnd() * 7; g.fillStyle = `rgba(${240 + rnd() * 15},${130 + rnd() * 40},${150 + rnd() * 30},0.8)`; g.beginPath(); g.arc(x, y, r, 0, 7); g.fill(); }
    const gr = g.createLinearGradient(0, 0, w, 0); gr.addColorStop(0.4, 'rgba(160,50,70,0)'); gr.addColorStop(0.5, 'rgba(160,50,70,0.35)'); gr.addColorStop(0.6, 'rgba(160,50,70,0)'); g.fillStyle = gr; g.fillRect(0, 0, w, h); }),
  mouthwall: () => C(512, 512, (g, w, h) => { g.fillStyle = '#a83a52'; g.fillRect(0, 0, w, h); for (let i = 0; i < 30; i++) { g.strokeStyle = `rgba(90,20,40,${0.15 + rnd() * 0.2})`; g.lineWidth = 3 + rnd() * 6; g.beginPath(); const y = rnd() * h; g.moveTo(0, y); g.bezierCurveTo(w * 0.3, y + rnd() * 60 - 30, w * 0.6, y + rnd() * 60 - 30, w, y + rnd() * 40 - 20); g.stroke(); } }),
  sign_bitter: () => board(900, 300, '#4a5a2a', '#d8e08a', [['BITTER', 130, '#f4f8d0'], ['SENSORS', 80, '#d8e08a']]),
  sign_sweet: () => board(700, 300, '#f28ab0', '#fff', [['SWEET', 150, '#fff']]),
  choc: () => C(256, 256, (g, w, h) => { g.fillStyle = '#5a3420'; g.fillRect(0, 0, w, h); for (let y = 0; y < 2; y++) for (let x = 0; x < 2; x++) { g.fillStyle = '#6e4228'; g.fillRect(x * 128 + 10, y * 128 + 10, 108, 108); g.fillStyle = '#4a2a18'; g.fillRect(x * 128 + 10, y * 128 + 108, 108, 10); } }),
  // ---------------- the party (the analogy) ----------------
  partywall: () => C(512, 512, (g, w, h) => { g.fillStyle = '#4a3a9a'; g.fillRect(0, 0, w, h); for (let i = 0; i < 60; i++) { const x = rnd() * w, y = rnd() * h, r = 4 + rnd() * 8; g.fillStyle = ['#f2c230', '#e86ab0', '#7ae0ff'][i % 3]; g.beginPath();
      for (let k = 0; k < 10; k++) { const a = k * Math.PI / 5, rr = k % 2 ? r * 0.45 : r; g.lineTo(x + Math.cos(a) * rr, y + Math.sin(a) * rr); } g.fill(); } }),
  speaker: () => C(256, 512, (g, w, h) => { g.fillStyle = '#1c1a22'; g.fillRect(0, 0, w, h); for (const [y, r] of [[120, 90], [330, 110]]) { g.fillStyle = '#2e2b36'; g.beginPath(); g.arc(128, y, r, 0, 7); g.fill(); g.fillStyle = '#121016'; g.beginPath(); g.arc(128, y, r * 0.55, 0, 7); g.fill(); g.strokeStyle = '#5a5668'; g.lineWidth = 6; g.beginPath(); g.arc(128, y, r, 0, 7); g.stroke(); }
    g.fillStyle = '#ff5a3a'; g.font = FONT(30); g.textAlign = 'center'; g.fillText('MEGA-BASS', 128, 480); }),
  volume: () => board(512, 200, '#f2c230', INK, [['VOLUME', 120, INK]], { clean: true }),
  dial: () => C(512, 512, (g, w, h) => { g.clearRect(0, 0, w, h); for (let k = 0; k <= 10; k++) { const a = Math.PI * 0.75 + k * Math.PI * 1.5 / 10; g.strokeStyle = k > 7 ? RED : INK; g.lineWidth = 14; g.beginPath(); g.moveTo(256 + Math.cos(a) * 200, 256 + Math.sin(a) * 200); g.lineTo(256 + Math.cos(a) * 240, 256 + Math.sin(a) * 240); g.stroke(); }
    g.fillStyle = INK; g.font = FONT(60); g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillText('0', 256 + Math.cos(Math.PI * 0.75) * 180 + 20, 256 + Math.sin(Math.PI * 0.75) * 180 - 10); g.fillStyle = RED; g.fillText('11', 256 + Math.cos(Math.PI * 0.25) * 180 - 26, 256 + Math.sin(Math.PI * 0.25) * 180 - 10); }),
  night: () => C(1024, 512, (g, w, h) => { const gr = g.createLinearGradient(0, 0, 0, h); gr.addColorStop(0, '#1c2a6a'); gr.addColorStop(1, '#4a3a9a'); g.fillStyle = gr; g.fillRect(0, 0, w, h);
    for (let k = 0; k < 120; k++) { g.fillStyle = 'rgba(255,255,240,0.9)'; g.fillRect(rnd() * w, rnd() * h * 0.5, 2, 2); }
    for (let k = 0; k < 16; k++) { const x = k * 66, bh = 120 + rnd() * 220; g.fillStyle = '#1a1840'; g.fillRect(x, h - bh, 60, bh); for (let j = 0; j < 20; j++) if (rnd() > 0.5) { g.fillStyle = '#ffd98a'; g.fillRect(x + 8 + (j % 3) * 16, h - bh + 14 + Math.floor(j / 3) * 26, 8, 12); } } }),
  partyfloor: () => C(512, 512, (g, w, h) => { g.fillStyle = '#8a5a3a'; g.fillRect(0, 0, w, h); for (let i = 0; i < 8; i++) { g.fillStyle = `rgba(40,20,10,${0.05 + rnd() * 0.12})`; g.fillRect(0, i * 64, w, 64); g.fillStyle = 'rgba(30,15,5,0.45)'; g.fillRect(0, i * 64, w, 3); g.fillRect(rnd() * w, i * 64, 3, 64); } }),
  banner: () => C(1024, 200, (g, w, h) => { g.clearRect(0, 0, w, h); for (let k = 0; k < 10; k++) { g.fillStyle = ['#e8506a', '#f2c230', '#3aa0d0', '#7ae07a'][k % 4]; g.beginPath(); g.moveTo(k * 102 + 6, 10); g.lineTo(k * 102 + 96, 10); g.lineTo(k * 102 + 51, 190); g.fill(); }
    g.fillStyle = '#fff'; g.font = FONT(72); g.textAlign = 'center'; g.textBaseline = 'middle'; 'PARTY!!!!'.split('').forEach((c, k) => g.fillText(c, k * 102 + 51 + 51, 70)); }),
  // ---------------- shared FX pool textures ----------------
  coin: () => C(128, 128, (g, w, h) => { g.fillStyle = '#d9a32e'; g.fillRect(0, 0, w, h); g.fillStyle = '#b8862a'; g.textAlign = 'center'; g.textBaseline = 'middle'; g.font = FONT(70); g.fillText('$', 64, 68); }),
  bill: () => C(256, 120, (g, w, h) => { g.fillStyle = '#9ec48a'; g.fillRect(0, 0, w, h); g.strokeStyle = '#2f5a2a'; g.lineWidth = 6; g.strokeRect(6, 6, w - 12, h - 12); g.fillStyle = '#2f5a2a'; g.beginPath(); g.ellipse(w / 2, h / 2, 30, 38, 0, 0, 7); g.fill(); g.font = FONT(44); g.textAlign = 'left'; g.fillText('20', 16, 52); g.textAlign = 'right'; g.fillText('20', w - 16, h - 16); }),
  tag: () => C(256, 110, (g, w, h) => { g.fillStyle = '#fff'; g.fillRect(0, 0, w, h); g.fillStyle = INK; g.font = FONT(50); g.textAlign = 'center'; g.fillText('BET', w / 2, 75); }),
};
