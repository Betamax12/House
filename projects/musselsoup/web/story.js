// "Mussel Soup": 24-shot timeline, timed to work/voice_tight.wav (76.7 s at 1.1x) -> 2,306 frames.
// World coordinates: three.js Y-up metres. Set X offsets: harbor 0, kitchen 120, micro stage 240, hangar 360, hospital 480.
// Inside a set the camera never cuts: a shot continues from the previous shot's last pose. Set changes are moving dissolves.
import { clamp, lerp, ramp, camFromKeys, idle, blinkAt, q, M } from './motion.js';
import { CAST } from './cast.js';

export const FPS = 30, TOTAL = 2306;
const sh = (id, a, b, set, xf = 0) => ({ id, a, b, set, xf });
export const SHOTS = [
  sh('s01', 0, 110, 'harbor'), sh('s02', 111, 174, 'harbor'), sh('s03', 175, 249, 'harbor'), sh('s04', 250, 334, 'harbor'),
  sh('s05', 335, 452, 'harbor'), sh('s06', 453, 518, 'harbor'), sh('s07', 519, 593, 'harbor', 10),
  sh('s08', 594, 650, 'kitchen'), sh('s09', 651, 697, 'kitchen'), sh('s10', 698, 779, 'kitchen'), sh('s11', 780, 847, 'kitchen'),
  sh('s12', 848, 961, 'kitchen'), sh('s13', 962, 1022, 'kitchen'), sh('s14', 1023, 1132, 'kitchen', 10),
  sh('s15', 1133, 1258, 'micro'), sh('s16', 1259, 1337, 'micro'), sh('s17', 1338, 1422, 'micro'), sh('s18', 1423, 1605, 'micro'),
  sh('s19', 1606, 1716, 'micro'), sh('s20', 1717, 1807, 'micro', 10),
  sh('s21', 1808, 1951, 'hangar', 10),
  sh('s22', 1952, 2050, 'hospital'), sh('s23', 2051, 2155, 'hospital', 10),
  sh('s24', 2156, 2305, 'harbor'),
];
export const shotAt = (f) => SHOTS.find((s) => f >= s.a && f <= s.b) || SHOTS[SHOTS.length - 1];
const byId = (id) => SHOTS.find((s) => s.id === id);
const SAME = (a, b) => a === b;

// ---------- story events shared with the Blender sets (sets_musselsoup.py reads them from frames.json 'fx') ----------
export const fxAt = (f, sid = shotAt(f).id) => {
  const S = byId(sid), n = +sid.slice(1), g = S.set;
  if (g === 'harbor') {
    const o = { red: n === 1 || n === 2 || n === 3 ? 0.15 : n === 4 ? 0.15 + 0.85 * M.smooth(ramp(f, 262, 320)) : 1 };
    o.pour = n === 1 ? ramp(f, -30, 100) : -1;                       // the hook pour, already under way at frame 0
    o.pot = n === 1 ? 'hand' : n <= 3 ? 'deck' : n >= 24 ? 'none' : 'deck';
    o.steam = n <= 3 ? 1 : 0;
    o.spoon = n === 3 ? ramp(f, 205, 230) : -1;                      // red warning pulse on the spoon
    o.buckets = n === 7 ? [ramp(f, 540, 575), ramp(f, 560, 592)] : n > 7 && n < 24 ? [1, 1] : [0, 0];
    o.laugh = n === 5 || n === 6 ? 1 : 0;
    o.blush = n === 6 && f >= 491 ? ramp(f, 491, 505) : -1;           // the sea "blushes": pink shimmer rings
    if (n === 24) { o.end = 1; o.pours = [0, 1, 2, 3, 4, 5, 6].map((k) => ramp(f, 2226 + k * 7, 2266 + k * 7)); }
    return o;
  }
  if (g === 'kitchen') {
    // wall clock: minutes since the pot went on
    const o = { clock: n === 8 ? lerp(0, 60, M.smooth(ramp(f, 600, 645))) : n === 9 ? 60 : n === 10 ? 60 + lerp(0, 30, M.smooth(ramp(f, 698, 712))) :
      n === 11 ? 90 + lerp(0, 30, M.smooth(ramp(f, 780, 794))) : n === 12 ? 120 + lerp(0, 30, M.smooth(ramp(f, 848, 862))) : n >= 13 ? 150 : 0 };
    o.boil = n === 8 || n === 14 ? 1 : 0.5; o.steam = 1;
    o.served = n === 8 ? 0 : n === 9 ? Math.min(5, Math.floor(ramp(f, 655, 690) * 6)) : 5;
    o.tingle = n === 10 && f >= 730 ? 1 : 0;
    o.numb = n === 11 && f >= 805 ? 1 : 0;
    o.drop = n === 12 ? ramp(f, 885, 905) : n > 12 ? 1 : -1;
    o.bang = n === 12 && f >= 905 ? ramp(f, 905, 925) : n === 13 ? 1 : -1;
    o.dive = n === 14 ? ramp(f, 1095, 1132) : 0;
    return o;
  }
  if (g === 'micro') {
    const o = { algae: n === 15 ? ramp(f, 1133, 1180) : 1, tox: n === 15 ? ramp(f, 1215, 1250) : 1 };
    o.x1000 = n === 16 ? M.back(ramp(f, 1283, 1300)) : n > 16 ? 1 : 0;
    o.rice = n === 17 ? M.back(ramp(f, 1380, 1395)) : n > 17 ? 1 : 0;
    o.flow = n === 18 ? 1 : 0;
    o.jugs = n === 18 ? Math.min(10, Math.floor(ramp(f, 1455, 1500) * 11)) : n > 18 ? 10 : 0;
    o.inside = n === 18 ? ramp(f, 1512, 1545) : n > 18 ? 1 : 0;
    o.chill = n === 18 && f >= 1550 ? 1 : 0;                       // the mussel "feels nothing": whistles, eyes half shut
    o.burn = n >= 19 ? 1 : 0;
    o.leach = n === 19 ? M.smooth(ramp(f, 1645, 1700)) : n > 19 ? 1 : 0;
    o.squeeze = n === 20 ? ramp(f, 1726, 1768) : 0;
    o.drink = n === 20 ? M.smooth(ramp(f, 1776, 1800)) : 0;
    return o;
  }
  if (g === 'hangar') return { coin: ramp(f, 1855, 1905), pin: f >= 1905 ? M.back(ramp(f, 1905, 1918)) : 0, search: 1 };
  if (g === 'hospital') {
    const o = { cab: n === 22 ? M.smooth(ramp(f, 1960, 1980)) : 1, vent: 1 };
    o.tod = n === 23 ? ramp(f, 2060, 2150) : 0;                      // "for a whole day": window and clock cycle 24 h
    return o;
  }
  return {};
};

