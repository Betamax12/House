// "The Space Dog the Soviets Said Was Fine": 37-shot timeline (Claude/timeline.md), timed to work/voice_final.wav (70.75 s, 2,123 frames).
// World coordinates: three.js Y-up metres. Set X offsets: pad 0, office 120, shop 240, street 360, flat 480, orbit 600, cabin 720, hall 840, lot 960.
// Shots that change set end in an 8-frame moving dissolve (xf), except the two planned hard cuts (into shots 4 and 21).
import { M, clamp, lerp, ramp, camFromKeys, idle, blinkAt, walk, q } from './motion.js';
import { CAST } from './cast.js';

export const FPS = 30, TOTAL = 2123;
const sh = (id, a, b, set, xf = 0) => ({ id, a, b, set, xf });
export const SHOTS = [
  sh('s01', 0, 43, 'pad'), sh('s02', 44, 118, 'pad', 8), sh('s03', 119, 188, 'street'), sh('s04', 189, 221, 'cabin', 8),
  sh('s05', 222, 284, 'office'), sh('s06', 285, 329, 'office'), sh('s07', 330, 379, 'office'), sh('s08', 380, 422, 'office'),
  sh('s09', 423, 488, 'office'), sh('s10', 489, 563, 'office', 8), sh('s11', 564, 590, 'shop'), sh('s12', 591, 659, 'shop'),
  sh('s13', 660, 689, 'shop', 8), sh('s14', 690, 758, 'street'), sh('s15', 759, 797, 'street'), sh('s16', 798, 857, 'street'),
  sh('s17', 858, 896, 'street', 8), sh('s18', 897, 989, 'flat', 8), sh('s19', 990, 1076, 'shop', 8), sh('s20', 1077, 1118, 'flat'),
  sh('s21', 1119, 1148, 'pad'), sh('s22', 1149, 1175, 'pad', 8), sh('s23', 1176, 1223, 'street'), sh('s24', 1224, 1259, 'street'),
  sh('s25', 1260, 1301, 'street'), sh('s26', 1302, 1319, 'street', 8), sh('s27', 1320, 1415, 'orbit', 8), sh('s28', 1416, 1466, 'hall'),
  sh('s29', 1467, 1538, 'hall'), sh('s30', 1539, 1604, 'hall', 8), sh('s31', 1605, 1688, 'cabin', 8), sh('s32', 1689, 1757, 'lot'),
  sh('s33', 1758, 1850, 'lot', 8), sh('s34', 1851, 1925, 'orbit'), sh('s35', 1926, 1997, 'orbit'), sh('s36', 1998, 2027, 'orbit', 8),
  sh('s37', 2028, 2122, 'street_night'),
];
export const shotAt = (f) => SHOTS.find((s) => f >= s.a && f <= s.b) || SHOTS[SHOTS.length - 1];
const byId = (id) => SHOTS.find((s) => s.id === id);

// ---------- story physics shared with the Blender sets (same formulas as sets_laika.py) ----------
const LAUNCH1 = { ignite: -6, lift: 6 }, LAUNCH2 = { ignite: 1138, lift: 1150 };
const rocketY = (f, L) => { const r = Math.max(0, f - L.lift) / 30; return 0.5 * 9 * r * r + 2 * r; };
const CARL0 = 1770;
const carPos = (f) => { const lt = Math.max(0, f - CARL0) / 30; return [960, 0.5 * 12 * lt * lt, -2.5 - 3 * lt * lt, Math.min(0.6, lt * 0.8)]; };
const NOSE = (f, L) => [0, rocketY(f, L) + 31.6, -1 + 1.06];

export const fxAt = (f, sid = shotAt(f).id) => {
  const S = byId(sid), n = +sid.slice(1);
  if (S.set === 'pad') return n >= 21 ? { ...LAUNCH2, nov3: n === 21 ? M.easeIn(ramp(f, 1122, 1145)) : 1 } : { ...LAUNCH1, nov3: 0 };
  if (S.set === 'office') return { pages: n === 7 ? ramp(f, 340, 376) : 0, toyhide: n >= 5 && f >= 246 ? 1 : 0 };
  if (S.set === 'shop') return { drum: n === 12 ? ramp(f, 600, 650) : n === 13 ? 1 : 0 };
  if (S.set === 'street') return { papers: n === 3 ? ramp(f, 119, 188) : n === 23 ? ramp(f, 1176, 1223) : -1, tram: -999 };
  if (S.set === 'street_night') return { star: ramp(f, 2034, 2112) };
  if (S.set === 'hall') return { beam: n === 28 ? 1 : n === 29 ? lerp(1, 0.15, M.smooth(ramp(f, 1467, 1500))) : 0.15 };
  if (S.set === 'cabin') return { heat: n === 31 ? M.smooth(ramp(f, 1612, 1682)) : 0.25 };
  if (S.set === 'lot') return { carlaunch: Math.max(0, f - CARL0) / 30 };
  if (S.set === 'orbit') return { caprot: n === 27 ? 0 : 1, counter: n === 35 ? ramp(f, 1936, 1956) : 0, fall: n === 36 ? M.easeIn(ramp(f, 1999, 2027)) : 0 };
  return {};
};

