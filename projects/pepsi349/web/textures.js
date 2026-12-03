// Painted canvas textures for the Pepsi 349 sets. Blender loads them from data/tex/<name>.png (exported by blender/export.mjs).
// Brand-neutral: the soda company is "blue cap", the rival is "red cap". No real logos.
const C = (w, h, draw) => { const c = document.createElement('canvas'); c.width = w; c.height = h; draw(c.getContext('2d'), w, h); return c; };
let seed = 349; const rnd = () => (seed = (seed * 16807) % 2147483647) / 2147483647;
const INK = '#2b1f1c', BLUE = '#1f4fa8', RED = '#d0302a', CREAM = '#f4efe2';
const FONT = (px, w = 'bold') => `${w} ${px}px "Arial Black", Impact, sans-serif`;
const fit = (g, t, px, maxw, w) => { let s = px; g.font = FONT(s, w); while (g.measureText(t).width > maxw && s > 8) { s -= 2; g.font = FONT(s, w); } return s; };
const grime = (g, w, h, n = 220, a = 0.05) => { for (let i = 0; i < n; i++) { g.fillStyle = `rgba(60,40,30,${0.01 + rnd() * a})`; g.fillRect(rnd() * w, rnd() * h, 2 + rnd() * 30, 1 + rnd() * 4); } };
// painted board with lines = [[text, px, colour, weight?]]
const board = (w, h, bg, edge, lines, opt = {}) => C(w, h, (g) => {
  g.fillStyle = bg; g.fillRect(0, 0, w, h); if (!opt.clean) grime(g, w, h);
  if (edge) { g.strokeStyle = edge; g.lineWidth = Math.min(w, h) * 0.06; g.strokeRect(h * 0.05, h * 0.05, w - h * 0.1, h - h * 0.1); }
  g.textAlign = 'center'; g.textBaseline = 'middle';
  const tot = lines.reduce((a, l) => a + l[1] * 1.15, 0); let y = h / 2 - tot / 2;
  for (const [t, px, col, wt] of lines) { fit(g, t, px, w * 0.86, wt); y += px * 0.575; g.fillStyle = col; g.fillText(t, w / 2, y); y += px * 0.575; }
});
// bottle-cap face: crimped silver ring + coloured centre + number
const capFace = (num, centre = BLUE, txt = '#ffffff') => C(256, 256, (g, w, h) => {
  g.fillStyle = '#9aa0aa'; g.fillRect(0, 0, w, h);
  g.fillStyle = '#c9ccd2'; g.beginPath(); for (let i = 0; i < 42; i++) { const a = i / 42 * Math.PI * 2, r = i % 2 ? 118 : 128; g.lineTo(128 + Math.cos(a) * r, 128 + Math.sin(a) * r); } g.fill();
  g.fillStyle = '#e6e8ec'; g.beginPath(); g.arc(128, 128, 104, 0, 7); g.fill();
  g.fillStyle = centre; g.beginPath(); g.arc(128, 128, 92, 0, 7); g.fill();
  if (num) { g.fillStyle = txt; g.textAlign = 'center'; g.textBaseline = 'middle'; fit(g, num, 92, 160); g.fillText(num, 128, 132); }
  g.fillStyle = 'rgba(255,255,255,0.25)'; g.beginPath(); g.ellipse(96, 86, 40, 18, -0.6, 0, 7); g.fill();
});
const digit = (d) => C(256, 384, (g, w, h) => {
  g.fillStyle = '#16181f'; g.fillRect(0, 0, w, h); g.fillStyle = '#23262f'; g.fillRect(12, 12, w - 24, h / 2 - 16); g.fillRect(12, h / 2 + 4, w - 24, h / 2 - 16);
  g.fillStyle = '#ffd84a'; g.font = FONT(300); g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillText(String(d), w / 2, h / 2 + 12);
  g.fillStyle = '#0c0d12'; g.fillRect(0, h / 2 - 4, w, 8);
});
const calPage = (top, big, small, col = RED) => C(400, 500, (g, w, h) => {
  g.fillStyle = CREAM; g.fillRect(0, 0, w, h); g.fillStyle = col; g.fillRect(0, 0, w, 120);
  g.fillStyle = '#fff'; g.textAlign = 'center'; fit(g, top, 72, w * 0.9); g.fillText(top, w / 2, 88);
  g.fillStyle = INK; fit(g, big, 220, w * 0.86); g.fillText(big, w / 2, 340);
  if (small) { g.fillStyle = col; fit(g, small, 44, w * 0.9); g.fillText(small, w / 2, 450); }
  for (let i = 0; i < 6; i++) { g.fillStyle = '#8a8378'; g.beginPath(); g.arc(60 + i * 56, 14, 7, 0, 7); g.fill(); }
});
const year = (y) => C(512, 360, (g, w, h) => { g.fillStyle = CREAM; g.fillRect(0, 0, w, h); g.fillStyle = '#3b2a1e'; g.fillRect(0, 0, w, 60);
  g.fillStyle = INK; g.textAlign = 'center'; g.textBaseline = 'middle'; g.font = FONT(190); g.fillText(y, w / 2, 215); });
