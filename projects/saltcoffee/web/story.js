// "Why Grandpa Puts Salt in His Coffee": 28-shot timeline, timed to work/voice_x1.1.wav (78.99 s) -> 2,380 frames.
// World coordinates: three.js Y-up metres. Set X offsets: kitchen 0, tongue 120, party 240.
// Inside a set the camera never cuts: a shot continues from the previous shot's last pose. Set changes are moving dissolves.
import { clamp, lerp, ramp, camFromKeys, idle, blinkAt, q, M } from './motion.js';
import { CAST } from './cast.js';

export const FPS = 30, TOTAL = 2380;
const sh = (id, a, b, set, xf = 0) => ({ id, a, b, set, xf });
export const SHOTS = [
  sh('s01', 0, 57, 'kitchen'), sh('s02', 58, 120, 'kitchen'), sh('s03', 121, 185, 'kitchen'), sh('s04', 186, 237, 'kitchen'),
  sh('s05', 238, 318, 'kitchen'), sh('s06', 319, 391, 'kitchen'), sh('s07', 392, 505, 'kitchen'), sh('s08', 506, 563, 'kitchen'),
  sh('s09', 564, 615, 'kitchen'), sh('s10', 616, 680, 'kitchen'), sh('s11', 681, 747, 'kitchen'), sh('s12', 748, 851, 'kitchen'),
  sh('s13', 852, 938, 'kitchen'), sh('s14', 939, 1054, 'kitchen'), sh('s15', 1055, 1124, 'kitchen'), sh('s16', 1125, 1263, 'kitchen'),
  sh('s17', 1264, 1352, 'kitchen', 10),
  sh('s18', 1353, 1465, 'tongue'), sh('s19', 1466, 1518, 'tongue'), sh('s20', 1519, 1616, 'tongue'), sh('s21', 1617, 1722, 'tongue'),
  sh('s22', 1723, 1860, 'tongue', 8),
  sh('s23', 1861, 1966, 'party', 8),
  sh('s24', 1967, 2050, 'kitchen'), sh('s25', 2051, 2133, 'kitchen'), sh('s26', 2134, 2197, 'kitchen'), sh('s27', 2198, 2278, 'kitchen'),
  sh('s28', 2279, 2379, 'kitchen'),
];
export const shotAt = (f) => SHOTS.find((s) => f >= s.a && f <= s.b) || SHOTS[SHOTS.length - 1];
const byId = (id) => SHOTS.find((s) => s.id === id);

// ---------- story events shared with the Blender sets (sets_saltcoffee.py reads them from frames.json 'fx') ----------
export const fxAt = (f, sid = shotAt(f).id) => {
  const S = byId(sid), n = +sid.slice(1);
  if (S.set === 'kitchen') {
    const o = {};
    // salt pouring from Ben's hand into his mug (pinch = only a few grains)
    o.pour = (f <= 62 || (f >= 405 && f <= 450)) ? 1 : (f >= 2021 && f <= 2046 ? 0.25 : 0);
    o.held = (f <= 70 || (f >= 392 && f <= 458) || (n === 24) || (n === 25 && f < 2088)) ? 1 : 0;
    o.shaker = n >= 27 ? 'center' : 'ben';
    o.stir = n === 5 ? 1 : 0;
    // Marco's sugar: three spoons, then the Monday fourth
    if (n === 6) { const S4 = [[324, 336], [336, 348], [348, 360], [372, 388]]; let k = S4.findIndex(([a, b]) => f < b); if (k < 0) k = 4; o.scoop = k + (k < 4 ? ramp(f, S4[k][0], S4[k][1]) : 0); }
    o.cal = f >= 852 ? 'd30' : f >= 794 ? 'd5' : f >= 748 ? 'd2' : 'mon';
    const flips = [748, 794, 852].filter((t) => f >= t && f < t + 14);
    o.flip = flips.length ? ramp(f, flips[0], flips[0] + 12) : -1;
    o.calprev = f >= 852 ? 'd5' : f >= 794 ? 'd2' : 'mon';
    o.calpulse = n === 6 && f >= 356 ? ramp(f, 356, 372) : 0;
    o.freeze = n === 7 && f >= 452 ? 1 : 0;
    if (n === 10 || n === 11 || (n === 12 && f < 770)) { o.bub = 1; o.bubs = M.back(ramp(f, 660, 676)); o.bubk = 'chat1'; o.react = n >= 11 ? ramp(f, 700, 770) : 0; }
    if (n === 28) { o.bub = 2; o.bubs = M.back(ramp(f, 2290, 2306)); o.bubk = 'chat2'; o.react = ramp(f, 2312, 2379); }
    o.bills = n === 12 && f >= 820 ? ramp(f, 820, 836) : n === 13 ? 1 : -1;
    o.slide = n === 14 ? M.smooth(ramp(f, 974, 1007)) : (n >= 15 && n <= 17) ? 1 : 0;
    o.anahold = (n === 15 || n === 16) ? 1 : 0;
    o.lid = n === 16 && f >= 1236 ? ramp(f, 1236, 1252) : -1;
    o.spark = (n === 4 && f >= 215) ? 1 : (n === 16 && f >= 1190) ? 2 : (n === 27 && f >= 2240) ? 3 : 0;
    o.web = n >= 26 ? 1 : 0; o.fly = n === 26 ? 1 : 0;
    o.reach = n === 27 ? ramp(f, 2234, 2262) : n === 28 ? 1 : 0;
    o.burst = n === 27 && f >= 2252 ? ramp(f, 2252, 2290) : -1;
    o.hoop = f >= 2328 ? 'salty' : 'sweet'; o.hoopflip = f >= 2328 && f < 2342 ? ramp(f, 2328, 2340) : -1;
    o.stand = n >= 27 ? 1 : 0; o.piastand = n >= 24 && n <= 26 ? 1 : 0;
    // 3D mugs only where nobody holds the same mug as a 2D prop
    o.benmug = (f <= 70 || (f >= 392 && f <= 458) || n === 14 || n === 17 || (n >= 24 && n <= 26)) ? 1 : 0;
    o.marcomug = [5, 6, 16, 17, 26].includes(n) ? 1 : 0;
    return o;
  }
  if (S.set === 'tongue') return {
    drops: f < 1530 ? 1 : 0, sugar: n === 20 ? ramp(f, 1519, 1556) : (n > 20 ? 1 : -1), salt: n === 21 ? ramp(f, 1626, 1662) : (n > 21 ? 1 : -1),
    rings: (f >= 1468 && f < 1612) ? 1 : 0, sweetrings: n === 20 && f >= 1572 ? 1 : 0, calm: n >= 21 && f >= 1660 ? 1 : 0,
    choc: n === 22 ? ramp(f, 1780, 1800) : -1, cara: n === 22 ? ramp(f, 1800, 1820) : -1, spark: n === 22 && f >= 1826 ? 1 : 0,
  };
  if (S.set === 'party') return { knob: 1 - M.smooth(ramp(f, 1872, 1900)) * 0.8, rings: f < 1895 ? 1 : 1 - ramp(f, 1895, 1912) };
  return {};
};

