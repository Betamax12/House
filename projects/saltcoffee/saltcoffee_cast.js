// ---------- Salt Coffee project additions (same locked Ricks look: thick FC ink, soft shade, white round heads) ----------
// Cardigan: OUTFIT.cardigan: knit cardigan over a pale shirt, V neck, big buttons, two patch pockets (Old Ben).
OUTFIT.cardigan = (g, b, o) => { const c = o.top ?? "#8a6a4a"; g.fillStyle = c; g.fillRect(b.x0 - 20, b.y0 - 20, b.w + 40, b.h + 40);
  P(g, [[b.cx - 26, b.y0 - 10], [b.cx + 26, b.y0 - 10], [b.cx, b.y0 + 110]]); fillLine(g, o.shirt ?? "#e9e2cf", 3, FC);
  line(g, [[b.cx, b.y0 + 110], [b.cx, b.y1 + 20]], 3, mulc(c, 0.7));
  for (const k of [128, 160, 192]) ell(g, b.cx + 7, b.y0 + k, 5, 5, "#e8d8b0", 2.5);
  for (const s of [-1, 1]) { P(g, [[b.cx + s * 18, b.y0 + 150], [b.cx + s * 46, b.y0 + 150], [b.cx + s * 46, b.y0 + 180], [b.cx + s * 18, b.y0 + 180]]); fillLine(g, mulc(c, 0.88), 2.5, FC); }
  g.fillStyle = mulc(c, 0.82); g.fillRect(b.x0 - 20, b.y1 - 16, b.w + 40, 14);
};
// Salt shaker: PROPS.salt(g, x, y): glass body with a silver cap and white salt inside.
PROPS.salt = (g, x, y) => {
  P(g, [[x - 16, y - 18], [x + 16, y - 18], [x + 19, y + 30], [x - 19, y + 30]]); fillLine(g, "#e8f3fb", 3.5, FC);
  P(g, [[x - 15, y + 2], [x + 15, y + 2], [x + 18, y + 28], [x - 18, y + 28]]); g.fillStyle = "#ffffff"; g.fill();
  P(g, sup(x, y - 24, 18, 10, 2, 2)); fillLine(g, "#c3cad3", 3.5, FC);
  for (const dx of [-7, 0, 7]) ell(g, x + dx, y - 28, 2, 2, FC, 0);
  g.fillStyle = "#2f5aa0"; g.font = "bold 14px sans-serif"; g.textAlign = "center"; g.fillText("S", x, y + 20); g.textAlign = "start";
};
// Sugar bowl: PROPS.sugar(g, x, y): round pink bowl with lid and spoon.
PROPS.sugar = (g, x, y) => {
  P(g, [...qc([x - 30, y - 8], [x, y + 44], [x + 30, y - 8])]); fillLine(g, "#f2a3b5", 3.5, FC);
  P(g, sup(x, y - 12, 32, 9, 2, 2)); fillLine(g, "#f7c6d1", 3.5, FC);
  line(g, [[x + 6, y - 14], [x + 26, y - 40]], 6, FC); line(g, [[x + 6, y - 14], [x + 26, y - 40]], 3, "#c3cad3");
};
// Big mug: PROPS.mug(g, x, y): Ben's chipped blue mug with steam.
PROPS.mug = (g, x, y) => {
  ell(g, x + 22, y + 4, 12, 14, null, 6);
  P(g, [[x - 20, y - 22], [x + 20, y - 22], [x + 17, y + 24], [x - 17, y + 24]]); fillLine(g, "#3f7fc4", 3.5, FC);
  ell(g, x, y - 22, 20, 6, "#6b3f22", 3);
  g.fillStyle = "#ffffff"; g.font = "bold 12px sans-serif"; g.textAlign = "center"; g.fillText("BEN", x, y + 6); g.textAlign = "start";
};

// Megaphone: PROPS.megaphone(g, x, y): red cone pointing outward with a white bell rim.
PROPS.megaphone = (g, x, y) => {
  P(g, [[x - 6, y - 14], [x + 46, y - 34], [x + 46, y + 34], [x - 6, y + 14]]); fillLine(g, "#e2453c", 3.5, FC);
  ell(g, x + 46, y, 9, 34, "#f6f3ee", 3.5); P(g, [[x - 18, y - 10], [x - 4, y - 10], [x - 4, y + 10], [x - 18, y + 10]]); fillLine(g, "#2b2a33", 3, FC);
};
// Chocolate bar and caramel drop (tongue world props in hand)
PROPS.chocbar = (g, x, y) => { P(g, [[x - 22, y - 34], [x + 22, y - 34], [x + 22, y + 34], [x - 22, y + 34]]); fillLine(g, "#5a3420", 3.5, FC); for (let k = 0; k < 3; k++) line(g, [[x - 22, y - 12 + k * 22], [x + 22, y - 12 + k * 22]], 2.5, "#3a2010"); line(g, [[x, y - 34], [x, y + 34]], 2.5, "#3a2010"); };
PROPS.caramel = (g, x, y) => { P(g, [...qc([x, y - 36], [x + 30, y + 6], [x, y + 26]), ...qc([x, y + 26], [x - 30, y + 6], [x, y - 36])]); fillLine(g, "#e0a040", 3.5, FC); ell(g, x - 8, y + 2, 6, 9, "#f6d48a", 0); };

export const CAST = {
  ben:      { name: 'Old Ben', outfit: 'cardigan', top: '#8a6a4a', shirt: '#e9e2cf', hairStyle: 'bald', hair: '#f2f0ea', moustache: '#b9b2a6', pants: '#5a5f6b' },
  daughter: { name: 'Ana (his daughter)', outfit: 'dress', top: '#d9534f', hairStyle: 'bun', hair: '#3a2418' },
  dad:      { name: 'Marco (son-in-law)', outfit: 'tee', top: '#3f8f6f', hair: '#1e1714', goatee: '#1e1714', pants: '#33415c' },
  grandson: { name: 'Leo (grandson, films it)', outfit: 'hoodie', top: '#f2b733', hairStyle: 'spiky', hair: '#2a1d16', kid: true },
  granddau: { name: 'Pia (granddaughter)', outfit: 'dress', top: '#8a5bc4', hairStyle: 'pigtails', hair: '#4a2c1c', kid: true },
};