// ---------- cameras ----------
const K = (f, pos, look, fov, roll = 0, ease = 'smooth') => ({ f, pos, look, fov, roll, ease });
const CAM = {
  // HOOK: mid-pour; follow the soup down into the sea, then pull back and swing to the village sniffing
  s01: [K(0, [1.35, 1.35, 0.15], [0.25, 1.05, -1.6], 50, -2), K(30, [1.6, 1.05, -0.55], [0.8, 0.0, -2.9], 54, 2, 'easeOut'),
        K(62, [1.1, 1.6, 1.3], [0.05, 1.0, -1.7], 52, -1.5, 'easeOut'), K(92, [0.4, 1.5, 1.1], [-0.3, 1.1, -1.4], 50, 1.5), K(110, [0.1, 1.5, 0.7], [-0.6, 1.2, -1.2], 50, -1)],
  s02: [K(132, [-0.2, 1.45, -2.2], [-1.5, 1.3, -0.1], 52, 1.5, 'easeOut'), K(156, [-0.7, 1.4, -2.3], [-1.8, 1.25, -0.2], 48, -1.5), K(174, [-0.3, 1.5, -2.4], [-0.6, 1.2, -0.6], 52, 1)],
  s03: [K(196, [0.75, 1.45, -0.35], [0.05, 1.3, -1.35], 44, -1.5, 'easeOut'), K(226, [0.45, 1.4, -0.55], [0.1, 1.25, -1.35], 40, 1.5), K(249, [0.3, 1.5, -0.45], [0.05, 1.35, -1.35], 42, -1)],
  s04: [K(272, [1.0, 2.6, 0.8], [0.2, 0.3, -3.5], 56, -1.5, 'easeOut'), K(305, [2.2, 4.0, 1.5], [0.0, -0.1, -3.5], 62, 1.5), K(334, [1.4, 2.6, 0.4], [-0.6, 0.9, -1.6], 58, -1, 'easeOut')],
  s05: [K(356, [0.2, 1.45, -3.0], [-0.9, 1.15, -0.4], 56, 1.5, 'easeOut'), K(380, [-0.4, 1.5, -3.1], [-1.1, 1.2, -0.3], 54, -1.5), K(405, [-0.95, 1.4, -2.3], [-1.3, 1.25, -0.2], 46, -1.5, 'easeOut'),
        K(430, [-1.4, 1.45, -2.5], [-1.2, 1.25, -0.2], 48, 1.5), K(452, [0.5, 1.5, -2.7], [0.6, 1.2, -0.5], 50, -1, 'easeOut')],
  s06: [K(472, [1.4, 1.45, -2.2], [1.6, 1.3, -0.2], 44, 1.5, 'easeOut'), K(495, [2.4, 1.5, 0.9], [1.3, 0.6, -3.0], 56, -1.5, 'easeOut'), K(518, [2.2, 1.6, 1.0], [0.8, 0.5, -3.2], 58, 1.5)],
  s07: [K(540, [-2.1, 1.35, -0.15], [-3.5, 0.9, -1.6], 52, -1.5, 'easeOut'), K(566, [-2.5, 1.05, -0.55], [-3.3, 0.55, -1.5], 48, 1.5, 'easeOut'), K(593, [-2.3, 1.3, -0.3], [-3.4, 0.9, -1.55], 50, -1)],
  // kitchen
  s08: [K(594, [119.7, 1.6, -1.1], [118.4, 1.4, -3.5], 56, 1.5), K(624, [119.1, 1.45, -1.6], [118.2, 1.3, -3.5], 48, -1.5, 'easeOut'), K(650, [119.45, 1.7, -1.5], [118.7, 1.75, -3.7], 50, 1.5)],
  s09: [K(672, [120.4, 1.55, -0.3], [120.4, 1.1, -2.6], 60, -1.5, 'easeOut'), K(697, [120.1, 1.6, -0.5], [120.4, 1.15, -2.7], 58, 1)],
  s10: [K(716, [120.2, 1.32, -1.75], [120.2, 1.2, -2.85], 44, 1.5, 'easeOut'), K(750, [119.6, 1.4, -1.55], [120.35, 1.15, -2.85], 48, -1.5, 'easeOut'), K(779, [120.9, 1.45, -1.5], [120.4, 1.15, -2.85], 50, 1)],
  s11: [K(800, [119.55, 1.25, -1.65], [120.25, 1.05, -2.75], 46, -1.5, 'easeOut'), K(825, [119.8, 1.15, -1.75], [120.3, 1.0, -2.75], 42, 1.5), K(847, [120.8, 1.35, -1.55], [120.25, 1.05, -2.8], 46, 1.5, 'easeOut')],
  s12: [K(872, [120.2, 1.25, -1.7], [120.2, 1.08, -2.65], 44, -1.5, 'easeOut'), K(905, [121.6, 1.5, -0.8], [120.6, 1.1, -2.7], 58, 2, 'easeOut'), K(938, [119.3, 1.6, -0.9], [120.4, 1.15, -2.8], 56, -1.5, 'easeOut'),
        K(961, [119.6, 1.5, -1.2], [120.3, 1.1, -2.8], 52, 1)],
  s13: [K(990, [120.15, 1.28, -1.85], [120.2, 1.15, -2.85], 42, -1.5, 'easeOut'), K(1022, [120.3, 1.3, -1.95], [120.2, 1.18, -2.85], 40, 1.5)],
  s14: [K(1045, [119.4, 1.5, -1.8], [118.2, 1.2, -3.4], 50, 1.5, 'easeOut'), K(1080, [118.8, 1.65, -2.55], [117.9, 1.0, -3.5], 48, -1.5, 'easeOut'),
        K(1118, [118.0, 1.55, -3.15], [117.8, 0.95, -3.55], 46, 1, 'easeIn'), K(1132, [117.85, 1.4, -3.4], [117.8, 0.9, -3.55], 44, 0, 'easeIn')],
  // micro stage (inside the bay)
  s15: [K(1133, [240.3, 1.6, 0.6], [240.0, 1.4, -2.6], 56, 1.5), K(1170, [239.7, 1.45, -0.3], [239.7, 1.3, -2.2], 50, -1.5, 'easeOut'),
        K(1210, [240.6, 1.75, -0.55], [240.2, 1.5, -2.8], 48, 1.5, 'easeOut'), K(1258, [241.7, 1.5, 0.1], [242.2, 1.2, -2.3], 54, -1.5, 'easeOut')],
  s16: [K(1290, [243.1, 1.4, -0.3], [243.0, 1.2, -2.4], 50, 1.5, 'easeOut'), K(1315, [242.6, 1.3, -0.6], [243.2, 1.1, -2.4], 46, -1.5), K(1337, [244.5, 1.35, -0.5], [244.8, 1.0, -2.1], 50, -1.5, 'easeOut')],
  s17: [K(1360, [246.3, 1.35, -0.8], [246.0, 0.95, -2.0], 46, 1.5, 'easeOut'), K(1395, [245.75, 1.3, -0.85], [245.8, 1.0, -2.0], 44, -1.5, 'easeOut'), K(1422, [247.0, 1.5, -0.4], [247.4, 1.1, -2.3], 52, 1.5, 'easeOut')],
  s18: [K(1445, [249.0, 1.6, 0.4], [249.4, 1.1, -2.4], 56, -1.5, 'easeOut'), K(1480, [250.5, 1.4, -0.3], [250.7, 0.9, -2.1], 50, 1.5, 'easeOut'), K(1520, [249.9, 1.3, -0.9], [249.6, 0.9, -2.6], 48, -1.5, 'easeOut'),
        K(1562, [248.7, 1.45, -0.5], [249.2, 1.05, -2.4], 50, 1.5, 'easeOut'), K(1605, [249.8, 1.7, -0.1], [249.6, 1.0, -2.5], 54, -1)],
  s19: [K(1630, [253.4, 1.5, -0.5], [253.0, 1.0, -2.2], 50, 1.5, 'easeOut'), K(1665, [252.7, 1.3, -0.9], [253.0, 0.95, -2.2], 44, -1.5, 'easeOut'), K(1696, [253.6, 1.6, -0.7], [253.0, 1.05, -2.2], 46, 1.5, 'easeOut'),
        K(1716, [254.7, 1.5, -0.3], [255.6, 1.1, -2.0], 52, -1)],
  s20: [K(1737, [256.8, 1.45, -0.25], [256.6, 1.1, -1.8], 50, -1.5, 'easeOut'), K(1770, [256.3, 1.3, -0.55], [256.5, 1.1, -1.7], 44, 1.5, 'easeOut'), K(1807, [257.2, 1.5, -0.35], [256.8, 1.2, -1.8], 48, -1)],
  // hangar
  s21: [K(1808, [361.6, 1.25, 1.3], [360.3, 1.5, -3.5], 58, 1.5), K(1845, [360.6, 1.5, 0.2], [359.8, 1.35, -1.4], 48, -1.5, 'easeOut'), K(1880, [360.15, 1.55, -0.3], [359.85, 1.5, -1.2], 42, 1.5, 'easeOut'),
        K(1915, [359.2, 1.4, 0.0], [359.9, 1.45, -1.3], 44, -1.5, 'easeOut'), K(1951, [360.8, 1.6, 0.6], [360.0, 1.3, -2.2], 54, 1.5)],
  // hospital
  s22: [K(1952, [482.2, 1.5, -0.4], [482.4, 1.2, -2.9], 52, 1.5), K(1985, [482.0, 1.45, -1.1], [482.5, 1.15, -3.0], 48, -1.5, 'easeOut'), K(2020, [481.3, 1.5, -0.6], [481.4, 1.15, -2.5], 52, 1.5, 'easeOut'),
        K(2050, [480.6, 1.6, -0.3], [480.0, 1.15, -3.0], 56, -1.5, 'easeOut')],
  s23: [K(2075, [479.95, 1.45, -1.3], [479.5, 1.2, -3.1], 50, 1.5, 'easeOut'), K(2105, [480.9, 1.8, -1.4], [480.6, 1.6, -3.6], 54, -1.5, 'easeOut'), K(2135, [479.95, 1.3, -2.0], [479.75, 1.25, -3.05], 42, 1.5, 'easeOut'),
        K(2155, [480.0, 1.3, -2.1], [479.75, 1.27, -3.05], 40, -1)],
  // ending: the bay is red again; seven pots go into the sea
  s24: [K(2156, [1.2, 3.2, 2.4], [0.0, 0.2, -3.8], 58, 1.5), K(2200, [3.6, 1.6, 0.4], [0.0, 0.9, -1.5], 56, -1.5, 'easeOut'), K(2245, [0.3, 1.7, 1.5], [0.0, 0.9, -1.8], 60, 1.5, 'easeOut'),
        K(2280, [-0.5, 2.6, 2.7], [0.0, 0.2, -3.2], 62, -1.5, 'easeOut'), K(2305, [-0.6, 2.9, 3.1], [0.0, 0.1, -3.4], 62, 1)],
};
const hand = (f, a = 0.03) => [a * Math.sin(f * 0.13) + a * 0.5 * Math.sin(f * 0.31), a * 0.7 * Math.sin(f * 0.17 + 1), a * 0.5 * Math.sin(f * 0.11 + 2)];
const add3 = (a, b) => a.map((v, i) => v + b[i]);
function keysFor(sid) {
  const S = byId(sid), i = SHOTS.indexOf(S), prev = SHOTS[i - 1];
  let keys = CAM[sid];
  if (prev && SAME(prev.set, S.set) && keys[0].f > S.a) { const pk = keysFor(prev.id), last = pk[pk.length - 1]; keys = [{ ...last, f: S.a }, ...keys]; }
  return keys;
}
const KICKS = [{ f: 30, a: 0.016 }, { f: 205, a: 0.012 }, { f: 403, a: 0.012 }, { f: 885, a: 0.016 }, { f: 905, a: 0.014 }, { f: 1290, a: 0.012 }, { f: 1905, a: 0.016 }, { f: 1960, a: 0.01 }, { f: 2230, a: 0.016 }];
export const camAt = (f, sid = shotAt(f).id) => {
  const c = camFromKeys(keysFor(sid), f, { creep: 0.0006, kicks: KICKS });
  const h = hand(f, 0.03); c.look = add3(c.look, h); c.roll = (c.roll || 0) + 0.8 * Math.sin(f * 0.07);
  return c;
};
export const dofAt = (f, sid = shotAt(f).id) => {
  const c = camAt(f, sid), d = Math.hypot(...c.look.map((v, i) => v - c.pos[i]));
  return { focus: Math.max(0.3, d), cinf: c.fov >= 56 ? 0 : 8 };
};

