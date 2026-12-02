// ---------- Laika project additions (same locked look: thick FC ink, soft shade, white head, Ricks faces) ----------
// dog(g, o, opts): a four-legged Ricks-style dog. Origin = ground under the chest, facing +x (flip with g.scale(-1, 1)).
// o:    { coat, patch, ear, harness, collar }
// opts: { expr, look, blink, talk, walk (0..1 leg phase), wag (-1..1 tail swing), ears ('up'|'back'), headTilt, sit }
export const dog = (g, o = {}, opts = {}) => {
  const { expr = "neutral", look = 0, wag = 0, ears = "up", headTilt = 0, sit = false } = opts;
  const coat = o.coat ?? "#f8f6f2", patch = o.patch ?? "#b9773f", LEG = 11.5;
  const legTop = -92, bodyCy = -132, hx = 92, hy = sit ? -262 : -222;
  const bust = !!opts.bust;
  // tail (behind): a curled brush stroke that swings with wag
  if (!bust) {
  const tb = [-104, bodyCy - 22], tc = [-150 - wag * 10, bodyCy - 70 + Math.abs(wag) * 8], te = [-128 + wag * 34, bodyCy - 108];
  limbStroke(g, qc(tb, tc, te, 12), 26, 14, FC); limbStroke(g, qc(tb, tc, te, 12), 15, 6, coat);
  }
  // legs: far pair first (darker), near pair after the body
  const leg = (x, ph, near) => { const up = Math.max(0, Math.sin(2 * Math.PI * ph)) * 22, sw = Math.sin(2 * Math.PI * ph) * 12;
    const fx = x + sw, fy = -6 - up; limbStroke(g, qc([x, legTop], [x + sw * 0.4, (legTop + fy) / 2], [fx, fy], 8), LEG * (near ? 1.05 : 0.95), LEG * 0.9, near ? FC : "#4a3530");
    ell(g, fx + 9, fy + 1, 17, 9, near ? FC : "#4a3530", 0); };
  const w = opts.walk ?? null, ph = (k) => (w == null ? 0 : w + k);
  if (!bust) {
  if (sit) { leg(52, 0, false); } else { leg(-58, ph(0.5), false); leg(58, ph(0), false); }
  // body: a fat horizontal pill with a tan saddle patch, harness on top
  const body = sup(-6, bodyCy, 112, 62, 2.4, 2.1, 72);
  softShade(g, body, -6, bodyCy, 110, coat, "#d8d1c8");
  clip(g, body, () => {
    P(g, sup(-46, bodyCy - 40, 58, 34, 2, 2)); g.fillStyle = patch; g.fill();
    if (o.harness) { g.fillStyle = o.harness; g.fillRect(-30, bodyCy - 70, 26, 140); g.fillRect(30, bodyCy - 70, 22, 140);
      line(g, [[-30, bodyCy - 70], [-30, bodyCy + 70]], 2.5, FC); line(g, [[52, bodyCy - 70], [52, bodyCy + 70]], 2.5, FC);
      for (const y of [-30, 10, 50]) ell(g, -17, bodyCy + y, 4, 4, "#d9d4c8", 2); }
  });
  inkRing(g, body, 11, 0.35, Math.PI * 0.5, FC);
  if (sit) { leg(70, 0, true); limbStroke(g, qc([-60, bodyCy + 30], [-40, -20], [-20, -8], 8), LEG * 1.2, LEG, FC); ell(g, -8, -6, 19, 9, FC, 0); }
  else { leg(-40, ph(0), true); leg(76, ph(0.5), true); }
  } else { for (const x of [40, 130]) ell(g, x, hy + 112, 22, 14, coat, 8); }
  // collar
  if (o.collar) { line(g, qc([hx - 66, hy + 70], [hx - 10, hy + 98], [hx + 50, hy + 74]), 13, FC); line(g, qc([hx - 66, hy + 70], [hx - 10, hy + 98], [hx + 50, hy + 74]), 7, o.collar); }
  // head (slightly smaller than a person's), ears, muzzle, face
  g.save(); g.translate(hx, hy); g.scale(0.86, 0.86); if (headTilt) g.rotate(headTilt * D2R);
  const earPts = (s) => ears === "back"
    ? [[s * 42, -78], [s * 112, -60], [s * 74, -22]]
    : [[s * 30, -84], [s * 70, -168], [s * 88, -62]];
  for (const s of [-1, 1]) { const e = earPts(s); P(g, e); softShade(g, e, s * 66, -100, 60, s < 0 ? patch : coat, s < 0 ? mulc(patch, 0.78) : "#d8d1c8"); inkRing(g, e, 10, 0.3, Math.PI * 0.5, FC);
    if (ears !== "back") { P(g, [[s * 44, -86], [s * 68, -140], [s * 78, -72]]); g.fillStyle = "#e9a6a0"; g.fill(); } }
  const hp = sup(0, 0, 102, 92, 2.05, 2.25, 80);
  softShade(g, hp, 0, 0, 100, coat, "#d8d1c8");
  clip(g, hp, () => { P(g, sup(-40, -18, 42, 46, 2, 2)); g.fillStyle = patch; g.fill(); });   // eye patch
  inkRing(g, hp, 12, 0.35, Math.PI * 0.5, FC);
  g.save(); g.translate(0, -8); g.scale(1.15, 1.15);
  face(g, 0, 0, expr, look, { blink: opts.blink, talk: opts.talk });
  g.restore();
  ell(g, look * 6, 4, 14, 9, FC, 0); ell(g, look * 6 - 4, 1, 4, 2.5, "#6b5a55", 0);              // nose
  g.restore();
};
// Premier's medal + newspaper prop, same ink.
PROPS.paper = (g, x, y) => { P(g, [[x - 40, y - 52], [x + 40, y - 58], [x + 44, y + 50], [x - 38, y + 54]]); fillLine(g, "#f1ecdf", 4, FC);
  g.fillStyle = "#2a2226"; g.fillRect(x - 32, y - 46, 66, 12); for (let i = 0; i < 6; i++) line(g, [[x - 30, y - 22 + i * 12], [x + 34, y - 24 + i * 12]], 3, "#9a948a"); };

