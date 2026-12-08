// "The Hour Hand": 18-shot timeline, timed to work/voice_tight.wav (83.06 s at 1.0x) -> 2,496 frames.
// World coordinates: three.js Y-up metres. Set X offsets: apartment 0, loop turntable 120, phone feed 240, office 360, clock stage 480, then/now gallery 600.
// Inside a set the camera never cuts: a shot continues from the previous shot's last pose. Set changes are moving dissolves.
import { clamp, lerp, ramp, camFromKeys, idle, blinkAt, q, M } from './motion.js';
import { CAST } from './cast.js';

export const FPS = 30, TOTAL = 2496;
const sh = (id, a, b, set, xf = 0) => ({ id, a, b, set, xf });
export const SHOTS = [
  sh('s01', 0, 118, 'aptn'), sh('s02', 119, 262, 'aptn'), sh('s03', 263, 330, 'aptn'), sh('s04', 331, 402, 'aptn', 10),
  sh('s05', 403, 533, 'loop', 10),
  sh('s06', 534, 690, 'phone', 10),
  sh('s07', 691, 858, 'apt', 10),
  sh('s08', 859, 962, 'office', 10),
  sh('s09', 963, 1180, 'apt'), sh('s10', 1181, 1290, 'apt', 10),
  sh('s11', 1291, 1408, 'clock'), sh('s12', 1409, 1598, 'clock', 10),
  sh('s13', 1599, 1678, 'apt', 10),
  sh('s14', 1679, 1853, 'gallery'), sh('s15', 1854, 2180, 'gallery', 10),
  sh('s16', 2181, 2288, 'aptn'), sh('s17', 2289, 2398, 'aptn'), sh('s18', 2399, 2495, 'aptn'),
];
export const shotAt = (f) => SHOTS.find((s) => f >= s.a && f <= s.b) || SHOTS[SHOTS.length - 1];
const byId = (id) => SHOTS.find((s) => s.id === id);

// ---------- shared story geometry ----------
// loop turntable: station k (0 desk, 1 bus seat, 2 noodle table) sits at angle theta + 120k (0 deg = facing the camera, +z)
const LOOP_C = [120, 0, -2.8];
export const loopTheta = (f) => -120 * M.smooth(ramp(f, 414, 428)) - 120 * M.smooth(ramp(f, 441, 455)) - 300 * M.easeIn(ramp(f, 508, 540)) - 0.06 * (f - 403);
const loopPos = (f, k, R, y = 0) => { const a = (loopTheta(f) + 120 * k) * Math.PI / 180; return [LOOP_C[0] + R * Math.sin(a), y, LOOP_C[2] + R * Math.cos(a)]; };
// phone feed strip: vignette k centred at x = PH_X + 1.8k + swipe
const PH_X = 240.9;
export const phoneSwipe = (f) => -1.8 * M.smooth(ramp(f, 592, 604)) - 1.8 * M.smooth(ramp(f, 622, 634));
// gallery vignettes (then: -7.2..-1.8, now: 1.8..7.2)
const GV = [595.0, 596.25, 597.5, 598.75, 601.25, 602.5, 603.75, 605.0];
export const busOld = (f) => 596.5 - 4.5 * M.easeIn(ramp(f, 1728, 1772));          // the bus leaves without her
export const busNew = (f) => 607.8 - 4.9 * M.easeOut(ramp(f, 1932, 1968));         // the bus arrives after she's already there
const COUNT = [[2037, 4], [2070, 120], [2082, 730], [2092, 1460], [2100, 2920], [2108, 4380]];

