// ---------- Pick Six project additions (same locked Ricks look: thick FC ink, soft shade, big oval head, Ricks faces) ----------
// horse(g, o, opts): a four-legged Ricks-style racehorse. Origin = ground under the chest, facing +x (flip with g.scale(-1, 1)).
// o:    { coat, mane, blaze, cloth, clothText, sock }
// opts: { expr, look, blink, talk, gallop (0..1 leg phase, null = standing), swish (-1..1 tail), headTilt, neck (deg, + = head up) }
export const horse = (g, o = {}, opts = {}) => {
  const { expr = "neutral", look = 0, swish = 0, headTilt = 0, neck = 0 } = opts;
  const coat = o.coat ?? "#9a6438", mane = o.mane ?? "#2a1d16", dark = mulc(coat, 0.8), LEG = 12;
  const legTop = -170, bodyCy = -226, gal = opts.gallop ?? null;
  // tail (behind): long hanging brush that swishes
  const tb = [-150, bodyCy - 34], tc = [-206 - swish * 12, bodyCy + 10], te = [-176 + swish * 40, bodyCy + 96];
  limbStroke(g, qc(tb, tc, te, 12), 30, 12, FC); limbStroke(g, qc(tb, tc, te, 12), 20, 5, mane);
  // legs: long, smooth, outlined coat-colour legs with dark hooves; far pair darker
  const leg = (x, ph, near, front) => {
    const sn = gal == null ? 0 : Math.sin(2 * Math.PI * ph), up = gal == null ? 0 : Math.max(0, sn) * 46, sw = sn * (front ? 34 : 26);
    const pts = qc([x, legTop - 20], [x + sw * 0.5 + (front ? 4 : -12), -100 - up * 0.5], [x + sw, -16 - up], 10), foot = pts[pts.length - 1];
    limbStroke(g, pts, 34, 24, FC); limbStroke(g, pts, 22, 13, near ? coat : dark);
    if (o.sock && near && !front) limbStroke(g, pts.slice(-4), 15, 13, "#f4efe6");
    P(g, [[foot[0] - 17, foot[1] - 6], [foot[0] + 17, foot[1] - 6], [foot[0] + 19, foot[1] + 12], [foot[0] - 19, foot[1] + 12]]); fillLine(g, "#2a2226", 3, FC);
  };
  const ph = (k) => (gal == null ? 0 : gal + k);
  leg(-104, ph(0.5), false, false); leg(92, ph(0.25), false, true);
  // neck: thick outlined stroke from the chest up under the head, with the mane along its back edge
  const nr = (neck - headTilt * 0.3) * D2R, hx = 196 + Math.sin(nr) * -20, hy = -436 - Math.sin(nr) * 30;
  const npts = qc([96, bodyCy - 10], [128, -330], [hx - 34, hy + 40], 12);
  limbStroke(g, npts, 112, 84, FC); limbStroke(g, npts, 92, 66, coat);
  limbStroke(g, qc([62, bodyCy - 58], [92, -360], [hx - 76, hy - 40], 12), 26, 16, mane);
  // body: long barrel
  const body = sup(-14, bodyCy, 150, 70, 2.3, 2.1, 80);
  softShade(g, body, -14, bodyCy, 150, coat, dark);
  clip(g, body, () => {
    if (o.cloth) { P(g, [[-74, bodyCy - 80], [44, bodyCy - 80], [52, bodyCy + 34], [-82, bodyCy + 34]]); g.fillStyle = o.cloth; g.fill();
      line(g, [[-82, bodyCy + 34], [52, bodyCy + 34]], 4, FC); line(g, [[-74, bodyCy - 66], [44, bodyCy - 66]], 9, "#f4efe6");
      if (o.clothText) { g.fillStyle = "#ffffff"; g.font = "bold 46px sans-serif"; g.textAlign = "center"; g.fillText(o.clothText, -16, bodyCy + 8); g.textAlign = "start"; } }
  });
  inkRing(g, body, 11, 0.35, Math.PI * 0.5, FC);
  if (o.cloth) { P(g, sup(-18, bodyCy - 78, 54, 14, 2, 2)); fillLine(g, "#5a3a22", 4, FC); }      // saddle
  leg(-80, ph(0), true, false); leg(116, ph(0.75), true, true);
  // head: a real horse head (long coat-coloured face, pale muzzle, white blaze), tipped forward so the muzzle points ahead.
  // Ricks parts kept: thick FC ink, soft shade, dot eyes on white, Ricks brows and mouths, so expressions match the human cast.
  const F = FACES[expr] ?? FACES.neutral, light = mulc(coat, 1.22), lx = look * 7;
  g.save(); g.translate(hx + 10, hy + 6); g.scale(0.92, 0.92); g.rotate((-30 + headTilt) * D2R);
  for (const s of [-1, 1]) { const e = [[s * 30, -82], [s * 50, -170], [s * 74, -74]]; P(g, e); softShade(g, e, s * 52, -110, 50, coat, dark); inkRing(g, e, 10, 0.3, Math.PI * 0.5, FC);
    P(g, [[s * 38, -86], [s * 50, -146], [s * 64, -84]]); g.fillStyle = mulc(coat, 0.62); g.fill(); }
  const hp = [...qc([-78, -20], [-86, -96], [0, -100], 8), ...qc([0, -100], [86, -96], [78, -20], 8),
              ...qc([78, -20], [62, 60], [64, 118], 8), ...qc([64, 118], [0, 196], [-64, 118], 10), ...qc([-64, 118], [-62, 60], [-78, -20], 8)];
  softShade(g, hp, 0, 20, 140, coat, dark);
  clip(g, hp, () => {
    if (o.blaze !== false) { P(g, [[-14, -96], [14, -96], [20, -40], [8, 60], [16, 110], [-16, 110], [-8, 60], [-20, -40]]); g.fillStyle = "#fbf6ee"; g.fill(); }   // blaze
    P(g, sup(0, 132, 84, 62, 2.2, 2.2, 60)); g.fillStyle = light; g.fill();                                                          // muzzle
  });
  inkRing(g, hp, 12, 0.35, Math.PI * 0.5, FC);
  line(g, qc([-62, 96], [0, 80], [62, 96]), 4, mulc(coat, 0.7));
  limbStroke(g, qc([-40, -92], [0, -132], [34, -94], 8), 30, 16, mane);                                  // forelock
  // eyes: white Ricks eye patches set wide on the forehead, Ricks eye kinds + brows on top
  [-1, 1].forEach((s, i) => {
    ell(g, s * 44 + lx * 0.4, -20, 28, 32, "#ffffff", 7);
    const ek = opts.blink && !["dash", "happy", "chev", "wink"].includes(F.eyes[i]) ? "dash" : F.eyes[i];
    g.save(); g.translate(s * 44 + lx, -20); g.scale(0.9, 0.9); EYES[ek](g, 0, 0, s); g.restore();
    const [di, dout, arch] = F.brows[i], a2 = [s * 20 + lx, -66 + di], b2 = [s * 66 + lx, -64 + dout];
    line(g, qc(a2, [(a2[0] + b2[0]) / 2, (a2[1] + b2[1]) / 2 - arch], b2), 11, mane);
  });
  for (const s of [-1, 1]) { P(g, sup(s * 30 + lx * 0.3, 98, 10, 13, 2, 2)); g.fillStyle = FC; g.fill(); }   // nostrils
  g.save(); g.translate(lx * 0.4, 122); g.scale(0.85, 0.8); RMOUTH[opts.talk ? (opts.talk > 0.5 ? "o" : "small") : F.mouth](g, 0, 0); g.restore();
  g.restore();
};

