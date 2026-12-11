// Render rick.js faces (+ outfit front/back) to transparent PNGs for the 3D characters.
// node faces.js <rick.js> <outdir> '<json cfg {exprs:[], chars:{name:{...outfit}}}>'
const { chromium } = require('playwright'); const fs = require('fs'), path = require('path');
const [rickPath, out, cfgS] = process.argv.slice(2); const cfg = JSON.parse(cfgS); fs.mkdirSync(out, { recursive: true });
const MOUTHS = `
// talking mouths for the 3D faces (matched to the reference close-ups): a D-shaped opening, dark red inside,
// white top teeth, pink tongue, thick ink outline; corners follow the expression (up = happy, down = cross)
const __D = (g, x, y, w, d, c, teeth, tongue) => {
  const top = qc([x - w, y - c], [x, y + c * 0.5], [x + w, y - c], 16), bot = qc([x + w, y - c], [x, y + d * 1.9], [x - w, y - c], 16), pts = [...top, ...bot];
  P(g, pts); fillLine(g, "#5e1a20", 0);
  g.save(); P(g, pts); g.clip();
  if (tongue) ell(g, x + 2, y + d * 0.95, w * 0.62, d * 0.42, "#e2697a", 0);
  if (teeth) { g.fillStyle = "#ffffff"; g.beginPath(); top.forEach(([px, py], i) => (i ? g.lineTo(px, py + d * 0.3) : g.moveTo(px, py + d * 0.3))); [...top].reverse().forEach(([px, py]) => g.lineTo(px, py - 4)); g.closePath(); g.fill(); }
  g.restore(); P(g, pts); fillLine(g, null, 6, FC);
};
const __O = (g, x, y, w, d) => { ell(g, x, y + d * 0.55, w, d, "#5e1a20", 0); g.save(); g.beginPath(); g.ellipse(x, y + d * 0.55, w, d, 0, 0, Math.PI * 2); g.clip(); ell(g, x, y + d * 1.25, w * 0.8, d * 0.5, "#e2697a", 0); g.restore(); ell(g, x, y + d * 0.55, w, d, null, 6); };
const __M3D = {
  m1: (g, x, y, c) => __D(g, x, y + 4, 20, 10, c * 0.6, false, false),
  m2: (g, x, y, c) => __D(g, x, y + 2, 30, 20, c, true, true),
  m3: (g, x, y, c) => __D(g, x, y, 40, 31, c * 1.2, true, true),
  mo: (g, x, y, c) => __O(g, x, y + 2, 15, 19),
};
// detailed eyes for the 3D faces (matched to the reference): white eyeball + ink outline + dark pupil; lids shape the mood
const __SKIN = "#f8f6f2";
const __ball = (g, x, y, rx, ry) => ell(g, x, y, rx, ry, "#ffffff", 5);
const __lid = (g, x, y, rx, ry, s, ly, slant) => {     // skin-coloured lid over the top of the eyeball + heavy lid line
  const a = [x - rx - 3, y + ly - slant * s * -1], b = [x + rx + 3, y + ly + slant * s * -1];
  const a2 = [x - s * (rx + 3), y + ly + slant], b2 = [x + s * (rx + 3), y + ly - slant];
  g.save(); g.beginPath(); g.ellipse(x, y, rx + 0.5, ry + 0.5, 0, 0, Math.PI * 2); g.clip();
  P(g, [a2, b2, [b2[0], y - ry - 8], [a2[0], y - ry - 8]]); g.fillStyle = __SKIN; g.fill(); g.restore();
  g.beginPath(); g.ellipse(x, y, rx, ry, 0, 0, Math.PI * 2); g.lineWidth = 5; g.strokeStyle = FC; g.stroke();
  line(g, [a2, b2], 7, FC);
};
// 2026-12 (railroad reference): small solid ink dot eyes, no eyeball whites except on shock; lids are a heavy ink bar
// across a clipped dot (deadpan / smug / mad). The attitude comes from the thick angled brows (browW 12, set lower).
const __dotlid = (g, x, y, s, cut, slant, rx = 9, ry = 12) => {
  g.save(); g.beginPath(); g.moveTo(x - 30, y + cut + slant * s); g.lineTo(x + 30, y + cut - slant * s); g.lineTo(x + 30, y + 40); g.lineTo(x - 30, y + 40); g.closePath(); g.clip();
  ell(g, x, y + 3, rx, ry, FC, 0); g.restore();
  line(g, [[x - 14, y + cut + slant * s * 0.47], [x + 14, y + cut - slant * s * 0.47]], 7, FC);
};
EYES.dot = (g, x, y) => ell(g, x, y + 3, 8.5, 12, FC, 0);
EYES.ring = (g, x, y) => { __ball(g, x, y, 19, 19); ell(g, x, y + 1, 5, 5, FC, 0); };
EYES.half = (g, x, y, s) => __dotlid(g, x, y, s, -1, 0);
EYES.smug = (g, x, y, s) => __dotlid(g, x, y, s, 2, -2.5);
EYES.mad = (g, x, y, s) => __dotlid(g, x, y, s, 0, 6);
FACES.angry = { ...FACES.angry, eyes: ['mad', 'mad'] }; FACES.fume = { ...FACES.fume, eyes: ['mad', 'mad'] };
const __glasses = (g, o) => { if (o.glasses !== 'round') return; for (const sx of [-1, 1]) ell(g, sx * 33, -14, 27, 25, 'rgba(255,255,255,0.18)', 4.5); line(g, [[-7, -16], [7, -16]], 4.5); for (const sx of [-1, 1]) line(g, [[sx * 60, -18], [sx * 92, -24]], 4.5); };
export { __glasses };
const __vein = (g, x, y) => { g.save(); g.translate(x, y); g.scale(0.8, 0.8); g.translate(-x, -y); for (const [dx, dy, r] of [[-1, -1, 0.6], [1, -1, 2.2], [1, 1, 3.8], [-1, 1, 5.4]]) line(g, qc([x + dx * 4, y + dy * 4], [x + dx * 14 * Math.cos(r), y + dy * 14 * Math.sin(r)], [x + dx * 13, y + dy * 3]), 4.5, "#d8262a"); g.restore(); };
export { face as __face, OUTFIT as __OUTFIT, RMOUTH as __RMOUTH, PROPS as __PROPS, FACES as __FACES, __M3D, __vein };
`;
const src = fs.readFileSync(rickPath, 'utf8') + MOUTHS;
(async () => {
  const b = await chromium.launch(); const p = await b.newPage();
  p.on('pageerror', e => console.log('ERR', e.message)); p.on('console', m => console.log(m.text()));
  await p.route('http://x.local/**', r => { const u = new URL(r.request().url()).pathname;
    r.fulfill({ body: u === '/rick.js' ? src : '<html><body></body></html>', contentType: u.endsWith('.js') ? 'text/javascript' : 'text/html' }); });
  await p.goto('http://x.local/index.html');
  const res = await p.evaluate(async (cfg) => {
    const R = await import('/rick.js'); const outp = {};
    if (cfg.exprs === 'all') cfg.exprs = Object.keys(R.__FACES);
    for (const pr of cfg.props || []) { if (!R.__PROPS[pr]) { console.log('no prop', pr); continue; }
      const c = document.createElement('canvas'); c.width = c.height = 600; const g = c.getContext('2d'); g.translate(300, 300); g.scale(2, 2); R.__PROPS[pr](g, 0, 0); outp[`prop_${pr}`] = c.toDataURL('image/png'); }
    for (const [name, o] of Object.entries(cfg.chars)) {
      for (const ex of cfg.exprs) {
        const c = document.createElement('canvas'); c.width = c.height = 600; const g = c.getContext('2d');
        g.translate(300, 300); g.scale(2, 2);                       // 1 head unit = 2 px; canvas spans head units [-150,150]
        g.translate(0, -8); g.scale(1.2, 1.2); g.translate(0, 8);
        R.__face(g, 0, 0, ex, 0, { moustache: o.moustache, goatee: o.goatee, browW: 12, browUp: 33 }); if (ex === 'angry' || ex === 'fume') R.__vein(g, -58, -44);
        g.setTransform(1, 0, 0, 1, 0, 0); g.translate(300, 300); g.scale(2, 2); R.__glasses(g, o);
        outp[`face_${name}_${ex}`] = c.toDataURL('image/png');
        const curve = ['smile', 'smirk', 'grin', 'beam', 'laugh', 'smugsmile', 'wink'].includes(ex) ? 9 : ['stern', 'angry', 'think', 'fume', 'deadpan', 'unimpressed'].includes(ex) ? -6 : 2;
        const origO = R.__RMOUTH.o;
        for (const [suf, extra, m] of [['m1', { talk: 0.8 }, 'm1'], ['m2', { talk: 0.8 }, 'm2'], ['m3', { talk: 0.8 }, 'm3'], ['mo', { talk: 0.8 }, 'mo'], ['blink', { blink: true }, null]]) {
          if (m) R.__RMOUTH.o = (g3, x, y) => R.__M3D[m](g3, x, y, curve);
          const c2 = document.createElement('canvas'); c2.width = c2.height = 600; const g2 = c2.getContext('2d');
          g2.translate(300, 300); g2.scale(2, 2); g2.translate(0, -8); g2.scale(1.2, 1.2); g2.translate(0, 8);
          R.__face(g2, 0, 0, ex, 0, { moustache: o.moustache, goatee: o.goatee, browW: 12, browUp: 33, ...extra }); if (ex === 'angry' || ex === 'fume') R.__vein(g2, -58, -44);
          g2.setTransform(1, 0, 0, 1, 0, 0); g2.translate(300, 300); g2.scale(2, 2); R.__glasses(g2, o);
          outp[`face_${name}_${ex}_${suf}`] = c2.toDataURL('image/png');
          R.__RMOUTH.o = origO;
        }
      }
      for (const side of ['front', 'back']) {                       // body front: OUTFIT painted in the rick body box (w 132, h 225)
        const c = document.createElement('canvas'); c.width = 512; c.height = 768; const g = c.getContext('2d');
        const BW = 66, BH = 225; g.scale(512 / 220, 768 / 330); g.translate(110, 330 / 2 + BH / 2 - 225 / 2);
        const b = { cx: 0, x0: -BW, x1: BW, y0: -BH / 2, y1: BH / 2, w: 2 * BW, h: BH };
        g.fillStyle = o.top || '#888'; g.fillRect(-200, -400, 400, 800);
        const oo = side === 'front' ? o : o.pants ? { top: o.top, pants: o.pants, outfit: 'tee' } : { ...o, num: undefined };
        R.__OUTFIT[side === 'front' || !o.pants ? (o.outfit || 'tee') : 'tee'](g, b, oo);
        if (side === 'back' && o.top) { g.fillStyle = o.top; g.fillRect(-200, -200, 400, 60 + 160); }   // no collar line on the back
        // extend the pants band to the bottom of the texture
        if (o.pants) { g.fillStyle = o.pants; g.fillRect(-200, b.y1 - 62, 400, 400); g.fillStyle = "#2e211d"; g.fillRect(-200, b.y1 - 64, 400, 4); }
        else {   // dresses / coats: continue the outfit's own bottom colour downwards
          const m = g.getTransform(), px = m.transformPoint({ x: 0, y: b.y1 - 12 }), d = g.getImageData(Math.round(px.x) + 30, Math.round(px.y), 1, 1).data;
          g.fillStyle = `rgb(${d[0]},${d[1]},${d[2]})`; g.fillRect(-200, b.y1 - 6, 400, 400); }
        outp[`body_${name}_${side}`] = c.toDataURL('image/png');
      }
    }
    return outp;
  }, cfg);
  for (const [k, d] of Object.entries(res)) fs.writeFileSync(path.join(out, k + '.png'), Buffer.from(d.split(',')[1], 'base64'));
  await b.close(); console.log('wrote', Object.keys(res).length);
})();