// ---------- story events shared with the Blender sets (sets_hourhand.py reads them from frames.json 'fx') ----------
export const fxAt = (f, sid = shotAt(f).id) => {
  const S = byId(sid), n = +sid.slice(1), g = S.set;
  if (g === 'apt' || g === 'aptn') {
    const o = { night: g === 'aptn' ? 1 : 0 };
    o.page = n === 1 ? Math.min(3, Math.floor(ramp(f, 40, 112) * 4)) : n === 17 || n === 18 ? 3 : n === 16 ? 3 : 3;   // diary text writes itself
    o.glow = n === 1 ? ramp(f, 70, 95) * (1 - ramp(f, 100, 118)) : n === 2 ? 1 - ramp(f, 119, 165) : 0;            // the 2.5 s beat: page glows
    o.lie = n === 3 ? ramp(f, 278, 290) : 0;
    o.tally = n === 2 ? Math.min(3, Math.floor(ramp(f, 172, 250) * 4)) : n === 1 ? 1 : 3;
    o.icons = n === 16 ? Math.min(3, Math.floor(ramp(f, 2186, 2272) * 4)) : n > 16 ? 3 : 0;
    o.strike = n === 17 ? M.smooth(ramp(f, 2355, 2386)) : n === 18 ? 1 : 0;
    o.pen = n <= 3 ? 1 : n === 17 ? 1 : 0;
    o.writing = n === 1 || (n === 17 && f > 2350 && f < 2388) ? 1 : 0;
    o.cake = n === 4 ? 1 : 0; o.candles = n === 4 ? 1 - ramp(f, 384, 388) : 0; o.smoke = n === 4 && f >= 386 ? ramp(f, 386, 402) : -1;
    o.door = n === 9 ? M.smooth(ramp(f, 968, 990)) : n === 10 ? 1 : 0;
    o.bag = n === 9 ? (f < 1106 ? -1 : M.easeIn(ramp(f, 1106, 1120))) : n === 10 ? 1 : -1;
    o.box = n === 13 ? 1 : 0; o.dust = n === 13 && f >= 1624 ? ramp(f, 1624, 1668) : -1;
    o.tick = n === 18 && f >= 2458 ? M.back(ramp(f, 2458, 2470)) : n === 18 ? 0 : 0;
    o.ring = n === 18 && f >= 2458 ? ramp(f, 2458, 2495) : -1;
    return o;
  }
  if (g === 'loop') return { theta: loopTheta(f), cal: ramp(f, 403, 533), spin: f >= 508 ? ramp(f, 508, 533) : 0 };
  if (g === 'phone') return { swipe: phoneSwipe(f), likes: ramp(f, 560, 690), conf: f >= 575 && f < 600 ? ramp(f, 575, 600) : -1 };
  if (g === 'office') return { plant: M.smooth(ramp(f, 866, 924)), sun: 1, cloud: f >= 930 ? ramp(f, 930, 945) : 0, flicker: f >= 930 ? 1 : 0 };
  if (g === 'clock') {
    // hour hand frozen; at "look away" the minute hand whips a full hour round, the hour hand jumps
    const o = { mins: 10 * 60 + 8 + (f - 1291) * 0.02 + 60 * M.smooth(ramp(f, 1524, 1560)) };
    o.siren = n === 11 && f >= 1350 && f < 1395 ? 1 : n === 11 ? 0.25 : 0.15;
    o.bulb = n === 11 && f >= 1383 ? 1 : 0;
    o.glow = n === 12 && f >= 1476 && f < 1512 ? 1 : 0;   // "It never moves": the hour hand outlined
    return o;
  }
  if (g === 'gallery') {
    const o = { busOld: busOld(f), busNew: busNew(f), smoke: f < 1740 ? 1 : 0, ring: f >= 1760 && f < 1820 ? 1 : 0 };
    let c = 0; for (const [ff, v] of COUNT) if (f >= ff) c = v; o.count = c;
    o.coins = f >= 2036 && f < 2160 ? 1 : 0; o.stack = ramp(f, 2040, 2110); o.party = f >= 2108 ? ramp(f, 2108, 2180) : -1;
    o.steam = f >= 1855 ? 1 : 0; o.sparkle = f >= 1990 && f < 2035 ? 1 : 0;
    return o;
  }
  return {};
};

