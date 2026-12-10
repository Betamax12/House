// ---------- Ten Alarms project additions: same locked Ricks look (thick FC ink, soft shade, white round heads) ----------
// Sky-blue short-sleeve work shirt, collar, button line, pocket with a pen, red lanyard + ID badge: OUTFIT.workshirt ("You").
OUTFIT.workshirt = (g, b, o) => {
  const c = o.top ?? "#8fc3e8"; g.fillStyle = c; g.fillRect(b.x0 - 20, b.y0 - 20, b.w + 40, b.h + 40);
  for (const s of [-1, 1]) { P(g, [[b.cx, b.y0 + 26], [b.cx + s * 36, b.y0 - 10], [b.cx + s * 50, b.y0 + 6], [b.cx + s * 10, b.y0 + 40]]); fillLine(g, "#f4f8fc", 3); }
  line(g, [[b.cx, b.y0 + 30], [b.cx, b.y1 - 46]], 3, mulc(c, 0.8)); for (let y = b.y0 + 52; y < b.y1 - 52; y += 28) ell(g, b.cx + 6, y, 4, 4, "#f4f8fc", 2);
  P(g, [[b.cx - 60, b.y0 + 62], [b.cx - 28, b.y0 + 62], [b.cx - 28, b.y0 + 94], [b.cx - 60, b.y0 + 94]]); fillLine(g, mulc(c, 0.92), 2.5);
  line(g, [[b.cx - 50, b.y0 + 48], [b.cx - 50, b.y0 + 70]], 5, "#2b2d3a");
  for (const s of [-1, 1]) line(g, [[b.cx + s * 26, b.y0 + 4], [b.cx + 14, b.y0 + 96]], 4, "#d9443c");
  P(g, [[b.cx + 2, b.y0 + 96], [b.cx + 28, b.y0 + 96], [b.cx + 28, b.y0 + 132], [b.cx + 2, b.y0 + 132]]); fillLine(g, "#ffffff", 3);
  ell(g, b.cx + 15, b.y0 + 108, 6, 6, "#c9a27a", 1.5); line(g, [[b.cx + 7, b.y0 + 122], [b.cx + 23, b.y0 + 122]], 2, "#2f7dc0");
  g.fillStyle = o.pants ?? "#3b4a6b"; g.fillRect(b.x0 - 20, b.y1 - 46, b.w + 40, 80); line(g, [[b.x0 - 20, b.y1 - 46], [b.x1 + 20, b.y1 - 46]], 3);
  P(g, [[b.x0 - 20, b.y1 - 52], [b.x1 + 20, b.y1 - 52], [b.x1 + 20, b.y1 - 44], [b.x0 - 20, b.y1 - 44]]); fillLine(g, "#2b2d3a", 0);
};
// Charcoal waistcoat over a white shirt, red tie, gold pocket-watch chain: OUTFIT.bossvest (the boss).
OUTFIT.bossvest = (g, b, o) => {
  g.fillStyle = "#f6f4ef"; g.fillRect(b.x0 - 20, b.y0 - 20, b.w + 40, b.h + 40);
  P(g, [[b.cx - 9, b.y0 + 8], [b.cx + 9, b.y0 + 8], [b.cx + 12, b.y0 + 90], [b.cx, b.y0 + 104], [b.cx - 12, b.y0 + 90]]); fillLine(g, "#c8352e", 3);
  const c = o.top ?? "#4a4d57";
  for (const s of [-1, 1]) { P(g, [[b.cx + s * 4, b.y0 + 110], [b.cx + s * 34, b.y0 - 20], [b.cx + s * 90, b.y0 - 20], [b.cx + s * 90, b.y1 + 20], [b.cx + s * 4, b.y1 + 20]]); fillLine(g, c, 3); }
  for (let y = b.y0 + 124; y < b.y1 - 50; y += 24) ell(g, b.cx - 12, y, 4.5, 4.5, "#d9b44a", 2);
  line(g, qc([b.cx + 20, b.y0 + 150], [b.cx + 44, b.y0 + 168], [b.cx + 66, b.y0 + 150]), 3, "#d9b44a");
  for (const s of [-1, 1]) line(g, [[b.cx + s * 34, b.y0 + 176], [b.cx + s * 64, b.y0 + 176]], 3, mulc(c, 0.75));
  g.fillStyle = o.pants ?? "#33363e"; g.fillRect(b.x0 - 20, b.y1 - 46, b.w + 40, 80); line(g, [[b.x0 - 20, b.y1 - 46], [b.x1 + 20, b.y1 - 46]], 3);
};
// Fluffy pink terry bathrobe, crossed lapels, tied belt, a rubber-duck patch: OUTFIT.robe (the friend who's "on the way").
OUTFIT.robe = (g, b, o) => {
  const c = o.top ?? "#f29bb8"; g.fillStyle = c; g.fillRect(b.x0 - 20, b.y0 - 20, b.w + 40, b.h + 40);
  for (let y = b.y0; y < b.y1 + 20; y += 14) for (let x = b.x0 - 10 + (y % 28 ? 7 : 0); x < b.x1 + 10; x += 14) ell(g, x, y, 2.2, 2.2, mulc(c, 0.9), 0);
  P(g, [[b.cx - 46, b.y0 - 20], [b.cx - 20, b.y0 - 20], [b.cx + 30, b.y0 + 130], [b.cx + 10, b.y0 + 140]]); fillLine(g, mulc(c, 1.08), 3);
  P(g, [[b.cx + 46, b.y0 - 20], [b.cx + 20, b.y0 - 20], [b.cx - 6, b.y0 + 70], [b.cx + 10, b.y0 + 84]]); fillLine(g, mulc(c, 1.08), 3);
  P(g, [[b.x0 - 20, b.y0 + 140], [b.x1 + 20, b.y0 + 140], [b.x1 + 20, b.y0 + 160], [b.x0 - 20, b.y0 + 160]]); fillLine(g, mulc(c, 0.8), 3);
  P(g, [[b.cx + 30, b.y0 + 150], [b.cx + 40, b.y0 + 200], [b.cx + 26, b.y0 + 202]]); fillLine(g, mulc(c, 0.8), 3);
  ell(g, b.cx - 40, b.y0 + 104, 13, 10, "#f5d23a", 2.5); ell(g, b.cx - 30, b.y0 + 92, 8, 8, "#f5d23a", 2.5); P(g, [[b.cx - 24, b.y0 + 92], [b.cx - 16, b.y0 + 94], [b.cx - 24, b.y0 + 97]]); fillLine(g, "#ee8a2a", 1.5);
  g.fillStyle = o.pants ?? mulc(c, 0.95); g.fillRect(b.x0 - 20, b.y1 - 30, b.w + 40, 60);
};
// Mint scrubs-style tunic with a V-neck and a clipboard pocket: OUTFIT.minttunic (a coworker at the office).
OUTFIT.minttunic = (g, b, o) => {
  const c = o.top ?? "#7fd1b9"; g.fillStyle = c; g.fillRect(b.x0 - 20, b.y0 - 20, b.w + 40, b.h + 40);
  P(g, [[b.cx - 34, b.y0 - 20], [b.cx, b.y0 + 44], [b.cx + 34, b.y0 - 20]]); fillLine(g, mulc(c, 0.82), 3);
  for (const s of [-1, 1]) { P(g, [[b.cx + s * 24, b.y0 + 150], [b.cx + s * 70, b.y0 + 150], [b.cx + s * 70, b.y0 + 192], [b.cx + s * 24, b.y0 + 192]]); fillLine(g, mulc(c, 0.92), 2.5); }
  line(g, [[b.cx + 40, b.y0 + 140], [b.cx + 40, b.y0 + 160]], 5, "#e8506a"); line(g, [[b.cx + 50, b.y0 + 142], [b.cx + 50, b.y0 + 160]], 5, "#2b2d3a");
  g.fillStyle = o.pants ?? "#4d5b72"; g.fillRect(b.x0 - 20, b.y1 - 40, b.w + 40, 80); line(g, [[b.x0 - 20, b.y1 - 40], [b.x1 + 20, b.y1 - 40]], 3);
};
// Props for this story
PROPS.alarmclock = (g, x, y) => { for (const s of [-1, 1]) ell(g, x + s * 20, y - 30, 11, 9, "#d9b44a", 3); line(g, [[x - 18, y + 26], [x - 26, y + 38]], 4); line(g, [[x + 18, y + 26], [x + 26, y + 38]], 4);
  ell(g, x, y, 32, 32, "#e8443c", 3.5); ell(g, x, y, 25, 25, "#fbf6ea", 2.5); line(g, [[x, y], [x, y - 17]], 3.5); line(g, [[x, y], [x + 12, y + 4]], 3.5); ell(g, x, y, 3, 3, "#2b2d3a", 0); };

export const CAST = {
  you: { outfit: "workshirt", top: "#8fc3e8", pants: "#3b4a6b", hairStyle: "spiky", hair: "#1e1714" },
  boss: { outfit: "bossvest", top: "#4a4d57", pants: "#33363e", hairStyle: "short", hair: "#8d8a86", moustache: "#5e5b57", weight: 1.12 },
  tropa: { outfit: "robe", top: "#f29bb8", hairStyle: "curly", hair: "#3a2416" },
  cowork: { outfit: "minttunic", top: "#7fd1b9", pants: "#4d5b72", hairStyle: "bob", hair: "#b5562c", glasses: "round" },
};
