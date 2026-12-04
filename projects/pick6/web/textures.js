// Painted canvas textures for the Pick Six sets. Blender loads them from data/tex/<name>.png (exported by blender/export.mjs).
// Brand-neutral: no real logos. The race day is "CHAMPIONSHIP DAY 2002", the bet processor is "TOTE SYSTEMS".
const C = (w, h, draw) => { const c = document.createElement('canvas'); c.width = w; c.height = h; draw(c.getContext('2d'), w, h); return c; };
let seed = 2002; const rnd = () => (seed = (seed * 16807) % 2147483647) / 2147483647;
const INK = '#2b1f1c', GREEN = '#1f6a3a', RED = '#c62f2f', CREAM = '#f4efe2', GOLD = '#e0a01a', NAVY = '#1c2a55';
const FONT = (px, w = 'bold') => `${w} ${px}px "Arial Black", Impact, sans-serif`;
const MONO = (px) => `bold ${px}px "Courier New", monospace`;
const fit = (g, t, px, maxw, w) => { let s = px; g.font = FONT(s, w); while (g.measureText(t).width > maxw && s > 8) { s -= 2; g.font = FONT(s, w); } return s; };
const grime = (g, w, h, n = 220, a = 0.05) => { for (let i = 0; i < n; i++) { g.fillStyle = `rgba(60,40,30,${0.01 + rnd() * a})`; g.fillRect(rnd() * w, rnd() * h, 2 + rnd() * 30, 1 + rnd() * 4); } };
const board = (w, h, bg, edge, lines, opt = {}) => C(w, h, (g) => {
  g.fillStyle = bg; g.fillRect(0, 0, w, h); if (!opt.clean) grime(g, w, h);
  if (edge) { g.strokeStyle = edge; g.lineWidth = Math.min(w, h) * 0.06; g.strokeRect(h * 0.05, h * 0.05, w - h * 0.1, h - h * 0.1); }
  g.textAlign = 'center'; g.textBaseline = 'middle';
  const tot = lines.reduce((a, l) => a + l[1] * 1.15, 0); let y = h / 2 - tot / 2;
  for (const [t, px, col, wt] of lines) { fit(g, t, px, w * 0.86, wt); y += px * 0.575; g.fillStyle = col; g.fillText(t, w / 2, y); y += px * 0.575; }
});
// LED tote board: black with amber rows
const tote = (rows, title, hi = -1) => C(1024, 640, (g, w, h) => {
  g.fillStyle = '#121418'; g.fillRect(0, 0, w, h); g.fillStyle = '#1e2128';
  for (let y = 0; y < h; y += 8) for (let x = (y / 8) % 2 * 4; x < w; x += 8) g.fillRect(x, y, 3, 3);
  g.fillStyle = '#ff5a3a'; g.textAlign = 'center'; g.textBaseline = 'middle'; fit(g, title, 76, w * 0.9); g.fillText(title, w / 2, 70);
  rows.forEach(([a, b], i) => { const y = 170 + i * 82; if (i === hi) { g.fillStyle = 'rgba(255,216,74,0.25)'; g.fillRect(30, y - 38, w - 60, 76); }
    g.fillStyle = i === hi ? '#fff3a0' : '#ffc23a'; g.font = MONO(58); g.textAlign = 'left'; g.fillText(a, 60, y); g.textAlign = 'right'; g.fillText(b, w - 60, y); });
});
// the Pick Six slip, big. state: 0 blank, 4 = first four singled, 6 = full (ALL, ALL), 7 = full + gold "WINNER"
const slip = (state, checks = false) => C(640, 900, (g, w, h) => {
  g.fillStyle = state === 7 ? '#fff2b8' : '#f8f3e4'; g.fillRect(0, 0, w, h); grime(g, w, h, 60, 0.04);
  g.fillStyle = RED; g.fillRect(0, 0, w, 120); g.fillStyle = '#fff'; g.textAlign = 'center'; g.textBaseline = 'middle'; g.font = FONT(80); g.fillText('PICK 6', w / 2, 64);
  const picks = ['#2', '#5', '#1', '#7', 'ALL', 'ALL'];
  for (let i = 0; i < 6; i++) {
    const y = 190 + i * 112; g.fillStyle = INK; g.font = FONT(40); g.textAlign = 'left'; g.fillText(`RACE ${i + 1}`, 40, y);
    g.strokeStyle = '#8a847a'; g.lineWidth = 4; g.strokeRect(330, y - 40, 260, 80);
    const on = (i < 4 && i < state) || (i === 4 && state >= 5) || (i === 5 && state >= 6);
    if (on) { g.fillStyle = i < 4 ? GREEN : '#1f4fa8'; g.font = FONT(i < 4 ? 54 : 50); g.textAlign = 'center'; g.fillText(picks[i], 460, y + 2); }
    if (checks && i < 4) { g.strokeStyle = '#2fa84a'; g.lineWidth = 12; g.beginPath(); g.moveTo(255, y); g.lineTo(280, y + 24); g.lineTo(318, y - 30); g.stroke(); }
  }
  if (state === 7) { g.save(); g.translate(w / 2, h - 70); g.rotate(-0.08); g.strokeStyle = GOLD; g.lineWidth = 10; g.strokeRect(-230, -50, 460, 100); g.fillStyle = GOLD; g.font = FONT(64); g.textAlign = 'center'; g.fillText('$3,000,000', 0, 4); g.restore(); }
});
// computer screen showing the ticket rows: before (red X losers) / after (green winners)
const screenSlip = (ok) => C(800, 600, (g, w, h) => {
  g.fillStyle = '#0c1a12'; g.fillRect(0, 0, w, h); g.fillStyle = '#3aff7a'; g.font = MONO(40); g.textAlign = 'left'; g.textBaseline = 'middle';
  g.fillText('> TICKET #0417  PICK-6', 30, 50);
  const lose = ['#2', '#5', '#1', '#7'], win = ['#4', '#3', '#8', '#2'];
  for (let i = 0; i < 6; i++) { const y = 130 + i * 72; g.fillStyle = '#3aff7a'; g.fillText(`RACE ${i + 1}:`, 30, y);
    if (i < 4) { g.fillStyle = ok ? '#3aff7a' : '#ff5a4a'; g.fillText(ok ? win[i] : lose[i], 290, y); g.fillText(ok ? 'WON' : 'LOST', 470, y); }
    else { g.fillStyle = '#7ac8ff'; g.fillText('ALL', 290, y); } }
  for (let y = 0; y < h; y += 4) { g.fillStyle = 'rgba(0,0,0,0.18)'; g.fillRect(0, y, w, 2); }
});
const scan = (g, w, h) => { for (let y = 0; y < h; y += 4) { g.fillStyle = 'rgba(0,0,0,0.16)'; g.fillRect(0, y, w, 2); } };
const horseIcon = (g, x, y, s, col) => { g.save(); g.translate(x, y); g.scale(s, s); g.fillStyle = col;
  g.beginPath(); g.ellipse(0, 0, 60, 24, 0, 0, 7); g.fill(); g.beginPath(); g.moveTo(40, -10); g.lineTo(70, -50); g.lineTo(92, -40); g.lineTo(62, 0); g.fill();
  for (const [lx, a] of [[-40, 0.5], [-30, -0.4], [30, 0.4], [44, -0.5]]) { g.save(); g.translate(lx, 14); g.rotate(a); g.fillRect(-5, 0, 10, 50); g.restore(); }
  g.beginPath(); g.moveTo(-58, -6); g.lineTo(-90, 20); g.lineTo(-80, 24); g.fill(); g.restore(); };
