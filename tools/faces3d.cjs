// Render rick.js faces (+ outfit front/back) to transparent PNGs for the 3D characters.
// node faces.js <rick.js> <outdir> '<json cfg {exprs:[], chars:{name:{...outfit}}}>'
const { chromium } = require('playwright'); const fs = require('fs'), path = require('path');
const [rickPath, out, cfgS] = process.argv.slice(2); const cfg = JSON.parse(cfgS); fs.mkdirSync(out, { recursive: true });
const src = fs.readFileSync(rickPath, 'utf8') + '\nexport { face as __face, OUTFIT as __OUTFIT };\n';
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
        for (const [suf, extra] of [['talk', { talk: 0.8 }], ['blink', { blink: true }]]) {   // mouth-open and blink variants
          const c2 = document.createElement('canvas'); c2.width = c2.height = 600; const g2 = c2.getContext('2d');
          g2.translate(300, 300); g2.scale(2, 2); g2.translate(0, -8); g2.scale(1.2, 1.2); g2.translate(0, 8);
          R.__face(g2, 0, 0, ex, 0, { moustache: o.moustache, goatee: o.goatee, ...extra });
          outp[`face_${name}_${ex}_${suf}`] = c2.toDataURL('image/png');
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