// ---------- actors ----------
const KS = 1.25;
const P_ = (T, who, opts, pos, s = 0.65, flip = false) => {
  const o = CAST[who];
  return { key: JSON.stringify([who, opts, flip]), x: pos[0], y: pos[1], z: pos[2], s,
    draw: (p) => { const g = p.g; g.save(); g.translate(300, 975); g.scale(flip ? -KS : KS, KS); T.rick(g, o, { weight: o.weight || 1, ...opts }); g.restore(); } };
};
const life = (f, seed) => { const i = idle(f, seed); return { bob: i.bob * 1.4, headTilt: q(i.headTilt, 1), blink: blinkAt(f, seed) }; };
const talkAt = (f, on) => (on ? q(0.5 + 0.5 * Math.sin(f * 1.9) * Math.sin(f * 0.7 + 1), 2) : 0);
const wave = (f, a = 'up', b = 'wave', sp = 0.5) => ({ a, b, t: q(0.5 + 0.5 * Math.sin(f * sp), 2) });
const hop = (f, k, amp = 0.14, sp = 0.45) => Math.abs(Math.sin(f * sp + k * 1.3)) * amp;
const walkTo = (f, f0, f1, a, b, lift = 0.05) => { const t = M.smooth(ramp(f, f0, f1)); return [lerp(a[0], b[0], t), lerp(a[1], b[1], t) + Math.abs(Math.sin(t * Math.PI * 6)) * lift * (t > 0 && t < 1 ? 1 : 0), lerp(a[2], b[2], t)]; };
const shake = (f, a = 0.012) => a * Math.sin(f * 2.3);
const SEAT = 0.46;
// harbor marks
const H_T = [0.0, 0, -1.35], H_ROSA = [-2.0, 0, -0.3], H_LUCA = [-1.2, 0, -0.1], H_PEPE = [1.6, 0, -0.2], H_NONNA = [-2.8, 0, 0.3], H_DARIO = [-3.5, 0, -1.35];
// kitchen seats (behind the table, facing the camera)
const K_ROSA = [119.5, SEAT, -2.85], K_DARIO = [120.2, SEAT, -2.85], K_LUCA = [120.9, SEAT, -2.85], K_NONNA = [121.6, SEAT, -2.85], K_PEPE = [122.25, SEAT, -2.3], K_STOVE = [118.55, 0, -3.15];

