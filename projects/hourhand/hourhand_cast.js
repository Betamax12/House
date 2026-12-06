// ---------- Hour Hand project additions (same locked Ricks look: thick FC ink, soft shade, white round heads) ----------
// Bob haircut with a blunt fringe: HATS.bob + HAIR_BEHIND.bob (Nora).
HATS.bob = (g, cx, cy, o) => {
  const c = o.hair ?? "#3b2418";
  const pts = [[cx - 104, cy + 20], ...qc([cx - 104, cy + 20], [cx - 118, cy - 124], [cx, cy - 122]), ...qc([cx, cy - 122], [cx + 118, cy - 124], [cx + 104, cy + 20]),
    [cx + 86, cy + 22], ...qc([cx + 86, cy + 22], [cx + 92, cy - 40], [cx + 70, cy - 58]), ...qc([cx + 70, cy - 58], [cx, cy - 44], [cx - 70, cy - 58]),
    ...qc([cx - 70, cy - 58], [cx - 92, cy - 40], [cx - 86, cy + 22])];
  softShade(g, pts, cx, cy - 70, 110, c, mulc(c, 0.7)); P(g, pts); fillLine(g, null);
  for (const k of [-40, 0, 40]) line(g, [[cx + k, cy - 104], [cx + k * 1.1, cy - 56]], 3, mulc(c, 0.6));
  line(g, qc([cx - 40, cy - 106], [cx + 10, cy - 114], [cx + 60, cy - 96]), 4, mulc(c, 1.6));
};
HAIR_BEHIND.bob = (g, cx, cy, o) => { const c = o.hair ?? "#3b2418"; P(g, sup(cx, cy - 10, 118, 112, 2.6, 2.6)); fillLine(g, mulc(c, 0.8)); };
// Ribbed turtleneck with an office lanyard: OUTFIT.turtleneck (Nora).
OUTFIT.turtleneck = (g, b, o) => {
  const c = o.top ?? "#d9a22e"; g.fillStyle = c; g.fillRect(b.x0 - 20, b.y0 - 20, b.w + 40, b.h + 40);
  for (let x = b.x0 + 8; x < b.x1; x += 18) line(g, [[x, b.y0 + 30], [x, b.y1 - 50]], 2, mulc(c, 0.84));
  P(g, sup(b.cx, b.y0 + 6, 46, 22, 2.4, 2.4)); fillLine(g, mulc(c, 0.92), 3);
  g.fillStyle = o.pants ?? "#2f3a4f"; g.fillRect(b.x0 - 20, b.y1 - 46, b.w + 40, 80); line(g, [[b.x0 - 20, b.y1 - 46], [b.x1 + 20, b.y1 - 46]], 3);
  if (o.lanyard !== false) {
    line(g, [[b.cx - 30, b.y0 + 24], [b.cx, b.y0 + 104], [b.cx + 30, b.y0 + 24]], 4, "#2f7dc0");
    P(g, [[b.cx - 22, b.y0 + 100], [b.cx + 22, b.y0 + 100], [b.cx + 22, b.y0 + 142], [b.cx - 22, b.y0 + 142]]); fillLine(g, "#f6f3ee", 3, FC);
    g.fillStyle = "#2f7dc0"; g.fillRect(b.cx - 14, b.y0 + 108, 28, 8);
  }
};
// Basketball jersey with a number: OUTFIT.jersey (Theo, the brother).
OUTFIT.jersey = (g, b, o) => {
  const c = o.top ?? "#7a2fb0"; g.fillStyle = "#f4f1ea"; g.fillRect(b.x0 - 20, b.y0 - 20, b.w + 40, b.h + 40);
  const v = [[b.x0 - 20, b.y0 - 20], [b.cx - 34, b.y0 - 20], [b.cx, b.y0 + 30], [b.cx + 34, b.y0 - 20], [b.x1 + 20, b.y0 - 20], [b.x1 + 20, b.y1 + 20], [b.x0 - 20, b.y1 + 20]];
  P(g, v); fillLine(g, c, 0); line(g, [[b.cx - 34, b.y0 - 6], [b.cx, b.y0 + 34], [b.cx + 34, b.y0 - 6]], 5, "#f2c230");
  g.fillStyle = "#f2c230"; g.font = "bold 72px sans-serif"; g.textAlign = "center"; g.lineWidth = 6; g.strokeStyle = FC;
  g.strokeText(o.num ?? "23", b.cx, b.y0 + 130); g.fillText(o.num ?? "23", b.cx, b.y0 + 130);
  g.fillStyle = o.pants ?? "#7a2fb0"; g.fillRect(b.x0 - 20, b.y1 - 40, b.w + 40, 80); line(g, [[b.x0 - 20, b.y1 - 40], [b.x1 + 20, b.y1 - 40]], 3);
};
// Floral blouse: OUTFIT.floral (Grandma June).
OUTFIT.floral = (g, b, o) => {
  const c = o.top ?? "#4fa3a0"; g.fillStyle = c; g.fillRect(b.x0 - 20, b.y0 - 20, b.w + 40, b.h + 40);
  for (let y = b.y0 + 24, r = 0; y < b.y1; y += 44, r++) for (let x = b.x0 + (r % 2 ? 4 : 26); x < b.x1 + 10; x += 46) {
    for (let k = 0; k < 5; k++) { const a = k * 1.2566; ell(g, x + Math.cos(a) * 8, y + Math.sin(a) * 8, 6, 6, "#f7d9e3", 0); } ell(g, x, y, 4, 4, "#f2c230", 0); }
  line(g, qc([b.cx - 30, b.y0 - 4], [b.cx, b.y0 + 24], [b.cx + 30, b.y0 - 4]), 3);
  g.fillStyle = o.pants ?? "#6a5a7a"; g.fillRect(b.x0 - 20, b.y1 - 46, b.w + 40, 80); line(g, [[b.x0 - 20, b.y1 - 46], [b.x1 + 20, b.y1 - 46]], 3);
};
// Wide straw sunhat with a flower, curly grey hair peeking out: HATS.sunhat (Grandma June).
HATS.sunhat = (g, cx, cy, o) => {
  const c = o.hatCol ?? "#e9cf8a", h = o.hair ?? "#dcd8d0";
  for (const s of [-1, 1]) for (let i = 0; i < 3; i++) ell(g, cx + s * (112 - i * 4), cy - 30 + i * 28, 24, 22, h, 3);
  P(g, sup(cx, cy - 66, 176, 30, 2.4, 2.4)); fillLine(g, c, 4);
  const d = [[cx - 86, cy - 72], ...qc([cx - 86, cy - 72], [cx - 90, cy - 170], [cx, cy - 168]), ...qc([cx, cy - 168], [cx + 90, cy - 170], [cx + 86, cy - 72])];
  softShade(g, d, cx, cy - 120, 100, c, mulc(c, 0.75)); P(g, d); fillLine(g, null);
  line(g, qc([cx - 88, cy - 92], [cx, cy - 106], [cx + 88, cy - 92]), 10, o.band ?? "#d9433a");
  for (let k = 0; k < 5; k++) { const a = k * 1.2566; ell(g, cx + 62 + Math.cos(a) * 14, cy - 104 + Math.sin(a) * 14, 12, 12, "#f6f1e6", 3); }
  ell(g, cx + 62, cy - 104, 8, 8, "#f2c230", 3);
};
// Bridal veil with a little tiara: HATS.veil (Ana, the friend getting married).
HATS.veil = (g, cx, cy, o) => {
  HATS.hair(g, cx, cy, { hair: o.hair ?? "#6b3a20" });
  P(g, [[cx - 40, cy - 116], [cx - 24, cy - 146], [cx, cy - 124], [cx + 24, cy - 146], [cx + 40, cy - 116]]); fillLine(g, "#f2c230", 3, FC);
};
HAIR_BEHIND.veil = (g, cx, cy, o) => { g.globalAlpha = 0.85; P(g, [[cx - 60, cy - 110], [cx + 60, cy - 110], [cx + 170, cy + 230], [cx - 170, cy + 230]]); fillLine(g, "#ffffff", 3, FC); g.globalAlpha = 1; };
// Beret: HATS.beret (Sam, the friend moving to Paris).
HATS.beret = (g, cx, cy, o) => {
  const c = o.hatCol ?? "#c0392b";
  const d = [[cx - 110, cy - 60], ...qc([cx - 110, cy - 60], [cx - 90, cy - 160], [cx + 20, cy - 150]), ...qc([cx + 20, cy - 150], [cx + 130, cy - 130], [cx + 104, cy - 70]), ...qc([cx + 104, cy - 70], [cx, cy - 86], [cx - 110, cy - 60])];
  softShade(g, d, cx, cy - 110, 110, c, mulc(c, 0.7)); P(g, d); fillLine(g, null); line(g, [[cx + 10, cy - 150], [cx + 16, cy - 172]], 6, FC);
};
// Wedding gown: OUTFIT.gown (Ana).
OUTFIT.gown = (g, b, o) => {
  g.fillStyle = "#fbf8f2"; g.fillRect(b.x0 - 20, b.y0 - 20, b.w + 40, b.h + 40);
  for (let x = b.x0 + 14; x < b.x1; x += 22) line(g, [[x, b.y0 + 110], [x + (x - b.cx) * 0.2, b.y1 + 10]], 2, "#e6e0d4");
  line(g, [[b.x0, b.y0 + 104], [b.x1, b.y0 + 104]], 5, "#e8b4c4");
};
// Bus driver's jacket: OUTFIT.driver (Mr. Okafor).
OUTFIT.driver = (g, b, o) => {
  const c = o.top ?? "#2f6b4f"; g.fillStyle = "#f4f1ea"; g.fillRect(b.x0 - 20, b.y0 - 20, b.w + 40, b.h + 40);
  for (const s of [-1, 1]) { P(g, [[b.cx + s * 10, b.y0 - 20], [b.cx + s * (b.w / 2 + 20), b.y0 - 20], [b.cx + s * (b.w / 2 + 20), b.y1 + 20], [b.cx + s * 10, b.y1 + 20]]); fillLine(g, c, 0); }
  line(g, [[b.cx - 10, b.y0], [b.cx - 10, b.y1]], 3); line(g, [[b.cx + 10, b.y0], [b.cx + 10, b.y1]], 3);
  P(g, [[b.cx - 8, b.y0], [b.cx + 8, b.y0], [b.cx + 4, b.y0 + 70], [b.cx - 4, b.y0 + 70]]); fillLine(g, "#f2c230", 2.5, FC);
  for (const k of [60, 120, 180]) ell(g, b.cx - 24, b.y0 + k, 5, 5, "#f2c230", 2);
  g.fillStyle = o.pants ?? "#2b3140"; g.fillRect(b.x0 - 20, b.y1 - 46, b.w + 40, 80); line(g, [[b.x0 - 20, b.y1 - 46], [b.x1 + 20, b.y1 - 46]], 3);
};
// ---- props ----
// Diary: PROPS.diary: hardback diary with an elastic band and a ribbon.
PROPS.diary = (g, x, y) => {
  P(g, [[x - 34, y - 44], [x + 34, y - 44], [x + 34, y + 44], [x - 34, y + 44]]); fillLine(g, "#2f6b8a", 3.5, FC);
  line(g, [[x + 22, y - 44], [x + 22, y + 44]], 5, "#f2c230"); line(g, [[x - 6, y + 44], [x - 2, y + 66]], 5, "#d9433a");
  P(g, [[x - 20, y - 20], [x + 10, y - 20], [x + 10, y - 4], [x - 20, y - 4]]); fillLine(g, "#f6f3ee", 2, FC);
};
// Pen: PROPS.pen.
PROPS.pen = (g, x, y) => { line(g, [[x - 30, y + 30], [x + 30, y - 30]], 11, FC); line(g, [[x - 28, y + 28], [x + 26, y - 26]], 6, "#2f7dc0"); line(g, [[x - 30, y + 30], [x - 38, y + 38]], 4, FC); };
// Instant noodle cup with a fork: PROPS.noodles.
PROPS.noodles = (g, x, y) => {
  line(g, [[x + 6, y - 20], [x + 26, y - 74]], 6, FC); line(g, [[x + 6, y - 20], [x + 26, y - 74]], 3, "#c9ccd1");
  P(g, [[x - 34, y - 26], [x + 34, y - 26], [x + 26, y + 34], [x - 26, y + 34]]); fillLine(g, "#f6f3ee", 3.5, FC);
  g.fillStyle = "#d9433a"; g.fillRect(x - 30, y - 8, 60, 16); line(g, [[x - 30, y - 8], [x + 30, y - 8]], 2.5); line(g, [[x - 29, y + 8], [x + 29, y + 8]], 2.5);
  for (let i = -2; i <= 2; i++) line(g, qc([x + i * 10, y - 26], [x + i * 10 + 8, y - 34], [x + i * 10 + 2, y - 40]), 3, "#e8c46a");
};
// Lasagna in a dish, steaming: PROPS.lasagna.
PROPS.lasagna = (g, x, y) => {
  P(g, [[x - 54, y - 10], [x + 54, y - 10], [x + 48, y + 28], [x - 48, y + 28]]); fillLine(g, "#2f6b8a", 3.5, FC);
  P(g, [[x - 48, y - 30], [x + 48, y - 30], [x + 48, y - 10], [x - 48, y - 10]]); fillLine(g, "#e8a43a", 3, FC);
  line(g, [[x - 46, y - 20], [x + 46, y - 20]], 4, "#c0392b");
  for (const k of [-24, 0, 24]) line(g, qc([x + k, y - 40], [x + k + 10, y - 56], [x + k, y - 72]), 3, "#d8d4cc");
};
// Puppy the size of a sofa: PROPS.puppy (draw big: scale up where it is used).
PROPS.puppy = (g, x, y) => {
  P(g, sup(x, y, 70, 40, 2.2, 2.2)); fillLine(g, "#e2b06a", 3.5, FC);
  ell(g, x + 62, y - 34, 34, 30, "#e2b06a", 3.5);
  ell(g, x + 82, y - 54, 12, 22, "#a8743a", 3, 0.5); ell(g, x + 44, y - 58, 12, 22, "#a8743a", 3, -0.5);
  ell(g, x + 56, y - 38, 4, 4, FC, 0); ell(g, x + 74, y - 38, 4, 4, FC, 0); ell(g, x + 88, y - 26, 6, 5, FC, 0);
  for (const k of [-46, -18, 18, 46]) line(g, [[x + k, y + 30], [x + k, y + 50]], 9, FC);
  line(g, qc([x - 68, y - 10], [x - 94, y - 30], [x - 86, y - 56]), 7, FC);
};
// Suitcase with travel stickers: PROPS.suitcase.
PROPS.suitcase = (g, x, y) => {
  line(g, [[x - 14, y - 40], [x - 14, y - 52], [x + 14, y - 52], [x + 14, y - 40]], 5, FC);
  P(g, [[x - 46, y - 40], [x + 46, y - 40], [x + 46, y + 40], [x - 46, y + 40]]); fillLine(g, "#c0392b", 3.5, FC);
  ell(g, x - 20, y - 8, 12, 12, "#f2c230", 2.5); P(g, [[x + 6, y + 4], [x + 34, y + 4], [x + 34, y + 24], [x + 6, y + 24]]); fillLine(g, "#4fa3a0", 2.5, FC);
};
// Bouquet: PROPS.bouquet (Ana's wedding).
PROPS.bouquet = (g, x, y) => {
  P(g, [[x - 10, y], [x + 10, y], [x + 4, y + 40], [x - 4, y + 40]]); fillLine(g, "#3f8f4f", 3, FC);
  for (const [dx, dy, c] of [[-16, -6, "#e8b4c4"], [14, -8, "#f6f1e6"], [0, -22, "#d9433a"], [-12, -26, "#f6f1e6"], [16, -26, "#e8b4c4"]]) ell(g, x + dx, y + dy, 13, 13, c, 3);
};
// Piggy bank: PROPS.piggy (Nora's quiet $4 a day).
PROPS.piggy = (g, x, y) => {
  P(g, sup(x, y, 40, 30, 2.2, 2.2)); fillLine(g, "#f2a7b8", 3.5, FC); ell(g, x + 40, y + 2, 10, 12, "#e88aa0", 3);
  ell(g, x + 20, y - 10, 4, 4, FC, 0); line(g, [[x - 10, y - 30], [x + 8, y - 30]], 4, FC);
  for (const k of [-22, 22]) line(g, [[x + k, y + 26], [x + k, y + 38]], 8, FC);
  P(g, [[x - 2, y - 52], [x + 14, y - 52], [x + 14, y - 34], [x - 2, y - 34]]); fillLine(g, "#f2c230", 2.5, FC);
};

// Phone book: PROPS.phonebook: fat yellow phone book (Theo's punchline).
PROPS.phonebook = (g, x, y) => {
  P(g, [[x - 38, y - 50], [x + 38, y - 50], [x + 38, y + 50], [x - 38, y + 50]]); fillLine(g, "#f2c230", 3.5, FC);
  P(g, [[x + 38, y - 50], [x + 52, y - 40], [x + 52, y + 58], [x + 38, y + 50]]); fillLine(g, "#f6f1e6", 3, FC);
  for (let k = 0; k < 5; k++) line(g, [[x + 40, y - 36 + k * 20], [x + 50, y - 30 + k * 20]], 1.5, "#b8b0a0");
  g.fillStyle = FC; g.font = "bold 16px sans-serif"; g.textAlign = "center"; g.fillText("PHONE", x, y - 8); g.fillText("BOOK", x, y + 12);
};

export const CAST = {};