PROPS.net = (g, x, y) => { line(g, [[x, y], [x + 10, y - 150]], 8, '#6b4a2a'); ell(g, x + 14, y - 200, 46, 52, null, 7);
  g.save(); g.beginPath(); g.ellipse(x + 14, y - 200, 46, 52, 0, 0, Math.PI * 2); g.clip(); for (let k = -4; k <= 4; k++) { line(g, [[x - 40 + k * 12, y - 260], [x + 60 + k * 12, y - 140]], 2, '#8a7c58'); line(g, [[x - 40 + k * 12, y - 140], [x + 60 + k * 12, y - 260]], 2, '#8a7c58'); } g.restore(); };
PROPS.icecream = (g, x, y) => { P(g, [[x - 16, y - 18], [x + 16, y - 18], [x, y + 30]]); fillLine(g, '#d9a35a', 4, FC); ell(g, x, y - 30, 22, 20, '#f2a6c4', 4); ell(g, x - 4, y - 50, 15, 13, '#f4efe2', 4); };
PROPS.toyrocket = (g, x, y) => { P(g, [[x - 12, y + 20], [x - 12, y - 40], [x, y - 66], [x + 12, y - 40], [x + 12, y + 20]]); fillLine(g, '#ece8dc', 4, FC); g.fillStyle = '#c63a2f'; g.fillRect(x - 12, y - 18, 24, 10);
  for (const s of [-1, 1]) { P(g, [[x + s * 12, y + 4], [x + s * 26, y + 26], [x + s * 12, y + 20]]); fillLine(g, '#c63a2f', 3, FC); } };

export const CAST = {
  laika:    { name: 'Laika', kind: 'dog', coat: '#f8f6f2', patch: '#b9773f', harness: '#c9473c', collar: '#3d6fb5' },
  premier:  { name: 'The Premier', outfit: 'suit', top: '#3b3e4a', tie: '#c0392b', hairStyle: 'bald', weight: 1.12 },
  engineer: { name: 'Chief Engineer', outfit: 'overalls', top: '#d9d2c2', pants: '#4b6b4f', hat: 'flatcap', hatCol: '#4a4038', glasses: 'round' },
  doctor:   { name: 'The Doctor', outfit: 'lab', shirt: '#e5c158', hair: '#4a3222', goatee: '#4a3222' },
  seller:   { name: 'Paper Seller', outfit: 'apron', top: '#6a9e5b', hat: 'cap', hatCol: '#b52a32' },
  kidA:     { name: 'Doctor\'s kid', kid: true, outfit: 'hoodie', top: '#e8b23a', hairStyle: 'pigtails', hair: '#6b4226' },
  kidB:     { name: 'Doctor\'s kid', kid: true, outfit: 'tee', top: '#5aa6c9', hair: '#3a2a22' },
  scientist:{ name: '2002 Scientist', outfit: 'suit', top: '#2d5a8c', shirt: '#f6f3ee', tie: '#e5c158', hair: '#e6e1d8', glasses: 'round', moustache: '#e6e1d8' },
};
