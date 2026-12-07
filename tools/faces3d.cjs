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
export { face as __face, OUTFIT as __OUTFIT, RMOUTH as __RMOUTH, __M3D };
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
    for (const [name, o] of Object.entries(cfg.chars)) {
      for (const ex of cfg.exprs) {
        const c = document.createElement('canvas'); c.width = c.height = 600; const g = c.getContext('2d');
        g.translate(300, 300); g.scale(2, 2);                       // 1 head unit = 2 px; canvas spans head units [-150,150]
        g.translate(0, -8); g.scale(1.2, 1.2); g.translate(0, 8);
        R.__face(g, 0, 0, ex, 0, { moustache: o.moustache, goatee: o.goatee });
        outp[`face_${name}_${ex}`] = c.toDataURL('image/png');
        const curve = ['smile', 'smirk', 'grin', 'beam', 'laugh', 'smugsmile', 'wink'].includes(ex) ? 9 : ['stern', 'angry', 'think'].includes(ex) ? -5 : 2;
        const origO = R.__RMOUTH.o;
        for (const [suf, extra, m] of [['m1', { talk: 0.8 }, 'm1'], ['m2', { talk: 0.8 }, 'm2'], ['m3', { talk: 0.8 }, 'm3'], ['mo', { talk: 0.8 }, 'mo'], ['blink', { blink: true }, null]]) {
          if (m) R.__RMOUTH.o = (g3, x, y) => R.__M3D[m](g3, x, y, curve);
          const c2 = document.createElement('canvas'); c2.width = c2.height = 600; const g2 = c2.getContext('2d');
          g2.translate(300, 300); g2.scale(2, 2); g2.translate(0, -8); g2.scale(1.2, 1.2); g2.translate(0, 8);
          R.__face(g2, 0, 0, ex, 0, { moustache: o.moustache, goatee: o.goatee, ...extra });
          outp[`face_${name}_${ex}_${suf}`] = c2.toDataURL('image/png');
          R.__RMOUTH.o = origO;
        }
      }
      for (const side of ['front', 'back']) {                       // body front: OUTFIT painted in the rick body box (w 132, h 225)
        const c = document.createElement('canvas'); c.width = 512; c.height = 768; const g = c.getContext('2d');
        const BW = 66, BH = 225; g.scale(512 / 220, 768 / 330); g.translate(110, 330 / 2 + BH / 2 - 225 / 2);
        const b = { cx: 0, x0: -BW, x1: BW, y0: -BH / 2, y1: BH / 2, w: 2 * BW, h: BH };
        g.fillStyle = o.top || '#888'; g.fillRect(-200, -400, 400, 800);
        const oo = side === 'front' ? o : { top: o.top, pants: o.pants, outfit: 'tee' };
        R.__OUTFIT[side === 'front' ? (o.outfit || 'tee') : 'tee'](g, b, oo);
        if (side === 'back') { g.fillStyle = o.top || '#888'; g.fillRect(-200, -200, 400, 60 + 160); }   // no collar line on the back
        // extend the pants band to the bottom of the texture
        g.fillStyle = o.pants || "#3b3f52"; g.fillRect(-200, b.y1 - 62, 400, 400); g.fillStyle = "#2e211d"; g.fillRect(-200, b.y1 - 64, 400, 4);
        outp[`body_${name}_${side}`] = c.toDataURL('image/png');
      }
    }
    return outp;
  }, cfg);
  for (const [k, d] of Object.entries(res)) fs.writeFileSync(path.join(out, k + '.png'), Buffer.from(d.split(',')[1], 'base64'));
  await b.close(); console.log('wrote', Object.keys(res).length);
})();