export const actorsAt = (f, T, sid = shotAt(f).id) => {
  const out = [], n = +sid.slice(1), L = (seed) => life(f, seed), fx = fxAt(f, sid);
  const add = (who, opts, pos, s, flip) => out.push(P_(T, who, opts, pos, s ?? 0.65, flip));
  const P = (who, seed, opts, pos, s, flip, still = false) => { const l = still ? { bob: 0, headTilt: 0, blink: 0 } : L(seed); add(who, { blink: l.blink, headTilt: l.headTilt, ...opts }, [pos[0], pos[1] + l.bob, pos[2]], s, flip); };
  const villagers = (mood) => {
    const lg = mood === 'laugh';
    P('rosa', 3, { expr: lg ? 'laugh' : mood, R: lg ? 'point' : 'mouth', L: 'hip', look: 0.6, talk: 0 }, [H_ROSA[0], lg ? hop(f, 1, 0.04, 0.6) : 0, H_ROSA[2]]);
    P('luca', 4, { expr: lg ? 'laugh' : mood, R: lg ? 'holdUp' : 'hang', propR: lg ? 'mussel' : null, L: lg ? 'mouth' : 'hip', look: 0.5 }, [H_LUCA[0], lg ? hop(f, 2, 0.05, 0.55) : 0, H_LUCA[2]]);
    P('pepe', 6, { expr: lg ? 'laugh' : mood, R: lg ? 'thumb' : 'hang', L: lg ? 'mouth' : 'hip', look: -0.6 }, [H_PEPE[0], lg ? hop(f, 3, 0.05, 0.5) : 0, H_PEPE[2]], 0.65, true);
    P('nonna', 5, { expr: lg ? 'smile' : mood, R: 'hold', L: 'hang', look: 0.5 }, H_NONNA);
  };
  switch (sid) {
    // ---------------- the harbor ----------------
    case 's01': case 's02': {
      P('tomas', 1, { expr: f < 60 ? 'stern' : 'smugsmile', R: 'holdUp', L: f < 100 ? 'holdUp' : 'hip', look: n === 2 ? -0.5 : 0.2 }, H_T);
      const sniff = n === 2 || f > 80;
      P('rosa', 3, { expr: sniff ? 'beam' : 'smile', R: sniff ? 'mouth' : 'hip', L: 'hip', look: 0.6, headTilt: sniff ? q(Math.sin(f * 0.15) * 0.08, 2) : 0 }, [H_ROSA[0], sniff ? 0.04 * Math.abs(Math.sin(f * 0.2)) : 0, H_ROSA[2]]);
      P('luca', 4, { expr: sniff ? 'grin' : 'smile', R: sniff ? 'chin' : 'hang', L: 'hip', look: 0.5 }, H_LUCA);
      P('nonna', 5, { expr: sniff ? 'smile' : 'smile', R: 'hold', L: 'hang', look: 0.5 }, H_NONNA);
      break;
    }
    case 's03': {
      P('tomas', 1, { expr: f < 205 ? 'stern' : 'angry', R: 'holdUp', propR: 'spoon', L: f < 220 ? 'hip' : 'point', look: 0, talk: talkAt(f, f > 184 && f < 240) }, [H_T[0], shake(f, f > 205 ? 0.004 : 0), H_T[2]]);
      break;
    }
    case 's04': P('tomas', 1, { expr: f < 300 ? 'stern' : 'think', R: 'cross', L: 'cross', look: -0.4 }, H_T); villagers('smile'); break;
    case 's05': case 's06': {
      P('tomas', 1, { expr: 'stern', R: 'cross', L: 'cross', look: -0.3 }, H_T);
      villagers('laugh');
      if (n === 5 && f >= 400) out.splice(-3, 1);   // Luca re-drawn talking below
      if (n === 5 && f >= 400) P('luca', 4, { expr: 'laugh', R: 'holdUp', propR: 'bucket', L: 'point', look: 0.4, talk: talkAt(f, f < 450) }, [H_LUCA[0], hop(f, 2, 0.05, 0.55), H_LUCA[2]]);
      if (n === 6) { out.splice(-2, 1); P('pepe', 6, { expr: 'laugh', R: f < 495 ? 'point' : 'up', L: 'hip', look: -0.6, talk: talkAt(f, f < 515) }, [H_PEPE[0], hop(f, 3, 0.06, 0.5), H_PEPE[2]], 0.65, true); }
      break;
    }
    case 's07': {
      const scoop = Math.sin(f * 0.35) > 0;
      P('dario', 2, { expr: f < 560 ? 'grin' : 'laugh', R: scoop ? 'hold' : 'holdUp', propR: scoop ? null : 'mussel', L: 'hip', look: 0.6 }, [H_DARIO[0], scoop ? -0.03 : 0, H_DARIO[2]]);
      P('tomas', 1, { expr: 'nervous', R: 'mouth', L: 'hang', look: -0.6 }, [-1.6, 0, -1.4], 0.65, true);
      break;
    }
    case 's24': {
      const row = [['nonna', 5], ['rosa', 3], ['dario', 2], ['tomas', 1], ['luca', 4], ['pepe', 6], ['doc', 7]];
      row.forEach(([who, seed], k) => {
        const u = fx.pours[k], tip = u > 0 && u < 1;
        P(who, seed, { expr: who === 'tomas' ? (f > 2270 ? 'smugsmile' : 'stern') : who === 'dario' ? (tip ? 'stern' : 'nervous') : tip ? 'stern' : 'smile', R: 'holdUp', L: tip ? 'holdUp' : 'hip', look: -0.3 + k * 0.1 }, [-3 + k, 0, -1.25]);
      });
      break;
    }
    // ---------------- Dario's kitchen ----------------
    case 's08': {
      P('dario', 2, { expr: f < 625 ? 'smile' : 'beam', R: wave(f, 'hold', 'holdUp', 0.5), L: 'hip', look: -0.6 }, K_STOVE, 0.65, true);
      P('rosa', 3, { pose: 'sit', expr: 'smile', R: 'hold', L: 'hang', look: -0.4 }, K_ROSA);
      P('luca', 4, { pose: 'sit', expr: 'grin', R: 'thumb', L: 'hang', look: -0.5 }, K_LUCA);
      P('nonna', 5, { pose: 'sit', expr: 'smile', R: 'hold', L: 'hang', look: -0.5 }, K_NONNA);
      P('pepe', 6, { pose: 'sit', expr: 'laugh', R: 'hold', L: 'thumb', look: -0.6 }, K_PEPE, 0.65, true);
      break;
    }
    case 's09': {
      const p = walkTo(f, 651, 668, K_STOVE, [119.05, 0, -2.35], 0.05);
      P('dario', 2, { expr: 'beam', R: 'holdUp', propR: 'pot', L: f > 668 ? 'point' : 'hip', look: 0.6, talk: talkAt(f, f > 670) }, p);
      P('rosa', 3, { pose: 'sit', expr: 'beam', R: 'up', L: 'hang', look: -0.4 }, K_ROSA);
      P('luca', 4, { pose: 'sit', expr: 'laugh', R: 'up', L: 'up', look: -0.5 }, K_LUCA);
      P('nonna', 5, { pose: 'sit', expr: 'smile', R: 'hold', L: 'hang', look: -0.5 }, K_NONNA);
      P('pepe', 6, { pose: 'sit', expr: 'grin', R: 'thumb', L: 'hold', look: -0.6 }, K_PEPE, 0.65, true);
      break;
    }
    case 's10': case 's11': case 's12': case 's13': {
      const slump = n === 12 ? M.smooth(ramp(f, 880, 910)) : n === 13 ? 1 : 0;
      const dE = n === 10 ? (f < 730 ? 'beam' : 'nervous') : n === 11 ? (f < 805 ? 'nervous' : 'shock') : n === 12 ? (f < 885 ? 'shock' : 'sleepy') : 'shock';
      const look = n === 13 ? (Math.sin(f * 0.25) > 0 ? 0.8 : -0.8) : 0;
      P('dario', 2, { pose: 'sit', expr: dE, R: n === 10 ? (f < 730 ? 'holdUp' : 'mouth') : n === 11 ? 'holdUp' : 'hang', propR: n === 10 && f < 730 ? 'spoon' : n === 11 ? 'spoon' : null,
        L: n === 10 && f >= 730 ? 'hang' : 'hang', look, talk: 0 }, [K_DARIO[0] + (n === 11 && f >= 805 ? shake(f, 0.01) : 0), K_DARIO[1] - 0.12 * slump, K_DARIO[2]], 0.65, false, n === 13);
      const alarm = n >= 12 && f >= 900;
      P('rosa', 3, { pose: alarm ? 'stand' : 'sit', expr: alarm ? 'shock' : n === 10 ? 'laugh' : 'smile', R: alarm ? 'mouth' : 'hold', L: alarm ? 'up' : 'hang', look: 0.6, talk: talkAt(f, n === 13) }, alarm ? [K_ROSA[0], 0, K_ROSA[2] + 0.1] : K_ROSA);
      P('luca', 4, { pose: alarm ? 'stand' : 'sit', expr: alarm ? 'shock' : n === 11 ? 'think' : 'laugh', R: alarm ? 'up' : 'hold', L: alarm ? 'up' : 'thumb', look: -0.6, talk: talkAt(f, n === 13) }, alarm ? [K_LUCA[0], 0, K_LUCA[2] + 0.1] : K_LUCA);
      P('nonna', 5, { pose: alarm ? 'stand' : 'sit', expr: alarm ? 'nervous' : 'smile', R: alarm ? 'mouth' : 'hold', L: 'hang', look: -0.6 }, alarm ? [K_NONNA[0], 0, K_NONNA[2] + 0.1] : K_NONNA);
      P('pepe', 6, { pose: alarm ? 'stand' : 'sit', expr: alarm ? 'shock' : 'grin', R: alarm ? 'point' : 'hold', L: alarm ? 'mouth' : 'hold', look: -0.7, talk: talkAt(f, n === 13) }, alarm ? [K_PEPE[0], 0, K_PEPE[2]] : K_PEPE, 0.65, true);
      break;
    }
    case 's14': {
      P('luca', 4, { expr: f < 1060 ? 'think' : 'shock', R: 'chin', L: 'hip', look: -0.6, talk: talkAt(f, f > 1030 && f < 1110) }, [118.75, 0, -3.05], 0.65, true);
      P('rosa', 3, { expr: 'nervous', R: 'mouth', L: 'hang', look: -0.5 }, [119.45, 0, -2.95], 0.65, true);
      P('dario', 2, { pose: 'sit', expr: 'shock', R: 'hang', L: 'hang', look: Math.sin(f * 0.25) > 0 ? 0.7 : -0.7 }, [K_DARIO[0], K_DARIO[1] - 0.12, K_DARIO[2]], 0.65, false, true);
      break;
    }
    // ---------------- micro stage ----------------
    case 's15': P('tomas', 1, { expr: f < 1200 ? 'stern' : 'shock', R: 'point', L: f < 1215 ? 'hip' : 'mouth', look: 0.6, talk: talkAt(f, f > 1140 && f < 1250) }, [239.0, 0, -1.7]); break;
    case 's16': P('tomas', 1, { expr: f < 1285 ? 'think' : 'shock', R: f < 1285 ? 'point' : 'up', L: f < 1285 ? 'chin' : 'up', look: 0.6 }, [242.2, 0, -1.7]); break;
    case 's17': P('tomas', 1, { expr: f < 1380 ? 'think' : 'nervous', R: 'holdUp', propR: 'magnifier', L: 'hip', look: 0.6 }, [245.25, 0, -1.7]); break;
    case 's18': P('tomas', 1, { expr: f < 1550 ? 'stern' : 'angry', R: f < 1520 ? 'point' : 'cross', L: f < 1520 ? 'hip' : 'cross', look: 0.6, talk: talkAt(f, f > 1423 && f < 1600) }, [248.4, 0, -1.4]); break;
    case 's19': P('tomas', 1, { expr: f < 1645 ? 'stern' : 'shock', R: 'point', L: 'hip', look: 0.6, talk: talkAt(f, f > 1606 && f < 1700) }, [252.1, 0, -1.6]); break;
    case 's20': {
      const dr = fx.drink;
      P('luca', 4, { expr: dr > 0 ? (dr < 1 ? 'smile' : 'sleepy') : 'grin', R: dr > 0 ? 'up' : 'holdUp', L: dr > 0 ? 'up' : 'hold', look: 0.4 }, [256.2, 0, -1.7]);
      P('pepe', 6, { expr: dr > 0 ? 'shock' : 'think', R: dr > 0 ? 'mouth' : 'chin', L: dr > 0 ? 'up' : 'hip', look: -0.6 }, [257.5, 0, -1.8], 0.65, true);
      break;
    }
    // ---------------- hangar ----------------
    case 's21': P('pilot', 8, { expr: f < 1855 ? 'smugsmile' : f < 1905 ? 'stern' : 'smirk', R: f < 1855 ? 'holdUp' : 'up', propR: f < 1855 ? 'dollar' : null, L: 'hip', look: 0.5 }, [359.5, 0, -1.2]); break;
    // ---------------- hospital ----------------
    case 's22': case 's23': {
      const eyes = Math.sin(f * 0.2) > 0 ? 0.8 : -0.8;
      P('dario', 2, { pose: 'sit', expr: 'shock', R: 'hang', L: 'hang', look: n === 23 ? eyes : 0.4, headTilt: 0 }, [479.75, 0.62, -3.05], 0.65, false, true);
      P('doc', 7, { expr: n === 22 ? (f < 1985 ? 'stern' : 'nervous') : 'stern', R: n === 22 && f < 1990 ? 'point' : 'holdUp', propR: n === 22 && f < 1990 ? null : 'clipboard', L: n === 22 && f >= 1990 ? 'up' : 'hip', look: -0.6, talk: talkAt(f, n === 22 && f > 1955 && f < 1985) }, [482.0, 0, -2.4], 0.65, true);
      P('rosa', 3, { expr: n === 22 && f >= 1985 ? 'shock' : 'nervous', R: 'mouth', L: 'hang', look: -0.5 }, [481.05, 0, -2.15]);
      if (n === 23) P('nonna', 5, { expr: 'nervous', R: 'hold', L: 'hang', look: -0.6 }, [481.55, 0, -2.55], 0.65, true);
      break;
    }
    default: break;
  }
  return out;
};