// Pick Six betting slip: PROPS.ticket(g, x, y, {won})
PROPS.ticket = (g, x, y, o = {}) => {
  P(g, [[x - 34, y - 50], [x + 34, y - 54], [x + 38, y + 50], [x - 30, y + 54]]); fillLine(g, "#f6f1e2", 4, FC);
  g.fillStyle = "#c62f2f"; g.font = "bold 15px sans-serif"; g.textAlign = "center"; g.fillText("PICK 6", x + 2, y - 30);
  for (let i = 0; i < 6; i++) { const yy = y - 14 + i * 11; line(g, [[x - 22, yy], [x + 4, yy - 1]], 3, "#8a847a"); g.fillStyle = i < 4 ? "#2a7a4a" : "#1f4fa8"; g.fillRect(x + 12, yy - 4, i < 4 ? 8 : 16, 6); }
  if (o.won) { g.fillStyle = "#e0a01a"; g.font = "bold 18px sans-serif"; g.fillText("$$$", x + 2, y + 66); }
  g.textAlign = "start";
};
// Racing binoculars: PROPS.binoculars(g, x, y)
PROPS.binoculars = (g, x, y) => { for (const s of [-1, 1]) { P(g, sup(x + s * 16, y, 14, 22, 3, 3)); fillLine(g, "#2a2a30", 4, FC); ell(g, x + s * 16, y - 20, 11, 5, "#8fc4e8", 3); } line(g, [[x - 4, y - 6], [x + 4, y - 6]], 6, FC); };

export const CAST = {
  chris:    { name: 'Chris (the coder)', outfit: 'hoodie', top: '#3a5a8f', hairStyle: 'curly', hair: '#5a3a24', glasses: 'round' },
  derrick:  { name: 'Derrick (the bettor)', outfit: 'tee', top: '#e0763a', hat: 'cap', hatCol: '#2a7a4a', goatee: '#2a1d16' },
  glen:     { name: 'Glen (the friend)', outfit: 'tee', top: '#8a3a7a', hairStyle: 'spiky', hair: '#d8a640', weight: 1.1 },
  clerk:    { name: 'OTB clerk', outfit: 'suit', top: '#2f8f8a', shirt: '#f6f3ee', tie: '#e0a01a', hairStyle: 'long', hair: '#8a4a2a' },
  official: { name: 'Racing official', outfit: 'suit', top: '#8a6a3a', shirt: '#f6f3ee', tie: '#2f5aa0', hat: 'fedora', hatCol: '#5a4632', moustache: '#3a2a22' },
  jockey:   { name: 'Jockey', outfit: 'tee', top: '#f2c230', hat: 'cap', hatCol: '#d23a3a', kid: true },
  volponi:  { name: 'Volponi (43-1)', kind: 'horse', coat: '#9a6438', mane: '#2a1d16', cloth: '#1f6a3a', clothText: 'V', sock: true },
};