// ---------- cameras ----------
const K = (f, pos, look, fov, roll = 0, ease = 'smooth') => ({ f, pos, look, fov, roll, ease });
const O = (f, M_, dist, yaw, h, fov, roll = 0, ease = 'smooth') => K(f, [M_[0] + dist * Math.sin(yaw * Math.PI / 180), M_[1] + h, M_[2] + dist * Math.cos(yaw * Math.PI / 180)], M_, fov, roll, ease);
const DESK = [-2.4, 1.05, -3.1], COUCH = [0.75, 1.1, -3.0], DOOR2 = [2.55, 1.25, -3.1], NORA10 = [1.85, 1.25, -2.9], BOX = [-0.6, 0.95, -2.75];
const BRAIN = [478.85, 1.3, -2.75], CLK = [480.4, 1.85, -3.6];
const gv = (k, dx = 0, h = 1.35, d = 2.9, fov = 56, roll = 0, f = 0, ease = 'smooth') => K(f, [GV[k] + dx, h, -1.75 + d + 0.6], [GV[k] + dx * 0.4, 1.0, -1.9], fov + 4, roll, ease);
const G = (f, k, dx, h, d, fov, roll, ease) => ({ ...gv(k, dx, h, d, fov, roll), f, ease: ease || 'smooth' });
const CAM = {
  // HOOK: already mid-sentence on the page; fast rise from the pen to Nora writing by lamplight
  s01: [K(0, [-2.05, 1.45, -1.75], [-2.45, 0.92, -3.1], 54, -2), K(34, [-2.75, 1.5, -1.5], [-2.35, 0.95, -3.1], 52, 1.5, 'easeOut'),
        K(76, [-2.1, 1.55, -1.45], [-2.4, 0.95, -3.1], 52, -1.5, 'easeOut'), K(118, [-2.4, 1.5, -1.65], [-2.4, 0.92, -3.1], 52, 1)],
  s02: [K(150, [-2.55, 1.52, -1.7], [-2.4, 0.9, -3.1], 52, -1.5, 'easeOut'), K(190, [-1.95, 1.75, -1.5], [-2.45, 1.6, -3.7], 52, 1.5, 'easeOut'),
        K(228, [-2.9, 1.7, -1.55], [-2.5, 1.65, -3.7], 50, -1.5), K(262, [-2.2, 1.55, -1.8], [-2.4, 1.3, -3.4], 48, 1)],
  s03: [K(296, [-2.2, 1.42, -1.75], [-2.4, 1.12, -3.3], 50, -1.5, 'easeOut'), K(330, [-2.65, 1.45, -1.7], [-2.4, 1.12, -3.3], 50, 1.5)],
  s04: [K(352, [-0.1, 1.5, -0.6], [0.6, 1.0, -2.8], 54, -1.5, 'easeOut'), K(380, [1.25, 1.3, -0.95], [0.75, 1.0, -2.8], 50, 1.5, 'easeOut'), K(402, [0.9, 1.4, -0.75], [0.7, 1.05, -2.8], 52, -1)],
  // the same-day turntable
  s05: [K(403, [119.55, 1.4, 0.25], [120.0, 0.95, -1.6], 52, 1.5), K(430, [120.45, 1.3, 0.3], [120.0, 0.9, -1.6], 50, -1.5, 'easeOut'), K(458, [119.6, 1.35, 0.2], [120.0, 0.9, -1.6], 50, 1.5, 'easeOut'),
        K(495, [120.35, 1.45, 0.5], [120.0, 0.95, -1.7], 52, -1.5), K(533, [120.0, 2.2, 1.4], [120.0, 0.7, -2.8], 60, 4, 'easeIn')],
  // the phone feed: from Nora into the giant screen, three swipes, back out to her face
  s06: [K(534, [239.45, 1.35, 0.55], [239.0, 1.1, -1.2], 52, -1.5), K(556, [239.95, 1.45, 0.4], [240.7, 1.45, -2.7], 54, 1.5, 'easeOut'),
        K(576, [240.85, 1.5, 0.15], [240.9, 1.45, -3.2], 54, -1, 'easeOut'), K(606, [240.95, 1.5, 0.05], [240.9, 1.45, -3.2], 53, 1), K(640, [240.8, 1.5, 0.1], [240.9, 1.4, -3.2], 53, -1),
        K(668, [240.6, 1.5, 0.3], [240.9, 1.35, -3.2], 54, 1), K(690, [239.4, 1.35, 0.25], [239.05, 1.1, -1.2], 48, -1.5, 'easeOut')],
  // Theo on the couch with the diary
  s07: [O(691, COUCH, 2.8, 18, 0.35, 54, 1.5), O(735, COUCH, 2.5, -8, 0.25, 52, -1.5, 'easeOut'), O(770, COUCH, 2.3, 10, 0.3, 52, 1.5, 'easeOut'),
        O(812, COUCH, 2.5, -14, 0.3, 52, -1.5, 'easeOut'), O(858, COUCH, 2.4, 6, 0.4, 52, 1.5)],
  // the office plant gets promoted to the window; Nora doesn't
  s08: [K(859, [360.8, 1.45, -0.55], [360.55, 1.1, -3.3], 56, 1.5), K(896, [360.25, 1.5, -0.6], [360.05, 1.2, -3.5], 58, -1.5, 'easeOut'),
        K(926, [359.75, 1.45, -0.9], [359.6, 1.25, -3.6], 56, 1.5, 'easeOut'), K(944, [361.05, 1.4, -1.0], [360.9, 1.3, -3.05], 52, -2, 'easeOut'), K(962, [360.75, 1.4, -1.2], [360.9, 1.3, -3.05], 50, 1)],
  // Grandma at the door
  s09: [K(963, [2.15, 1.5, -0.4], [3.1, 1.35, -3.8], 52, 1.5), K(1010, [2.7, 1.45, -0.6], [3.2, 1.25, -3.6], 50, -1.5, 'easeOut'), K(1060, [2.35, 1.45, -0.55], [2.6, 1.15, -3.2], 56, 1.5),
        K(1104, [3.55, 1.05, -1.45], [3.2, 0.6, -3.3], 52, -1.5, 'easeOut'), K(1135, [2.95, 1.45, -1.55], [3.15, 1.3, -3.4], 46, 1.5, 'easeOut'), K(1180, [2.6, 1.45, -1.3], [2.75, 1.25, -3.2], 52, -1)],
  s10: [O(1200, NORA10, 2.3, -22, 0.15, 50, 1.5, 'easeOut'), O(1230, NORA10, 2.1, -8, 0.05, 50, -1.5), O(1262, NORA10, 2.0, 14, 0.12, 48, 1.5, 'easeOut'), O(1290, NORA10, 1.9, 4, 0.1, 48, -1)],
  // the brain: change alarm vs dusty progress bulb
  s11: [O(1291, BRAIN, 3.0, 14, 0.4, 56, 1.5), O(1330, BRAIN, 2.6, -6, 0.3, 54, -1.5, 'easeOut'), O(1362, BRAIN, 2.2, -16, 0.45, 52, 1.5, 'easeOut'),
        O(1388, BRAIN, 2.0, 12, 0.2, 50, -1.5, 'easeOut'), O(1408, BRAIN, 2.5, 6, 0.3, 54, 1)],
  // the hour hand
  s12: [K(1440, [480.75, 1.2, 0.4], [480.6, 1.85, -3.5], 60, -1.5, 'easeOut'), K(1476, [480.1, 2.15, -1.3], [480.3, 2.35, -3.9], 50, 1.5, 'easeOut'),
        K(1510, [480.35, 2.25, -1.2], [480.3, 2.35, -3.9], 50, -1), K(1532, [481.3, 1.4, -0.2], [480.95, 1.65, -3.2], 58, 1.5, 'easeOut'), K(1566, [481.35, 1.3, -0.6], [480.95, 1.45, -2.8], 52, -1.5, 'easeOut'),
        K(1598, [481.0, 1.45, -0.2], [480.85, 1.7, -3.3], 56, 1)],
  // digging out the old diary
  s13: [O(1599, BOX, 2.4, 20, 0.5, 52, 1.5), O(1630, BOX, 1.9, -6, 0.35, 50, -1.5, 'easeOut'), O(1655, BOX, 1.7, 10, 0.3, 48, 1.5, 'easeOut'), O(1678, BOX, 2.0, -8, 0.4, 50, -1)],
  // then (grey) -> now (warm): the camera trucks left to right past every vignette
  s14: [G(1679, 0, -0.45, 1.4, 2.4, 52, 1.5), G(1712, 0, 0.15, 1.3, 2.1, 50, -1.5, 'easeOut'), G(1742, 1, -0.1, 1.35, 2.2, 52, 1.5, 'easeOut'), G(1764, 1, 0.2, 1.3, 2.1, 50, -1.5),
        G(1782, 2, -0.1, 1.3, 2.1, 50, 1.5, 'easeOut'), G(1810, 2, 0.2, 1.35, 2.0, 48, -1.5), G(1832, 3, -0.1, 1.3, 2.1, 50, 1.5, 'easeOut'), G(1853, 3, 0.35, 1.4, 2.3, 52, -1)],
  s15: [K(1866, [600.0, 1.6, 1.0], [600.0, 1.4, -2.5], 58, 1.5, 'easeOut'), G(1880, 4, -0.15, 1.35, 2.1, 50, -1.5, 'easeOut'), G(1922, 4, 0.2, 1.3, 2.0, 48, 1.5),
        G(1945, 5, -0.2, 1.35, 2.4, 54, -1.5, 'easeOut'), G(1980, 5, 0.25, 1.3, 2.3, 52, 1.5), G(1998, 6, -0.1, 1.3, 2.1, 50, -1.5, 'easeOut'), G(2030, 6, 0.2, 1.3, 2.0, 48, 1.5),
        G(2050, 7, -0.25, 1.35, 2.2, 52, -1.5, 'easeOut'), G(2090, 7, 0.1, 1.45, 1.9, 50, 1.5), G(2125, 7, -0.15, 1.3, 2.0, 50, -1.5, 'easeOut'), G(2180, 7, -1.4, 1.7, 3.2, 60, 1)],
  // the tally wall: every mark becomes a tiny something
  s16: [K(2181, [-1.8, 1.5, -1.1], [-2.5, 1.55, -3.7], 56, 1.5), K(2220, [-2.85, 1.55, -1.2], [-2.5, 1.58, -3.7], 56, -1.5, 'easeOut'), K(2255, [-2.1, 1.55, -1.3], [-2.55, 1.6, -3.8], 54, 1.5, 'easeOut'),
        K(2288, [-2.6, 1.5, -1.7], [-2.45, 1.25, -3.3], 48, -1)],
  s17: [K(2320, [-2.15, 1.5, -1.6], [-2.4, 0.92, -3.1], 54, 1.5, 'easeOut'), K(2352, [-2.5, 1.48, -1.65], [-2.4, 0.9, -3.1], 52, -1.5, 'easeOut'), K(2398, [-2.3, 1.5, -1.6], [-2.4, 0.92, -3.1], 52, 1)],
  // pull back and up to the wall clock: she was the hour hand
  s18: [K(2425, [-2.15, 1.5, -1.65], [-2.25, 1.35, -3.3], 46, -1.5, 'easeOut'), K(2458, [-1.95, 1.6, -1.2], [-2.05, 1.72, -3.6], 56, 1.5, 'easeOut'), K(2495, [-1.85, 1.62, -0.95], [-2.05, 1.75, -3.6], 58, -1)],
};
const hand = (f, a = 0.03) => [a * Math.sin(f * 0.13) + a * 0.5 * Math.sin(f * 0.31), a * 0.7 * Math.sin(f * 0.17 + 1), a * 0.5 * Math.sin(f * 0.11 + 2)];
const add3 = (a, b) => a.map((v, i) => v + b[i]);
function keysFor(sid) {
  const S = byId(sid), i = SHOTS.indexOf(S), prev = SHOTS[i - 1];
  let keys = CAM[sid];
  if (prev && prev.set === S.set && !prev.xf && keys[0].f > S.a) { const pk = keysFor(prev.id), last = pk[pk.length - 1]; keys = [{ ...last, f: S.a }, ...keys]; }
  return keys;
}
const KICKS = [{ f: 76, a: 0.014 }, { f: 185, a: 0.012 }, { f: 280, a: 0.012 }, { f: 384, a: 0.01 }, { f: 737, a: 0.012 }, { f: 932, a: 0.014 }, { f: 1108, a: 0.016 },
  { f: 1194, a: 0.012 }, { f: 1360, a: 0.012 }, { f: 1563, a: 0.016 }, { f: 1625, a: 0.012 }, { f: 1955, a: 0.014 }, { f: 2108, a: 0.016 }, { f: 2355, a: 0.01 }, { f: 2460, a: 0.012 }];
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
const hop = (f, k, amp = 0.14, sp = 0.45) => Math.abs(Math.sin(f * sp + k * 1.3)) * amp;
const walkTo = (f, f0, f1, a, b, lift = 0.05) => { const t = M.smooth(ramp(f, f0, f1)); return [lerp(a[0], b[0], t), lerp(a[1], b[1], t) + Math.abs(Math.sin(t * Math.PI * 6)) * lift * (t > 0 && t < 1 ? 1 : 0), lerp(a[2], b[2], t)]; };
const shake = (f, a = 0.012) => a * Math.sin(f * 2.3);
const alt = (f, sp, a, b) => (Math.sin(f * sp) > 0 ? a : b);
const SEAT = 0.46;
// apartment marks
const A_DESK = [-2.4, SEAT, -3.3], A_CAKE = [0.75, 0, -2.85], A_THEO = [0.4, SEAT, -3.35], A_NORA7 = [1.05, 0, -2.8], A_JUNE = [3.25, 0, -3.45], A_NORA9 = [1.85, 0, -2.95], A_BOX = [-0.6, 0, -3.0];