// ---------- cameras ----------
// key = [frame, pos, look, fov, roll?, ease?]. Inside a set the first key of a shot repeats the previous shot's last pose (no cut).
const K = (f, pos, look, fov, roll = 0, ease = 'smooth') => ({ f, pos, look, fov, roll, ease });
const CAL = [2.7, 1.75, -4.95];
const CAM = {
  // hook: macro on the salt raining into BEN's mug, rising to Old Ben's smug face
  s01: [K(0, [1.42, 1.02, -1.2], [1.62, 0.86, -1.66], 38, -2), K(28, [1.25, 1.12, -0.75], [1.66, 0.98, -1.7], 40, 1.5, 'easeOut'), K(57, [1.05, 1.3, -0.25], [1.8, 1.12, -1.75], 44, -1.5)],
  // whip to the family along the table
  s02: [K(70, [2.75, 1.45, 0.3], [0.2, 1.05, -2.6], 46, 2, 'easeOut'), K(120, [2.55, 1.4, 0.1], [0.15, 1.05, -2.6], 44, -1.5)],
  // the whole family laughs: wide front
  s03: [K(150, [-0.5, 1.6, 1.3], [0.0, 1.05, -2.6], 56, 1.5, 'easeOut'), K(185, [0.3, 1.55, 1.2], [0.0, 1.05, -2.6], 54, -1.5)],
  // flash-forward: they take one sip
  s04: [K(205, [0.0, 1.35, -0.4], [0.0, 1.12, -2.6], 48, 2, 'easeOut'), K(237, [0.05, 1.3, -0.7], [0.0, 1.12, -2.6], 46, -2)],
  // "the normal way": rise over the breakfast table
  s05: [K(262, [0.1, 2.15, -0.9], [0.0, 0.76, -1.85], 48, 0, 'easeOut'), K(318, [-0.35, 1.75, -0.5], [-0.1, 0.95, -2.15], 46, 2)],
  // three spoons of sugar... four if it's Monday (whip to the calendar)
  s06: [K(330, [0.12, 1.12, -1.35], [0.25, 0.8, -2.0], 38, -2, 'easeOut'), K(352, [0.45, 1.08, -1.3], [0.25, 0.8, -2.0], 36, 2), K(360, [1.0, 1.95, -1.15], [2.2, 1.75, -4.0], 40, 0), K(368, [1.55, 1.85, -1.95], CAL, 32, 1, 'easeOut'), K(391, [1.7, 1.82, -1.95], [2.7, 1.72, -4.95], 36, -1.5)],
  // Ben shakes the salt... the whole kitchen freezes (pull back wide)
  s07: [K(412, [2.75, 1.35, -0.55], [1.8, 1.08, -1.75], 42, -1.5, 'easeOut'), K(448, [2.45, 1.28, -0.75], [1.72, 1.0, -1.75], 38, 1.5), K(478, [3.4, 1.9, 1.0], [0.3, 1.0, -2.4], 52, -1, 'easeOut'), K(505, [3.1, 1.85, 1.25], [0.1, 1.0, -2.4], 50, 1.5)],
  // "Dad... that's the salt." over Ben's shoulder to Ana
  s08: [K(522, [3.08, 1.45, -1.2], [-0.3, 1.15, -2.6], 30, 1.5, 'easeOut'), K(563, [2.95, 1.42, -1.3], [-0.25, 1.15, -2.6], 28, -1.5)],
  // "Grandpa, are you making soup?"
  s09: [K(580, [0.55, 1.25, -0.95], [0.98, 1.12, -2.55], 40, -2, 'easeOut'), K(615, [0.35, 1.3, -0.85], [0.8, 1.1, -2.55], 44, 1.5)],
  // Leo films it: tilt up to the chat bubble
  s10: [K(632, [1.75, 1.3, -0.55], [1.05, 1.2, -2.5], 44, 1.5, 'easeOut'), K(680, [1.45, 1.55, -0.7], [1.02, 1.6, -2.4], 46, -1.5)],
  s11: [K(700, [1.15, 1.78, -0.85], [1.02, 1.75, -2.35], 46, -1.5, 'easeOut'), K(747, [0.55, 1.6, 0.3], [0.4, 1.3, -2.4], 50, 1.5, 'easeOut')],
  // Day two (calendar), they laugh; Day five (calendar), they bet (bills on the table)
  s12: [K(756, [1.55, 1.85, -1.95], CAL, 32, -1, 'easeOut'), K(776, [0.4, 1.55, 0.0], [0.1, 1.05, -2.45], 52, 1.5, 'easeOut'), K(798, [1.55, 1.85, -1.95], CAL, 32, -1.5, 'easeOut'),
        K(820, [0.7, 1.45, -0.9], [0.65, 0.82, -1.95], 44, 1, 'easeOut'), K(851, [0.4, 1.55, -0.3], [0.5, 1.0, -2.3], 48, -1.5)],
  // Day thirty: Ben still smiling over his mug
  s13: [K(860, [1.55, 1.85, -1.95], CAL, 32, 1.5, 'easeOut'), K(886, [2.75, 1.38, -0.75], [1.9, 1.15, -1.75], 40, -1, 'easeOut'), K(938, [2.55, 1.32, -0.95], [1.85, 1.15, -1.75], 36, 1.5)],
  // he slides his cup across the table (low, following the mug)
  s14: [K(955, [2.35, 0.98, -0.95], [1.55, 0.86, -1.75], 40, 1.5, 'easeOut'), K(974, [2.2, 0.98, -1.0], [1.4, 0.86, -1.8], 40, -1), K(1007, [0.25, 0.98, -1.15], [-0.4, 0.86, -2.05], 40, -1, 'linear'),
        K(1054, [-1.25, 1.4, 0.15], [0.9, 1.0, -2.1], 50, 1.5, 'easeOut')],
  // Ana tastes it... and stops
  s15: [K(1075, [-0.65, 1.3, -1.05], [-0.38, 1.2, -2.6], 40, -1.5, 'easeOut'), K(1098, [-0.5, 1.26, -1.15], [-0.38, 1.2, -2.6], 38, 1.5, 'easeOut'), K(1124, [-0.46, 1.26, -1.2], [-0.38, 1.2, -2.6], 36, -1)],
  // not salty, smooth, almost sweet... no sugar in it (the sugar bowl lid pops)
  s16: [K(1150, [-1.3, 1.38, -0.75], [-0.3, 1.15, -2.5], 44, 1.5, 'easeOut'), K(1200, [-1.0, 1.48, -0.4], [-0.05, 1.12, -2.5], 48, -1.5), K(1232, [0.3, 1.22, -0.95], [0.05, 0.85, -1.65], 40, 1, 'easeOut'),
        K(1263, [0.55, 1.4, -0.45], [0.15, 1.0, -2.3], 48, -1.5)],
  // "Wait... how?" wide puzzled family, then push into Ana's face (dissolve into the tongue)
  s17: [K(1292, [1.1, 1.65, 0.6], [0.0, 1.05, -2.4], 54, 1.5, 'easeOut'), K(1352, [-0.36, 1.22, -1.75], [-0.38, 1.2, -2.6], 40, -1, 'easeIn')],
  // inside the mouth: coffee drops rain on the tongue, down to the bitter sensors
  s18: [K(1353, [120.2, 3.4, 1.2], [120.0, 0.6, -3.0], 56, -2), K(1405, [119.4, 2.2, 0.6], [119.8, 0.7, -3.0], 52, 1.5, 'easeOut'), K(1440, [119.9, 1.3, 0.0], [119.9, 0.95, -3.1], 52, -1.5, 'easeOut'), K(1465, [119.7, 1.25, -0.2], [120.0, 0.95, -3.1], 50, 1.5)],
  // they scream at every drop
  s19: [K(1490, [120.9, 1.0, 0.0], [119.9, 0.85, -3.1], 46, 2, 'easeOut'), K(1518, [120.5, 1.1, -0.2], [119.9, 0.9, -3.1], 48, -1.5)],
  // sugar crashes in; the sweet sensors shout louder
  s20: [K(1535, [123.6, 2.2, 1.4], [120.2, 0.8, -2.4], 52, -1.5, 'easeOut'), K(1580, [123.2, 1.7, 1.0], [120.6, 0.9, -2.2], 50, 1.5), K(1616, [122.0, 1.45, 1.2], [120.4, 0.9, -2.6], 48, -1.5, 'easeOut')],
  // salt slips in (low, along the tongue) and quiets the bitter sensors
  s21: [K(1635, [122.8, 0.6, -1.0], [121.0, 0.3, -2.6], 44, 1.5, 'easeOut'), K(1665, [121.4, 0.75, -1.2], [120.0, 0.5, -3.0], 46, -1.5, 'linear'), K(1700, [120.4, 1.25, -0.6], [119.9, 1.0, -3.1], 48, 1.5, 'easeOut'), K(1722, [120.0, 1.3, -0.4], [119.9, 1.0, -3.1], 50, -1)],
  // chocolate and caramel finally get heard
  s22: [K(1750, [120.0, 1.6, 1.0], [120.0, 1.1, -2.4], 52, 1.5, 'easeOut'), K(1790, [119.2, 1.35, -0.2], [119.6, 1.2, -1.8], 44, -1.5, 'easeOut'), K(1815, [120.8, 1.35, -0.2], [120.4, 1.2, -1.7], 44, 1.5, 'easeOut'),
        K(1860, [120.0, 1.9, 1.6], [120.0, 1.1, -2.0], 56, -1.5, 'easeOut')],
  // the party: turn down the one loud guy
  s23: [K(1866, [238.6, 1.75, 1.2], [240.3, 1.25, -2.8], 52, -1.5), K(1888, [241.0, 1.45, -1.6], [241.45, 1.25, -3.2], 38, 1.5, 'easeOut'), K(1912, [240.9, 1.5, -0.6], [240.3, 1.25, -3.0], 42, -1.5, 'easeOut'),
        K(1966, [239.0, 1.7, 0.9], [240.1, 1.2, -2.6], 52, 1.5, 'easeOut')],
  // kitchen: the trick is the amount, one tiny pinch (macro)
  s24: [K(1967, [2.6, 1.45, 0.0], [1.7, 1.05, -1.8], 46, 1.5), K(2000, [2.2, 1.2, -0.9], [1.65, 1.0, -1.75], 40, -1.5, 'easeOut'), K(2030, [1.95, 1.0, -1.05], [1.62, 0.88, -1.66], 34, 1.5, 'easeOut'), K(2050, [1.9, 1.02, -1.1], [1.62, 0.9, -1.66], 32, -1)],
  // just enough to shush: Ben and Pia
  s25: [K(2075, [2.55, 1.35, -0.35], [1.7, 1.12, -1.9], 44, -1.5, 'easeOut'), K(2133, [2.35, 1.3, -0.55], [1.65, 1.12, -1.9], 40, 1.5)],
  // the sugar bowl sits untouched (cobweb, a fly)
  s26: [K(2145, [0.35, 1.05, -1.05], [0.0, 0.82, -1.6], 38, 1.5, 'easeOut'), K(2197, [-0.3, 1.0, -1.1], [0.0, 0.82, -1.6], 36, -1.5)],
  // five hands reach for the salt
  s27: [K(2215, [0.25, 2.25, 1.3], [0.25, 1.0, -2.1], 60, -1.5, 'easeOut'), K(2250, [0.55, 1.9, 0.9], [0.3, 1.0, -2.0], 56, 1.5), K(2278, [0.35, 1.75, 1.1], [0.25, 1.1, -2.2], 58, -1.5)],
  // "Day one of OUR salty coffee": bubble, then pull back to the whole family and the HOME SALTY HOME hoop
  s28: [K(2300, [0.3, 1.85, -0.4], [0.25, 1.85, -2.3], 50, 1.5, 'easeOut'), K(2335, [0.4, 1.6, 0.6], [0.25, 1.3, -2.3], 56, -1.5, 'easeOut'), K(2379, [0.2, 1.75, 1.3], [0.2, 1.45, -3.0], 56, 1.5)],
};
const hand = (f, a = 0.03) => [a * Math.sin(f * 0.13) + a * 0.5 * Math.sin(f * 0.31), a * 0.7 * Math.sin(f * 0.17 + 1), a * 0.5 * Math.sin(f * 0.11 + 2)];
const add3 = (a, b) => a.map((v, i) => v + b[i]);
function keysFor(sid) {
  const S = byId(sid), i = SHOTS.indexOf(S), prev = SHOTS[i - 1];
  let keys = CAM[sid];
  if (prev && prev.set === S.set && keys[0].f > S.a) { const pk = keysFor(prev.id), last = pk[pk.length - 1]; keys = [{ ...last, f: S.a }, ...keys]; }
  return keys;
}
const KICKS = [{ f: 452, a: 0.012 }, { f: 1096, a: 0.01 }, { f: 1236, a: 0.012 }, { f: 1519, a: 0.02 }, { f: 1534, a: 0.012 }, { f: 2252, a: 0.016 }];
const MACRO = new Set(['s01', 's06', 's24', 's26']);
export const camAt = (f, sid = shotAt(f).id) => {
  const c = camFromKeys(keysFor(sid), f, { creep: 0.0006, kicks: KICKS });
  const h = hand(f, MACRO.has(sid) ? 0.012 : 0.03); c.look = add3(c.look, h); c.roll = (c.roll || 0) + 0.8 * Math.sin(f * 0.07);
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
const hop = (f, k, amp = 0.14, sp = 0.45) => Math.abs(Math.sin(f * sp + k * 1.3)) * amp;
const kidS = 0.62, SEAT = 0.46, KSEAT = 0.6;
// seated family (behind the table, facing the camera) and Ben at the head of the table (flipped: his right hand reaches the table)
const SIT = { granddau: [-1.05, KSEAT, -2.55], daughter: [-0.38, SEAT, -2.6], dad: [0.32, SEAT, -2.6], grandson: [0.98, KSEAT, -2.55], ben: [1.95, SEAT, -1.75] };
const STAND = { granddau: [-0.95, 0, -2.4], daughter: [-0.4, 0, -2.7], dad: [0.25, 0, -2.75], grandson: [0.8, 0, -2.45], ben: [1.45, 0, -2.0] };
const walkIn = (f, f0, f1, a, b) => { const t = M.smooth(ramp(f, f0, f1)); return [lerp(a[0], b[0], t), Math.abs(Math.sin(t * Math.PI * 6)) * 0.05 * (t > 0 && t < 1 ? 1 : 0), lerp(a[2], b[2], t)]; };

export const actorsAt = (f, T, sid = shotAt(f).id) => {
  const out = [], n = +sid.slice(1), L = (seed) => life(f, seed);
  const add = (who, opts, pos, s, flip) => out.push(P_(T, who, opts, pos, s ?? (CAST[who].kid ? kidS : 0.65), flip));
  const P = (who, seed, opts, pos, s, flip, still = false) => { const l = still ? { bob: 0, headTilt: 0, blink: 0 } : L(seed); add(who, { blink: l.blink, headTilt: l.headTilt, ...opts }, [pos[0], pos[1] + l.bob, pos[2]], s, flip); };
  // the family at the breakfast table. e = {who: opts}; dy = {who: extra lift (laugh bounce)}
  const fam = (e, dy = {}, still = false) => {
    for (const [who, seed] of [['granddau', 1], ['daughter', 2], ['dad', 3], ['grandson', 4], ['ben', 5]]) {
      if (e[who] === null) continue;
      const p = SIT[who], o = { pose: 'sit', look: who === 'ben' ? -0.5 : 0.4, ...(e[who] || {}) };
      P(who, seed, o, [p[0], p[1] + (dy[who] || 0), p[2]], undefined, who === 'ben', still);
    }
  };
  const famStand = (e, dy = {}) => {
    for (const [who, seed] of [['granddau', 1], ['daughter', 2], ['dad', 3], ['grandson', 4], ['ben', 5]]) {
      const p = STAND[who], flip = who === 'ben' || who === 'grandson';
      P(who, seed, { look: flip ? -0.4 : 0.4, ...(e[who] || {}) }, [p[0], p[1] + (dy[who] || 0), p[2]], undefined, flip);
    }
  };
  const shake = (f, sp = 1.6) => wave(f, 'holdUp', 'hold', sp);
  const laughY = (k, a = 0.035) => hop(f, k, a, 0.55);
  switch (sid) {
    // ---------------- kitchen ----------------
    case 's01': case 's02': {
      const turned = f >= 109;
      fam({
        ben: { expr: f < 35 ? 'smugsmile' : f < 90 ? 'wink' : 'smugsmile', R: f <= 70 ? shake(f) : 'hold', propR: f <= 70 ? 'salt' : 'mug', L: 'hang' },
        granddau: { expr: turned ? 'shock' : 'smile', look: turned ? 0.7 : 0.1, R: turned ? 'mouth' : 'hold', propR: turned ? null : 'mug' },
        daughter: { expr: turned ? 'shock' : 'neutral', look: turned ? 0.7 : 0, R: 'hold', propR: 'mug' },
        dad: { expr: turned ? 'shock' : 'bored', look: turned ? 0.8 : -0.2, R: 'hold', propR: 'mug', L: turned ? 'up' : 'hang' },
        grandson: { expr: turned ? 'shock' : 'grin', look: turned ? 0.8 : 0, R: 'holdUp', propR: 'phone' },
      });
      break;
    }
    case 's03': fam({
      ben: { expr: 'smugsmile', R: 'hold', propR: 'mug' },
      granddau: { expr: 'laugh', look: 0.6, R: 'mouth', L: 'up' },
      daughter: { expr: f < 159 ? 'think' : 'smirk', look: 0.7, R: 'chin' },
      dad: { expr: 'laugh', look: 0.8, R: 'point', L: 'up', talk: talkAt(f, f < 175) },
      grandson: { expr: 'laugh', look: 0.8, R: 'point', L: wave(f, 'up', 'wave', 0.8) },
    }, { granddau: laughY(0), dad: laughY(1), grandson: laughY(2) }); break;
    case 's04': { const wow = f >= 217; fam({
      ben: { expr: 'wink', R: 'hold', propR: 'mug' },
      granddau: { expr: wow ? 'shock' : 'sleepy', R: 'mouth', propR: 'mug' }, daughter: { expr: wow ? 'shock' : 'sleepy', R: 'mouth', propR: 'mug' },
      dad: { expr: wow ? 'shock' : 'sleepy', R: 'mouth', propR: 'mug' }, grandson: { expr: wow ? 'shock' : 'sleepy', R: 'mouth', propR: 'mug' },
    }); break; }
    case 's05': fam({
      ben: { expr: 'neutral', R: 'hold', propR: 'mug', look: -0.2 },
      granddau: { expr: 'smile', R: wave(f, 'hold', 'holdUp', 0.6), look: 0.2 }, daughter: { expr: 'smile', R: 'hold', propR: 'mug', look: 0.3 },
      dad: { expr: 'grin', R: 'hold', look: -0.2, talk: talkAt(f, f > 290 && f < 310) }, grandson: { expr: 'grin', R: 'holdUp', propR: 'phone', look: -0.3 },
    }); break;
    case 's06': fam({
      ben: { expr: 'smirk', R: 'hold', propR: 'mug' }, granddau: { expr: 'grin', R: 'up', look: 0.3 },
      daughter: { expr: f < 356 ? 'smile' : 'smirk', R: 'hold', propR: 'mug', look: 0.4 },
      dad: { expr: f < 356 ? 'grin' : 'smugsmile', R: 'hold', look: -0.3 }, grandson: { expr: 'laugh', R: 'holdUp', propR: 'phone' },
    }); break;
    case 's07': { const fr = f >= 452; fam({
      ben: { expr: fr ? 'smugsmile' : 'smirk', R: f <= 458 ? shake(f, 1.9) : 'hold', propR: f <= 458 ? 'salt' : 'mug', look: -0.4 },
      granddau: { expr: fr ? 'shock' : 'grin', R: fr ? 'up' : 'hold', L: fr ? 'up' : 'hang', look: 0.8 },
      daughter: { expr: fr ? 'shock' : 'neutral', R: 'hold', propR: 'mug', look: 0.8 },
      dad: { expr: fr ? 'shock' : 'grin', R: fr ? 'holdUp' : 'hold', propR: 'mug', look: 0.9 },
      grandson: { expr: fr ? 'shock' : 'grin', R: 'holdUp', propR: 'phone', L: fr ? 'mouth' : 'hang', look: 0.9 },
    }, {}, fr); break; }
    case 's08': fam({
      ben: { expr: f < 545 ? 'smugsmile' : 'wink', R: 'hold', propR: 'mug', look: -0.6 },
      granddau: { expr: 'shock', R: 'mouth', look: 0.7 },
      daughter: { expr: f < 523 ? 'stern' : 'think', R: 'point', L: 'hang', look: 0.8, talk: talkAt(f, f > 506 && f < 548) },
      dad: { expr: 'smirk', R: 'hold', propR: 'mug', look: 0.8 }, grandson: { expr: 'grin', R: 'holdUp', propR: 'phone', look: 0.8 },
    }); break;
    case 's09': fam({
      ben: { expr: 'smugsmile', R: 'hold', propR: 'mug', look: -0.5 },
      granddau: { expr: 'laugh', R: 'mouth', look: 0.7 }, daughter: { expr: 'smirk', R: 'chin', look: 0.7 },
      dad: { expr: 'laugh', R: 'hold', propR: 'mug', L: 'up', look: 0.8 },
      grandson: { expr: f < 600 ? 'grin' : 'laugh', R: 'point', L: 'up', look: 0.8, talk: talkAt(f, f > 564 && f < 604) },
    }, { dad: laughY(1), grandson: laughY(2, 0.03), granddau: laughY(0) }); break;
    case 's10': case 's11': fam({
      ben: { expr: n === 11 ? 'bored' : 'smugsmile', R: 'hold', propR: 'mug', look: -0.5 },
      granddau: { expr: 'laugh', R: 'mouth', L: 'up', look: 0.6 }, daughter: { expr: 'smirk', R: 'chin', look: 0.6 },
      dad: { expr: 'laugh', R: 'hold', propR: 'mug', L: 'up', look: 0.6 },
      grandson: { expr: n === 10 ? 'grin' : 'laugh', R: 'holdUp', propR: 'phone', L: n === 11 ? 'up' : 'hang', look: 0.7, talk: talkAt(f, f > 678 && f < 735) },
    }, n === 11 ? { dad: laughY(1), grandson: laughY(2, 0.03), granddau: laughY(0) } : {}); break;
    case 's12': { const bet = f >= 794; fam({
      ben: { expr: bet ? 'smugsmile' : 'neutral', R: 'hold', propR: 'mug', look: -0.5 },
      granddau: { expr: bet ? 'grin' : 'laugh', R: bet ? 'point' : 'mouth', look: 0.6 },
      daughter: { expr: bet ? 'think' : 'laugh', R: bet ? 'chin' : 'mouth', look: 0.6 },
      dad: { expr: bet ? 'sly' : 'laugh', R: bet ? (f < 836 ? 'holdUp' : 'hold') : 'hold', propR: bet ? null : 'mug', L: bet ? 'hang' : 'up', look: 0.6, talk: talkAt(f, bet && f < 830) },
      grandson: { expr: bet ? 'smirk' : 'laugh', R: bet ? 'point' : 'holdUp', propR: bet ? null : 'phone', look: 0.7 },
    }, bet ? {} : { dad: laughY(1), grandson: laughY(2, 0.03), granddau: laughY(0), daughter: laughY(3, 0.02) }); break; }
    case 's13': fam({
      ben: { expr: f < 900 ? 'smugsmile' : 'smile', R: f > 880 ? 'mouth' : 'hold', propR: 'mug', look: -0.3 },
      granddau: { expr: 'think', R: 'chin', look: 0.6 }, daughter: { expr: 'bored', R: 'hold', propR: 'mug', look: 0.6 },
      dad: { expr: 'nervous', R: 'hold', look: 0.6 }, grandson: { expr: 'think', R: 'holdUp', propR: 'phone', look: 0.6 },
    }); break;
    case 's14': fam({
      ben: { expr: f < 1028 ? 'smile' : 'wink', R: f >= 970 && f < 1015 ? 'point' : 'hang', L: 'hang', look: -0.7, talk: talkAt(f, f >= 1026 && f < 1046) },
      granddau: { expr: 'shock', R: 'mouth', look: 0.6 }, daughter: { expr: f < 1010 ? 'think' : 'nervous', R: 'hold', look: 0.8 },
      dad: { expr: 'smirk', R: 'hold', propR: 'mug', look: 0.7 }, grandson: { expr: 'grin', R: 'holdUp', propR: 'phone', look: 0.7 },
    }); break;
    case 's15': { const st = f >= 1096; fam({
      ben: { expr: 'smugsmile', R: 'hold', look: -0.7 },
      granddau: { expr: st ? 'shock' : 'think', R: 'mouth', look: 0.3 },
      daughter: { expr: st ? 'shock' : f >= 1068 ? 'sleepy' : 'nervous', R: f >= 1068 && !st ? 'mouth' : 'hold', propR: 'mug', look: 0.1 },
      dad: { expr: st ? 'shock' : 'smirk', R: 'hold', propR: 'mug', look: -0.6 }, grandson: { expr: st ? 'shock' : 'grin', R: 'holdUp', propR: 'phone', look: -0.6 },
    }, {}, st && f < 1110); break; }
    case 's16': { const ex = f < 1160 ? 'think' : f < 1190 ? 'smugsmile' : f < 1225 ? 'beam' : 'shock'; fam({
      ben: { expr: 'wink', R: 'hold', propR: 'mug', look: -0.7 },
      granddau: { expr: f < 1225 ? 'think' : 'shock', R: f < 1225 ? 'chin' : 'up', look: 0.3 },
      daughter: { expr: ex, R: f < 1225 ? 'hold' : 'point', propR: f < 1225 ? 'mug' : null, look: f < 1225 ? 0.2 : 0.4, talk: talkAt(f, false) },
      dad: { expr: f < 1225 ? 'think' : 'shock', R: f >= 1232 ? 'point' : 'hold', L: f >= 1236 ? 'up' : 'hang', look: -0.5 },
      grandson: { expr: f < 1225 ? 'think' : 'shock', R: 'holdUp', propR: 'phone', look: -0.5 },
    }); break; }
    case 's17': fam({
      ben: { expr: 'smugsmile', R: 'hold', propR: 'mug', look: -0.6 },
      granddau: { expr: 'think', R: 'chin', look: 0.4 }, daughter: { expr: 'think', R: 'chin', look: 0.2 },
      dad: { expr: 'think', R: 'chin', L: 'hip', look: 0.5 }, grandson: { expr: 'think', R: 'chin', look: 0.6 },
    }); break;
    case 's24': case 's25': case 's26': {
      const shush = n === 25 && f >= 2088;
      fam({
        ben: { expr: shush ? 'wink' : n === 24 ? 'smugsmile' : 'smile', R: n === 24 ? (f >= 2021 && f <= 2046 ? wave(f, 'holdUp', 'hold', 1.2) : 'holdUp') : shush ? 'mouth' : 'point', propR: n === 24 ? 'salt' : null, L: 'hang', look: -0.6, talk: talkAt(f, n === 25 && f < 2080) },
        granddau: null,
        daughter: { expr: 'smile', R: 'hold', propR: 'mug', look: 0.6 }, dad: { expr: 'smirk', R: 'hold', propR: 'mug', look: 0.6 }, grandson: { expr: 'grin', R: 'holdUp', propR: 'phone', look: 0.7 },
      });
      P('granddau', 6, { expr: shush ? 'smugsmile' : n === 26 ? 'smile' : 'think', R: shush ? 'mouth' : 'hang', L: n === 24 ? 'chin' : 'hang', look: 0.6 }, [1.38, 0, -2.15]);
      break;
    }
    case 's27': { const r = f >= 2234; famStand({
      granddau: { expr: r ? 'beam' : 'grin', R: r ? 'point' : 'hang', L: r ? 'up' : 'hang' },
      daughter: { expr: r ? 'laugh' : 'smile', R: r ? 'point' : 'hold', propR: r ? null : 'mug' },
      dad: { expr: r ? 'grin' : 'smirk', L: r ? 'point' : 'hang', R: r ? 'up' : 'hold', propR: r ? null : 'mug' },
      grandson: { expr: r ? 'laugh' : 'grin', R: r ? 'point' : 'holdUp', propR: r ? null : 'phone' },
      ben: { expr: r ? 'beam' : 'smugsmile', R: r ? 'point' : 'hold', propR: r ? null : 'mug' },
    }, r ? { granddau: laughY(0, 0.05), grandson: laughY(2, 0.05) } : {}); break; }
    case 's28': famStand({
      granddau: { expr: 'beam', R: 'holdUp', propR: 'mug', L: 'up' }, daughter: { expr: 'laugh', R: 'holdUp', propR: 'mug' },
      dad: { expr: 'grin', R: 'holdUp', propR: 'mug', L: 'up' }, grandson: { expr: 'laugh', R: 'holdUp', propR: 'phone', L: 'wave' },
      ben: { expr: f > 2328 ? 'beam' : 'wink', R: 'holdUp', propR: 'mug', L: wave(f, 'up', 'wave', 0.4) },
    }, { granddau: laughY(0, 0.06), grandson: laughY(2, 0.05), dad: laughY(1, 0.03) }); break;
    // ---------------- inside the mouth ----------------
    case 's18': case 's19': case 's20': case 's21': case 's22': {
      const BS = [['bs1', 118.7, -2.9], ['bs2', 119.5, -3.2], ['bs3', 120.3, -3.0], ['bs4', 121.1, -3.3]];
      const scream = f >= 1468 && f < 1660, calm = f >= 1660, drip = f >= 1370;
      BS.forEach(([w, x, z], k) => P(w, 20 + k, {
        expr: calm ? (n === 22 && f > 1826 ? 'smile' : 'sleepy') : scream ? (k % 2 ? 'angry' : 'shock') : drip ? 'stern' : 'neutral',
        R: calm ? 'mouth' : scream ? 'up' : 'hang', L: scream ? (k % 2 ? 'mouth' : 'up') : 'hang', look: (k % 3 - 1) * 0.4, talk: scream ? talkAt(f + k * 3, true) : 0,
      }, [x, 0.3 + (scream ? hop(f, k, 0.08, 0.7) : 0), z]));
      const SW = [['sw1', 121.6, -0.9], ['sw2', 122.3, -1.3]], loud = n === 20 && f >= 1560;
      SW.forEach(([w, x, z], k) => P(w, 30 + k, {
        expr: n < 20 ? 'smile' : loud ? 'angry' : n === 20 ? 'laugh' : n === 22 && f > 1826 ? 'beam' : 'smile',
        R: n === 20 ? (loud ? 'mouth' : 'up') : 'hang', L: n === 20 ? 'up' : n === 22 ? wave(f + k * 5, 'up', 'wave', 0.5) : 'hang', look: -0.5, talk: loud ? talkAt(f + k * 4, true) : 0,
      }, [x, 0.3 + (n === 20 ? hop(f, k + 2, 0.1, 0.6) : 0), z], undefined, true));
      if (n === 22) {
        const cp = walkIn(f, 1730, 1770, [119.4, 0, -6.0], [119.6, 0, -1.7]), kp = walkIn(f, 1745, 1785, [120.6, 0, -6.0], [120.4, 0, -1.6]);
        P('choc', 40, { expr: f > 1783 ? 'beam' : 'smile', R: f > 1780 ? 'holdUp' : 'hang', propR: f > 1780 ? 'chocbar' : null, L: f > 1826 ? 'up' : 'hang', look: 0.3, talk: talkAt(f, f > 1783 && f < 1850) }, cp);
        P('cara', 41, { expr: f > 1802 ? 'beam' : 'smile', R: f > 1800 ? 'holdUp' : 'hang', propR: f > 1800 ? 'caramel' : null, L: f > 1826 ? 'up' : 'hang', look: -0.3, talk: talkAt(f + 5, f > 1802 && f < 1855) }, kp, undefined, true);
      }
      break;
    }
    // ---------------- the party ----------------
    case 's23': {
      const yell = f < 1902, calm = f >= 1905;
      P('loud', 50, { expr: yell ? 'angry' : calm ? 'smugsmile' : 'nervous', R: yell ? 'holdUp' : 'hang', propR: yell ? 'megaphone' : null, L: yell ? 'up' : 'hip', look: 0.3, talk: talkAt(f, yell) }, [240.5, yell ? hop(f, 0, 0.08, 0.8) : 0, -3.0], 0.65 * (yell ? 1 : 1 - 0.12 * ramp(f, 1900, 1915)));
      P('host', 51, { expr: f < 1900 ? 'sly' : 'smugsmile', R: f >= 1866 && f < 1905 ? 'point' : 'hip', L: 'hang', look: -0.6 }, [242.15, 0, -2.7], 0.65, true);
      [['g1', 239.2, -2.2], ['g2', 239.85, -1.8], ['g3', 238.6, -2.9]].forEach(([w, x, z], k) => P(w, 52 + k, {
        expr: yell ? (k === 1 ? 'shock' : 'angry') : f < 1925 ? 'smile' : (k === 1 ? 'laugh' : 'smile'),
        R: yell ? 'mouth' : 'hold', L: yell ? (k % 2 ? 'up' : 'hip') : 'hang', look: k === 2 ? 0.4 : 0.6, talk: talkAt(f + k * 4, yell || (f > 1930 && k === 1)),
      }, [x, yell ? hop(f, k + 1, 0.06, 0.7) : 0, z]));
      break;
    }
    default: break;
  }
  return out;
};
