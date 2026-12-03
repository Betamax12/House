// "The Night 800,000 People Won a Million Pesos": 40-shot timeline (Claude/timeline.md), timed to work/voice_x1.1.wav (73.93 s, 2,218 frames).
// World coordinates: three.js Y-up metres. Set X offsets: street 0, studio 120, office 240, factory 360, court 480, home 600.
// Inside a set the camera never cuts: each shot continues from where the previous one ended. Set changes are 8-frame moving dissolves (xf).
import { M, clamp, lerp, ramp, camFromKeys, idle, blinkAt, q } from './motion.js';
import { CAST } from './cast.js';

export const FPS = 30, TOTAL = 2218;
const sh = (id, a, b, set, xf = 0) => ({ id, a, b, set, xf });
export const SHOTS = [
  sh('s01', 0, 44, 'street'), sh('s02', 45, 90, 'street', 8), sh('s03', 91, 138, 'office'), sh('s04', 139, 212, 'office', 8),
  sh('s05', 213, 270, 'street'), sh('s06', 271, 337, 'street', 8), sh('s07', 338, 400, 'factory', 8), sh('s08', 401, 462, 'studio', 8),
  sh('s09', 463, 543, 'street', 8), sh('s10', 544, 614, 'home', 8), sh('s11', 615, 677, 'street'), sh('s12', 678, 727, 'street'),
  sh('s13', 728, 799, 'street', 8), sh('s14', 800, 842, 'office'), sh('s15', 843, 904, 'office', 8), sh('s16', 905, 956, 'street_night', 8),
  sh('s17', 957, 997, 'studio'), sh('s18', 998, 1073, 'studio', 8), sh('s19', 1074, 1125, 'street_night'), sh('s20', 1126, 1159, 'street_night'),
  sh('s21', 1160, 1200, 'street_night', 8), sh('s22', 1201, 1249, 'office_night', 8), sh('s23', 1250, 1300, 'factory'), sh('s24', 1301, 1360, 'factory'),
  sh('s25', 1361, 1410, 'factory', 8), sh('s26', 1411, 1480, 'office'), sh('s27', 1481, 1530, 'office', 8), sh('s28', 1531, 1585, 'street'),
  sh('s29', 1586, 1637, 'street', 8), sh('s30', 1638, 1697, 'office'), sh('s31', 1698, 1741, 'office', 8), sh('s32', 1742, 1822, 'street'),
  sh('s33', 1823, 1860, 'street', 8), sh('s34', 1861, 1904, 'street_night'), sh('s35', 1905, 1935, 'street_night', 8), sh('s36', 1936, 1974, 'court'),
  sh('s37', 1975, 2028, 'court'), sh('s38', 2029, 2066, 'court', 8), sh('s39', 2067, 2142, 'home_night'), sh('s40', 2143, 2217, 'home_night'),
];
export const shotAt = (f) => SHOTS.find((s) => f >= s.a && f <= s.b) || SHOTS[SHOTS.length - 1];
const byId = (id) => SHOTS.find((s) => s.id === id);

