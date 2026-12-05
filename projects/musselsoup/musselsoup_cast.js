// ---------- Mussel Soup project additions (same locked Ricks look: thick FC ink, soft shade, white round heads) ----------
// Fisherman's oilskin: OUTFIT.slicker: bright yellow raincoat, toggle buttons, big flap pockets, dark collar (Old Tomas).
OUTFIT.slicker = (g, b, o) => {
  const c = o.top ?? "#f2c230"; g.fillStyle = c; g.fillRect(b.x0 - 20, b.y0 - 20, b.w + 40, b.h + 40);
  line(g, [[b.cx, b.y0 - 10], [b.cx, b.y1 + 10]], 3, mulc(c, 0.6));
  for (const k of [40, 88, 136]) { P(g, [[b.cx - 14, b.y0 + k - 4], [b.cx + 14, b.y0 + k - 4], [b.cx + 14, b.y0 + k + 4], [b.cx - 14, b.y0 + k + 4]]); fillLine(g, "#6a4a2a", 2.5, FC); }
  for (const s of [-1, 1]) { P(g, [[b.cx + s * 24, b.y0 + 120], [b.cx + s * 70, b.y0 + 120], [b.cx + s * 70, b.y0 + 168], [b.cx + s * 24, b.y0 + 168]]); fillLine(g, mulc(c, 0.9), 3, FC);
    line(g, [[b.cx + s * 24, b.y0 + 134], [b.cx + s * 70, b.y0 + 134]], 2.5, mulc(c, 0.6)); }
  for (const s of [-1, 1]) { P(g, [[b.cx, b.y0 + 2], [b.cx + s * 48, b.y0 - 10], [b.cx + s * 36, b.y0 + 30]]); fillLine(g, "#3f4a52", 3, FC); }
};
// Breton stripes: OUTFIT.stripes: navy-and-white striped fisherman's top (Dario, the neighbor).
OUTFIT.stripes = (g, b, o) => {
  const c = o.top ?? "#24407a"; g.fillStyle = "#f6f3ee"; g.fillRect(b.x0 - 20, b.y0 - 20, b.w + 40, b.h + 40);
  g.fillStyle = c; for (let y = b.y0 + 14; y < b.y1 + 20; y += 26) g.fillRect(b.x0 - 20, y, b.w + 40, 12);
  line(g, qc([b.cx - 34, b.y0 - 4], [b.cx, b.y0 + 14], [b.cx + 34, b.y0 - 4]), 3);
};
// Sou'wester: HATS.souwester: yellow fisherman's rain hat with the long back brim.
HATS.souwester = (g, cx, cy, o) => {
  const c = o.hatCol ?? "#f2c230";
  // floppy brim: short at the front, long droop down the back and over the ears
  const br = [[cx - 150, cy + 24], ...qc([cx - 150, cy + 24], [cx - 140, cy - 70], [cx, cy - 72]), ...qc([cx, cy - 72], [cx + 126, cy - 70], [cx + 128, cy - 34]),
    ...qc([cx + 128, cy - 34], [cx + 40, cy - 30], [cx - 60, cy - 36]), ...qc([cx - 60, cy - 36], [cx - 110, cy - 20], [cx - 150, cy + 24])];
  softShade(g, br, cx, cy - 40, 140, mulc(c, 0.92), mulc(c, 0.68)); P(g, br); fillLine(g, null);
  const d = [[cx - 88, cy - 56], ...qc([cx - 88, cy - 56], [cx - 84, cy - 146], [cx, cy - 142]), ...qc([cx, cy - 142], [cx + 84, cy - 146], [cx + 88, cy - 56]), ...qc([cx + 88, cy - 56], [cx, cy - 68], [cx - 88, cy - 56])];
  softShade(g, d, cx, cy - 110, 100, c, mulc(c, 0.72)); P(g, d); fillLine(g, null);
  line(g, qc([cx - 84, cy - 70], [cx, cy - 84], [cx + 84, cy - 70]), 3, mulc(c, 0.6));
  line(g, qc([cx - 100, cy - 30], [cx - 120, cy + 10], [cx - 110, cy + 60]), 3, FC);
};
// Headscarf: HATS.scarf: tied kerchief with polka dots (village fishwife).
HATS.scarf = (g, cx, cy, o) => {
  const c = o.hatCol ?? "#d9433a";
  const d = [[cx - 104, cy - 10], ...qc([cx - 104, cy - 10], [cx - 112, cy - 146], [cx, cy - 144]), ...qc([cx, cy - 144], [cx + 112, cy - 146], [cx + 104, cy - 10]), ...qc([cx + 104, cy - 10], [cx, cy - 92], [cx - 104, cy - 10])];
  softShade(g, d, cx, cy - 90, 110, c, mulc(c, 0.7)); P(g, d); fillLine(g, null);
  for (const [dx, dy] of [[-50, -100], [0, -120], [50, -100], [-70, -50], [70, -50], [-20, -80], [30, -76]]) ell(g, cx + dx, cy + dy, 7, 7, "#f6f1e6", 0);
  P(g, [[cx + 96, cy - 20], [cx + 140, cy - 36], [cx + 128, cy + 4]]); fillLine(g, c);
};
// Soup pot: PROPS.pot(g, x, y): big steel pot full of black mussels, steam curl.
PROPS.pot = (g, x, y) => {
  P(g, [[x - 50, y - 26], [x + 50, y - 26], [x + 44, y + 40], [x - 44, y + 40]]); fillLine(g, "#b6bec7", 3.5, FC);
  for (const s of [-1, 1]) line(g, [[x + s * 50, y - 14], [x + s * 66, y - 14]], 6, FC);
  ell(g, x, y - 26, 50, 12, "#d98a3a", 3.5);
  for (const dx of [-30, -10, 12, 32]) ell(g, x + dx, y - 30, 10, 6, "#2a2a3a", 2, dx * 0.02);
  line(g, qc([x - 6, y - 44], [x - 20, y - 64], [x + 2, y - 84]), 3, "#c3cad3");
};
// Mussel bucket: PROPS.bucket(g, x, y): tin bucket heaped with mussels.
PROPS.bucket = (g, x, y) => {
  line(g, qc([x - 34, y - 20], [x, y - 70], [x + 34, y - 20]), 4, FC);
  P(g, [[x - 36, y - 20], [x + 36, y - 20], [x + 28, y + 40], [x - 28, y + 40]]); fillLine(g, "#8a97a6", 3.5, FC);
  for (const [dx, dy] of [[-20, -26], [0, -32], [20, -26], [-8, -22], [12, -22]]) ell(g, x + dx, y + dy, 12, 7, "#22243a", 2.5, dx * 0.03);
};
// Spoon of broth: PROPS.spoon(g, x, y): soup spoon with orange broth.
PROPS.spoon = (g, x, y) => {
  line(g, [[x, y + 30], [x + 6, y - 26]], 7, FC); line(g, [[x, y + 30], [x + 6, y - 26]], 4, "#c3cad3");
  ell(g, x + 8, y - 40, 16, 12, "#c3cad3", 3.5); ell(g, x + 8, y - 41, 11, 7, "#e08a3a", 0);
};
// Single mussel: PROPS.mussel(g, x, y): glossy blue-black shell.
PROPS.mussel = (g, x, y) => {
  P(g, [[x - 30, y - 6], ...qc([x - 30, y - 6], [x, y - 30], [x + 32, y - 4]), ...qc([x + 32, y - 4], [x, y + 22], [x - 30, y - 6])]); fillLine(g, "#2a2d4a", 3.5, FC);
  line(g, qc([x - 20, y - 6], [x, y - 16], [x + 22, y - 6]), 2, "#5a6a9a");
};
// Silver dollar: PROPS.dollar(g, x, y): coin with a hidden pin poking out.
PROPS.dollar = (g, x, y) => {
  line(g, [[x + 14, y - 14], [x + 40, y - 40]], 3, "#8a9099");
  ell(g, x, y, 24, 24, "#d4d9df", 3.5); ell(g, x, y, 16, 16, null, 2); g.fillStyle = FC; g.font = "bold 18px sans-serif"; g.textAlign = "center"; g.fillText("$1", x, y + 6); g.textAlign = "start";
};

