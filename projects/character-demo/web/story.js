// Character demo: two shots on the kit's example sets (blender/parts/d_sets_example.py), 9:16, 30 fps, 7 s.
//  street (0-104):  Mo walks along the sidewalk, stops and waves; Pip turns, spots him and grins; both beam.
//  study (105-209): Dr. Vale thinks by the desk, points at the globe, then a shocked pop with arms up.
// Coordinates are three.js Y-up metres; the study set sits at X = 60 (SET_X in d_sets_example.py).
import { M, clamp, camFromKeys, idle, blinkAt, walk, q } from './motion.js';
import { CAST } from './cast.js';

export const FPS = 30, TOTAL = 210, XF = 8;
export const SHOTS = [
  { id: 'street', a: 0, b: 104, set: 'street' },
  { id: 'study', a: 105, b: 209, set: 'study' },
];
export const shotAt = (f) => SHOTS.find((s) => f >= s.a && f <= s.b) || SHOTS[SHOTS.length - 1];

// ---------- camera ----------
const CAM = {
  street: [
    { f: 0, pos: [1.0, 1.05, 4.2], look: [1.9, 1.3, -3.1], fov: 52 },
    { f: 104, pos: [3.3, 0.95, 3.2], look: [2.9, 1.2, -3.1], fov: 44, path: [[2.1, 1.05, 3.9]] },
  ],
  study: [
    { f: 97, pos: [58.3, 1.7, 2.5], look: [60.5, 1.05, -1.4], fov: 46 },
    { f: 209, pos: [62.3, 1.3, 1.5], look: [60.7, 1.0, -1.4], fov: 36, path: [[60.2, 1.5, 2.6]] },
  ],
};
export const camAt = (f, sid = shotAt(f).id) => camFromKeys(CAM[sid], f, { creep: 0.0008, kicks: sid === 'study' ? [{ f: 167, a: 0.012 }] : [] });
export const dofAt = (f, sid = shotAt(f).id) => ({ focus: sid === 'street' ? 5.5 : 4.2, cinf: 0 });

// ---------- actors (2D cards) ----------
// The export canvas is 600 x 1000 units; card bottom sits ~2.5% below the ground, so feet go at y = 975.
const K = 1.25;
const card = (T, who, opts, pos, s = 0.62, flip = false) => ({
  key: JSON.stringify([who, opts, flip]),
  draw: (p) => { const g = p.g; g.save(); g.translate(300, 975); g.scale(flip ? -K : K, K); T.rick(g, CAST[who], opts); g.restore(); },
  x: pos[0], y: pos[1], z: pos[2], s,
});
const life = (f, seed) => { const i = idle(f, seed); return { bob: i.bob * 1.6, headTilt: Math.round(i.headTilt), blink: blinkAt(f, seed) }; };

export const actorsAt = (f, T, sid = shotAt(f).id) => {
  const out = [];
  if (sid === 'street') {
    const SW = 0.12;                                         // sidewalk top
    // Mo: walk in (0-44), settle, wave (48-84), then a happy thumbs-up
    const w = walk(Math.min(f, 44), 0, 1.6, 0.8), mx = -0.2 + Math.min(w.dist, 2.35);
    const moving = f < 44, mL = life(f, 3);
    const waveT = q(0.5 + 0.5 * Math.sin(f * 0.55), 1);
    const mo = {
      expr: f < 48 ? 'smile' : f < 84 ? 'grin' : 'beam', look: 0.5, blink: mL.blink, headTilt: mL.headTilt,
      walk: moving ? q(w.phase * 20, 0) / 20 : null,
      L: 'hang', R: f >= 48 && f < 84 ? { a: 'up', b: 'wave', t: waveT } : f >= 84 ? 'thumb' : 'hang',
      squash: f >= 84 && f < 92 ? q(0.06 * Math.sin((f - 84) / 8 * Math.PI), 2) : 0,
    };
    const moBob = moving ? Math.abs(Math.sin(w.phase * 2 * Math.PI)) * 0.03 : mL.bob;
    out.push(card(T, 'mo', mo, [mx, SW + moBob, -3.0]));
    // Pip: looking away, notices the wave (~58), turns and grins, beams with Mo
    const pL = life(f, 7), notice = f >= 58;
    const pip = {
      expr: !notice ? 'bored' : f < 66 ? 'shock' : f < 84 ? 'grin' : 'laugh', look: notice ? -0.6 : 0.7, blink: notice ? 0 : pL.blink,
      headTilt: notice ? -4 : pL.headTilt, L: f >= 84 ? 'wave' : 'hang', R: notice ? 'hip' : 'hang',
      squash: f >= 58 && f < 66 ? q(-0.07 * Math.sin((f - 58) / 8 * Math.PI), 2) : 0,
    };
    out.push(card(T, 'pip', pip, [3.6, SW + pL.bob, -3.35], 0.6));
  } else {
    // Dr. Vale: think (105-139), point at the globe (140-166), shock pop (167+)
    const vL = life(f, 11), t = f - 105;
    const pop = t >= 62 ? M.spring((t - 62) / 30, 2.5, 6) : 0;
    const vale = {
      expr: t < 35 ? 'think' : t < 62 ? 'smirk' : 'shock', look: t < 35 ? 0.4 : -0.8, blink: t < 62 ? vL.blink : 0,
      headTilt: t < 35 ? 6 + vL.headTilt : t < 62 ? -3 : 0,
      L: t < 35 ? 'hang' : t < 62 ? 'point' : 'up', R: t < 35 ? 'chin' : t < 62 ? 'hip' : 'up',
      squash: t >= 62 ? q(0.12 * (1 - pop), 2) : 0,
    };
    const jump = t >= 62 ? Math.max(0, Math.sin(clamp((t - 62) / 10) * Math.PI)) * 0.12 : 0;
    out.push(card(T, 'vale', vale, [61.05, vL.bob + jump, -1.25], 0.64));
  }
  return out;
};
