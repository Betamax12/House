// ---------- Pepsi 349 project additions (same locked Ricks look: thick FC ink, soft shade, white head) ----------
// Bottle cap with a number on it: PROPS.cap349(g, x, y, {num, glow})
PROPS.cap349 = (g, x, y, o = {}) => {
  const n = 16, R = 44, r = 38, pts = [];
  for (let i = 0; i < n * 2; i++) { const a = (i / (n * 2)) * Math.PI * 2, rr = i % 2 ? r : R; pts.push([x + Math.cos(a) * rr, y + Math.sin(a) * rr]); }
  if (o.glow) { ell(g, x, y, 74, 74, "rgba(255,222,120,0.45)", 0); }
  P(g, pts); fillLine(g, "#c9ccd2", 4, FC);
  ell(g, x, y, 32, 32, "#1f4fa8", 3);
  g.fillStyle = "#ffffff"; g.font = "bold 25px sans-serif"; g.textAlign = "center"; g.textBaseline = "middle";
  g.fillText(o.num ?? "349", x, y + 1); g.textAlign = "start"; g.textBaseline = "alphabetic";
};
// Glass soda bottle (generic, no logo): PROPS.sodabottle(g, x, y)
PROPS.sodabottle = (g, x, y) => {
  P(g, [[x - 8, y - 70], [x + 8, y - 70], [x + 9, y - 44], [x + 18, y - 22], [x + 18, y + 36], [x - 18, y + 36], [x - 18, y - 22], [x - 9, y - 44]]);
  fillLine(g, "#3a2420", 4, FC);
  g.fillStyle = "#1f4fa8"; g.fillRect(x - 18, y - 6, 36, 22); g.fillStyle = "#e23a3a"; g.fillRect(x - 18, y + 4, 36, 5);
  ell(g, x, y - 72, 11, 5, "#c9ccd2", 3);
  line(g, [[x - 10, y - 16], [x - 10, y + 28]], 3, "rgba(255,255,255,0.35)");
};
// Protest placard: PROPS.placard(g, x, y, {text})
PROPS.placard = (g, x, y, o = {}) => {
  x += 60; y -= 30;
  line(g, [[x - 60, y + 30], [x, y - 120]], 8, "#7a5a3a");
  P(g, [[x - 70, y - 220], [x + 70, y - 214], [x + 66, y - 120], [x - 66, y - 126]]); fillLine(g, "#f4efe2", 4, FC);
  g.fillStyle = "#c62f2f"; g.font = "bold 40px sans-serif"; g.textAlign = "center"; g.fillText(o.text ?? "PAY 349!", x, y - 156); g.textAlign = "start";
};
// TV news microphone: PROPS.mic(g, x, y)
PROPS.mic = (g, x, y) => { line(g, [[x, y + 10], [x + 4, y - 34]], 9, "#2a2a30"); ell(g, x + 5, y - 46, 13, 15, "#4a4a52", 4); };

// 500-peso bill held in a hand: PROPS.peso(g, x, y)
PROPS.peso = (g, x, y) => { P(g, [[x - 46, y - 26], [x + 46, y - 30], [x + 48, y + 22], [x - 44, y + 26]]); fillLine(g, '#d9c27a', 4, FC);
  ell(g, x - 18, y - 2, 13, 15, '#b9a35a', 2.5); g.fillStyle = '#5a4a1a'; g.font = 'bold 22px sans-serif'; g.textAlign = 'center'; g.fillText('500', x + 18, y + 8); g.textAlign = 'start'; };

export const CAST = {
  rosa:   { name: 'Aling Rosa (store owner)', outfit: 'apron', top: '#e0607a', hairStyle: 'bun', hair: '#2a1d16', glasses: 'round', weight: 1.08 },
  boyet:  { name: 'Boyet (cap hunter)', kid: true, outfit: 'tee', top: '#2f8fd0', hairStyle: 'spiky', hair: '#1d1512' },
  lola:   { name: 'Lola Pining', outfit: 'dress', top: '#7a5aa0', hairStyle: 'bun', hair: '#d8d4cc', glasses: 'round' },
  anchor: { name: 'TV Anchor', outfit: 'suit', top: '#2b3e6b', shirt: '#f6f3ee', tie: '#d23a3a', hair: '#1d1512', moustache: '#1d1512' },
  exec:   { name: 'Soda Exec', outfit: 'suit', top: '#1e4fa0', shirt: '#f6f3ee', tie: '#e8e8e8', hairStyle: 'curly', hair: '#3a2a22', glasses: 'aviator', weight: 1.1 },
  dado:   { name: 'Mang Dado (driver)', outfit: 'tee', top: '#e6c23a', hat: 'cap', hatCol: '#c63a2f', moustache: '#1d1512' },
  judge:  { name: 'The Judge', outfit: 'suit', top: '#1d1a22', shirt: '#f6f3ee', tie: '#7a1f24', hairStyle: 'bald', beard: '#e6e1d8' },
};