export const TEXTURES = {
  // ---- street + store
  sign_store: () => board(1400, 300, '#f2c94a', RED, [["ROSA'S SARI-SARI STORE", 120, INK]]),
  poster_fever: () => C(600, 820, (g, w, h) => {
    g.fillStyle = BLUE; g.fillRect(0, 0, w, h);
    for (let i = 0; i < 18; i++) { g.fillStyle = `rgba(255,255,255,${0.05 + rnd() * 0.05})`; g.beginPath(); g.moveTo(w / 2, h * 0.55); const a = i / 18 * 6.283; g.lineTo(w / 2 + Math.cos(a) * 900, h * 0.55 + Math.sin(a) * 900); g.lineTo(w / 2 + Math.cos(a + 0.17) * 900, h * 0.55 + Math.sin(a + 0.17) * 900); g.fill(); }
    g.textAlign = 'center'; g.fillStyle = '#fff'; fit(g, 'NUMBER', 120, w * 0.9); g.fillText('NUMBER', w / 2, 130); g.fillStyle = '#ffd84a'; fit(g, 'FEVER!', 150, w * 0.9); g.fillText('FEVER!', w / 2, 270);
    g.drawImage(capFace('???', RED), w / 2 - 120, 320, 240, 240);
    g.fillStyle = '#fff'; fit(g, 'WIN UP TO', 60, w * 0.9); g.fillText('WIN UP TO', w / 2, 630); g.fillStyle = '#ffd84a'; fit(g, '₱1,000,000', 110, w * 0.92); g.fillText('₱1,000,000', w / 2, 740);
    g.fillStyle = RED; g.fillRect(0, h - 40, w, 40); g.fillStyle = '#fff'; g.font = FONT(26); g.fillText('CHECK UNDER YOUR CAP', w / 2, h - 11); }),
  tv_day: () => C(512, 384, (g, w, h) => { g.fillStyle = '#2b5fb8'; g.fillRect(0, 0, w, h); g.fillStyle = '#ffd84a'; g.textAlign = 'center'; g.font = FONT(64); g.fillText('NUMBER FEVER', w / 2, 120);
    g.fillStyle = '#fff'; g.font = FONT(44); g.fillText("TONIGHT'S NUMBER:", w / 2, 210); g.fillStyle = '#ffd84a'; g.font = FONT(110); g.fillText('127', w / 2, 330);
    for (let y = 0; y < h; y += 4) { g.fillStyle = 'rgba(0,0,0,0.12)'; g.fillRect(0, y, w, 2); } }),
  tv_wait: () => C(512, 384, (g, w, h) => { g.fillStyle = '#1c3f86'; g.fillRect(0, 0, w, h); g.fillStyle = '#ffd84a'; g.textAlign = 'center'; g.font = FONT(64); g.fillText('NUMBER FEVER', w / 2, 130);
    g.fillStyle = '#fff'; g.font = FONT(56); g.fillText('LIVE DRAW', w / 2, 230); g.fillStyle = '#ff6a5a'; g.font = FONT(44); g.fillText('● TONIGHT', w / 2, 310); for (let y = 0; y < h; y += 4) { g.fillStyle = 'rgba(0,0,0,0.12)'; g.fillRect(0, y, w, 2); } }),
  tv_349: () => C(512, 384, (g, w, h) => { g.fillStyle = '#1c3f86'; g.fillRect(0, 0, w, h); g.fillStyle = '#fff'; g.textAlign = 'center'; g.font = FONT(46); g.fillText('WINNING NUMBER', w / 2, 90);
    g.fillStyle = '#ffd84a'; g.font = FONT(220); g.fillText('349', w / 2, 300); for (let y = 0; y < h; y += 4) { g.fillStyle = 'rgba(0,0,0,0.12)'; g.fillRect(0, y, w, 2); } }),
  cal_may25: () => calPage('MAY 1992', '25', 'MONDAY'),
  claims: () => board(1200, 320, '#f4efe2', BLUE, [['CLAIMS', 140, BLUE], ['₱500 GOODWILL · LINE HERE', 60, RED]]),
  jeep: () => C(1024, 256, (g, w, h) => { g.fillStyle = '#e9e4d6'; g.fillRect(0, 0, w, h);
    const cols = [RED, '#f2c94a', '#2f8fd0', '#3aa05a']; for (let i = 0; i < 4; i++) { g.fillStyle = cols[i]; g.fillRect(0, 150 + i * 18, w, 12); }
    g.fillStyle = RED; g.font = FONT(70, 'italic bold'); g.textAlign = 'center'; g.fillText('LUCKY STAR', w / 2, 110); g.fillStyle = INK; g.font = FONT(28); g.fillText('QUIAPO · CUBAO · SAN JUAN', w / 2, 140); }),
  truck_red: () => C(1024, 400, (g, w, h) => { g.fillStyle = '#c62b2b'; g.fillRect(0, 0, w, h); g.fillStyle = '#fff';
    g.beginPath(); g.moveTo(0, 260); for (let x = 0; x <= w; x += 16) g.lineTo(x, 250 + Math.sin(x / 90) * 40); g.lineTo(w, 300); for (let x = w; x >= 0; x -= 16) g.lineTo(x, 280 + Math.sin(x / 90) * 40); g.fill();
    g.font = FONT(120, 'italic bold'); g.textAlign = 'center'; g.fillText('RED COLA', w / 2, 170); }),
  truck_blue: () => C(1024, 400, (g, w, h) => { g.fillStyle = BLUE; g.fillRect(0, 0, w, h); g.fillStyle = '#fff'; g.fillRect(0, 230, w, 26); g.fillStyle = RED; g.fillRect(0, 262, w, 26);
    g.fillStyle = '#fff'; g.font = FONT(110, 'italic bold'); g.textAlign = 'center'; g.fillText('BLUE CAP', w / 2, 170); }),
  crate_red: () => board(256, 192, '#c62b2b', null, [['RED COLA', 44, '#fff']], { clean: true }),
  crate_blue: () => board(256, 192, BLUE, null, [['BLUE CAP', 44, '#fff']], { clean: true }),
  ticket: () => C(512, 256, (g, w, h) => { g.fillStyle = '#fff6d8'; g.fillRect(0, 0, w, h); g.strokeStyle = RED; g.lineWidth = 10; g.strokeRect(8, 8, w - 16, h - 16);
    g.fillStyle = RED; g.font = FONT(56); g.textAlign = 'center'; g.fillText('LUCKY 7', w / 2, 80); g.fillStyle = INK; g.font = FONT(80); g.fillText('WINNER!', w / 2, 170);
    g.fillStyle = '#8a8378'; g.font = 'bold 9px Arial'; g.fillText('void', w - 60, h - 26); g.strokeStyle = 'rgba(208,48,42,0.0)'; }),
  ticket_void: () => C(512, 256, (g, w, h) => { g.fillStyle = '#fff6d8'; g.fillRect(0, 0, w, h); g.strokeStyle = RED; g.lineWidth = 10; g.strokeRect(8, 8, w - 16, h - 16);
    g.fillStyle = RED; g.font = FONT(56); g.textAlign = 'center'; g.fillText('LUCKY 7', w / 2, 80); g.fillStyle = INK; g.font = FONT(80); g.fillText('WINNER!', w / 2, 170);
    g.fillStyle = INK; g.font = 'bold 13px Arial'; g.fillText('void', w - 60, h - 26); g.strokeStyle = RED; g.lineWidth = 3; g.beginPath(); g.arc(w - 60, h - 30, 18, 0, 7); g.stroke(); }),
  placard: () => board(512, 320, CREAM, null, [['PAY', 110, RED], ['349!', 130, INK]], { clean: true }),
  walls: () => C(512, 512, (g, w, h) => { g.fillStyle = '#e8d6b0'; g.fillRect(0, 0, w, h); grime(g, w, h, 500, 0.06); for (let i = 0; i < 30; i++) { g.fillStyle = `rgba(120,90,60,${rnd() * 0.08})`; g.fillRect(rnd() * w, rnd() * h, 40 + rnd() * 120, 3); } }),
  asphalt: () => C(1024, 1024, (g, w, h) => { g.fillStyle = '#5a5a5e'; g.fillRect(0, 0, w, h); for (let i = 0; i < 9000; i++) { const v = 60 + rnd() * 60; g.fillStyle = `rgb(${v},${v},${v + 4})`; g.fillRect(rnd() * w, rnd() * h, 2, 2); }
    for (let i = 0; i < 30; i++) { g.fillStyle = `rgba(40,40,44,0.25)`; g.beginPath(); g.ellipse(rnd() * w, rnd() * h, 40 + rnd() * 120, 20 + rnd() * 60, rnd() * 3, 0, 7); g.fill(); }
    g.fillStyle = '#f2e6b8'; for (let k = 0; k < 4; k++) g.fillRect(80 + k * 256, 500, 140, 18); }),
  pavement: () => C(512, 512, (g, w, h) => { g.fillStyle = '#b9b2a4'; g.fillRect(0, 0, w, h); g.strokeStyle = '#8f887c'; g.lineWidth = 4; for (let k = 0; k <= 4; k++) { g.beginPath(); g.moveTo(k * 128, 0); g.lineTo(k * 128, h); g.stroke(); g.beginPath(); g.moveTo(0, k * 128); g.lineTo(w, k * 128); g.stroke(); } grime(g, w, h, 300, 0.08); }),
  snacks: () => C(512, 256, (g, w, h) => { g.fillStyle = '#6b4a34'; g.fillRect(0, 0, w, h); const cols = ['#f2c94a', RED, '#3aa05a', '#2f8fd0', '#e86ab0', '#f08a2a'];
    for (let r = 0; r < 3; r++) for (let i = 0; i < 9; i++) { g.fillStyle = cols[(i + r * 2) % 6]; g.fillRect(8 + i * 56, 10 + r * 82, 46, 66); g.fillStyle = 'rgba(255,255,255,0.5)'; g.fillRect(14 + i * 56, 20 + r * 82, 34, 10); } }),
  // ---- caps
  cap_349: () => capFace('349'), cap_127: () => capFace('127'), cap_588: () => capFace('588'), cap_blank: () => capFace(''),
  cap_red: () => capFace('', RED),
  capheap: () => C(512, 512, (g, w, h) => { g.fillStyle = '#7d8590'; g.fillRect(0, 0, w, h); const f = capFace('349'); for (let i = 0; i < 260; i++) { const s = 34 + rnd() * 20; g.drawImage(f, rnd() * w - s / 2, rnd() * h - s / 2, s, s); } }),
  label_349: () => board(256, 192, '#c9a46a', null, [['CAPS', 40, INK], ['349', 90, BLUE]], { clean: true }),
  // ---- studio
  studio_bg: () => C(1600, 640, (g, w, h) => { const gr = g.createLinearGradient(0, 0, 0, h); gr.addColorStop(0, '#0f2a66'); gr.addColorStop(1, '#2b5fb8'); g.fillStyle = gr; g.fillRect(0, 0, w, h);
    for (let i = 0; i < 26; i++) { const bw = 30 + rnd() * 70, bh = 80 + rnd() * 260, x = i * 64 + rnd() * 20; g.fillStyle = '#16346f'; g.fillRect(x, h - bh, bw, bh); for (let k = 0; k < 20; k++) { g.fillStyle = rnd() < 0.4 ? '#ffe9a0' : '#1d3d7a'; g.fillRect(x + 6 + (k % 3) * 9, h - bh + 10 + Math.floor(k / 3) * 14, 5, 7); } }
    g.fillStyle = '#ffd84a'; g.textAlign = 'center'; g.font = FONT(110, 'italic bold'); g.fillText('NUMBER FEVER', w / 2, 150); g.fillStyle = '#fff'; g.font = FONT(44); g.fillText('NIGHTLY DRAW · LIVE', w / 2, 220); }),
  onair: () => board(512, 180, '#c62b2b', '#ffd84a', [['ON AIR', 110, '#fff']], { clean: true }),
  board_title: () => board(1024, 200, '#0f2a66', '#ffd84a', [['WINNING NUMBER', 110, '#ffd84a']], { clean: true }),
  ...Object.fromEntries([...Array(10).keys()].map((d) => ['dig' + d, () => digit(d)])),
  // ---- office
  skyline: () => C(1024, 512, (g, w, h) => { const gr = g.createLinearGradient(0, 0, 0, h); gr.addColorStop(0, '#7ec4f0'); gr.addColorStop(1, '#d8f0ff'); g.fillStyle = gr; g.fillRect(0, 0, w, h);
    for (let i = 0; i < 18; i++) { const bw = 40 + rnd() * 70, bh = 120 + rnd() * 280, x = i * 60 + rnd() * 20; g.fillStyle = ['#8aa4c0', '#a7b8cc', '#6f8aa8'][i % 3]; g.fillRect(x, h - bh, bw, bh); for (let k = 0; k < 30; k++) { g.fillStyle = 'rgba(255,255,255,0.35)'; g.fillRect(x + 6 + (k % 4) * 9, h - bh + 10 + Math.floor(k / 4) * 16, 5, 9); } } }),
  skyline_night: () => C(1024, 512, (g, w, h) => { g.fillStyle = '#0d1636'; g.fillRect(0, 0, w, h); g.fillStyle = '#f4f1d0'; g.beginPath(); g.arc(800, 90, 40, 0, 7); g.fill();
    for (let i = 0; i < 18; i++) { const bw = 40 + rnd() * 70, bh = 120 + rnd() * 280, x = i * 60 + rnd() * 20; g.fillStyle = '#1b2650'; g.fillRect(x, h - bh, bw, bh); for (let k = 0; k < 30; k++) { g.fillStyle = rnd() < 0.5 ? '#ffd98a' : '#26315e'; g.fillRect(x + 6 + (k % 4) * 9, h - bh + 10 + Math.floor(k / 4) * 16, 5, 9); } } }),
  banner_fever: () => board(1200, 260, BLUE, '#ffd84a', [['NUMBER FEVER', 150, '#fff']], { clean: true }),
  banner_ext: () => board(900, 260, '#ffd84a', RED, [['+5 WEEKS!', 150, RED]], { clean: true }),
  sales: () => C(800, 600, (g, w, h) => { g.fillStyle = '#f7f7f2'; g.fillRect(0, 0, w, h); g.fillStyle = BLUE; g.fillRect(0, 0, w, 80); g.fillStyle = '#fff'; g.font = FONT(46); g.fillText('SALES', 30, 58);
    g.strokeStyle = INK; g.lineWidth = 5; g.beginPath(); g.moveTo(80, 120); g.lineTo(80, 540); g.lineTo(760, 540); g.stroke();
    const bars = [70, 90, 85, 130, 190, 280]; bars.forEach((b, i) => { g.fillStyle = i < 4 ? '#7d8fb0' : BLUE; g.fillRect(120 + i * 105, 540 - b, 70, b); }); }),
  calendar: () => calPage('MAY 1992', '8', 'LAST DAY?'),
  cal_w1: () => calPage('+1 WEEK', 'MAY 15', 'STILL GOING', BLUE), cal_w2: () => calPage('+2 WEEKS', 'MAY 22', 'STILL GOING', BLUE),
  cal_w3: () => calPage('+3 WEEKS', 'MAY 29', 'STILL GOING', BLUE), cal_w4: () => calPage('+4 WEEKS', 'JUN 5', 'STILL GOING', BLUE), cal_w5: () => calPage('+5 WEEKS', 'JUN 12', 'THE END', BLUE),
  stamp_ext: () => C(512, 200, (g, w, h) => { g.strokeStyle = RED; g.lineWidth = 14; g.strokeRect(10, 10, w - 20, h - 20); g.fillStyle = RED; g.textAlign = 'center'; g.textBaseline = 'middle'; g.font = FONT(96); g.fillText('EXTENDED!', w / 2, h / 2 + 4); }),
  stamp_void: () => C(512, 200, (g, w, h) => { g.strokeStyle = RED; g.lineWidth = 14; g.strokeRect(10, 10, w - 20, h - 20); g.fillStyle = RED; g.textAlign = 'center'; g.textBaseline = 'middle'; g.font = FONT(110); g.fillText('VOID', w / 2, h / 2 + 4); }),
  capboard: () => C(800, 800, (g, w, h) => { g.fillStyle = '#f4efe2'; g.fillRect(0, 0, w, h); g.drawImage(capFace('349'), 100, 40, 600, 600);
    g.fillStyle = INK; g.font = 'bold 18px Arial'; g.textAlign = 'left'; g.fillText('SECURITY CODE: L-2560-FQ', 470, 690); g.strokeStyle = RED; g.lineWidth = 6; g.beginPath(); g.ellipse(590, 684, 150, 34, 0, 0, 7); g.stroke();
    g.fillStyle = BLUE; g.font = FONT(44); g.textAlign = 'center'; g.fillText('IS YOUR CAP REAL?', w / 2, 770); }),
  wood: () => C(512, 512, (g, w, h) => { g.fillStyle = '#7a4a2a'; g.fillRect(0, 0, w, h); for (let i = 0; i < 80; i++) { g.strokeStyle = `rgba(40,20,10,${0.08 + rnd() * 0.12})`; g.lineWidth = 1 + rnd() * 3; g.beginPath(); const y = rnd() * h; g.moveTo(0, y); g.bezierCurveTo(w * 0.3, y + rnd() * 20 - 10, w * 0.6, y + rnd() * 20 - 10, w, y + rnd() * 10 - 5); g.stroke(); } }),
  carpet: () => C(512, 512, (g, w, h) => { g.fillStyle = '#5a6b8a'; g.fillRect(0, 0, w, h); for (let i = 0; i < 4000; i++) { g.fillStyle = `rgba(255,255,255,${rnd() * 0.06})`; g.fillRect(rnd() * w, rnd() * h, 2, 2); } }),
  // ---- factory
  concrete: () => C(512, 512, (g, w, h) => { g.fillStyle = '#9a9890'; g.fillRect(0, 0, w, h); for (let i = 0; i < 5000; i++) { const v = 130 + rnd() * 40; g.fillStyle = `rgba(${v},${v},${v - 6},0.5)`; g.fillRect(rnd() * w, rnd() * h, 2, 2); }
    g.fillStyle = '#e8b83a'; g.fillRect(0, 230, w, 20); grime(g, w, h, 200, 0.1); }),
  sign_qc: () => board(1024, 260, '#e8b83a', INK, [['QUALITY CONTROL', 110, INK], ['CHECK EVERY CAP TWICE', 50, RED]]),
  sign_safe: () => board(800, 260, '#2f8a4a', '#fff', [['DAYS WITHOUT A MISTAKE: 99', 70, '#fff']]),
  // ---- court
  seal: () => C(512, 512, (g, w, h) => { g.fillStyle = 'rgba(0,0,0,0)'; g.clearRect(0, 0, w, h); g.fillStyle = '#d9a83a'; g.beginPath(); g.arc(256, 256, 250, 0, 7); g.fill(); g.fillStyle = '#7a1f24'; g.beginPath(); g.arc(256, 256, 200, 0, 7); g.fill();
    g.fillStyle = '#d9a83a'; g.textAlign = 'center'; g.font = FONT(38); g.fillText('SUPREME COURT', 256, 150); g.font = FONT(150); g.fillText('⚖', 256, 330); }),
  marble: () => C(512, 512, (g, w, h) => { g.fillStyle = '#ece6da'; g.fillRect(0, 0, w, h); for (let i = 0; i < 40; i++) { g.strokeStyle = `rgba(140,130,120,${0.1 + rnd() * 0.2})`; g.lineWidth = 1 + rnd() * 2; g.beginPath(); let x = rnd() * w, y = rnd() * h; g.moveTo(x, y); for (let k = 0; k < 6; k++) { x += rnd() * 80 - 40; y += rnd() * 80 - 20; g.lineTo(x, y); } g.stroke(); }
    g.strokeStyle = 'rgba(120,110,100,0.4)'; g.lineWidth = 3; g.strokeRect(0, 0, w, h); }),
  yr1992: () => year('1992'), yr1997: () => year('1997'), yr2001: () => year('2001'), yr2006: () => year('2006'),
  // ---- home
  photo: () => C(256, 320, (g, w, h) => { g.fillStyle = '#f4efe2'; g.fillRect(0, 0, w, h); g.fillStyle = '#8fbfe0'; g.fillRect(16, 16, w - 32, h - 90); g.fillStyle = '#3aa05a'; g.fillRect(16, 150, w - 32, h - 224);
    for (const [x, c] of [[80, '#e0607a'], [150, '#2f8fd0']]) { g.fillStyle = '#f4efe2'; g.beginPath(); g.arc(x, 120, 22, 0, 7); g.fill(); g.fillStyle = c; g.fillRect(x - 18, 142, 36, 60); } g.fillStyle = INK; g.font = 'italic 22px serif'; g.textAlign = 'center'; g.fillText('1992', w / 2, h - 30); }),
  coin: () => C(128, 128, (g, w, h) => { g.fillStyle = '#d9a32e'; g.fillRect(0, 0, w, h); g.fillStyle = '#b8862a'; g.textAlign = 'center'; g.textBaseline = 'middle'; g.font = FONT(70); g.fillText('₱', 64, 68); }),
  bill: () => C(256, 120, (g, w, h) => { g.fillStyle = '#c9b46a'; g.fillRect(0, 0, w, h); g.strokeStyle = '#7a6a2a'; g.lineWidth = 6; g.strokeRect(6, 6, w - 12, h - 12); g.fillStyle = '#5a4a1a'; g.font = FONT(56); g.textAlign = 'center'; g.fillText('500', w / 2, 82); }),
  tag: () => C(256, 110, (g, w, h) => { g.fillStyle = '#fff'; g.fillRect(0, 0, w, h); g.fillStyle = INK; g.font = FONT(50); g.textAlign = 'center'; g.fillText('349', w / 2, 75); }),
};
