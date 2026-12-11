// ---------- Side Door project additions: locked railroad-reference look (flat white heads, thick ink, tailored costumes, stitching) ----------
// Mustard knit cardigan over a white shirt, brown knit tie, elbow-patch-style pocket with two pens, stitched hem: OUTFIT.cardigan (Gary).
OUTFIT.cardigan = (g, b, o) => {
  g.fillStyle = "#f6f4ef"; g.fillRect(b.x0 - 20, b.y0 - 20, b.w + 40, b.h + 40);
  P(g, [[b.cx - 8, b.y0 + 6], [b.cx + 8, b.y0 + 6], [b.cx + 11, b.y0 + 86], [b.cx, b.y0 + 98], [b.cx - 11, b.y0 + 86]]); fillLine(g, "#7a4a2a", 3);
  for (let y = b.y0 + 20; y < b.y0 + 90; y += 12) line(g, [[b.cx - 7, y], [b.cx + 7, y + 3]], 1.6, "#5e3820");
  const c = o.top ?? "#d9a62e";
  for (const s of [-1, 1]) { P(g, [[b.cx + s * 6, b.y0 + 104], [b.cx + s * 30, b.y0 - 20], [b.cx + s * 92, b.y0 - 20], [b.cx + s * 92, b.y1 + 20], [b.cx + s * 6, b.y1 + 20]]); fillLine(g, c, 3);
    g.save(); P(g, [[b.cx + s * 6, b.y0 + 104], [b.cx + s * 30, b.y0 - 20], [b.cx + s * 92, b.y0 - 20], [b.cx + s * 92, b.y1 + 20], [b.cx + s * 6, b.y1 + 20]]); g.clip();
    for (let x = b.cx + s * 14; Math.abs(x - b.cx) < 96; x += s * 11) line(g, [[x, b.y0 - 20], [x, b.y1 + 20]], 1.4, mulc(c, 0.86)); g.restore();
    line(g, [[b.cx + s * 12, b.y0 + 100], [b.cx + s * 12, b.y1 - 50]], 2, "#fff6d8", [6, 6]); }
  for (let y = b.y0 + 118; y < b.y1 - 54; y += 26) ell(g, b.cx - 16, y, 5, 5, "#7a4a2a", 2);
  P(g, [[b.cx + 30, b.y0 + 150], [b.cx + 66, b.y0 + 150], [b.cx + 66, b.y0 + 182], [b.cx + 30, b.y0 + 182]]); fillLine(g, mulc(c, 0.9), 2.5);
  line(g, [[b.cx + 40, b.y0 + 134], [b.cx + 40, b.y0 + 156]], 4.5, "#2f5fb0"); line(g, [[b.cx + 52, b.y0 + 136], [b.cx + 52, b.y0 + 156]], 4.5, "#c8352e");
  g.fillStyle = o.pants ?? "#5a5148"; g.fillRect(b.x0 - 20, b.y1 - 46, b.w + 40, 80); line(g, [[b.x0 - 20, b.y1 - 46], [b.x1 + 20, b.y1 - 46]], 3);
  line(g, [[b.x0 - 20, b.y1 - 52], [b.x1 + 20, b.y1 - 52]], 2, "#fff6d8", [7, 6]);
};
// Sharp magenta blazer: wide notched lapels, gold buttons, white pocket square, black top, stitched lapel edges: OUTFIT.blazer (Brenda).
OUTFIT.blazer = (g, b, o) => {
  g.fillStyle = "#24222a"; g.fillRect(b.x0 - 20, b.y0 - 20, b.w + 40, b.h + 40);
  const c = o.top ?? "#c23a7a";
  for (const s of [-1, 1]) { P(g, [[b.cx + s * 4, b.y0 + 120], [b.cx + s * 26, b.y0 - 20], [b.cx + s * 92, b.y0 - 20], [b.cx + s * 92, b.y1 + 20], [b.cx + s * 4, b.y1 + 20]]); fillLine(g, c, 3);
    P(g, [[b.cx + s * 8, b.y0 + 116], [b.cx + s * 26, b.y0 - 16], [b.cx + s * 58, b.y0 + 10], [b.cx + s * 44, b.y0 + 34], [b.cx + s * 52, b.y0 + 46]]); fillLine(g, mulc(c, 0.82), 3);
    line(g, [[b.cx + s * 14, b.y0 + 108], [b.cx + s * 30, b.y0 - 4], [b.cx + s * 50, b.y0 + 14]], 2, "#ffd7e8", [6, 5]); }
  for (const y of [b.y0 + 138, b.y0 + 172]) ell(g, b.cx + 14, y, 6, 6, "#e5c158", 2.5);
  P(g, [[b.cx - 70, b.y0 + 70], [b.cx - 40, b.y0 + 70], [b.cx - 44, b.y0 + 58], [b.cx - 56, b.y0 + 52], [b.cx - 66, b.y0 + 58]]); fillLine(g, "#ffffff", 2.5);
  line(g, [[b.cx - 74, b.y0 + 72], [b.cx - 36, b.y0 + 72]], 3);
  for (const s of [-1, 1]) line(g, [[b.cx + s * 40, b.y0 + 186], [b.cx + s * 72, b.y0 + 186]], 3, mulc(c, 0.7));
  g.fillStyle = o.pants ?? "#2a2a33"; g.fillRect(b.x0 - 20, b.y1 - 46, b.w + 40, 80); line(g, [[b.x0 - 20, b.y1 - 46], [b.x1 + 20, b.y1 - 46]], 3);
};

export const CAST = {
  gary: { outfit: "cardigan", top: "#d9a62e", pants: "#5a5148", hat: "flatcap", hatCol: "#6b5136", hair: "#4a4542", glasses: "round", moustache: true },
  brenda: { outfit: "blazer", top: "#c23a7a", pants: "#2a2a33", hairStyle: "bun", hair: "#1e1714", hat: "beret", hatCol: "#d9363e" },
  tyler: { outfit: "hoodie", top: "#3d9a5b", pants: "#3b4a6b", hairStyle: "messy", hair: "#c9852e", hat: "beanie", hatCol: "#f08a24" },
};