// ---------- story events shared with the Blender sets (sets_pepsi.py reads these from frames.json 'fx') ----------
const SX = 2.4;   // Rosa's store centre (street set)
const redX = (f) => -18 + (f - 213) * 0.6, blueX = (f) => -24 + (f - 225) * 0.45;
const BOYET_HAND = [-4.4, 1.05, -4.0];
export const fxAt = (f, sid = shotAt(f).id) => {
  const S = byId(sid), n = +sid.slice(1);
  if (S.set === 'street' || S.set === 'street_night') {
    const night = S.set === 'street_night' ? 1 : 0, o = { night, tv349: night ? (n >= 19 ? 2 : 1) : 0, calmay: night };
    if (n === 1) o.capfly = ramp(f, 2, 40);
    if (n === 5) { o.redx = redX(f); o.bluex = blueX(f); }
    if (n === 6) { o.blueout = f >= 298 ? 1 : 0; o.dust = f >= 305 ? ramp(f, 305, 335) : -1; }
    if (n === 11) { o.pop = ramp(f, 615, 677); o.jeep = -26 + (f - 615) * 0.35; }
    if (n === 12) { o.fish = ramp(f, 690, 722); o.hand = BOYET_HAND; }
    if (n === 13) o.glint = [7.95, 1.42, -4.25];
    if (n >= 19 && n <= 21) o.glow = n - 18;
    if (n === 28 || n === 29) o.ticket = 1;
    if (n === 34 || n === 35) { o.burn = 1; o.vigil = n === 35 ? 1 : 0; }
    return o;
  }
  if (S.set === 'office' || S.set === 'office_night') {
    const o = { night: S.set === 'office_night' ? 1 : 0, banner: n === 3 ? ramp(f, 100, 125) : 1, flip: n === 3 ? 0 : n === 4 ? 5 * ramp(f, 141, 172) : 5 };
    if (n === 4) o.bills = f >= 180 ? ramp(f, 180, 212) : -1;
    if (n === 14) o.arrow = ramp(f, 806, 830);
    if (n === 15) o.stampext = f >= 878 ? ramp(f, 878, 890) : 0;
    if (n === 22) o.sweat = [0.12, 1.95, -2.35];
    if (n === 26 || n === 27) { o.capboard = 1; o.flash = n === 26 && f < 1452 ? 1 : 0; o.stampvoid = n === 27 && f >= 1505 ? ramp(f, 1505, 1517) : 0; }
    if (n === 30 || n === 31) { o.claims = 1; o.slide = n === 30 ? (f >= 1660 ? ramp(f, 1660, 1690) : -1) : -1; }
    return o;
  }
  if (S.set === 'studio') {
    if (n === 8) return { digits: [1, 2, 7], prev: [1, 2, 7], flips: [1, 1, 1], env: 0 };
    if (n === 17) return { digits: [0, 0, 0], prev: [0, 0, 0], flips: [1, 1, 1], env: ramp(f, 965, 990) };
    return { digits: [f >= 1006 ? 3 : 0, f >= 1030 ? 4 : 0, f >= 1055 ? 9 : 0], prev: [0, 0, 0], flips: [ramp(f, 1006, 1012), ramp(f, 1030, 1036), ramp(f, 1055, 1061)], env: 1 };
  }
  if (S.set === 'factory') return { belt349: n >= 24 ? 1 : 0, pile: n === 7 ? 0.1 : n === 23 ? ramp(f, 1250, 1300) : 1, pour: n >= 23 ? 1 : 0 };
  if (S.set === 'court') return { year: n === 36 ? 3 * ramp(f, 1940, 1968) : 3, gavel: n === 37 ? ramp(f, 2000, 2026) : n === 38 ? 1 + 0.25 * ramp(f, 2045, 2049) : 0, slam: n === 38 && f >= 2049 ? ramp(f, 2049, 2066) : -1 };
  if (S.set === 'home' || S.set === 'home_night') return { night: S.set === 'home_night' ? 1 : 0, jars: n === 10 ? ramp(f, 548, 610) : 1, coindrop: n === 10 ? ramp(f, 548, 610) : -1, drawer: n === 39 ? ramp(f, 2085, 2115) : n === 40 ? 1 : 0 };
  return {};
};

