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