// ---------- cameras ----------
// key = [frame, pos, look, fov, roll?, ease?]. Within a set the first key of a shot repeats the previous shot's last pose,
// so every composition change inside a set is a fast eased camera move (no cut).
const K = (f, pos, look, fov, roll = 0, ease = 'smooth', path) => ({ f, pos, look, fov, roll, ease, path });
const CAM = {
  s01: [K(0, [7, 1.2, 9], [0, 3, -1], 58, -2), K(43, [6, 9, 15], [0, 14, -1], 55, 1, 'easeOut')],
  s02: null,  // follows the rocket (see camAt)
  s03: [K(119, [363.9, 2.0, -2.2], [363.7, 1.6, -3.8], 34, 2), K(150, [364.2, 1.8, 0.2], [364.2, 1.5, -4.0], 46, 0, 'easeOut'), K(188, [364.5, 1.7, 1.6], [364.4, 1.4, -4.2], 50, -1)],
  s04: [K(189, [720, 0.95, 2.3], [720, 0.7, -0.4], 46, 0), K(221, [720.1, 0.86, 1.6], [720, 0.68, -0.4], 44, 1.5)],
  s05: [K(222, [120.15, 1.1, -0.9], [120.02, 1.0, -1.45], 30, 0), K(246, [120.7, 1.6, 1.9], [120.25, 1.35, -2.0], 48, -1, 'easeOut'), K(284, [121.0, 1.55, 1.6], [120.3, 1.4, -2.1], 46, 1)],
  s06: [K(297, [120.45, 2.25, -2.0], [120.2, 2.2, -4.4], 42, -2, 'easeOut'), K(329, [120.35, 2.2, -2.2], [120.25, 2.2, -4.4], 40, 1)],
  s07: [K(339, [121.35, 2.0, -0.9], [120.4, 2.05, -4.2], 50, 2, 'easeOut'),   // pull back from the calendar macro: face + flipping calendar together (no cropped face)
          K(379, [121.6, 1.6, -1.5], [120.6, 1.45, -3.9], 46, -1, 'smooth', [[122.4, 1.6, -1.6]])],
  s08: [K(392, [118.5, 2.2, 3.7], [120.8, 1.25, -1.4], 56, -1.5, 'easeOut'), K(422, [118.8, 2.1, 3.4], [120.9, 1.25, -1.3], 55, 1)],
  s09: [K(435, [123.6, 1.6, 2.6], [121.0, 1.45, -1.6], 46, 2, 'easeOut'), K(488, [124.1, 1.7, 3.3], [121.0, 1.45, -1.6], 50, -1)],   // pull back to the whole panicking group
  s10: [K(501, [122.5, 1.65, -2.3], [120.75, 1.45, -3.85], 42, -2, 'easeOut', [[123.2, 1.7, -0.6]]), K(563, [122.75, 1.72, -1.6], [120.75, 1.45, -3.85], 48, 2)],
  s11: [K(564, [236.4, 1.3, 2.2], [239.4, 1.0, -0.6], 50, -2), K(590, [237.1, 1.4, 2.7], [239.7, 1.0, -0.5], 50, 1)],
  s12: [K(603, [244.5, 1.95, 5.7], [241.6, 1.2, 0.85], 30, 1.5, 'easeOut'), K(659, [243.9, 1.85, 4.7], [241.4, 1.15, 0.8], 48, -1)],   // pull back as the drum slides in
  s13: [K(670, [241.7, 1.95, 2.6], [241.3, 1.1, 0.9], 36, -1.5, 'easeOut'), K(689, [241.6, 1.9, 2.4], [241.3, 1.1, 0.9], 34, 1)],
  s14: [K(690, [356.0, 5.5, 2.0], [356.0, 3.0, -5.0], 52, 2), K(714, [355.0, 1.3, -1.0], [356.2, 0.8, -5.6], 50, -1, 'easeOut'), K(758, [354.8, 1.25, -1.4], [356.0, 0.8, -5.6], 48, 1)],
  s15: [K(771, [357.0, 0.75, -4.2], [356.75, 0.6, -5.6], 36, 2, 'easeOut'), K(797, [356.95, 0.72, -4.4], [356.75, 0.6, -5.6], 34, -1)],
  s16: [K(812, [357.55, 0.95, -3.55], [356.8, 0.62, -5.5], 44, -2, 'easeOut'), K(857, [358.1, 1.45, -2.0], [356.85, 0.8, -5.5], 52, 1)],   // stay on Laika shivering, slow pull back into the blizzard
  s17: [K(866, [357.2, 1.4, -0.6], [356.8, 1.2, -5.2], 54, 1, 'easeOut'), K(896, [357.2, 1.6, -0.9], [357.0, 9.0, -12.0], 60, -2, 'easeIn')],
  s18: [K(897, [483.4, 1.5, 3.1], [478.8, 1.0, 0.2], 56, -1.5), K(944, [482.7, 1.3, 2.6], [479.3, 0.9, 0.6], 50, 1), K(989, [482.3, 1.3, 2.4], [479.6, 0.9, 0.7], 48, -1)],
  s19: [K(990, [235.65, 2.05, -6.95], [235.8, 2.03, -7.7], 30, 0), K(1040, [236.4, 1.85, -5.4], [235.4, 1.95, -7.6], 44, -1.5, 'easeOut'), K(1076, [236.9, 1.7, -4.6], [235.2, 1.9, -7.6], 50, 1)],
  s20: [K(1077, [481.7, 1.5, 0.3], [480.3, 1.35, -3.0], 44, -1), K(1118, [481.2, 1.5, -0.6], [480.3, 1.4, -3.0], 40, 1.5)],
  s21: [K(1119, [12.05, 1.62, 5.4], [12.0, 1.6, 4.0], 36, 0), K(1130, [12.15, 1.68, 5.9], [12.0, 1.65, 4.0], 40, 1), K(1148, [16.0, 3.0, 14.0], [0.0, 10.0, -1.0], 56, 2, 'easeOut')],   // whip lands on the rocket = s22's first frame
  s22: null,  // whips up with the second liftoff (see camAt)
  s23: [K(1176, [364.6, 4.0, -1.0], [364.6, 2.6, -4.0], 55, 2), K(1223, [365.2, 1.7, 0.6], [364.6, 1.4, -4.2], 52, -1, 'easeOut')],
  s24: [K(1234, [364.0, 1.6, -2.2], [363.6, 1.5, -3.8], 36, -1.5, 'easeOut'), K(1259, [364.3, 1.7, -1.1], [363.6, 1.45, -3.8], 44, 1)],   // headline close, pull back to the shouting seller
  s25: [K(1272, [367.6, 1.6, -1.8], [366.4, 1.4, -4.0], 42, 2, 'easeOut', [[366.2, 1.8, -1.2]]), K(1301, [367.9, 1.65, -1.0], [366.4, 1.4, -4.0], 46, -1)],
  s26: [K(1308, [365.9, 1.7, -1.4], [365.3, 1.5, -3.5], 38, 0, 'easeOut'), K(1319, [365.85, 1.68, -1.55], [365.3, 1.5, -3.5], 36, 1)],
  s27: [K(1320, [601.3, -0.4, 2.3], [599.95, -0.6, 1.0], 38, 0), K(1370, [604.0, 1.2, 6.5], [600, -0.6, 0], 52, -2, 'easeOut'), K(1415, [603.0, 2.2, 7.2], [600, -1.5, -2], 54, 1)],
  s28: [K(1416, [839.8, 2.6, 3.2], [839.4, 3.0, -7], 46, -1), K(1466, [840.4, 2.7, 6.6], [838.4, 2.6, -7], 56, 1.5)],   // pull back to reveal the hall
  s29: [K(1479, [838.6, 2.3, -0.8], [839.4, 3.3, -9.6], 46, -1.5, 'easeOut'), K(1538, [839.4, 2.8, -2.4], [840.3, 3.6, -9.7], 40, 1)],
  s30: [K(1551, [840.9, 3.5, -3.6], [841.4, 4.4, -9.7], 38, 1, 'easeOut'), K(1604, [841.1, 4.0, -5.8], [841.45, 4.55, -9.7], 32, -1.5)],
  s31: [K(1605, [720.6, 1.4, 2.6], [720, 1.0, -0.4], 50, 1), K(1640, [720.15, 1.2, 1.4], [719.6, 1.1, -0.5], 46, -1.5), K(1688, [719.75, 1.15, 0.85], [719.4, 1.1, -0.45], 40, 1)],
  s32: [K(1689, [964.5, 1.6, 6.5], [960, 1.0, -2.5], 52, -1), K(1757, [962.4, 1.3, 2.6], [960.4, 1.05, -2.3], 44, 1.5)],
  s33: null,  // follows the launching car (see camAt)
  s34: [K(1851, [605, 3, 9], [600, -2, -5], 48, -2), K(1925, [611, 8, 18], [600, -3, -6], 58, 2, 'smooth', [[609, 6, 15]])],   // pull back: the capsule shrinks against the planet
  s35: [K(1938, [603.9, 1.1, 4.3], [602.0, 1.2, 0.45], 46, 1.5, 'easeOut'),   // chase close, then pull back as the counter spins up
          K(1997, [604.6, 1.15, 5.6], [601.7, 0.95, 0.4], 50, -1)],   // counter stays fully in frame
  s36: null,  // tilts down with the falling capsule (see camAt)
  s37: [K(2028, [355.0, 3.0, 0.5], [385.0, 24.0, -1.5], 55, -2), K(2072, [351.5, 0.9, -0.6], [372.0, 6.0, -6.0], 64, 1, 'easeOut'), K(2122, [351.2, 0.9, -0.4], [372.0, 6.3, -6.0], 64, -1)],
};
const hand = (f, a = 0.03) => [a * Math.sin(f * 0.13) + a * 0.5 * Math.sin(f * 0.31), a * 0.7 * Math.sin(f * 0.17 + 1), a * 0.5 * Math.sin(f * 0.11 + 2)];
const add3 = (a, b) => a.map((v, i) => v + b[i]);
function keysFor(sid) {
  const S = byId(sid), i = SHOTS.indexOf(S), prev = SHOTS[i - 1];
  let keys = CAM[sid];
  if (prev && prev.set === S.set && keys && keys[0].f > S.a) {   // continue from where the previous shot's camera ended
    const pk = keysFor(prev.id), last = pk[pk.length - 1]; keys = [{ ...last, f: S.a, path: undefined }, ...keys];
  }
  return keys;
}
export const camAt = (f, sid = shotAt(f).id) => {
  let c;
  if (sid === 's02') {            // ride with the rocket, Laika in the nose porthole, then pull back to the full plume
    const n = NOSE(f, LAUNCH1), u = M.smooth(ramp(f, 80, 118));
    c = { pos: [lerp(3.2, 9, u), n[1] - lerp(2.0, 12, u), lerp(8.5, 30, u)], look: [0, n[1] - lerp(0.4, 9, u), -1], fov: lerp(40, 58, u), roll: lerp(-3, 2, u) };
  } else if (sid === 's22') {
    const n = NOSE(f, LAUNCH2), u = M.easeOut(ramp(f, 1149, 1162));
    c = { pos: [lerp(16, 10, u), lerp(3, Math.max(8, n[1] - 18), u), lerp(14, 22, u)], look: [0, lerp(10, n[1] - 14, u), -1], fov: 56, roll: lerp(2, -3, u) };
  } else if (sid === 's33') {
    const [x, y, z] = carPos(f), u = M.smooth(ramp(f, 1760, 1850));
    c = { pos: [lerp(962.4, 966, u), 1.3 + y * 0.75 + u * 2.1, lerp(2.6, 9, u)], look: [x + 0.4 * (1 - u), 1.05 + y + 0.05 * u, z + 0.2 * (1 - u)], fov: lerp(44, 58, u), roll: lerp(1.5, 3, u) };   // starts exactly where s32 ends (no cut)
  } else if (sid === 's36') {
    const fall = M.easeIn(ramp(f, 1999, 2027)), cy = -fall * 9, cz = -fall * 4;
    c = { pos: [lerp(604.6, 604, fall), lerp(1.15, -2, fall), lerp(5.6, 7, fall)], look: [lerp(601.7, 600, fall), 0.95 * (1 - fall) + cy, 0.4 * (1 - fall) + cz], fov: lerp(50, 56, fall), roll: lerp(-1, -4, fall) };   // starts where s35 ends
  } else c = camFromKeys(keysFor(sid), f, { creep: 0.0006, kicks: KICKS });
  const h = hand(f); c.look = add3(c.look, h); c.roll = (c.roll || 0) + 0.8 * Math.sin(f * 0.07);
  return c;
};
const KICKS = [{ f: 300, a: 0.01 }, { f: 404, a: 0.012 }, { f: 1155, a: 0.02 }, { f: 1541, a: 0.012 }, { f: 1772, a: 0.02 }];
export const dofAt = (f, sid = shotAt(f).id) => {
  const c = camAt(f, sid), d = Math.hypot(...c.look.map((v, i) => v - c.pos[i]));
  const wide = c.fov >= 54 || ['s02', 's22', 's33', 's34', 's36'].includes(sid);
  return { focus: Math.max(0.6, d), cinf: wide ? 0 : 8 };
};

