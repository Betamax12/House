// ---------- Grown Up project additions (same locked Ricks look: thick FC ink, soft shade, white round heads) ----------
// Pajamas: OUTFIT.pajamas: soft button-up PJs with little yellow stars and a darker cuffed hem (young Milo at bedtime).
OUTFIT.pajamas = (g, b, o) => {
  const c = o.top ?? "#4a7fd0"; g.fillStyle = c; g.fillRect(b.x0 - 20, b.y0 - 20, b.w + 40, b.h + 40);
  for (const [dx, dy] of [[-40, 40], [34, 70], [-22, 130], [44, 160], [-46, 190], [10, 100]]) {
    const x = b.cx + dx, y = b.y0 + dy, pts = [];
    for (let i = 0; i < 10; i++) { const a = -Math.PI / 2 + i * Math.PI / 5, r = i % 2 ? 4.5 : 10; pts.push([x + Math.cos(a) * r, y + Math.sin(a) * r]); }
    P(g, pts); fillLine(g, "#f7d54a", 2, mulc(c, 0.6));
  }
  for (const s of [-1, 1]) { P(g, [[b.cx, b.y0 + 4], [b.cx + s * 38, b.y0 - 6], [b.cx + s * 26, b.y0 + 24]]); fillLine(g, mulc(c, 1.25), 3, FC); }
  for (const k of [52, 90, 128]) ell(g, b.cx, b.y0 + k, 5, 5, "#f6f1e6", 2.5);
  g.fillStyle = mulc(c, 0.75); g.fillRect(b.x0 - 20, b.y1 - 18, b.w + 40, 16);
};
// Tired office suit: OUTFIT.officesuit: grey suit, white shirt, tie pulled loose and crooked, ID badge on a lanyard (grown-up Milo).
OUTFIT.officesuit = (g, b, o) => {
  OUTFIT.suit(g, b, { ...o, top: o.top ?? "#6b7280", shirt: "#f4f4f0", tie: null });
  P(g, [[b.cx - 4, b.y0 + 18], [b.cx + 12, b.y0 + 16], [b.cx + 20, b.y0 + 96], [b.cx + 6, b.y0 + 108], [b.cx - 2, b.y0 + 94]]); fillLine(g, o.tie ?? "#c0392b", 3, FC);
  line(g, [[b.cx - 30, b.y0 + 4], [b.cx - 20, b.y0 + 120]], 2.5, "#2f5aa0");
  P(g, [[b.cx - 34, b.y0 + 118], [b.cx - 6, b.y0 + 118], [b.cx - 6, b.y0 + 152], [b.cx - 34, b.y0 + 152]]); fillLine(g, "#f6f3ee", 2.5, FC);
  ell(g, b.cx - 20, b.y0 + 130, 6, 6, "#9ab0c8", 0);
};
// Grandpa's knit sweater: OUTFIT.sweater: chunky knit with a diamond band across the chest, ribbed collar and hem.
OUTFIT.sweater = (g, b, o) => {
  const c = o.top ?? "#7a5a8a"; g.fillStyle = c; g.fillRect(b.x0 - 20, b.y0 - 20, b.w + 40, b.h + 40);
  g.fillStyle = mulc(c, 0.8); g.fillRect(b.x0 - 20, b.y0 + 50, b.w + 40, 44);
  for (let i = -3; i <= 3; i++) { const x = b.cx + i * 24, y = b.y0 + 72; P(g, [[x, y - 16], [x + 11, y], [x, y + 16], [x - 11, y]]); fillLine(g, "#f2d27a", 2.2, mulc(c, 0.55)); }
  P(g, sup(b.cx, b.y0 + 2, 40, 14, 2, 2)); fillLine(g, mulc(c, 0.85), 3, FC);
  for (let i = -4; i <= 4; i++) line(g, [[b.cx + i * 13, b.y1 - 16], [b.cx + i * 13, b.y1 - 2]], 2, mulc(c, 0.65));
  g.fillStyle = mulc(c, 0.82); g.fillRect(b.x0 - 20, b.y1 - 18, b.w + 40, 3);
};
// Wall countdown calendar: PROPS.calendar(g, x, y): tear-off pad with big red "3652" and a red X slash.
PROPS.calendar = (g, x, y) => {
  P(g, [[x - 40, y - 46], [x + 40, y - 46], [x + 40, y + 46], [x - 40, y + 46]]); fillLine(g, "#fbf8f0", 3.5, FC);
  P(g, [[x - 40, y - 46], [x + 40, y - 46], [x + 40, y - 24], [x - 40, y - 24]]); fillLine(g, "#e2453c", 3.5, FC);
  for (const dx of [-22, 0, 22]) ell(g, x + dx, y - 46, 4, 6, "#c3cad3", 2);
  g.fillStyle = FC; g.font = "bold 26px sans-serif"; g.textAlign = "center"; g.fillText("3652", x, y + 14);
  g.font = "bold 11px sans-serif"; g.fillText("DAYS LEFT", x, y + 34); g.textAlign = "start";
  line(g, [[x - 30, y - 16], [x + 30, y + 40]], 4, "#e2453c"); line(g, [[x + 30, y - 16], [x - 30, y + 40]], 4, "#e2453c");
};
// Ice cream cone: PROPS.icecream(g, x, y): waffle cone, two scoops (pink + mint), a cherry.
PROPS.icecream = (g, x, y) => {
  P(g, [[x - 18, y - 4], [x + 18, y - 4], [x, y + 46]]); fillLine(g, "#e0a85a", 3.5, FC);
  for (const k of [-8, 4, 16]) line(g, [[x - 16 + (k + 8) * 0.4, y - 2 + k + 8], [x + 12 - k * 0.3, y + 4 + k]], 2, "#b07a3a");
  ell(g, x, y - 14, 20, 16, "#9fe0c0", 3.5); ell(g, x, y - 38, 18, 15, "#f59ab8", 3.5); ell(g, x + 2, y - 58, 6, 6, "#d9233a", 3);
};
// Alarm clock: PROPS.alarm(g, x, y): red twin-bell clock reading 5:40.
PROPS.alarm = (g, x, y) => {
  for (const s of [-1, 1]) ell(g, x + s * 22, y - 28, 12, 9, "#c3cad3", 3);
  ell(g, x, y, 32, 32, "#e2453c", 3.5); ell(g, x, y, 24, 24, "#fbf8f0", 3);
  line(g, [[x, y], [x - 9, y + 13]], 3.5, FC); line(g, [[x, y], [x, y - 18]], 3, FC);
  for (const s of [-1, 1]) line(g, [[x + s * 20, y + 26], [x + s * 26, y + 40]], 5, FC);
};
// Football: PROPS.ball(g, x, y): classic black-and-white ball.
PROPS.ball = (g, x, y) => {
  ell(g, x, y, 26, 26, "#fbf8f0", 3.5); const pts = [];
  for (let i = 0; i < 5; i++) { const a = -Math.PI / 2 + i * 2 * Math.PI / 5; pts.push([x + Math.cos(a) * 10, y + Math.sin(a) * 10]); }
  P(g, pts); g.fillStyle = FC; g.fill();
  for (let i = 0; i < 5; i++) { const a = -Math.PI / 2 + i * 2 * Math.PI / 5; line(g, [[x + Math.cos(a) * 10, y + Math.sin(a) * 10], [x + Math.cos(a) * 24, y + Math.sin(a) * 24]], 2.5, FC); }
};
// Gold star sticker: PROPS.goldstar(g, x, y).
PROPS.goldstar = (g, x, y) => {
  const pts = []; for (let i = 0; i < 10; i++) { const a = -Math.PI / 2 + i * Math.PI / 5, r = i % 2 ? 12 : 28; pts.push([x + Math.cos(a) * r, y + Math.sin(a) * r]); }
  P(g, pts); fillLine(g, "#f7c933", 3.5, FC); ell(g, x - 6, y - 6, 4, 6, "#fff3b0", 0);
};
// Paycheck: PROPS.paycheck(g, x, y): long pale-green cheque with a $ sign.
PROPS.paycheck = (g, x, y) => {
  P(g, [[x - 46, y - 20], [x + 46, y - 20], [x + 46, y + 20], [x - 46, y + 20]]); fillLine(g, "#cfe8c8", 3.5, FC);
  g.fillStyle = "#2f7a3a"; g.font = "bold 22px sans-serif"; g.textAlign = "center"; g.fillText("$", x - 28, y + 8); g.textAlign = "start";
  for (const k of [-6, 6]) line(g, [[x - 10, y + k], [x + 36, y + k]], 2, "#6a9a6a");
};
// Red marker: PROPS.marker(g, x, y): fat red felt-tip, cap off.
PROPS.marker = (g, x, y) => {
  P(g, [[x - 8, y - 46], [x + 8, y - 46], [x + 8, y + 14], [x - 8, y + 14]]); fillLine(g, "#e2453c", 3.5, FC);
  P(g, [[x - 8, y - 46], [x + 8, y - 46], [x + 4, y - 60], [x - 4, y - 60]]); fillLine(g, "#f6f3ee", 3, FC);
  P(g, [[x - 4, y - 60], [x + 4, y - 60], [x, y - 70]]); fillLine(g, "#c0392b", 3, FC);
};
// Pink eraser: PROPS.eraser(g, x, y): chunky wedge eraser.
PROPS.eraser = (g, x, y) => {
  P(g, [[x - 30, y - 16], [x + 24, y - 22], [x + 32, y + 12], [x - 24, y + 18]]); fillLine(g, "#f59ab8", 3.5, FC);
  line(g, [[x - 20, y - 4], [x + 22, y - 9]], 2.5, "#e27098");
};
// Ice cream tub: PROPS.tub(g, x, y): family-size tub, lid off, spoon in it.
PROPS.tub = (g, x, y) => {
  line(g, [[x + 4, y - 20], [x + 20, y - 58]], 7, FC); line(g, [[x + 4, y - 20], [x + 20, y - 58]], 4, "#c3cad3");
  P(g, [[x - 30, y - 22], [x + 30, y - 22], [x + 24, y + 30], [x - 24, y + 30]]); fillLine(g, "#f6f3ee", 3.5, FC);
  P(g, [[x - 28, y - 8], [x + 28, y - 8], [x + 27, y + 6], [x - 27, y + 6]]); g.fillStyle = "#f59ab8"; g.fill();
  ell(g, x, y - 22, 30, 7, "#f9d0dc", 3);
};
// Homework sheet: PROPS.sheet(g, x, y): lined paper with scribbles and a red "F"-free smiley.
PROPS.sheet = (g, x, y) => {
  P(g, [[x - 26, y - 34], [x + 26, y - 34], [x + 26, y + 34], [x - 26, y + 34]]); fillLine(g, "#fbf8f0", 3.5, FC);
  for (let i = 0; i < 5; i++) line(g, [[x - 18, y - 20 + i * 11], [x + 18, y - 20 + i * 11]], 2, "#9ab0d8");
};

export const CAST = {
  milo:   { name: 'Milo, age 8', kid: true, outfit: 'pajamas', top: '#4a7fd0', hairStyle: 'curly', hair: '#d9702a' },
  miloG:  { name: 'Milo, age 34', outfit: 'officesuit', top: '#6b7280', tie: '#c0392b', hairStyle: 'curly', hair: '#c4631f', glasses: 'round', pants: '#4b5160' },
  mom:    { name: 'Mom', outfit: 'apron', top: '#2f9a8a', hairStyle: 'curly', hair: '#5a2a16' },
  grandpa:{ name: 'Grandpa', outfit: 'sweater', top: '#7a5a8a', hat: 'flatcap', hatCol: '#5a5048', moustache: '#e8e4dc', hairStyle: 'bald', hair: '#e8e4dc', pants: '#5a4a3a' },
  boss:   { name: 'The Boss', outfit: 'suit', top: '#1f2a44', shirt: '#f6f3ee', tie: '#f2b733', hairStyle: 'bald', hair: '#3a2a22', goatee: '#3a2a22', weight: 1.15 },
  kid:    { name: 'Street kid', kid: true, outfit: 'tee', top: '#f2b733', hat: 'cap', hatCol: '#2f8f4f' },
};
