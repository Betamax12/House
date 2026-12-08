// ---------- Sleep Paralysis ("Only Once") project additions: same locked Ricks look (thick FC ink, soft shade, white round heads) ----------
// Navy pajamas with yellow moons and stars, a breast pocket and piped collar: OUTFIT.moonpj ("You").
OUTFIT.moonpj = (g, b, o) => {
  const c = o.top ?? "#2c3f7a"; g.fillStyle = c; g.fillRect(b.x0 - 20, b.y0 - 20, b.w + 40, b.h + 40);
  for (let y = b.y0 + 30, r = 0; y < b.y1 - 40; y += 40, r++) for (let x = b.x0 + (r % 2 ? 0 : 22); x < b.x1 + 10; x += 44) {
    if ((r + Math.round(x)) % 3 === 0) { ell(g, x, y, 8, 8, "#f2c94c", 0); ell(g, x + 4, y - 3, 7, 7, c, 0); }   // crescent moon
    else { for (let k = 0; k < 4; k++) { const a = k * Math.PI / 2; line(g, [[x, y], [x + Math.cos(a) * 6, y + Math.sin(a) * 6]], 2.4, "#f2c94c"); } }
  }
  for (const s of [-1, 1]) { P(g, [[b.cx, b.y0 + 30], [b.cx + s * 40, b.y0 - 8], [b.cx + s * 52, b.y0 + 8], [b.cx + s * 8, b.y0 + 46]]); fillLine(g, mulc(c, 1.25), 3); }
  for (let y = b.y0 + 62; y < b.y1 - 50; y += 30) ell(g, b.cx, y, 4.5, 4.5, "#f6f1e6", 2);
  P(g, [[b.cx + 22, b.y0 + 64], [b.cx + 54, b.y0 + 64], [b.cx + 54, b.y0 + 96], [b.cx + 22, b.y0 + 96]]); fillLine(g, mulc(c, 1.2), 2.5);
  g.fillStyle = o.pants ?? "#2c3f7a"; g.fillRect(b.x0 - 20, b.y1 - 46, b.w + 40, 80); line(g, [[b.x0 - 20, b.y1 - 46], [b.x1 + 20, b.y1 - 46]], 3);
};
// Lime gamer hoodie with a controller print and drawstrings: OUTFIT.gamer (the roommate).
OUTFIT.gamer = (g, b, o) => {
  const c = o.top ?? "#7bc043"; g.fillStyle = c; g.fillRect(b.x0 - 20, b.y0 - 20, b.w + 40, b.h + 40);
  P(g, sup(b.cx, b.y0 + 4, 54, 22, 2, 2)); fillLine(g, mulc(c, 0.82), 3);
  for (const s of [-1, 1]) { line(g, [[b.cx + s * 12, b.y0 + 18], [b.cx + s * 15, b.y0 + 66]], 3, "#f4f1ea"); ell(g, b.cx + s * 15, b.y0 + 70, 4, 4, "#f4f1ea", 2); }
  const y = b.y0 + 104; P(g, [[b.cx - 40, y - 14], [b.cx + 40, y - 14], [b.cx + 48, y + 12], [b.cx + 30, y + 20], [b.cx + 14, y + 8], [b.cx - 14, y + 8], [b.cx - 30, y + 20], [b.cx - 48, y + 12]]);
  fillLine(g, "#2b2d3a", 3); line(g, [[b.cx - 30, y - 2], [b.cx - 18, y - 2]], 3, "#f4f1ea"); line(g, [[b.cx - 24, y - 8], [b.cx - 24, y + 4]], 3, "#f4f1ea");
  ell(g, b.cx + 20, y - 6, 4, 4, "#e8506a", 0); ell(g, b.cx + 28, y + 1, 4, 4, "#2f7dc0", 0);
  P(g, [[b.cx - 44, b.y0 + 150], [b.cx + 44, b.y0 + 150], [b.cx + 52, b.y0 + 190], [b.cx - 52, b.y0 + 190]]); fillLine(g, mulc(c, 0.9), 3);
  g.fillStyle = o.pants ?? "#444a5e"; g.fillRect(b.x0 - 20, b.y1 - 40, b.w + 40, 80); line(g, [[b.x0 - 20, b.y1 - 40], [b.x1 + 20, b.y1 - 40]], 3);
};
// Coral cable-knit sweater with a heart patch: OUTFIT.knit (Mom).
OUTFIT.knit = (g, b, o) => {
  const c = o.top ?? "#e8735a"; g.fillStyle = c; g.fillRect(b.x0 - 20, b.y0 - 20, b.w + 40, b.h + 40);
  for (const x of [b.cx - 44, b.cx, b.cx + 44]) for (let y = b.y0 + 30; y < b.y1 - 50; y += 22) { line(g, qc([x - 9, y], [x, y + 9], [x + 9, y]), 3, mulc(c, 0.8)); line(g, qc([x - 9, y + 11], [x, y + 20], [x + 9, y + 11]), 3, mulc(c, 0.8)); }
  P(g, sup(b.cx, b.y0 + 2, 44, 18, 2.4, 2.4)); fillLine(g, mulc(c, 0.86), 3);
  for (let x = b.x0 - 10; x < b.x1 + 10; x += 9) line(g, [[x, b.y1 - 62], [x, b.y1 - 48]], 2.2, mulc(c, 0.75));
  g.fillStyle = o.pants ?? "#5a4a6e"; g.fillRect(b.x0 - 20, b.y1 - 46, b.w + 40, 80); line(g, [[b.x0 - 20, b.y1 - 46], [b.x1 + 20, b.y1 - 46]], 3);
};
// Brown cardigan with leather elbow patches, buttons and a pen in the pocket over a checked shirt: OUTFIT.grandcardi (Grandpa).
OUTFIT.grandcardi = (g, b, o) => {
  g.fillStyle = "#f2efe6"; g.fillRect(b.x0 - 20, b.y0 - 20, b.w + 40, b.h + 40);
  for (let x = b.cx - 30; x < b.cx + 30; x += 12) line(g, [[x, b.y0 - 20], [x, b.y1]], 2, "#9ab3d1"); for (let y = b.y0; y < b.y1; y += 12) line(g, [[b.cx - 30, y], [b.cx + 30, y]], 2, "#9ab3d1");
  const c = o.top ?? "#8a5a3a";
  for (const s of [-1, 1]) { P(g, [[b.cx + s * 14, b.y0 - 20], [b.cx + s * 90, b.y0 - 20], [b.cx + s * 90, b.y1 + 20], [b.cx + s * 12, b.y1 + 20]]); fillLine(g, c, 3); }
  for (let y = b.y0 + 40; y < b.y1 - 40; y += 34) ell(g, b.cx - 18, y, 5, 5, "#e9d6a8", 2);
  P(g, [[b.cx + 28, b.y0 + 64], [b.cx + 60, b.y0 + 64], [b.cx + 60, b.y0 + 98], [b.cx + 28, b.y0 + 98]]); fillLine(g, mulc(c, 0.85), 2.5);
  line(g, [[b.cx + 36, b.y0 + 50], [b.cx + 36, b.y0 + 72]], 5, "#2f7dc0");
  g.fillStyle = o.pants ?? "#6e6a5e"; g.fillRect(b.x0 - 20, b.y1 - 46, b.w + 40, 80); line(g, [[b.x0 - 20, b.y1 - 46], [b.x1 + 20, b.y1 - 46]], 3);
};
// Props for this story
PROPS.garlic = (g, x, y) => { for (let i = -2; i <= 2; i++) { ell(g, x + i * 16, y + Math.abs(i) * -5, 10, 11, "#f4efe2", 3); line(g, [[x + i * 16, y - 10 + Math.abs(i) * -5], [x + i * 16, y - 16 + Math.abs(i) * -5]], 2.5, "#9bbf6a"); } line(g, qc([x - 34, y - 12], [x, y - 40], [x + 34, y - 12]), 3, "#7a5a3a"); };
PROPS.broom = (g, x, y) => { line(g, [[x, y - 70], [x, y + 30]], 7, "#b0753c"); P(g, [[x - 8, y + 26], [x + 8, y + 26], [x + 26, y + 70], [x - 26, y + 70]]); fillLine(g, "#e5c158", 3); for (let k = -18; k <= 18; k += 9) line(g, [[x + k * 0.4, y + 32], [x + k, y + 68]], 2, "#b8952e"); line(g, [[x - 12, y + 34], [x + 12, y + 34]], 4, "#c0392b"); };
PROPS.laptop = (g, x, y) => { P(g, [[x - 34, y - 26], [x + 34, y - 26], [x + 34, y + 18], [x - 34, y + 18]]); fillLine(g, "#3a3f4f", 3.5); P(g, [[x - 28, y - 20], [x + 28, y - 20], [x + 28, y + 12], [x - 28, y + 12]]); fillLine(g, "#e9f5e7", 2);
  for (let r = 0; r < 4; r++) line(g, [[x - 24, y - 14 + r * 8], [x + 24, y - 14 + r * 8]], 1.5, "#7bc043"); for (let k = -16; k <= 24; k += 20) line(g, [[x + k, y - 20], [x + k, y + 12]], 1.5, "#7bc043");
  P(g, [[x - 40, y + 18], [x + 40, y + 18], [x + 46, y + 28], [x - 46, y + 28]]); fillLine(g, "#5a6070", 3); };
PROPS.tennisball = (g, x, y) => { ell(g, x, y, 22, 22, "#d6e84a", 3.5); line(g, qc([x - 20, y - 8], [x, y + 4], [x + 20, y - 8]), 3, "#f6f6ec"); line(g, qc([x - 20, y + 10], [x, y - 2], [x + 20, y + 10]), 3, "#f6f6ec"); };

export const CAST = {
  you: { outfit: "moonpj", top: "#2c3f7a", pants: "#2c3f7a", hairStyle: "messy", hair: "#2a1c14" },
  roomie: { outfit: "gamer", top: "#7bc043", pants: "#444a5e", hat: "beanie", hatCol: "#e8506a", hair: "#7a4a22" },
  mom: { outfit: "knit", top: "#e8735a", pants: "#5a4a6e", hairStyle: "bun", hair: "#9a5a2a", glasses: "round" },
  grandpa: { outfit: "grandcardi", top: "#8a5a3a", pants: "#6e6a5e", hairStyle: "horseshoe", hair: "#e6e2da", moustache: "#a49d92", glasses: "round", weight: 1.05 },
};