// ---------- actors ----------
const KS = 1.25;
const P_ = (T, who, opts, pos, s = 0.65, flip = false) => {
  const o = CAST[who], isDog = o.kind === 'dog';
  return { key: JSON.stringify([who, opts, flip]), x: pos[0], y: pos[1], z: pos[2], s,
    draw: (p) => { const g = p.g; g.save(); g.translate(300, 975); g.scale(flip ? -KS : KS, KS); isDog ? T.dog(g, o, opts) : T.rick(g, o, { weight: o.weight || 1, ...opts }); g.restore(); } };
};
const life = (f, seed) => { const i = idle(f, seed); return { bob: i.bob * 1.4, headTilt: q(i.headTilt, 1), blink: blinkAt(f, seed) }; };
const talkAt = (f, on) => (on ? q(0.5 + 0.5 * Math.sin(f * 1.9) * Math.sin(f * 0.7 + 1), 2) : 0);
const wave = (f, a = 'up', b = 'wave', sp = 0.5) => ({ a, b, t: q(0.5 + 0.5 * Math.sin(f * sp), 2) });
const walker = (f, f0, f1, p0, p1) => { const u = clamp((f - f0) / (f1 - f0)); return { pos: p0.map((v, i) => lerp(v, p1[i], u)), phase: u > 0 && u < 1 ? q(((f - f0) / 15) % 1, 2) : null, u }; };
const H = (T, out) => (who, opts, pos, s, flip) => out.push(P_(T, who, opts, pos, s, flip));
const SW = 0.16;   // street sidewalk top