// ---------- cameras ----------
// key = [frame, pos, look, fov, roll?, ease?]. Inside a set the first key of a shot repeats the previous shot's last pose (no cut).
const K = (f, pos, look, fov, roll = 0, ease = 'smooth', path) => ({ f, pos, look, fov, roll, ease, path });
const CAM = {
  s01: [K(0, [3.6, 1.35, -3.0], [3.05, 1.3, -4.7], 46, -2), K(44, [4.2, 1.9, -1.4], [3.4, 2.3, -3.5], 50, 2, 'easeOut')],   // follow the cap up
  s02: [K(90, [4.0, 2.0, 4.4], [3.0, 1.3, -4.6], 60, -1, 'easeOut')],                                                        // pull back to the queue
  s03: [K(91, [241.6, 1.9, 1.8], [239.4, 2.5, -4.2], 52, 1), K(138, [240.6, 1.9, 0.4], [239.3, 2.4, -4.2], 48, -1, 'easeOut')],
  s04: [K(150, [242.2, 2.25, -3.0], [242.2, 2.25, -4.46], 40, -2, 'easeOut'), K(172, [242.15, 2.2, -3.1], [242.2, 2.25, -4.46], 38, 1),
        K(212, [242.6, 1.8, 0.4], [240.3, 1.5, -2.6], 52, -1.5, 'easeOut')],
  s05: [K(213, [-1.5, 6.5, 4.6], [0.5, 1.5, -3], 56, 2), K(270, [-0.8, 2.4, 4.3], [0.0, 1.4, -3], 54, -1, 'easeOut')],
  s06: [K(290, [4.85, 1.5, -2.3], [4.85, 1.3, -4.9], 52, -1.5, 'easeOut'), K(337, [4.6, 1.6, -1.9], [4.7, 1.4, -4.8], 52, 1.5)],
  s07: [K(338, [357.8, 1.35, 0.2], [359.0, 0.95, -1.0], 46, -1), K(400, [360.8, 1.45, 0.6], [360.3, 1.0, -1.0], 46, 1.5, 'easeOut')],
  s08: [K(401, [118.0, 1.7, 2.4], [119.8, 1.6, -2.5], 50, -1.5), K(462, [120.5, 1.75, 0.6], [120.4, 1.7, -2.6], 46, 1, 'easeOut')],
  s09: [K(463, [3.75, 1.95, -4.6], [3.75, 1.95, -6.05], 38, 0), K(500, [3.0, 1.45, -2.8], [3.4, 1.4, -4.8], 44, -1.5, 'easeOut'),
        K(543, [1.6, 1.8, -1.0], [0.6, 1.6, -5.3], 50, 1.5)],
  s10: [K(544, [598.3, 1.25, 0.7], [598.9, 0.95, -0.9], 40, -1.5), K(614, [601.4, 1.4, 0.9], [600.6, 1.05, -1.1], 46, 1.5, 'easeOut')],
  s11: [K(615, [3.6, 1.6, 2.5], [2.6, 1.4, -4.5], 52, 1), K(677, [3.0, 7.0, 4.8], [2.4, 1.0, -4.5], 60, -2, 'easeOut')],
  s12: [K(698, [-3.0, 0.8, -1.3], [-4.8, 0.6, -3.8], 50, 2, 'easeOut'), K(727, [-3.2, 0.9, -1.7], [-4.85, 0.7, -3.85], 46, -1)],
  s13: [K(742, [9.6, 1.3, -2.2], [7.8, 1.15, -4.6], 42, -1.5, 'easeOut'), K(770, [8.6, 1.55, -2.6], [7.5, 1.5, -4.4], 38, 1), K(799, [6.3, 1.6, -2.2], [7.5, 1.45, -4.5], 44, -1.5)],
  s14: [K(800, [241.6, 1.7, 1.2], [242.8, 1.6, -3.1], 52, 1), K(842, [242.2, 1.8, -0.2], [242.9, 1.75, -3.1], 50, -1.5, 'easeOut')],
  s15: [K(860, [241.8, 1.8, -1.2], [241.85, 1.7, -4.2], 50, 1.5, 'easeOut'), K(904, [242.4, 1.8, -0.2], [241.8, 1.65, -4.1], 52, -1)],
  s16: [K(905, [3.4, 2.0, 0.5], [3.6, 1.6, -5.0], 52, -1), K(956, [3.9, 1.75, -2.8], [3.8, 1.85, -6.0], 42, 1.5, 'easeOut')],
  s17: [K(957, [121.6, 1.75, 1.6], [120.2, 1.7, -2.5], 46, 1), K(997, [120.5, 1.75, -0.5], [120.1, 1.65, -2.5], 38, -1, 'easeOut')],
  s18: [K(1008, [121.75, 2.05, -1.7], [121.75, 2.05, -2.76], 40, -2, 'easeOut'), K(1020, [121.8, 2.06, -1.75], [121.75, 2.05, -2.76], 39, -1),
        K(1032, [122.4, 2.05, -1.65], [122.4, 2.05, -2.76], 40, 2, 'easeOut'), K(1045, [122.45, 2.06, -1.7], [122.4, 2.05, -2.76], 39, 1),
        K(1057, [123.05, 2.05, -1.65], [123.05, 2.05, -2.76], 40, -1.5, 'easeOut'), K(1073, [122.5, 2.2, -0.3], [122.4, 2.05, -2.76], 52, 1)],
  s19: [K(1074, [3.6, 1.7, 1.2], [3.2, 1.5, -4.6], 54, -2), K(1125, [3.9, 2.4, 2.2], [3.2, 1.6, -4.6], 56, 1.5)],
  s20: [K(1159, [3.4, 11, 4], [2.4, 3, -20], 56, -2, 'easeOut')],
  s21: [K(1200, [2.4, 30, 16], [2.4, 0, -30], 60, 2, 'easeOut')],
  s22: [K(1201, [241.6, 1.9, 1.2], [240.2, 1.75, -2.6], 48, 1), K(1249, [240.7, 1.8, -0.6], [240.15, 1.75, -2.6], 40, -1.5, 'easeOut')],
  s23: [K(1250, [365.0, 1.5, 0.6], [365.5, 1.1, -1.4], 40, -1), K(1300, [367.5, 2.8, 3.6], [365.3, 1.3, -1.8], 54, 1.5, 'easeOut')],
  s24: [K(1315, [360.9, 1.5, 0.3], [360.0, 1.1, -1.0], 40, -1.5, 'easeOut'), K(1360, [360.3, 1.4, 0.1], [360.0, 1.0, -1.0], 36, 1)],
  s25: [K(1410, [365, 3.8, 6.8], [359, 1.2, -4], 58, -1.5, 'easeOut')],
  s26: [K(1411, [240.0, 1.8, 2.2], [238.3, 1.7, -2.8], 50, 1), K(1450, [238.7, 1.8, -0.2], [238.0, 1.75, -2.8], 44, -1, 'easeOut'),
        K(1480, [238.01, 1.3, -2.05], [237.745, 1.25, -2.91], 34, 1.5, 'easeOut')],   // rack in to the tiny circled code
  s27: [K(1500, [239.0, 1.75, -0.8], [238.5, 1.75, -2.6], 44, -1.5, 'easeOut'), K(1530, [238.9, 1.8, -0.5], [238.2, 1.7, -2.7], 50, 1)],
  s28: [K(1531, [2.9, 1.9, -3.4], [2.7, 1.55, -5.9], 46, 1), K(1585, [2.85, 1.6, -4.5], [2.75, 1.25, -5.8], 40, -1, 'easeOut')],
  s29: [K(1610, [2.82, 1.35, -5.45], [2.8, 1.057, -5.78], 36, -1.5, 'easeOut'), K(1637, [2.8, 1.3, -5.42], [2.8, 1.057, -5.78], 32, 1)],
  s30: [K(1638, [241.0, 1.7, 2.6], [240.0, 1.3, -1.5], 52, -1), K(1697, [240.6, 1.6, 1.6], [239.95, 1.25, -1.5], 48, 1.5, 'easeOut')],
  s31: [K(1741, [239.9, 1.6, 0.9], [239.7, 1.45, -0.75], 38, -1, 'easeOut')],
  s32: [K(1742, [16.0, 1.9, -1.3], [14.0, 1.5, -5], 48, -1.5), K(1782, [11.5, 3.5, 1.5], [8.5, 1.4, -4.6], 52, 1, 'easeOut'), K(1822, [2.5, 4.5, 3.5], [-3.5, 1.3, -4.5], 56, -1)],
  s33: [K(1838, [-2, 0.7, 2.8], [-6, 1.4, 0], 48, 1.5, 'easeOut'), K(1860, [-1.6, 0.8, 2.3], [-4.8, 1.4, 0], 46, -1)],
  s34: [K(1861, [-9.0, 1.9, 4.5], [-14, 1.3, 0.3], 52, -1), K(1904, [-9.8, 1.7, 3.8], [-14, 1.4, 0.3], 48, 1.5, 'easeOut')],
  s35: [K(1920, [-11.0, 0.75, -2.7], [-11.6, 0.3, -4.2], 40, -1, 'easeOut'), K(1935, [-11.05, 0.7, -2.85], [-11.6, 0.3, -4.2], 38, 1)],
  s36: [K(1936, [480, 6, 6], [480, 2, -4], 56, 2), K(1974, [478.4, 1.85, 0.4], [477.3, 1.75, -3.0], 46, -1, 'easeOut')],
  s37: [K(1990, [480.4, 1.1, -0.2], [480, 2.45, -4.6], 46, 1.5, 'easeOut'), K(2028, [480.3, 1.3, -1.0], [480, 2.6, -4.6], 44, -1)],
  s38: [K(2040, [481.3, 2.3, -2.6], [480.8, 2.0, -3.75], 40, -2, 'easeOut'), K(2066, [481.5, 2.2, 2.2], [480, 1.4, -2.0], 54, 1.5, 'easeOut')],
  s39: [K(2067, [601.4, 1.7, 1.6], [600.4, 1.2, -1.9], 48, -1), K(2105, [601.0, 1.5, 0.6], [600.4, 1.1, -1.95], 46, 1, 'easeOut'), K(2142, [600.9, 1.4, -0.4], [600.6, 0.95, -1.9], 42, -1)],
  s40: [K(2165, [601.0, 1.15, -1.45], [600.88, 0.77, -1.8], 34, -1.5, 'easeOut'), K(2217, [600.7, 1.1, -1.42], [600.88, 0.77, -1.8], 30, 1.5)],
};
const hand = (f, a = 0.03) => [a * Math.sin(f * 0.13) + a * 0.5 * Math.sin(f * 0.31), a * 0.7 * Math.sin(f * 0.17 + 1), a * 0.5 * Math.sin(f * 0.11 + 2)];
const add3 = (a, b) => a.map((v, i) => v + b[i]);
const sameSet = (a, b) => a.set.split('_')[0] === b.set.split('_')[0] && a.set === b.set;
function keysFor(sid) {
  const S = byId(sid), i = SHOTS.indexOf(S), prev = SHOTS[i - 1];
  let keys = CAM[sid];
  if (prev && sameSet(prev, S) && keys[0].f > S.a) { const pk = keysFor(prev.id), last = pk[pk.length - 1]; keys = [{ ...last, f: S.a, path: undefined }, ...keys]; }
  return keys;
}
const KICKS = [{ f: 1006, a: 0.012 }, { f: 1030, a: 0.012 }, { f: 1055, a: 0.016 }, { f: 1505, a: 0.012 }, { f: 2049, a: 0.025 }];
export const camAt = (f, sid = shotAt(f).id) => {
  const c = camFromKeys(keysFor(sid), f, { creep: 0.0006, kicks: KICKS });
  const h = hand(f, sid === 's29' || sid === 's40' ? 0.006 : 0.03); c.look = add3(c.look, h); c.roll = (c.roll || 0) + 0.8 * Math.sin(f * 0.07);
  return c;
};
export const dofAt = (f, sid = shotAt(f).id) => {
  const c = camAt(f, sid), d = Math.hypot(...c.look.map((v, i) => v - c.pos[i]));
  return { focus: Math.max(0.3, d), cinf: c.fov >= 54 ? 0 : 8 };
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
const swing = (u, a, b) => ({ a, b, t: q(clamp(u), 2) });
const walker = (f, f0, f1, p0, p1) => { const u = clamp((f - f0) / (f1 - f0)); return { pos: p0.map((v, i) => lerp(v, p1[i], u)), phase: u > 0 && u < 1 ? q(((f - f0) / 15) % 1, 2) : null, u }; };
const hop = (f, k, amp = 0.14, sp = 0.45) => Math.abs(Math.sin(f * sp + k * 1.3)) * amp;
const SW = 0.15;   // street pavement top
const kidS = 0.62;

export const actorsAt = (f, T, sid = shotAt(f).id) => {
  const out = [], n = +sid.slice(1), L = (seed) => life(f, seed);
  const add = (who, opts, pos, s, flip) => out.push(P_(T, who, opts, pos, s ?? (CAST[who].kid ? kidS : 0.65), flip));
  const P = (who, seed, opts, pos, s, flip) => { const l = L(seed); add(who, { blink: l.blink, headTilt: l.headTilt, ...opts }, [pos[0], pos[1] + l.bob, pos[2]], s, flip); };
  const ROSA_C = [SX + 0.2, 0.16, -6.45];
  const xs = ['x1', 'x2', 'x3', 'x4', 'x5', 'x6', 'x7', 'x8', 'x9', 'x10'];
  switch (sid) {
    // ---------------- street ----------------
    case 's01': case 's02': {
      P('boyet', 1, { expr: f < 30 ? 'grin' : 'laugh', look: 0.3, R: f < 8 ? 'holdUp' : swing(ramp(f, 2, 10), 'holdUp', 'up'), propR: 'sodabottle', L: f > 30 ? 'up' : 'hip' }, [SX + 0.6, SW + (f > 30 ? hop(f, 0, 0.08) : 0), -4.75]);
      P('rosa', 2, { expr: 'beam', look: -0.2, R: 'holdUp', propR: 'sodabottle', L: wave(f, 'up', 'wave', 0.6), talk: talkAt(f, n === 2) }, ROSA_C, 0.66);
      if (n === 2) {
        [[1.9, 'x1'], [1.0, 'x2'], [0.1, 'x5'], [4.1, 'x4'], [5.0, 'x9'], [5.9, 'x3']].forEach(([x, w], k) =>
          P(w, 10 + k, { expr: ['beam', 'grin', 'laugh', 'smile', 'beam', 'grin'][k], look: x < SX ? 0.5 : -0.5, R: wave(f + k * 5, 'holdUp', 'up', 0.5), propR: 'sodabottle', L: k % 2 ? 'hip' : 'hang' }, [x, SW + hop(f, k, 0.05, 0.3), -4.45 + (k % 2) * 0.25]));
      }
      break;
    }
    case 's05': {
      P('dado', 20, { expr: f < 245 ? 'shock' : 'laugh', look: -0.6, R: f > 245 ? 'point' : 'hang', L: f > 245 ? 'hip' : 'hang' }, [-1.4, SW, -4.45]);
      P('x6', 21, { expr: f < 250 ? 'neutral' : 'grin', look: -0.5, R: 'holdUp', propR: 'sodabottle' }, [0.5, SW, -4.7]);
      break;
    }
    case 's06': {
      const out_ = f >= 298, blow = f >= 305 && f < 330;
      P('rosa', 22, { expr: f < 298 ? 'bored' : blow ? 'smirk' : 'smugsmile', look: 0.4, R: out_ ? 'holdUp' : 'point', propR: out_ ? 'sodabottle' : null, L: 'hip', talk: blow ? 0.5 : 0 }, [SX + 1.95, SW, -4.55], 0.66);
      break;
    }
    case 's09': {
      const cmp = f >= 490;
      P('boyet', 23, { expr: f < 500 ? 'think' : f < 520 ? 'shock' : 'beam', look: f < 505 ? 0.6 : -0.2, R: 'holdUp', propR: 'cap349', L: f > 520 ? 'up' : 'hip' }, [SX + 1.0, SW + (f > 520 ? hop(f, 1, 0.07) : 0), -4.75]);
      P('rosa', 24, { expr: cmp ? 'beam' : 'smile', look: -0.6, R: f > 505 ? 'point' : 'hang', L: 'hip', talk: talkAt(f, f > 515) }, [0.5, SW, -4.7], 0.66, true);
      P('x7', 25, { expr: 'shock', look: 0.4, L: 'mouth', R: 'mouth' }, [-1.3, SW, -4.4]);
      break;
    }
    case 's11': {
      [[0.4, 'x1', -4.4], [1.6, 'x2', -4.6], [3.0, 'boyet', -4.7], [4.4, 'x4', -4.45], [5.6, 'x9', -4.6], [6.8, 'x3', -4.4], [-1.0, 'x5', -4.5], [8.2, 'x6', -4.55],
       [1.0, 'x8', -1.6], [4.0, 'x10', -2.0], [6.4, 'x7', -1.4]].forEach(([x, w, z], k) => {
        const drink = Math.sin(f * 0.18 + k) > 0;
        P(w, 30 + k, { expr: drink ? 'laugh' : 'beam', look: (k % 3 - 1) * 0.5, R: drink ? 'mouth' : 'holdUp', propR: 'sodabottle', L: k % 2 ? 'up' : 'hip' }, [x, (z > -3.6 ? 0 : SW) + hop(f, k, 0.06, 0.35), z]);
      });
      P('rosa', 41, { expr: 'laugh', look: 0, R: 'holdUp', propR: 'sodabottle', L: 'up' }, ROSA_C, 0.66);
      break;
    }
    case 's12': {
      P('boyet', 42, { expr: f < 712 ? 'think' : 'beam', look: -0.7, R: 'holdUp', L: f > 712 ? 'up' : 'hip' }, [-4.6, SW, -4.2]);
      break;
    }
    case 's13': {
      P('lola', 43, { expr: f < 750 ? 'think' : 'beam', look: 0.5, R: 'holdUp', propR: 'magnifier', L: 'holdUp', propL: 'cap349' }, [7.5, SW, -4.35]);
      P('x5', 44, { expr: f < 770 ? 'neutral' : 'shock', look: 0.6, R: 'hang', L: 'hip' }, [5.7, SW, -4.6]);
      break;
    }
    case 's16': case 's19': case 's20': case 's21': {
      const win = n >= 19, jump = (k) => (win ? hop(f, k, 0.22, 0.5) : 0);
      P('rosa', 50, { expr: win ? 'laugh' : 'think', look: 0.3, R: win ? wave(f, 'up', 'holdUp', 0.9) : 'chin', propR: win ? 'cap349' : null, L: win ? 'up' : 'hip' }, [ROSA_C[0], ROSA_C[1] + jump(0) * 0.5, ROSA_C[2]], 0.66);
      P('boyet', 51, { expr: win ? 'laugh' : 'think', look: 0.6, R: win ? 'up' : 'holdUp', propR: 'cap349', L: win ? 'up' : 'hip' }, [SX + 0.8, SW + jump(1), -4.8]);
      P('dado', 52, { expr: win ? 'shock' : 'think', look: 0.4, R: win ? 'up' : 'chin', propR: win ? 'cap349' : null, L: win ? 'up' : 'hip' }, [SX + 2.0, SW + jump(2), -4.6]);
      [[SX - 0.8, 'x2'], [SX + 3.0, 'x8'], [SX - 1.9, 'x4']].forEach(([x, w], k) =>
        P(w, 53 + k, { expr: win ? ['beam', 'laugh', 'shock'][k] : 'neutral', look: 0.5 - k * 0.4, R: win ? 'up' : 'hang', L: win ? wave(f + k * 5) : 'hip', propR: win ? 'cap349' : null }, [x, SW + jump(3 + k), -4.4 + (k % 2) * 0.3]));
      if (n >= 20) [[-6, -3.2], [-3, -3.0], [7, -3.1], [10, -3.3]].forEach(([x, z], k) => P(xs[(k + 3) % 10], 60 + k, { expr: 'laugh', R: 'up', L: 'up' }, [x, hop(f, k, 0.2, 0.5), z]));
      break;
    }
    case 's28': case 's29': {
      P('rosa', 61, { expr: f < 1560 ? 'think' : 'stern', look: 0.4, R: 'holdUp', propR: 'magnifier', L: 'hip' }, ROSA_C, 0.66);
      break;
    }
    case 's32': {
      const Q = ['x1', 'x2', 'x3', 'x9', 'x5', 'x6', 'x8', 'x4', 'x10', 'x7', 'x1', 'x2', 'x3', 'x9', 'x5', 'x6'];
      Q.forEach((w, k) => P(w, 70 + k, { expr: ['bored', 'sleepy', 'bored', 'think', 'nervous'][k % 5], look: 0.6, R: k === 0 ? 'holdUp' : k % 3 ? 'hang' : 'cross', L: k % 3 ? 'hip' : 'cross', propR: k === 0 ? 'peso' : null },
        [13.0 - k * 1.05, SW, -4.25 + (k % 2) * 0.2], CAST[w].kid ? kidS : 0.65, k === 0));
      break;
    }
    case 's33': {
      const w = walker(f, 1823, 1860, [-9.0, 0, 0.2], [-6.2, 0, 0.2]);
      P('dado', 80, { expr: 'angry', look: 0.6, R: wave(f, 'holdUp', 'up', 0.7), propR: 'placard', L: 'point', walk: w.phase }, w.pos);
      [['x4', -1.4, -1.0], ['x8', -1.8, 1.1], ['x2', -3.0, 0.0], ['x5', -3.2, -1.3], ['x3', -4.4, 0.8], ['x9', -4.8, -0.6]].forEach(([who, dx, dz], k) =>
        P(who, 81 + k, { expr: k % 2 ? 'angry' : 'stern', look: 0.6, R: k % 2 ? 'holdUp' : wave(f + k * 4, 'holdUp', 'up', 0.7), propR: 'placard', L: 'hip', walk: w.phase != null ? q((w.phase + k * 0.3) % 1, 2) : null }, [w.pos[0] + dx, 0, w.pos[2] + dz]));
      break;
    }
    case 's34': {
      [['x4', -17.5, -4.3], ['x2', -16.6, -4.5], ['x8', -10.8, -4.4]].forEach(([w, x, z], k) => P(w, 90 + k, { expr: 'shock', look: k === 2 ? -0.6 : 0.6, L: 'mouth', R: k ? 'up' : 'mouth' }, [x, SW, z]));
      break;
    }
    // ---------------- office ----------------
    case 's03': {
      P('exec', 100, { expr: f < 110 ? 'smirk' : 'grin', look: 0.4, R: 'up', L: 'up', talk: 0 }, [238.9, 0, -3.9], 0.68);
      break;
    }
    case 's04': {
      if (f > 165) P('exec', 101, { expr: f < 182 ? 'smirk' : 'nervous', look: 0.3, R: f > 182 ? 'up' : 'hip', L: f > 182 ? 'up' : 'hang' }, [240.1, 0, -2.5], 0.68);
      break;
    }
    case 's14': {
      P('exec', 102, { expr: f < 812 ? 'grin' : 'beam', look: 0.6, R: f < 812 ? 'point' : 'up', L: f < 812 ? 'hip' : 'up' }, [242.4, hop(f, 0, f > 812 ? 0.1 : 0, 0.5), -2.9], 0.68);
      break;
    }
    case 's15': {
      const slam = f >= 872 && f < 884;
      P('exec', 103, { expr: f < 878 ? 'grin' : 'laugh', look: 0.6, R: slam ? 'up' : f < 872 ? 'holdUp' : 'thumb', L: 'hip', talk: talkAt(f, f > 880) }, [241.45, 0, -3.85], 0.68);
      break;
    }
    case 's22': {
      P('exec', 104, { expr: f < 1225 ? 'nervous' : 'shock', look: 0.2, R: 'holdUp', propR: 'phone', L: f > 1225 ? 'mouth' : 'hip', talk: talkAt(f, f > 1205 && f < 1222) }, [240.1, 0, -2.5], 0.68);
      break;
    }
    case 's26': case 's27': {
      P('exec', 105, { expr: n === 26 ? 'smirk' : f < 1500 ? 'stern' : 'smugsmile', look: n === 26 ? -0.6 : 0.3, R: n === 26 ? 'point' : f < 1500 ? 'cross' : wave(f, 'hip', 'point', 0.8), L: n === 26 ? 'hip' : 'cross',
        talk: talkAt(f, n === 27 && f > 1485 && f < 1528), headTilt: n === 27 && f > 1485 ? q(8 * Math.sin(f * 0.6), 1) : 0 }, [238.55, 0, -2.5], 0.68, n === 26);
      P('rep1', 106, { expr: 'think', look: -0.5, R: 'holdUp', propR: 'clipboard' }, [239.3, 0, 0.5]);
      P('rep2', 107, { expr: n === 27 ? 'shock' : 'neutral', look: -0.4, R: 'holdUp', propR: 'phone' }, [237.0, 0, 0.7]);
      P('dado', 108, { expr: n === 27 ? 'angry' : 'think', look: -0.4, R: n === 27 ? 'point' : 'chin', L: 'hip' }, [238.2, 0, 1.0]);
      break;
    }
    case 's30': case 's31': {
      P('exec', 110, { expr: 'smile', look: -0.5, R: n === 30 && f > 1655 && f < 1690 ? 'point' : 'cross', L: 'cross', talk: talkAt(f, n === 30 && f < 1660) }, [240.1, 0, -2.5], 0.68);
      const got = n === 31 || f > 1690;
      P('dado', 111, { expr: n === 31 ? (f < 1720 ? 'think' : 'bored') : f < 1690 ? 'grin' : 'shock', look: 0.5, R: got ? 'holdUp' : 'hang', propR: got ? 'peso' : null, L: 'hip' },
        [239.7, n === 31 ? -0.04 * ramp(f, 1715, 1741) : 0, -0.75]);
      break;
    }
    // ---------------- studio ----------------
    case 's08': case 's17': case 's18': {
      const open_ = n === 17 && f > 965;
      P('anchor', 120, { expr: n === 8 ? 'smile' : n === 17 ? (f < 985 ? 'stern' : 'shock') : 'stern', look: n === 8 ? -0.2 : 0.4, R: n === 17 ? 'holdUp' : n === 8 ? 'point' : 'hang', propR: n === 17 ? 'envelope' : 'mic', L: n === 17 ? 'holdUp' : 'hang',
        talk: talkAt(f, n === 8 || (n === 18)) }, [120.0, 0.25, -2.55], 0.66);
      break;
    }
    // ---------------- factory ----------------
    case 's07': case 's23': case 's24': case 's25': {
      P('worker', 130, { expr: n === 7 ? 'bored' : n === 24 ? 'shock' : 'nervous', look: -0.5, R: n === 24 ? 'up' : 'holdUp', propR: n === 24 ? null : 'clipboard', L: n === 24 ? 'up' : 'hip' }, [361.6, 0, -0.2], 0.65);
      break;
    }
    // ---------------- court ----------------
    case 's36': case 's37': case 's38': {
      P('judge', 140, { expr: 'stern', look: 0.2, R: n === 37 && f > 2000 ? 'up' : n === 38 && f < 2049 ? 'up' : 'hip', L: 'hip', talk: talkAt(f, n === 38 && f > 2052) }, [480.0, 1.0, -4.55], 0.68);
      const lost = n === 38 && f > 2052;
      P('dado', 141, { expr: lost ? 'sleepy' : 'nervous', look: 0.6, R: lost ? 'hang' : 'chin', L: 'hang', headTilt: lost ? 14 : 0 }, [478.6, lost ? -0.06 : 0, -0.85]);
      P('exec', 142, { expr: lost ? 'smugsmile' : 'neutral', look: -0.6, R: lost ? 'thumb' : 'cross', L: lost ? 'hip' : 'cross' }, [481.4, 0, -0.85], 0.68);
      [['x3', -2.6, 0.2], ['x9', -1.6, 0.25], ['x6', 1.5, 0.2], ['x1', 2.6, 0.25]].forEach(([w, dx, dz], k) =>
        P(w, 143 + k, { pose: 'sit', expr: lost ? 'shock' : 'think', look: -0.2, L: lost && k === 1 ? 'mouth' : 'hang', R: 'hang' }, [480 + dx, 0.0, -0.4 + dz]));
      break;
    }
    // ---------------- home ----------------
    case 's10': {
      const k = Math.floor(ramp(f, 548, 610) * 10);
      P('lola', 150, { expr: f < 590 ? 'think' : 'smugsmile', look: -0.3, R: 'holdUp', propR: 'coin', L: 'hip' }, [lerp(598.9, 601.0, ramp(f, 548, 610)), 0, -1.55]);
      break;
    }
    case 's39': {
      P('rosa', 151, { expr: f < 2100 ? 'neutral' : 'smile', look: 0.6, R: f > 2080 ? 'holdUp' : 'hang', L: 'hang', headTilt: f > 2110 ? 6 : 0 }, [600.0, 0, -1.75], 0.66);
      break;
    }
    default: break;
  }
  return out;
};