export const TEXTURES = {
  // ---- race track
  dirt: () => C(512, 512, (g, w, h) => { g.fillStyle = '#b9845a'; g.fillRect(0, 0, w, h); for (let i = 0; i < 5000; i++) { g.fillStyle = `rgba(${90 + rnd() * 60},${60 + rnd() * 30},40,${0.15 + rnd() * 0.2})`; g.fillRect(rnd() * w, rnd() * h, 2 + rnd() * 3, 2); }
    for (let i = 0; i < 40; i++) { g.strokeStyle = 'rgba(120,80,50,0.25)'; g.lineWidth = 2; g.beginPath(); const y = rnd() * h; g.moveTo(0, y); g.lineTo(w, y + rnd() * 6 - 3); g.stroke(); } }),
  grass: () => C(512, 512, (g, w, h) => { g.fillStyle = '#5aa64a'; g.fillRect(0, 0, w, h); for (let i = 0; i < 8; i++) { g.fillStyle = i % 2 ? 'rgba(255,255,255,0.05)' : 'rgba(0,40,0,0.04)'; g.fillRect(0, i * 64, w, 64); }
    for (let i = 0; i < 3000; i++) { g.fillStyle = `rgba(30,${90 + rnd() * 80},30,0.4)`; g.fillRect(rnd() * w, rnd() * h, 2, 4); } }),
  crowd: () => C(1024, 512, (g, w, h) => { g.fillStyle = '#8a7a6a'; g.fillRect(0, 0, w, h); const cols = ['#e0763a', '#2f8fd0', '#f2c230', '#e86ab0', '#3aa05a', '#f4efe2', '#8a3a7a', '#d23a3a'];
    for (let r = 0; r < 9; r++) { g.fillStyle = 'rgba(0,0,0,0.18)'; g.fillRect(0, r * 57 + 44, w, 6);
      for (let k = 0; k < 34; k++) { const x = k * 30 + (r % 2) * 15 + rnd() * 6, y = r * 57 + 30; g.fillStyle = cols[Math.floor(rnd() * cols.length)]; g.fillRect(x - 10, y, 20, 18); g.fillStyle = '#fbf6ee'; g.beginPath(); g.arc(x, y - 6, 10, 0, 7); g.fill(); } } }),
  hills: () => C(2048, 512, (g, w, h) => { const gr = g.createLinearGradient(0, 0, 0, h); gr.addColorStop(0, '#7cc4f0'); gr.addColorStop(1, '#cfe9f7'); g.fillStyle = gr; g.fillRect(0, 0, w, h);
    for (let k = 0; k < 6; k++) { g.fillStyle = 'rgba(255,255,255,0.9)'; const x = rnd() * w, y = 40 + rnd() * 120; for (let j = 0; j < 4; j++) { g.beginPath(); g.arc(x + j * 34, y + (j % 2) * 8, 30, 0, 7); g.fill(); } }
    g.fillStyle = '#8fb880'; g.beginPath(); g.moveTo(0, h); for (let x = 0; x <= w; x += 32) g.lineTo(x, 330 + 40 * Math.sin(x * 0.006) + 20 * Math.sin(x * 0.017)); g.lineTo(w, h); g.fill();
    g.fillStyle = '#6a9a62'; g.beginPath(); g.moveTo(0, h); for (let x = 0; x <= w; x += 32) g.lineTo(x, 390 + 26 * Math.sin(x * 0.009 + 1)); g.lineTo(w, h); g.fill();
    for (let k = 0; k < 40; k++) { const x = rnd() * w; g.fillStyle = '#4a7a42'; g.beginPath(); g.arc(x, 395 + 26 * Math.sin(x * 0.009 + 1), 14 + rnd() * 10, 0, 7); g.fill(); } }),
  dusk: () => C(2048, 512, (g, w, h) => { const gr = g.createLinearGradient(0, 0, 0, h); gr.addColorStop(0, '#5a4a9a'); gr.addColorStop(0.55, '#f0906a'); gr.addColorStop(1, '#ffd28a'); g.fillStyle = gr; g.fillRect(0, 0, w, h);
    g.fillStyle = '#ffe6a0'; g.beginPath(); g.arc(w * 0.6, 360, 70, 0, 7); g.fill();
    g.fillStyle = '#5a5a7a'; g.beginPath(); g.moveTo(0, h); for (let x = 0; x <= w; x += 32) g.lineTo(x, 330 + 40 * Math.sin(x * 0.006) + 20 * Math.sin(x * 0.017)); g.lineTo(w, h); g.fill();
    g.fillStyle = '#3e3e5e'; g.beginPath(); g.moveTo(0, h); for (let x = 0; x <= w; x += 32) g.lineTo(x, 390 + 26 * Math.sin(x * 0.009 + 1)); g.lineTo(w, h); g.fill(); }),
  sign_cup: () => board(1600, 300, NAVY, GOLD, [['CHAMPIONSHIP DAY 2002', 130, '#fff'], ['$4,000,000 CLASSIC', 64, GOLD]]),
  finish: () => board(512, 256, '#f4efe2', RED, [['FINISH', 140, RED]]),
  tote_odds: () => tote([['GOLD MEDAL', '9-5'], ['WAR DRUM', '2-1'], ['HOLIDAY', '6-1'], ['BREWSKI', '12-1'], ['VOLPONI', '43-1'], ['TIDDLES', '20-1']], 'RACE 8  ·  CLASSIC', 4),
  tote_pot: () => tote([['RACES', '6 IN A ROW'], ['POT', 'MILLIONS'], ['WINNERS', '?']], 'PICK 6 POOL'),
  tote_off: () => tote([['WINNER', 'VOLPONI'], ['ODDS', '43-1'], ['PICK 6', '1 TICKET'], ['PAYS', '$3,100,000']], 'OFFICIAL', 0),
  tote_r4: () => tote([['WINNER', '#2'], ['2ND', '#8'], ['3RD', '#4'], ['STATUS', 'FINAL']], 'RACE 4  ·  OFFICIAL', 3),
  silks: () => C(256, 256, (g, w, h) => { g.fillStyle = GREEN; g.fillRect(0, 0, w, h); g.fillStyle = '#f4efe6'; for (let i = 0; i < 4; i++) g.fillRect(0, i * 64 + 24, w, 16); }),
  rp: () => C(256, 256, (g, w, h) => { g.fillStyle = CREAM; g.fillRect(0, 0, w, h); g.strokeStyle = INK; g.lineWidth = 14; g.strokeRect(7, 7, w - 14, h - 14); }),
  rp1: () => board(256, 256, CREAM, NAVY, [['RACE', 50, NAVY], ['1', 140, RED]], { clean: true }), rp2: () => board(256, 256, CREAM, NAVY, [['RACE', 50, NAVY], ['2', 140, RED]], { clean: true }),
  rp3: () => board(256, 256, CREAM, NAVY, [['RACE', 50, NAVY], ['3', 140, RED]], { clean: true }), rp4: () => board(256, 256, CREAM, NAVY, [['RACE', 50, NAVY], ['4', 140, RED]], { clean: true }),
  rp5: () => board(256, 256, CREAM, NAVY, [['RACE', 50, NAVY], ['5', 140, RED]], { clean: true }), rp6: () => board(256, 256, CREAM, NAVY, [['RACE', 50, NAVY], ['6', 140, RED]], { clean: true }),
  check: () => C(256, 256, (g, w, h) => { g.clearRect(0, 0, w, h); g.strokeStyle = '#1c7a32'; g.lineWidth = 46; g.lineCap = 'round'; g.lineJoin = 'round'; g.beginPath(); g.moveTo(40, 140); g.lineTo(100, 200); g.lineTo(220, 50); g.stroke();
    g.strokeStyle = '#4ad46a'; g.lineWidth = 26; g.stroke(); }),
  // ---- betting office (OTB)
  sign_otb: () => board(1400, 260, '#1f4fa8', '#fff', [['OFF-TRACK BETTING', 120, '#fff']]),
  sign_pick6: () => board(1200, 400, RED, GOLD, [['PICK 6', 170, '#fff'], ['PICK ALL SIX WINNERS', 60, GOLD]]),
  sign_hold: () => board(1100, 300, '#ffe14a', INK, [['BETS SENT TO TRACK', 80, INK], ['AFTER RACE 4', 110, RED]]),
  sign_tray: () => board(512, 160, CREAM, null, [['TO TRACK: LATER', 60, INK]], { clean: true }),
  tv_race: () => C(640, 480, (g, w, h) => { g.fillStyle = '#7cc4f0'; g.fillRect(0, 0, w, h); g.fillStyle = '#5aa64a'; g.fillRect(0, 220, w, h); g.fillStyle = '#b9845a'; g.fillRect(0, 290, w, 120);
    g.fillStyle = '#fff'; g.fillRect(0, 282, w, 8); horseIcon(g, 200, 340, 0.9, '#7a4a2a'); horseIcon(g, 360, 360, 0.9, '#3a2a22'); horseIcon(g, 500, 335, 0.9, '#9a6438');
    g.fillStyle = 'rgba(0,0,0,0.6)'; g.fillRect(0, 0, w, 70); g.fillStyle = '#ffd84a'; g.font = FONT(44); g.textAlign = 'left'; g.fillText('LIVE  RACE 4', 20, 50); scan(g, w, h); }),
  tv_r4done: () => C(640, 480, (g, w, h) => { g.fillStyle = '#16181f'; g.fillRect(0, 0, w, h); g.fillStyle = '#ffd84a'; g.font = FONT(64); g.textAlign = 'center'; g.fillText('RACE 4', w / 2, 150);
    g.fillStyle = '#4ad46a'; g.font = FONT(96); g.fillText('FINISHED', w / 2, 290); g.fillStyle = '#fff'; g.font = FONT(40); g.fillText('WINNER: #2', w / 2, 390); scan(g, w, h); }),
  term_win: () => C(640, 480, (g, w, h) => { g.fillStyle = '#0c1a12'; g.fillRect(0, 0, w, h); g.fillStyle = '#3aff7a'; g.font = MONO(44); g.textAlign = 'center'; g.fillText('PICK 6 WINNERS', w / 2, 120);
    g.fillStyle = '#ffd84a'; g.font = FONT(220); g.fillText('1', w / 2, 360); scan(g, w, h); }),
  odds_wall: () => C(1024, 512, (g, w, h) => { g.fillStyle = '#1c2a55'; g.fillRect(0, 0, w, h); g.fillStyle = '#ffd84a'; g.font = FONT(44); g.textAlign = 'center'; g.fillText('TODAY · CHAMPIONSHIP DAY', w / 2, 60);
    for (let i = 0; i < 8; i++) { g.fillStyle = i % 2 ? '#e8eef8' : '#cfdcf0'; g.font = MONO(36); g.textAlign = 'left'; g.fillText(`RACE ${i + 1}`, 40, 120 + i * 48); g.textAlign = 'right'; g.fillText(`${['9-5', '5-2', '3-1', '7-2', '6-1', '4-1', '8-1', '43-1'][i]}`, w - 40, 120 + i * 48); } }),
  wallpaper: () => C(512, 512, (g, w, h) => { g.fillStyle = '#d8c8a0'; g.fillRect(0, 0, w, h); for (let x = 0; x < w; x += 64) { g.fillStyle = 'rgba(120,90,50,0.12)'; g.fillRect(x, 0, 18, h); } grime(g, w, h, 120, 0.05); }),
  carpet: () => C(512, 512, (g, w, h) => { g.fillStyle = '#7a3a3a'; g.fillRect(0, 0, w, h); for (let i = 0; i < 4000; i++) { g.fillStyle = `rgba(255,220,180,${rnd() * 0.07})`; g.fillRect(rnd() * w, rnd() * h, 2, 2); }
    g.strokeStyle = 'rgba(240,200,120,0.25)'; g.lineWidth = 6; for (let x = 0; x < w; x += 128) for (let y = 0; y < h; y += 128) { g.beginPath(); g.arc(x + 64, y + 64, 30, 0, 7); g.stroke(); } }),
  // ---- Chris's computer room
  sign_tote: () => board(1200, 260, '#2b2f3d', '#7ac8ff', [['TOTE SYSTEMS', 110, '#fff'], ['BET PROCESSING CENTER', 50, '#7ac8ff']]),
  screen_code: () => C(800, 600, (g, w, h) => { g.fillStyle = '#0c1a12'; g.fillRect(0, 0, w, h); g.font = MONO(28); g.textAlign = 'left';
    const L = ['if (race < 5) {', '  hold(bets);', '}', 'send(bets, TRACK);', '// TODO: check', 'pool += ticket;', 'for (r = 1; r <= 6; r++)', '  verify(r);', 'return OK;', 'log("sent")'];
    L.forEach((t, i) => { g.fillStyle = i === 1 ? '#ffd84a' : '#3aff7a'; g.fillText(t, 30 + (t.startsWith(' ') ? 20 : 0), 50 + i * 54); }); scan(g, w, h); }),
  screen_hole: () => C(800, 600, (g, w, h) => { g.fillStyle = '#0c1a2a'; g.fillRect(0, 0, w, h); g.fillStyle = '#7ac8ff'; g.font = FONT(40); g.textAlign = 'center'; g.fillText('BET FLOW', w / 2, 60);
    for (let i = 0; i < 6; i++) { g.fillStyle = i < 4 ? '#3a5a8a' : '#2a6a4a'; g.fillRect(40 + i * 122, 200, 100, 80); g.fillStyle = '#fff'; g.font = FONT(30); g.fillText(`R${i + 1}`, 90 + i * 122, 252); }
    g.strokeStyle = '#ff4a3a'; g.lineWidth = 10; g.beginPath(); g.ellipse(530, 240, 60, 110, 0, 0, 7); g.stroke();
    g.fillStyle = '#ff4a3a'; g.font = FONT(44); g.fillText('BETS ARRIVE HERE', w / 2, 420); g.fillStyle = '#ffd84a'; g.font = FONT(34); g.fillText('(after race 4)', w / 2, 480); scan(g, w, h); }),
  screen_x: () => screenSlip(false), screen_ok: () => screenSlip(true),
  servers: () => C(256, 512, (g, w, h) => { g.fillStyle = '#2a2e38'; g.fillRect(0, 0, w, h); for (let i = 0; i < 10; i++) { const y = 14 + i * 50; g.fillStyle = '#3a404c'; g.fillRect(12, y, w - 24, 40); g.fillStyle = '#1c1f26'; for (let k = 0; k < 8; k++) g.fillRect(24 + k * 14, y + 10, 8, 20); } }),
  poster_lab: () => board(400, 560, '#f2c230', INK, [['ZERO', 90, INK], ['BUGS', 90, RED], ['(SO FAR)', 40, INK]]),
  // ---- the friends' den
  pennant: () => C(512, 200, (g, w, h) => { g.clearRect(0, 0, w, h); g.fillStyle = '#1c3f86'; g.beginPath(); g.moveTo(0, 0); g.lineTo(w, h / 2); g.lineTo(0, h); g.fill();
    g.fillStyle = '#ffd84a'; g.font = FONT(56); g.textAlign = 'left'; g.textBaseline = 'middle'; g.fillText('DRAGONS', 30, h / 2); }),
  poster_den: () => C(420, 600, (g, w, h) => { g.fillStyle = '#2a2240'; g.fillRect(0, 0, w, h); horseIcon(g, 210, 300, 1.7, '#e0a01a'); g.fillStyle = '#fff'; g.textAlign = 'center'; g.font = FONT(70); g.fillText('BET', w / 2, 100); g.fillStyle = '#ffd84a'; g.fillText('BIG', w / 2, 540); }),
  pizza: () => C(256, 256, (g, w, h) => { g.fillStyle = '#c9a46a'; g.fillRect(0, 0, w, h); g.fillStyle = RED; g.font = FONT(44); g.textAlign = 'center'; g.fillText('PIZZA', w / 2, 120); g.font = FONT(26); g.fillText('HOT · FAST', w / 2, 170); }),
  rug: () => C(512, 512, (g, w, h) => { g.fillStyle = '#3a6a8a'; g.fillRect(0, 0, w, h); g.strokeStyle = '#e0a01a'; g.lineWidth = 20; g.strokeRect(30, 30, w - 60, h - 60); g.strokeStyle = '#f4efe2'; g.lineWidth = 8; g.strokeRect(70, 70, w - 140, h - 140); }),
  slip0: () => slip(0), slip1: () => slip(1), slip2: () => slip(2), slip3: () => slip(3), slip4: () => slip(4), slip5: () => slip(5), slip6: () => slip(6), slipwin: () => slip(7, true),
  // ---- classroom (the exam gag)
  chalk: () => C(1024, 512, (g, w, h) => { g.fillStyle = '#2f4a3a'; g.fillRect(0, 0, w, h); grime(g, w, h, 300, 0.06); g.fillStyle = '#f4f1e8'; g.font = FONT(64, 'bold'); g.textAlign = 'left';
    g.fillText('ANSWERS:', 60, 110); ['1 - B', '2 - C', '3 - A', '4 - D'].forEach((t, i) => g.fillText(t, 100 + (i % 2) * 420, 230 + Math.floor(i / 2) * 120)); g.font = FONT(36); g.fillText('(tests collected after)', 60, 470); }),
  exam: () => C(400, 520, (g, w, h) => { g.fillStyle = '#fbf8ee'; g.fillRect(0, 0, w, h); g.fillStyle = INK; g.font = FONT(44); g.textAlign = 'center'; g.fillText('FINAL EXAM', w / 2, 60);
    for (let i = 0; i < 4; i++) { g.textAlign = 'left'; g.font = FONT(34); g.fillStyle = INK; g.fillText(`${i + 1}. ____`, 40, 150 + i * 90); } }),
  exam_done: () => C(400, 520, (g, w, h) => { g.fillStyle = '#fbf8ee'; g.fillRect(0, 0, w, h); g.fillStyle = INK; g.font = FONT(44); g.textAlign = 'center'; g.fillText('FINAL EXAM', w / 2, 60);
    ['B', 'C', 'A', 'D'].forEach((a, i) => { g.textAlign = 'left'; g.font = FONT(34); g.fillStyle = INK; g.fillText(`${i + 1}. __`, 40, 150 + i * 90); g.fillStyle = '#1f4fa8'; g.font = FONT(46); g.fillText(a, 160, 152 + i * 90); });
    g.fillStyle = RED; g.font = FONT(120); g.fillText('A+', 200, 470); }),
  sign_exam: () => board(900, 220, CREAM, RED, [['NO CHEATING', 110, RED]]),
  // ---- federal court
  seal: () => C(512, 512, (g, w, h) => { g.clearRect(0, 0, w, h); g.fillStyle = '#d9a83a'; g.beginPath(); g.arc(256, 256, 250, 0, 7); g.fill(); g.fillStyle = '#1c2a55'; g.beginPath(); g.arc(256, 256, 200, 0, 7); g.fill();
    g.fillStyle = '#d9a83a'; g.textAlign = 'center'; g.font = FONT(40); g.fillText('FEDERAL COURT', 256, 150); g.font = FONT(150); g.fillText('⚖', 256, 330); }),
  docket: () => board(800, 560, CREAM, NAVY, [['UNITED STATES', 70, NAVY], ['v.', 60, INK], ['HARN, DAVIS', 76, RED], ['& DaSILVA', 76, RED]]),
  stamp_void: () => C(512, 200, (g, w, h) => { g.clearRect(0, 0, w, h); g.strokeStyle = RED; g.lineWidth = 14; g.strokeRect(10, 10, w - 20, h - 20); g.fillStyle = RED; g.font = FONT(96); g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillText('FORFEITED', w / 2, h / 2 + 4); }),
  // ---- generic
  wood: () => C(512, 512, (g, w, h) => { g.fillStyle = '#7a4a2a'; g.fillRect(0, 0, w, h); for (let i = 0; i < 80; i++) { g.strokeStyle = `rgba(40,20,10,${0.08 + rnd() * 0.12})`; g.lineWidth = 1 + rnd() * 3; g.beginPath(); const y = rnd() * h; g.moveTo(0, y); g.bezierCurveTo(w * 0.3, y + rnd() * 20 - 10, w * 0.6, y + rnd() * 20 - 10, w, y + rnd() * 10 - 5); g.stroke(); } }),
  marble: () => C(512, 512, (g, w, h) => { g.fillStyle = '#ece6da'; g.fillRect(0, 0, w, h); for (let i = 0; i < 40; i++) { g.strokeStyle = `rgba(140,130,120,${0.1 + rnd() * 0.2})`; g.lineWidth = 1 + rnd() * 2; g.beginPath(); let x = rnd() * w, y = rnd() * h; g.moveTo(x, y); for (let k = 0; k < 6; k++) { x += rnd() * 80 - 40; y += rnd() * 80 - 20; g.lineTo(x, y); } g.stroke(); }
    g.strokeStyle = 'rgba(120,110,100,0.4)'; g.lineWidth = 3; g.strokeRect(0, 0, w, h); }),
  floorboards: () => C(512, 512, (g, w, h) => { g.fillStyle = '#a8784a'; g.fillRect(0, 0, w, h); for (let i = 0; i < 8; i++) { g.fillStyle = `rgba(60,30,10,${0.05 + rnd() * 0.1})`; g.fillRect(0, i * 64, w, 64); g.fillStyle = 'rgba(40,20,10,0.4)'; g.fillRect(0, i * 64, w, 3); g.fillRect(rnd() * w, i * 64, 3, 64); } }),
  coin: () => C(128, 128, (g, w, h) => { g.fillStyle = '#d9a32e'; g.fillRect(0, 0, w, h); g.fillStyle = '#b8862a'; g.textAlign = 'center'; g.textBaseline = 'middle'; g.font = FONT(70); g.fillText('$', 64, 68); }),
  bill: () => C(256, 120, (g, w, h) => { g.fillStyle = '#9ec48a'; g.fillRect(0, 0, w, h); g.strokeStyle = '#2f5a2a'; g.lineWidth = 6; g.strokeRect(6, 6, w - 12, h - 12); g.fillStyle = '#2f5a2a'; g.beginPath(); g.ellipse(w / 2, h / 2, 30, 38, 0, 0, 7); g.fill(); g.font = FONT(44); g.textAlign = 'left'; g.fillText('100', 16, 52); g.textAlign = 'right'; g.fillText('100', w - 16, h - 16); }),
  tag: () => C(256, 110, (g, w, h) => { g.fillStyle = '#fff'; g.fillRect(0, 0, w, h); g.fillStyle = INK; g.font = FONT(50); g.textAlign = 'center'; g.fillText('43-1', w / 2, 75); }),
};