export const actorsAt = (f, T, sid = shotAt(f).id) => {
  const out = [], add = H(T, out), n = +sid.slice(1), L = (seed) => life(f, seed);
  const crowdPad = (cheer) => {
    [['engineer', 13.4, -1.0, 3], ['engB', 14.5, -0.6, 4], ['engC', 15.6, -1.2, 5], ['aide', 12.4, -0.3, 6], ['doctor', 16.6, -0.5, 7]].forEach(([w, x, z, sd], k) => {
      const l = L(sd), hop = cheer ? Math.abs(Math.sin(f * 0.45 + k)) * 0.12 : 0;
      add(w, { expr: cheer ? ['beam', 'laugh', 'grin', 'beam', 'smile'][k] : ['shock', 'nervous', 'think', 'stern', 'nervous'][k], blink: l.blink, headTilt: l.headTilt, look: -0.6,
        L: cheer ? wave(f + k * 7) : 'hang', R: cheer ? wave(f + k * 5, 'up', 'wave', 0.6) : k === 2 ? 'chin' : 'hang' }, [x, l.bob + hop, z]);
    });
  };
  const laikaPort = (nose, s, expr) => { const k = 0.002925 * s; add('laika', { bust: true, expr, ears: 'back', blink: blinkAt(f, 2) }, [nose[0] - 115 * k, nose[1] - 277 * k, nose[2] + 0.45], s); };
  switch (sid) {
    case 's01': crowdPad(f > 20); break;
    case 's02': laikaPort(NOSE(f, LAUNCH1), 1.4, f < 70 ? 'beam' : 'nervous'); break;
    case 's03': case 's23': case 's24': case 's25': case 's26': {
      const sl = L(9), talking = (n === 24 && f > 1228) || (n === 25 && f > 1262) || (n === 3 && f > 125 && f < 186) || n === 23;
      add('seller', { expr: n === 23 ? 'laugh' : 'beam', talk: talkAt(f, n === 24 || n === 3), blink: sl.blink, headTilt: sl.headTilt, look: 0.3,
        R: n === 23 ? wave(f, 'holdUp', 'up', 0.7) : 'holdUp', propR: 'paper', L: n === 23 ? 'up' : 'hip' }, [363.6, SW + sl.bob, -3.8]);
      const ba = L(11), wait = n === 26;
      add('buyerA', { expr: wait ? 'think' : n === 25 ? 'grin' : 'smile', look: wait ? -0.6 : -0.3, blink: wait ? 0 : ba.blink, headTilt: wait ? q(6 * M.smooth(ramp(f, 1302, 1315)), 1) : ba.headTilt,
        R: wait ? { a: 'holdUp', b: 'hold', t: q(ramp(f, 1302, 1312), 2) } : 'holdUp', propR: 'paper', talk: talkAt(f, n === 25 && f > 1280) }, [365.3, SW + ba.bob, -3.5]);
      const bb = L(12), scramble = n === 23 ? walker(f, 1180, 1220, [366.8, SW, -4.0], [365.0, SW, -3.0]) : null;
      add('buyerB', { expr: n === 23 ? 'shock' : 'smile', blink: bb.blink, headTilt: bb.headTilt, walk: scramble ? scramble.phase : null, R: n === 23 ? 'up' : 'hold', look: -0.5 }, scramble ? scramble.pos : [366.2, SW + bb.bob, -4.0]);
      const bc = L(13);
      add('buyerC', { expr: n === 3 ? 'grin' : 'beam', blink: bc.blink, headTilt: bc.headTilt, R: n === 3 || n === 23 ? wave(f + 9) : 'hip', look: 0.5 }, [362.5, SW + bc.bob, -3.4]);
      if (n >= 24) { const s2 = L(14); add('seller2', { expr: 'beam', talk: talkAt(f, n === 25 && f > 1262 && f < 1300), blink: s2.blink, headTilt: s2.headTilt, R: 'holdUp', propR: 'paper', look: -0.4 }, [366.4, SW + s2.bob, -4.3]); }
      if (n === 25 || n === 26) add('stray', { expr: n === 26 ? 'think' : 'smile', wag: q(Math.sin(f * 0.6), 2), look: -0.4, blink: blinkAt(f, 21) }, [366.0, SW, -3.25], 0.42, true);
      break;
    }
    case 's04': add('laika', { expr: 'nervous', ears: 'back', blink: blinkAt(f, 2), talk: q(0.5 + 0.5 * Math.sin(f * 1.4), 2), sit: true }, [719.85, 0.36, -0.15], 0.48); break;
    case 's05': case 's06': case 's07': case 's08': case 's09': case 's10': {
      const pl = L(21);
      let ppos = [120.35, pl.bob, -2.3], popts = { expr: 'smirk', blink: pl.blink, headTilt: pl.headTilt, look: 0.2, weight: 1.12, R: 'hang', L: 'hang' };
      if (n === 5) { const sw = f > 246; popts = { ...popts, expr: f < 255 ? 'smirk' : 'grin', R: sw ? { a: 'holdUp', b: 'up', t: q(0.5 + 0.5 * Math.sin(f * 0.25), 2) } : 'hip', propR: sw ? 'toyrocket' : null }; }
      if (n >= 6) { const w = walker(f, 286, 300, [120.35, 0, -2.3], [120.75, 0, -3.85]); ppos = n === 6 ? [w.pos[0], pl.bob, w.pos[2]] : [120.75, pl.bob, -3.85];
        popts = { ...popts, walk: n === 6 ? w.phase : null };
        if (n === 6) popts = { ...popts, expr: f > 300 ? 'beam' : 'smirk', R: f > 296 && f < 306 ? 'holdUp' : 'point', squash: f >= 300 && f < 306 ? q(0.08 * Math.sin((f - 300) / 6 * Math.PI), 2) : 0, look: -0.4 };
        if (n === 7) popts = { ...popts, expr: 'smugsmile', L: 'holdUp', R: 'hip', look: 0.4 };
        if (n === 8 || n === 9) popts = { ...popts, expr: n === 8 ? 'smirk' : 'bored', R: 'cross', L: 'cross', look: 0.6 };
        if (n === 10) { const sh_ = f >= 492 && f < 520; popts = { ...popts, expr: f < 527 ? 'bored' : 'smirk', L: sh_ ? { a: 'hang', b: 'up', t: q(Math.sin(ramp(f, 492, 520) * Math.PI) * 0.55, 2) } : 'hip',
          R: sh_ ? { a: 'hang', b: 'up', t: q(Math.sin(ramp(f, 492, 520) * Math.PI) * 0.55, 2) } : f >= 527 ? 'point' : 'hang', talk: talkAt(f, f > 527 && f < 559), look: 0.6 }; } }
      add('premier', popts, ppos, 0.68);
      if (n === 6) { const al = L(22); add('aide', { expr: 'beam', blink: al.blink, headTilt: al.headTilt, L: wave(f, 'up', 'hold', 0.9), R: wave(f + 3, 'up', 'hold', 0.9), look: 0.5 }, [119.1, al.bob, -3.5]); }
      if (n >= 8) {
        const panic = n === 8, faint = n === 8 && f > 402;
        const e1 = L(23), e2 = L(24), e3 = L(25);
        add('engineer', { expr: n === 9 ? (f < 455 ? 'angry' : 'nervous') : n === 10 ? (f > 527 ? 'shock' : 'nervous') : 'shock', talk: talkAt(f, n === 9 && f > 425 && f < 486), blink: e1.blink, headTilt: e1.headTilt, look: -0.6,
          R: n === 9 ? wave(f, 'holdUp', 'up', 0.8) : panic ? 'up' : 'hang', propR: n === 9 ? 'clipboard' : null, L: panic ? 'up' : 'hip' }, [121.3, e1.bob, -0.1]);
        add('engB', { expr: n === 10 && f > 527 ? 'shock' : 'nervous', blink: e2.blink, headTilt: e2.headTilt, look: -0.7, L: 'mouth', R: panic ? 'up' : 'hang' }, [122.0, e2.bob, 0.35]);
        add('engC', { expr: faint ? 'sleepy' : 'shock', blink: e3.blink, headTilt: faint ? q(28 * M.smooth(ramp(f, 402, 412)), 1) : e3.headTilt, look: -0.5, L: 'up', R: 'up', squash: faint ? q(-0.1 * M.smooth(ramp(f, 402, 412)), 2) : 0 },
          [120.6, faint ? -0.35 * M.smooth(ramp(f, 402, 414)) + e3.bob : e3.bob, 0.45]);
      }
      break;
    }
    case 's11': case 's12': case 's13': case 's19': {
      if (n === 19) { const el = L(31); add('engineer', { expr: f < 1040 ? 'think' : 'nervous', blink: el.blink, headTilt: el.headTilt, look: -0.7, R: f < 1035 ? 'point' : { a: 'hang', b: 'up', t: q(0.45 * Math.sin(ramp(f, 1035, 1070) * Math.PI), 2) }, L: 'hip' }, [236.7, el.bob, -6.5]); break; }
      const a1 = L(32), a2 = L(33), a3 = L(34);
      add('engB', { expr: 'stern', blink: a1.blink, headTilt: a1.headTilt, look: -0.8, R: 'hold', L: 'hold' }, [238.7, a1.bob, -0.1]);
      add('engineer', { expr: n === 12 ? 'beam' : 'grin', blink: a2.blink, headTilt: a2.headTilt, look: n === 13 ? -0.6 : -0.3,
        R: n === 11 ? { a: 'up', b: 'hold', t: q(Math.abs(Math.sin(f * 0.43)), 2) } : n === 12 ? 'holdUp' : 'thumb', L: n === 12 ? 'holdUp' : 'hip' }, n === 12 ? [lerp(243.4, 242.0, M.smooth(ramp(f, 600, 650))), a2.bob, lerp(2.1, 1.3, M.smooth(ramp(f, 600, 650)))] : n === 13 ? [242.3, a2.bob, 1.5] : [241.9, a2.bob, -0.2]);
      add('engC', { expr: n === 13 ? 'beam' : 'smile', blink: a3.blink, headTilt: a3.headTilt, look: -0.4, R: n === 13 ? 'thumb' : 'holdUp', propR: n === 13 ? null : 'clipboard' }, [242.9, a3.bob, n === 13 ? 1.9 : 0.9]);
      break;
    }
    case 's14': case 's15': case 's16': case 's17': {
      const ll = L(2), scared = n === 14 && f > 738;
      const lo = { expr: n === 14 ? (scared ? 'shock' : 'neutral') : n === 15 ? 'beam' : n === 16 ? 'nervous' : 'neutral', look: n === 14 ? -0.6 : 0.2, blink: ll.blink,
        wag: n === 15 ? q(Math.sin(f * 0.8), 2) : 0, ears: n === 16 || scared ? 'back' : 'up', headTilt: n === 16 ? q(2.5 * Math.sin(f * 2.1), 1) : n === 14 && !scared ? q(-10 + 6 * Math.sin(f * 0.3), 1) : ll.headTilt };
      add('laika', lo, [356.65, SW + (n === 16 ? 0.01 * Math.sin(f * 2.3) : ll.bob * 0.3), -5.55], 0.5, n === 14 && !scared);
      if (n === 14 || n === 17) {
        const w = walker(f, 690, 745, [352.2, SW, -4.6], [355.5, SW, -4.9]), el = L(35);
        add('engineer', { expr: n === 17 ? 'smirk' : 'sly', walk: n === 14 ? w.phase : null, blink: el.blink, headTilt: el.headTilt, look: 0.6,
          R: n === 17 ? { a: 'hang', b: 'up', t: q(0.45 * Math.sin(ramp(f, 860, 890) * Math.PI), 2) } : 'holdUp', propR: n === 14 ? 'net' : null, L: n === 17 ? { a: 'hang', b: 'up', t: q(0.45 * Math.sin(ramp(f, 860, 890) * Math.PI), 2) } : 'hang' },
          n === 14 ? [w.pos[0], w.pos[1] + (w.phase != null ? Math.abs(Math.sin(w.phase * Math.PI * 2)) * 0.03 : 0), w.pos[2]] : [355.4, SW + el.bob, -4.9]);
      }
      if (n === 17) { const e2 = L(36); add('engB', { expr: 'smirk', blink: e2.blink, headTilt: e2.headTilt, look: -0.6, L: { a: 'hang', b: 'up', t: q(0.45 * Math.sin(ramp(f, 864, 894) * Math.PI), 2) }, R: { a: 'hang', b: 'up', t: q(0.45 * Math.sin(ramp(f, 864, 894) * Math.PI), 2) } }, [357.9, SW + e2.bob, -4.8]); }
      break;
    }
    case 's18': case 's20': {
      if (n === 18) {
        const d = walker(f, 897, 930, [476.4, 0, 1.6], [477.5, 0, 1.3]), dl = L(41);
        add('doctor', { expr: 'smile', walk: d.phase, blink: dl.blink, headTilt: dl.headTilt, look: 0.5, R: f > 930 ? 'wave' : 'hang' }, [d.pos[0], dl.bob, d.pos[2]]);
        const lw = walker(f, 900, 935, [477.0, 0, 1.2], [478.7, 0, 0.8]), jump = f > 945 && f < 962 ? Math.sin(ramp(f, 945, 962) * Math.PI) * 0.35 : 0;
        add('laika', { expr: f > 940 ? 'beam' : 'smile', walk: lw.phase, wag: q(Math.sin(f * 0.9), 2), blink: blinkAt(f, 2), look: 0.4 }, [lw.pos[0], jump, lw.pos[2]], 0.5);
        const ka = walker(f, 905, 935, [481.9, 0, 1.9], [480.6, 0, 1.1]), kb = walker(f, 910, 940, [482.1, 0, 0.4], [481.0, 0, 0.2]), k1 = L(42), k2 = L(43);
        add('kidA', { expr: 'laugh', walk: ka.phase, blink: k1.blink, headTilt: k1.headTilt, look: -0.6, L: wave(f), R: 'up' }, [ka.pos[0], k1.bob, ka.pos[2]], 0.62);
        add('kidB', { expr: f > 948 ? 'beam' : 'grin', walk: kb.phase, blink: k2.blink, headTilt: k2.headTilt, look: -0.7, R: f > 925 && f < 948 ? 'holdUp' : f >= 948 ? 'up' : 'hang' }, [kb.pos[0], k2.bob, kb.pos[2]], 0.62);
      } else {
        const dl = L(44), sad = M.smooth(ramp(f, 1090, 1105));
        add('doctor', { expr: sad > 0.5 ? 'stern' : 'smile', blink: dl.blink, headTilt: q(dl.headTilt - 5 * sad, 1), look: -0.2, L: 'hang', R: 'chin' }, [480.4, dl.bob, -2.75]);
        add('kidA', { pose: 'sit', expr: 'sleepy', headTilt: q(10 + 2 * Math.sin(f * 0.08), 1) }, [477.6, 0.62, -2.95], 0.62);
        add('kidB', { pose: 'sit', expr: 'sleepy', headTilt: q(-12 + 2 * Math.sin(f * 0.09 + 1), 1) }, [478.5, 0.62, -2.95], 0.62);
        add('laika', { expr: 'sleepy', sit: true, ears: 'back' }, [479.3, 0, -2.6], 0.5, true);
      }
      break;
    }
    case 's21': case 's22': crowdPad(n === 22); break;
    case 's27': if (f < 1385) laikaPort([600, -0.55, 1.07], 0.6, 'neutral'); break;
    case 's28': case 's29': case 's30': {
      const w = walker(f, 1418, 1452, [833.4, 0.9, -6.1], [835.7, 0.9, -6.0]), sl = L(51);
      add('scientist', { expr: n === 30 ? 'stern' : n === 29 ? 'neutral' : 'smile', walk: n === 28 ? w.phase : null, blink: sl.blink, headTilt: sl.headTilt, look: 0.6,
        R: n >= 29 ? 'point' : 'hang', talk: talkAt(f, n === 29 && f > 1490) }, n === 28 ? [w.pos[0], w.pos[1] + sl.bob, w.pos[2]] : [835.7, 0.9 + sl.bob, -6.0]);
      const clap = n === 28 && f < 1460, gasp = n === 30 && f > 1545;
      [['aud1', 837.5, 0.45, -2.4], ['aud2', 839.5, 0.45, -2.4], ['aud4', 838.5, 0.6, -1.0], ['aud3', 841.5, 0.6, -1.0], ['aud5', 842.5, 0.75, 0.4]].forEach(([w_, x, y, z], k) => {
        const al = L(52 + k);
        add(w_, { pose: 'sit', expr: gasp ? 'shock' : clap ? 'beam' : ['think', 'neutral', 'smile', 'think', 'bored'][k], blink: al.blink, headTilt: al.headTilt, look: -0.3,
          L: clap ? wave(f + k * 4, 'hold', 'up', 1.6) : gasp && k === 2 ? 'mouth' : 'hang', R: clap ? wave(f + k * 4 + 2, 'hold', 'up', 1.6) : gasp && k === 0 ? 'mouth' : 'hang' }, [x, y + al.bob * 0.5, z]);
      });
      break;
    }
    case 's32': case 's33': {
      const [cx, cy, cz] = carPos(f), k_ = 0.002925 * 0.45;
      add('cardog', { bust: true, expr: n === 33 ? 'shock' : 'nervous', ears: 'back', blink: blinkAt(f, 61), talk: q(0.5 + 0.5 * Math.sin(f * 1.3), 2) }, [cx - 115 * k_, cy + 0.98 - 277 * k_, cz + 1.0], 0.45);
      const w = walker(f, 1689, 1757, [961.8, 0, -0.6], [964.4, 0, 0.3]), ol = L(62);
      add('owner', { expr: n === 33 && f > 1775 ? 'shock' : 'smile', walk: n === 32 ? w.phase : null, blink: ol.blink, headTilt: ol.headTilt, look: n === 33 ? -0.7 : 0.6,
        R: 'holdUp', propR: 'icecream', L: n === 33 && f > 1775 ? 'up' : 'hang' }, n === 32 ? [w.pos[0], ol.bob, w.pos[2]] : [964.4, ol.bob, 0.3]);
      break;
    }
    case 's37': {
      const dl = L(71), k1 = L(72), k2 = L(73), seen = f > 2045;
      add('doctor', { expr: 'smile', blink: dl.blink, headTilt: q(-6 + dl.headTilt, 1), look: -0.3, L: 'hang', R: seen ? 'point' : 'hang' }, [356.5, dl.bob, -2.8]);
      add('kidA', { expr: seen ? 'beam' : 'smile', blink: k1.blink, headTilt: k1.headTilt, look: -0.4, R: seen ? 'up' : 'hang', L: seen ? wave(f) : 'hang' }, [356.1, k1.bob, -2.1], 0.62);
      add('kidB', { expr: seen ? 'laugh' : 'smile', blink: k2.blink, headTilt: k2.headTilt, look: -0.3, R: seen ? 'point' : 'hang' }, [356.3, k2.bob, -3.5], 0.62);
      add('stray', { expr: 'smile', look: 0.5, wag: q(Math.sin(f * 0.5), 2), blink: blinkAt(f, 74), sit: true }, [355.8, 0, -1.4], 0.42);
      break;
    }
    default: break;
  }
  return out;
};