export const actorsAt = (f, T, sid = shotAt(f).id) => {
  const out = [], n = +sid.slice(1), L = (seed) => life(f, seed), fx = fxAt(f, sid);
  const add = (who, opts, pos, s, flip) => out.push(P_(T, who, opts, pos, s ?? 0.65, flip));
  const P = (who, seed, opts, pos, s, flip, still = false) => { const l = still ? { bob: 0, headTilt: 0, blink: 0 } : L(seed); add(who, { blink: l.blink, headTilt: l.headTilt, ...opts }, [pos[0], pos[1] + l.bob, pos[2]], s, flip); };
  switch (sid) {
    // ---------------- apartment, night: the diary ----------------
    case 's01': case 's02': case 's03': {
      const writing = n === 1 || (n === 2 && f < 160);
      const ex = n === 3 ? (f < 285 ? 'bored' : 'think') : n === 2 && f > 175 ? 'sleepy' : 'bored';
      P('nora', 1, { pose: 'sit', expr: ex, R: writing ? alt(f, 0.9, 'hold', 'cross') : 'hold', propR: null, L: n === 2 && f > 175 ? 'chin' : 'hang', look: n === 2 && f > 175 ? -0.4 : 0.3 }, [A_DESK[0] + (writing ? shake(f, 0.006) : 0), A_DESK[1], A_DESK[2]]);
      break;
    }
    case 's04': {
      const blow = f >= 378 && f < 392;
      P('nora', 1, { expr: blow ? 'think' : f < 392 ? 'bored' : 'sleepy', R: 'hang', L: 'hang', look: 0, talk: blow ? 0.6 : 0 }, [A_CAKE[0], 0, A_CAKE[2]]);
      break;
    }
    case 's16': case 's17': case 's18': {
      const ex = n === 16 ? (f < 2215 ? 'think' : f < 2250 ? 'shock' : 'smile') : n === 17 ? (f < 2350 ? 'smile' : 'smirk') : f < 2440 ? 'smile' : 'beam';
      const R_ = n === 17 && f > 2350 && f < 2388 ? alt(f, 0.9, 'hold', 'cross') : n === 18 && f > 2445 ? 'point' : 'hold';
      P('nora', 1, { pose: 'sit', expr: ex, R: R_, propR: null, L: n === 16 ? 'point' : 'hang', look: n === 16 ? -0.6 : n === 18 && f > 2445 ? 0.6 : 0.2 }, A_DESK, 0.65, n === 16 && f < 2250);
      break;
    }
    // ---------------- apartment, day ----------------
    case 's07': {
      const flip = Math.sin(f * 0.5) > 0;
      const book = f >= 826;
      P('theo', 2, { pose: 'sit', expr: f < 737 ? 'grin' : 'laugh', R: 'holdUp', propR: 'diary', L: book ? 'holdUp' : f >= 737 ? 'mouth' : 'hang', propL: book ? 'phonebook' : null, look: 0.5,
        talk: talkAt(f, f >= 760 && f < 852), headTilt: f >= 737 ? q(Math.sin(f * 0.6) * 0.1, 2) : 0 }, [A_THEO[0], A_THEO[1] + (f >= 737 ? hop(f, 1, 0.03, 0.7) : 0), A_THEO[2] + (flip ? 0.0 : 0.0)]);
      P('nora', 1, { expr: f < 760 ? 'stern' : 'angry', R: 'cross', L: 'cross', look: -0.6 }, A_NORA7, 0.65, true);
      break;
    }
    case 's09': case 's10': {
      const enter = walkTo(f, 985, 1050, [3.3, 0, -3.9], A_JUNE, 0.04);
      const jp = n === 10 ? A_JUNE : f < 985 ? [3.3, 0, -3.9] : enter;
      const dropped = n === 10 || f >= 1106;
      if (n === 10 || f >= 985) P('june', 3, { expr: n === 10 ? 'shock' : f < 1070 ? 'smile' : f < 1106 ? 'think' : 'shock', R: dropped ? 'mouth' : 'holdUp', propR: dropped ? null : 'suitcase', L: dropped ? 'up' : 'hip', look: -0.6,
        talk: talkAt(f, n === 9 && f >= 1138 && f < 1185) }, [jp[0], jp[1] + (f >= 1106 && f < 1130 ? shake(f, 0.01) : 0), jp[2]], 0.65, true);
      const nE = n === 9 ? (f < 1070 ? 'smile' : 'beam') : f < 1225 ? 'think' : f < 1250 ? 'nervous' : 'shock';
      const look = n === 10 && f < 1250 ? (Math.sin(f * 0.22) > 0 ? 0.7 : -0.7) : 0.6;
      P('nora', 1, { expr: nE, R: n === 10 ? (f < 1250 ? 'chin' : 'point') : 'wave', L: n === 10 && f >= 1250 ? 'hip' : 'hang', look }, A_NORA9);
      break;
    }
    case 's13': {
      const up = f >= 1622;
      P('nora', 1, { expr: up ? (f < 1640 ? 'shock' : 'think') : 'think', R: up ? 'holdUp' : 'hold', propR: up ? 'diary' : null, L: up ? 'mouth' : 'hold', look: 0.2 }, [A_BOX[0], up ? 0 : -0.06 + 0.03 * Math.sin(f * 0.6), A_BOX[2]]);
      break;
    }
    // ---------------- the same-day turntable ----------------
    case 's05': {
      const front = f < 428 ? 0 : f < 455 ? 1 : 2;
      const exS = (k) => (k === front ? (k === 2 && f > 495 ? 'sleepy' : 'bored') : 'bored');
      P('nora', 1, { pose: 'sit', expr: exS(0), R: 'hold', L: 'chin', look: 0 }, loopPos(f, 0, 0.95, SEAT));
      P('nora', 4, { pose: 'sit', expr: exS(1), R: 'up', L: 'hang', look: -0.4 }, loopPos(f, 1, 0.95, SEAT));
      P('nora', 5, { pose: 'sit', expr: exS(2), R: 'hold', L: 'chin', look: 0.2 }, loopPos(f, 2, 0.95, SEAT));
      break;
    }
    // ---------------- phone feed ----------------
    case 's06': {
      const sw = phoneSwipe(f), sad = f >= 664;
      P('nora', 1, { expr: sad ? 'bored' : f < 560 ? 'bored' : 'think', R: 'holdUp', propR: 'phone', L: sad ? 'chin' : 'hang', look: 0.6 }, [239.0, 0, -1.2]);
      const X = (k) => PH_X + 1.8 * k + sw, Z = -3.15, Y = 0.3;
      P('ana', 6, { expr: 'beam', R: 'holdUp', propR: 'bouquet', L: 'wave', look: 0.3 }, [X(0) - 0.15, Y + hop(f, 1, 0.03, 0.5), Z], 0.52);
      P('sam', 7, { expr: 'grin', R: 'wave', L: 'hip', look: 0.4 }, [X(1) - 0.3, Y, Z], 0.52);
      P('jo', 8, { expr: 'laugh', R: 'thumb', L: 'hip', look: 0.5 }, [X(2) - 0.5, Y + hop(f, 2, 0.03, 0.6), Z], 0.48);
      break;
    }
    // ---------------- office ----------------
    case 's08': {
      const dark = f >= 930;
      P('nora', 1, { pose: 'sit', expr: dark ? (f < 945 ? 'bored' : 'sleepy') : 'think', R: 'hold', L: 'chin', look: dark ? 0 : -0.7 }, [360.9, SEAT, -3.05]);
      break;
    }
    // ---------------- clock stage ----------------
    case 's11': {
      P('nora', 1, { expr: f < 1350 ? 'think' : f < 1383 ? 'shock' : 'think', R: f < 1383 ? 'point' : 'chin', L: 'hip', look: -0.7, talk: 0 }, [479.0, 0, -2.3], 0.65, true);
      break;
    }
    case 's12': {
      const p = walkTo(f, 1409, 1436, [479.0, 0, -2.3], [480.9, 0, -2.6], 0.05);
      const away = f >= 1520 && f < 1563;
      P('nora', 1, { expr: away ? 'sleepy' : f >= 1563 ? 'shock' : 'bored', R: away ? 'hip' : f >= 1563 ? 'up' : 'hang', L: away ? 'hip' : f >= 1563 ? 'mouth' : 'hang', look: away ? 0.7 : -0.6 }, [p[0], p[1] + (f >= 1563 ? hop(f, 1, 0.04, 0.8) : 0), p[2]], 0.65, !away);
      break;
    }
    // ---------------- then / now gallery ----------------
    case 's14': {
      P('nora0', 1, { expr: 'nervous', R: 'mouth', L: 'up', look: 0.6 }, [GV[0] - 0.25, 0, -1.65]);
      const run = walkTo(f, 1734, 1766, [GV[1] + 0.3, 0, -1.6], [GV[1] - 0.35, 0, -1.65], 0.08);
      P('nora0', 2, { expr: f < 1750 ? 'nervous' : 'shock', R: f < 1750 ? 'point' : 'up', L: 'hang', look: -0.7 }, run, 0.65, true);
      P('nora0', 3, { expr: 'nervous', R: 'mouth', L: 'mouth', look: 0.6 }, [GV[2] - 0.25, shake(f, f >= 1766 ? 0.012 : 0), -1.65]);
      P('nora0', 4, { expr: f < 1825 ? 'think' : 'shock', R: f < 1825 ? 'chin' : 'up', L: f < 1825 ? 'hang' : 'up', look: 0.6 }, [GV[3] - 0.25, 0, -1.65]);
      // the warm side is already visible through the doorway as we cross
      P('nora', 9, { expr: 'beam', R: 'holdUp', propR: 'lasagna', L: 'hip', look: 0.5 }, [GV[4] - 0.3, 0, -1.65]);
      break;
    }
    case 's15': {
      P('nora', 9, { expr: f < 1900 ? 'smile' : 'beam', R: 'holdUp', propR: 'lasagna', L: 'hip', look: 0.5 }, [GV[4] - 0.3, 0, -1.65]);
      const sp = walkTo(f, 1930, 1950, [GV[5] - 0.9, 0, -1.6], [GV[5] - 0.25, 0, -1.65], 0.12);
      const won = f >= 1952;
      P('nora', 10, { expr: won ? 'beam' : 'grin', R: won ? 'up' : 'point', L: won ? 'up' : 'hang', look: 0.6 }, [sp[0], sp[1] + (won && f < 1985 ? hop(f, 1, 0.06, 0.6) : 0), sp[2]]);
      if (f >= 1966) P('okafor', 11, { expr: 'smugsmile', R: alt(f, 0.25, 'wave', 'thumb'), L: 'hip', look: -0.6 }, [busNew(f) - 0.95, 0, -2.4], 0.65, true);
      P('nora', 12, { expr: 'smugsmile', R: 'holdUp', propR: 'phone', L: 'hip', look: 0.4, talk: talkAt(f, f >= 1990 && f < 2030) }, [GV[6] - 0.3, 0, -1.65]);
      const rich = f >= 2108;
      P('nora', 13, { expr: rich ? 'beam' : 'smugsmile', R: rich ? 'up' : 'holdUp', propR: rich ? null : 'piggy', L: rich ? 'up' : 'thumb', look: 0.5 }, [GV[7] - 0.4, rich ? hop(f, 2, 0.08, 0.5) : 0, -1.65]);
      break;
    }
    default: break;
  }
  return out;
};