export const CAST = {
  tomas: { name: 'Old Tomas', outfit: 'slicker', top: '#f2c230', hat: 'souwester', hatCol: '#f2c230', hairStyle: 'bald', hair: '#ece8e0', beard: '#ece8e0', pants: '#3f4a52' },
  dario: { name: 'Dario (neighbor)', outfit: 'stripes', top: '#24407a', hairStyle: 'hair', hair: '#1e1714', moustache: '#1e1714', pants: '#6a5a48', weight: 1.2 },
  rosa:  { name: 'Rosa (fishwife)', outfit: 'apron', top: '#c0392b', hat: 'scarf', hatCol: '#2f8f8a', hairStyle: 'bun', hair: '#4a2a18' },
  luca:  { name: 'Luca (young fisher)', outfit: 'tee', top: '#e2703a', hat: 'beanie', hatCol: '#2f5aa0', pants: '#4b5160' },
  nonna: { name: 'Nonna', outfit: 'dress', top: '#6a4a8a', hairStyle: 'bun', hair: '#d8d4cc', glasses: 'round' },
  pepe:  { name: 'Pepe', outfit: 'overalls', top: '#e8e2d0', pants: '#3f6a8a', hat: 'flatcap', hatCol: '#5a5048', hairStyle: 'bald', hair: '#3a2a22', goatee: '#3a2a22' },
  doc:   { name: 'Dr. Ines', outfit: 'lab', hairStyle: 'bun', hair: '#1e1714', glasses: 'round' },
  pilot: { name: 'Spy pilot, 1960', outfit: 'pilot', hat: 'pilot', pants: '#28324f' },
};
