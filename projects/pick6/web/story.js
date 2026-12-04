// "He Bet on Races That Had Already Finished": 37-shot timeline, timed to work/voice_tight.wav (71.12 s) -> 2,150 frames.
// World coordinates: three.js Y-up metres. Set X offsets: track 0 (+ track_dusk), otb 120, lab 240, den 360, class 480, court 600.
// Inside a set the camera never cuts: a shot continues from the previous shot's last pose. Set changes are 8-frame moving dissolves.
import { clamp, lerp, ramp, camFromKeys, idle, blinkAt, q } from './motion.js';
import { CAST } from './cast.js';

export const FPS = 30, TOTAL = 2150;
const sh = (id, a, b, set, xf = 0) => ({ id, a, b, set, xf });
export const SHOTS = [
  sh('s01', 0, 47, 'track', 8), sh('s02', 48, 100, 'lab', 8), sh('s03', 101, 172, 'track'), sh('s04', 173, 222, 'track'), sh('s05', 223, 275, 'track', 8),
  sh('s06', 276, 358, 'otb', 8), sh('s07', 359, 418, 'track'), sh('s08', 419, 468, 'track', 8), sh('s09', 469, 540, 'lab'), sh('s10', 541, 575, 'lab'),
  sh('s11', 576, 603, 'lab', 8), sh('s12', 604, 700, 'otb'), sh('s13', 701, 776, 'otb', 8), sh('s14', 777, 822, 'lab', 8), sh('s15', 823, 853, 'den'),
  sh('s16', 854, 941, 'den'), sh('s17', 942, 1005, 'den', 8), sh('s18', 1006, 1048, 'track', 8), sh('s19', 1049, 1120, 'lab'), sh('s20', 1121, 1184, 'lab', 8),
  sh('s21', 1185, 1281, 'class', 8), sh('s22', 1282, 1386, 'track'), sh('s23', 1387, 1438, 'track'), sh('s24', 1439, 1497, 'track'), sh('s25', 1498, 1531, 'track'),
  sh('s26', 1532, 1565, 'track', 8), sh('s27', 1566, 1605, 'otb', 8), sh('s28', 1606, 1632, 'den'), sh('s29', 1633, 1692, 'den'), sh('s30', 1693, 1750, 'den', 8),
  sh('s31', 1751, 1815, 'track', 8), sh('s32', 1816, 1865, 'otb'), sh('s33', 1866, 1915, 'otb', 8), sh('s34', 1916, 2005, 'court'), sh('s35', 2006, 2049, 'court', 8),
  sh('s36', 2050, 2078, 'track_dusk'), sh('s37', 2079, 2149, 'track_dusk'),
];
export const shotAt = (f) => SHOTS.find((s) => f >= s.a && f <= s.b) || SHOTS[SHOTS.length - 1];
const byId = (id) => SHOTS.find((s) => s.id === id);

// ---------- story events shared with the Blender sets (sets_pick6.py reads them from frames.json 'fx') ----------
export const fxAt = (f, sid = shotAt(f).id) => {
  const S = byId(sid), n = +sid.slice(1);
  if (S.set.startsWith('track')) {
    const o = { dusk: S.set === 'track_dusk' ? 1 : 0, tote: 'cup', checks: 0, gchecks: 0, gate: n >= 24 && n <= 31 ? 1 : 0, flash: 0 };
    if (n === 3) o.tote = 'r4';
    if (n === 7) o.checks = Math.floor(clamp((f - 362) / 50) * 6.99);
    if (n === 8 || n === 22) o.tote = 'pot';
    if (n === 18) o.flash = f >= 1030 && f < 1036 ? 1 : 0;
    if (n === 22) o.gchecks = Math.floor(clamp((f - 1300) / 70) * 6.99);
    if (n === 23) o.gate = f >= 1426 ? ramp(f, 1426, 1434) : 0;
    if (n === 24) o.tote = 'odds';
    if (n === 25) o.flash = f >= 1517 && f < 1523 ? 1 : 0;
    if (n === 26 || n === 31) o.tote = 'off';
    if (n === 31) o.flash = [1760, 1778, 1795, 1806].some((k) => f >= k && f < k + 3) ? 1 : 0;
    if (n >= 36) o.garland = 1;
    return o;
  }
  if (S.set === 'otb') {
    const o = { tv: 'race', hold: 0, tray: 3, term: 0, easel: n >= 32 ? 1 : 0, rows: 0 };
    if (n === 12) o.tray = 3 + Math.floor(ramp(f, 615, 690) * 6);
    if (n >= 13) o.tray = 9;
    if (n === 13) { o.tv = f >= 760 ? 'done' : 'race'; o.hold = f >= 724 ? 1 : 0; }
    if (n === 27) { o.term = 1; o.tv = 'done'; }
    if (n === 32) o.rows = 1;
    if (n === 33) o.rows = f >= 1880 ? 2 : 1;
    return o;
  }
  if (S.set === 'lab') {
    const o = { screen: 'code', bills: -1 };
    if (n === 2) o.bills = ramp(f, 54, 100);
    if (n === 11) o.screen = 'hole';
    if (n === 19) o.screen = 'x';
    if (n === 20) o.screen = f >= 1143 ? 'ok' : 'x';
    return o;
  }
  if (S.set === 'den') {
    let slip = 0;
    if (n === 16) slip = f >= 926 ? 4 : f >= 920 ? 3 : f >= 913 ? 2 : f >= 895 ? 1 : 0;
    if (n === 17) slip = f >= 989 ? 6 : f >= 966 ? 5 : 4;
    if (n >= 28) slip = n >= 29 && f >= 1647 ? 7 : 6;
    let pen = -1, pw = 0;
    if (n === 16 || n === 17) {
      const W = [[895, 0], [913, 1], [920, 2], [926, 3], [948, 4], [989, 5]];
      let k = W.findIndex(([t]) => f < t + 6); if (k < 0) k = W.length - 1;
      const [t, r] = W[k], pr = k ? W[k - 1] : [854, 0];
      pen = f >= t - 2 ? r : lerp(pr[1], r, ramp(f, pr[0] + 6, t - 2));
      pw = f >= t - 2 && f < t + 8 ? 1 : 0;
    }
    return { pen, pw, slip, bills: n === 30 ? ramp(f, 1700, 1750) : -1, sparks: n === 29 && f >= 1647 ? 1 : 0, ring: n === 15 ? 1 : 0 };
  }
  if (S.set === 'class') return { exam: f >= 1262 ? 1 : 0, chalk: ramp(f, 1231, 1268) };
  if (S.set === 'court') return { stamp: n === 35 && f >= 2023 ? ramp(f, 2023, 2031) : -1, gavel: n === 35 ? (f < 2023 ? ramp(f, 2006, 2020) : 1 + ramp(f, 2023, 2026)) : 0, slam: n === 35 && f >= 2026 ? ramp(f, 2026, 2045) : -1 };
  return {};
};

// ---------- cameras ----------
// key = [frame, pos, look, fov, roll?, ease?]. Inside a set the first key of a shot repeats the previous shot's last pose (no cut).
const K = (f, pos, look, fov, roll = 0, ease = 'smooth') => ({ f, pos, look, fov, roll, ease });
const CAM = {
  // track: race in progress, crane down to the rail as the pack thunders past the finish post
  s01: [K(0, [-6.0, 7.5, 9.0], [2.0, 1.2, -5.0], 56, -2), K(47, [-2.4, 1.6, 2.2], [3.0, 1.3, -5.0], 50, 2, 'easeOut')],
  s02: [K(48, [241.6, 1.55, -0.6], [240.0, 1.15, -2.6], 46, 1.5), K(100, [240.9, 1.75, 0.4], [240.0, 1.4, -2.7], 54, -1.5, 'easeOut')],
  // "betting on races that had already finished": OFFICIAL board, then down to Derrick at the rail, ticket up
  s03: [K(101, [3.0, 4.6, 6.0], [6.0, 5.4, -20.0], 44, 1.5), K(140, [4.8, 2.0, 3.6], [4.0, 2.2, -10.0], 50, -1, 'easeOut'), K(172, [5.2, 1.55, 1.6], [3.8, 1.25, -1.0], 44, 1.5, 'easeOut')],
  // the slow-looking horse alone by the starting gate
  s04: [K(190, [-15.6, 1.5, -1.2], [-17.3, 1.15, -4.4], 44, -1.5, 'easeOut'), K(222, [-16.2, 1.45, -1.8], [-17.3, 1.2, -4.4], 40, 1.5)],
  // whip back to the friends at the rail: "ruined everything"
  s05: [K(240, [3.4, 1.6, 3.4], [3.2, 1.3, -0.8], 50, 2, 'easeOut'), K(275, [3.6, 1.5, 2.8], [3.2, 1.3, -0.8], 46, -1.5)],
  // OTB: PICK 6 sign, down to the clerk holding up a slip
  s06: [K(276, [121.4, 2.9, 0.6], [120.0, 2.85, -3.1], 44, -1.5), K(318, [120.8, 2.2, -0.2], [120.0, 2.3, -3.1], 50, 1, 'easeOut'), K(358, [120.4, 1.75, -1.4], [119.6, 1.55, -4.0], 46, -1.5, 'easeOut')],
  // six race panels along the rail; the camera dollies past them as each gets its tick
  s07: [K(359, [9.0, 1.9, 1.6], [12.0, 1.6, -1.45], 46, -1.5), K(418, [23.0, 1.8, 2.0], [26.0, 1.6, -1.45], 46, 1.5)],
  // up to the PICK 6 POOL board in the infield
  s08: [K(440, [15.0, 2.0, 3.6], [8.0, 4.4, -20.0], 50, -1, 'easeOut'), K(468, [12.0, 2.3, 3.0], [7.0, 4.8, -20.0], 44, 1.5)],
  // lab: from the TOTE SYSTEMS sign down to Chris at the keyboard
  s09: [K(469, [241.8, 2.2, 0.4], [240.0, 2.3, -4.9], 46, 1.5), K(505, [241.2, 1.5, -0.4], [240.1, 1.0, -2.8], 48, -1, 'easeOut'), K(540, [239.0, 1.35, -0.9], [240.0, 1.0, -2.8], 44, 1.5)],
  // along the humming server racks
  s10: [K(541, [238.6, 1.55, 0.6], [236.4, 1.35, -2.2], 48, -1.5), K(575, [238.3, 1.6, -0.4], [236.3, 1.45, -3.0], 44, 1.5, 'easeOut')],
  // rack in to the monitor: the hole in the bet flow
  s11: [K(588, [240.0, 1.07, -2.65], [240.0, 1.06, -3.3], 34, -1, 'easeOut'), K(603, [240.02, 1.065, -2.75], [240.0, 1.06, -3.3], 30, 1)],
  // OTB: slips pile into the "TO TRACK: LATER" tray, the clerk yawns
  s12: [K(604, [117.6, 1.35, -2.4], [118.3, 1.15, -3.35], 40, 1.5), K(650, [118.4, 1.6, -1.2], [118.9, 1.3, -3.8], 48, -1.5, 'easeOut'), K(700, [119.0, 1.7, -0.6], [119.3, 1.45, -4.0], 48, 1.5)],
  // the clock, the TV ("race 4 finished") and the yellow AFTER RACE 4 sign
  s13: [K(716, [121.0, 1.8, -1.6], [120.4, 1.75, -5.95], 52, -1.5, 'easeOut'), K(750, [120.0, 1.85, -1.3], [119.7, 1.65, -5.95], 54, 1.5, 'easeOut'), K(776, [118.8, 1.8, -1.6], [118.6, 1.6, -5.9], 50, -1)],
  // lab: Chris on the phone
  s14: [K(777, [241.4, 1.45, -0.4], [240.1, 1.0, -2.6], 46, -1.5), K(822, [239.0, 1.4, -0.6], [240.1, 1.0, -2.6], 44, 1.5, 'easeOut')],
  // den: Derrick picks up, Glen beside him under the DRAGONS pennant
  s15: [K(823, [361.0, 1.55, 0.2], [360.0, 1.15, -3.3], 50, 1.5), K(853, [360.5, 1.5, -0.2], [360.0, 1.1, -3.3], 48, -1.5, 'easeOut')],
  // top-down onto the slip on the coffee table: one pick per race, races 1-4
  s16: [K(870, [360.0, 1.35, -1.75], [360.0, 0.43, -2.0], 46, 0, 'easeOut'), K(905, [360.12, 1.12, -1.68], [360.03, 0.43, -2.06], 42, -3), K(941, [359.94, 1.0, -1.86], [360.0, 0.43, -1.98], 38, 3)],
  // "every horse in the last two": pull up and back to the friends
  s17: [K(958, [360.1, 1.1, -1.78], [360.02, 0.43, -1.98], 42, -2), K(975, [360.0, 1.12, -1.9], [360.0, 0.43, -2.05], 44, -2, 'easeOut'), K(1005, [360.6, 1.55, -0.2], [360.0, 1.0, -3.2], 50, 1.5, 'easeOut')],
  // race 4 ends: low at the finish post as the pack crosses, photo flash
  s18: [K(1006, [-5.0, 1.0, 0.6], [-6.0, 1.1, -4.5], 50, -2), K(1027, [-1.5, 1.0, 0.4], [0.6, 1.1, -4.5], 48, 1, 'linear'), K(1048, [1.5, 1.2, 0.4], [6.0, 1.2, -4.5], 46, 2, 'easeOut')],
  // lab: Chris logs in
  s19: [K(1049, [241.2, 1.4, -0.4], [240.0, 0.98, -2.6], 46, 1.5), K(1120, [240.5, 1.3, -0.8], [240.0, 0.98, -2.9], 42, -1.5, 'easeOut')],
  // monitor: the four losers flip to winners
  s20: [K(1135, [239.98, 1.08, -2.62], [240.0, 1.06, -3.3], 36, -1, 'easeOut'), K(1160, [240.06, 1.075, -2.76], [240.0, 1.05, -3.3], 32, 2), K(1184, [239.95, 1.06, -2.68], [240.0, 1.07, -3.3], 36, -1.5)],
  // classroom: the teacher reads the answers, Chris fills them in
  s21: [K(1185, [481.6, 1.25, -0.5], [481.0, 0.74, -1.2], 44, -1.5), K(1225, [482.0, 1.7, 0.6], [479.6, 1.55, -3.6], 48, 1.5, 'easeOut'), K(1281, [481.3, 1.25, -0.4], [481.0, 0.76, -1.2], 40, -1.5, 'easeOut')],
  // the starting gate: every horse in the last two races gets a tick
  s22: [K(1282, [-15.0, 2.2, 3.5], [-22.0, 1.4, -5.2], 50, 1.5), K(1340, [-17.5, 1.8, 1.6], [-22.0, 1.5, -5.2], 46, -1.5, 'easeOut'), K(1386, [-19.0, 1.6, 0.6], [-22.0, 1.4, -5.6], 44, 1.5)],
  // "then comes the final race": the gate bangs open
  s23: [K(1400, [-16.0, 1.3, -0.5], [-21.0, 1.3, -5.0], 46, -1.5, 'easeOut'), K(1438, [-12.0, 1.6, 1.5], [-17.0, 1.3, -5.0], 50, 2, 'easeOut')],
  // odds board: VOLPONI 43-1, tilt down to him running
  s24: [K(1452, [4.0, 5.2, 0.0], [6.0, 5.2, -20.0], 40, -1.5, 'easeOut'), K(1470, [-6.8, 1.7, 0.5], [-8.6, 1.2, -3.6], 52, 1.5, 'easeOut'), K(1497, [-2.4, 1.6, 0.7], [-4.2, 1.2, -3.6], 50, -1)],
  // he crosses the line first
  s25: [K(1515, [0.4, 1.4, 0.8], [-0.6, 1.1, -3.6], 48, 1, 'linear'), K(1531, [3.4, 1.35, 1.0], [2.6, 1.1, -3.6], 46, -2, 'easeOut')],
  // nobody picked him: grandstand of stunned faces
  s26: [K(1532, [2.0, 1.9, 0.5], [0.0, 1.7, 3.5], 50, 1.5), K(1565, [-1.5, 1.75, 0.2], [-1.5, 1.6, 3.5], 46, -1.5, 'easeOut')],
  // OTB: the clerk's terminal says 1
  s27: [K(1566, [120.0, 1.7, -1.2], [120.8, 1.4, -3.5], 48, 1.5), K(1605, [120.8, 1.38, -2.75], [120.8, 1.35, -3.5], 38, -1, 'easeOut')],
  // den: only them!
  s28: [K(1606, [361.4, 1.6, 0.6], [360.0, 1.2, -3.0], 52, -2), K(1632, [360.7, 1.5, 0.1], [360.0, 1.25, -3.0], 50, 2, 'easeOut')],
  // the only winning ticket in America: rack down to the glowing slip
  s29: [K(1650, [360.1, 1.2, -1.6], [360.0, 0.43, -2.0], 44, -1.5, 'easeOut'), K(1672, [359.95, 1.05, -1.7], [360.0, 0.43, -2.05], 40, 2), K(1692, [360.08, 0.95, -1.82], [360.0, 0.43, -1.98], 36, -2)],
  // three million dollars: money rains, pull out to the friends
  s30: [K(1693, [360.1, 1.05, -1.8], [360.0, 0.6, -2.4], 42, 1), K(1750, [360.9, 1.6, 0.6], [360.0, 1.2, -3.0], 52, -1.5, 'easeOut')],
  // track: reporters and the official at the rail, OFFICIAL board behind
  s31: [K(1751, [9.0, 1.8, 3.5], [6.0, 1.5, -1.0], 48, -1.5), K(1815, [7.6, 1.65, 2.2], [6.2, 1.45, -1.0], 42, 1.5, 'easeOut')],
  // OTB: the official studies the slip on an easel: four perfect picks...
  s32: [K(1816, [121.0, 1.7, 3.6], [122.3, 1.4, 0.5], 48, 1.5), K(1865, [122.0, 1.7, 2.2], [122.75, 1.6, 0.5], 38, -1.5, 'easeOut')],
  // ...then ALL, ALL
  s33: [K(1876, [122.3, 1.6, 2.0], [122.8, 1.45, 0.5], 40, 1.5, 'easeOut'), K(1892, [122.45, 1.45, 1.9], [122.8, 1.32, 0.5], 38, -1, 'easeOut'), K(1915, [121.4, 1.6, 2.6], [122.4, 1.4, 0.5], 46, -1.5, 'easeOut')],
  // federal court: crane down from the seal to the three friends at the defence table
  s34: [K(1916, [600.0, 4.6, -3.8], [600.0, 4.6, -6.0], 46, 1), K(1960, [600.0, 2.6, -4.2], [600.0, 1.2, 0.0], 52, -1.5, 'easeOut'), K(2005, [600.5, 2.0, -3.6], [600.0, 1.25, -0.9], 48, 1.5)],
  // FORFEITED stamp, gavel
  s35: [K(2018, [600.4, 1.6, -2.4], [600.0, 0.78, -1.7], 42, -1.5, 'easeOut'), K(2049, [600.8, 1.75, -2.9], [600.0, 1.2, -1.2], 48, 1.5, 'easeOut')],
  // dusk: Volponi in the winner's circle
  s36: [K(2050, [-2.2, 2.6, 7.6], [-6.0, 1.3, 3.0], 46, -1.5), K(2078, [-3.2, 2.2, 7.0], [-6.0, 1.3, 3.0], 44, 1.5, 'easeOut')],
  s37: [K(2110, [-4.6, 1.75, 5.6], [-6.0, 1.45, 3.0], 38, -1.5, 'easeOut'), K(2149, [-5.0, 1.7, 5.0], [-6.0, 1.55, 3.0], 32, 1.5)],
};
const hand = (f, a = 0.03) => [a * Math.sin(f * 0.13) + a * 0.5 * Math.sin(f * 0.31), a * 0.7 * Math.sin(f * 0.17 + 1), a * 0.5 * Math.sin(f * 0.11 + 2)];
const add3 = (a, b) => a.map((v, i) => v + b[i]);
const sameSet = (a, b) => a.set === b.set;
function keysFor(sid) {
  const S = byId(sid), i = SHOTS.indexOf(S), prev = SHOTS[i - 1];
  let keys = CAM[sid];
  if (prev && sameSet(prev, S) && keys[0].f > S.a) { const pk = keysFor(prev.id), last = pk[pk.length - 1]; keys = [{ ...last, f: S.a }, ...keys]; }
  return keys;
}
const KICKS = [{ f: 1030, a: 0.014 }, { f: 1426, a: 0.02 }, { f: 1517, a: 0.016 }, { f: 2026, a: 0.025 }, { f: 2023, a: 0.012 }];
const STILL = new Set(['s11']);
export const camAt = (f, sid = shotAt(f).id) => {
  const c = camFromKeys(keysFor(sid), f, { creep: 0.0006, kicks: KICKS });
  const h = hand(f, STILL.has(sid) ? 0.006 : 0.03); c.look = add3(c.look, h); c.roll = (c.roll || 0) + 0.8 * Math.sin(f * 0.07);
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
// a horse card (optionally ridden): horse drawn at HS inside the 600x1000 card, jockey seated on the saddle
const HS = 0.85, HORSE_S = 1.1;
const H_ = (T, who, opts, pos, rider = null, flip = false) => {
  const o = CAST[who];
  return { key: JSON.stringify([who, opts, rider, flip]), x: pos[0], y: pos[1], z: pos[2], s: HORSE_S,
    draw: (p) => { const g = p.g; g.save(); g.translate(300, 975); g.scale(flip ? -1 : 1, 1); g.translate(-30, 0); g.scale(HS, HS); T.horse(g, o, opts);
      if (rider) { const r = CAST[rider.who], bob = opts.gallop != null ? Math.sin(opts.gallop * 6.283) * 6 : 0; g.save(); g.translate(-10, -250 + bob); g.scale(0.62, 0.62); T.rick(g, r, { pose: 'sit', ...rider.opts }); g.restore(); }
      g.restore(); } };
};
const life = (f, seed) => { const i = idle(f, seed); return { bob: i.bob * 1.4, headTilt: q(i.headTilt, 1), blink: blinkAt(f, seed) }; };
const talkAt = (f, on) => (on ? q(0.5 + 0.5 * Math.sin(f * 1.9) * Math.sin(f * 0.7 + 1), 2) : 0);
const wave = (f, a = 'up', b = 'wave', sp = 0.5) => ({ a, b, t: q(0.5 + 0.5 * Math.sin(f * sp), 2) });
const hop = (f, k, amp = 0.14, sp = 0.45) => Math.abs(Math.sin(f * sp + k * 1.3)) * amp;
const gal = (f, k) => q(((f * 0.09 + k * 0.37) % 1), 2);
const kidS = 0.62;

export const actorsAt = (f, T, sid = shotAt(f).id) => {
  const out = [], n = +sid.slice(1), L = (seed) => life(f, seed);
  const add = (who, opts, pos, s, flip) => out.push(P_(T, who, opts, pos, s ?? (CAST[who].kid ? kidS : 0.65), flip));
  const P = (who, seed, opts, pos, s, flip) => { const l = L(seed); add(who, { blink: l.blink, headTilt: l.headTilt, ...opts }, [pos[0], pos[1] + l.bob, pos[2]], s, flip); };
  const H = (who, opts, pos, rider, flip) => out.push(H_(T, who, opts, pos, rider, flip));
  // a racing pack moving +x: [horse, jockey, lane z, start x, speed m/frame, phase]
  const pack = (f0, x0, list) => list.forEach(([h, j, z, dx, v, k]) => {
    const x = x0 + dx + (f - f0) * v, ph = gal(f, k);
    H(h, { expr: k % 2 ? 'stern' : 'grin', gallop: ph, swish: q(Math.sin(f * 0.4 + k), 1), neck: -8 }, [x, Math.abs(Math.sin(ph * 6.283)) * 0.08, z], { who: j, opts: { expr: 'stern', R: 'up', L: 'hang' } });
  });
  const FIELD = [['h1', 'j1', -3.4, 0.0, 0.36, 0], ['h2', 'j2', -4.7, -1.4, 0.35, 1], ['h3', 'j3', -6.0, 1.1, 0.37, 2], ['h4', 'j4', -7.2, -2.6, 0.345, 3]];
  const friendsRail = (expr, opts = {}) => {
    P('derrick', 1, { expr: expr[0], look: 0.4, R: 'holdUp', propR: 'ticket', L: 'hip', ...opts.d }, [3.2, 0, -0.9]);
    P('chris', 2, { expr: expr[1], look: 0.3, R: 'hang', L: 'hang', ...opts.c }, [4.2, 0, -0.7]);
    P('glen', 3, { expr: expr[2], look: -0.3, R: 'hip', L: 'hang', ...opts.g }, [2.2, 0, -0.75]);
  };
  const crowd = (exprs, opts = {}, dx = 0) => [['y1', -4.0, 2.6], ['y2', -2.9, 2.9], ['y3', -1.7, 2.5], ['y4', -0.6, 2.9], ['y5', 0.5, 2.6], ['y6', 1.6, 2.9], ['y7', 2.7, 2.6], ['y8', 3.8, 2.9]].forEach(([w, x, z], k) =>
    { const o = typeof opts === 'function' ? opts(k) : opts; P(w, 20 + k, { expr: exprs[k % exprs.length], look: (k % 3 - 1) * 0.5, ...o, jump: undefined }, [x + dx, hop(f, k, o.jump || 0, 0.5), z]); });
  switch (sid) {
    // ---------------- track ----------------
    case 's01': pack(0, -7.6, FIELD); crowd(['laugh', 'beam', 'shock', 'grin'], (k) => ({ R: k % 2 ? 'up' : 'holdUp', propR: k % 2 ? null : 'binoculars', L: k % 3 ? 'wave' : 'up', jump: 0.12 })); break;
    case 's03': {
      pack(60, 30, FIELD.map((r) => [...r.slice(0, 4), r[4] * 0.35, r[5]]));   // the race is already over: the pack trots away
      friendsRail(['smirk', 'sly', 'grin'], { d: { R: f > 150 ? 'holdUp' : 'hang', propR: 'ticket', talk: 0 } });
      break;
    }
    case 's04': H('volponi', { expr: f < 205 ? 'neutral' : 'smile', look: 0.3, swish: q(Math.sin(f * 0.15), 1), headTilt: q(4 * Math.sin(f * 0.08), 1), blink: blinkAt(f, 7) }, [-17.6, 0, -4.4]); break;
    case 's05': friendsRail(['shock', 'shock', 'shock'], { d: { R: 'mouth', L: 'mouth', propR: null }, c: { L: 'up', R: 'up' }, g: { R: 'mouth', L: 'hip' } }); break;
    case 's07': case 's08': {
      P('official', 4, { expr: 'smile', look: 0.5, R: n === 7 ? 'point' : 'up', L: 'hip', talk: talkAt(f, true) }, [n === 7 ? 10.6 + clamp((f - 359) / 59) * 14 : 12.0, 0, n === 7 ? -0.5 : -0.6]);
      break;
    }
    case 's18': pack(1006, -7, FIELD); crowd(['laugh', 'shock', 'beam', 'angry'], (k) => ({ R: k % 2 ? 'up' : 'point', L: k % 3 ? 'wave' : 'up', jump: 0.1 })); break;
    case 's22': {
      [['h1', -3.4], ['h2', -4.4], ['h3', -5.4], ['volponi', -6.4], ['h4', -7.4]].forEach(([h, z], k) =>
        H(h, { expr: h === 'volponi' ? 'neutral' : 'stern', look: 0.4, swish: q(Math.sin(f * 0.2 + k), 1), blink: blinkAt(f, 30 + k) }, [-22.6, 0, z], { who: h === 'volponi' ? 'jockey' : ['j1', 'j2', 'j3', 'jockey', 'j4'][k], opts: { expr: 'neutral', R: 'hang' } }));
      break;
    }
    case 's23': {
      const go = f >= 1426;
      [['h1', -3.4], ['h2', -4.4], ['h3', -5.4], ['volponi', -6.4], ['h4', -7.4]].forEach(([h, z], k) => {
        const x = go ? -22.6 + (f - 1426) * (0.18 + 0.03 * k) * (h === 'volponi' ? 0.7 : 1) : -22.6;
        H(h, { expr: go ? (h === 'volponi' ? 'shock' : 'grin') : 'stern', gallop: go ? gal(f, k) : null, swish: q(Math.sin(f * 0.3 + k), 1), neck: go ? -8 : 0 }, [x, 0, z], { who: h === 'volponi' ? 'jockey' : ['j1', 'j2', 'j3', 'jockey', 'j4'][k], opts: { expr: go ? 'grin' : 'neutral', R: go ? 'up' : 'hang' } });
      });
      break;
    }
    case 's24': case 's25': {
      // Volponi surges past the pack toward the finish at x 0
      const vx = n === 24 ? -14 + (f - 1439) * 0.17 : -4.0 + (f - 1498) * 0.2;
      H('volponi', { expr: n === 25 && f > 1515 ? 'laugh' : 'grin', gallop: gal(f, 9), swish: 0.8, neck: -10 }, [vx, Math.abs(Math.sin(gal(f, 9) * 6.283)) * 0.08, -3.6], { who: 'jockey', opts: { expr: 'beam', R: 'up', L: 'up' } });
      FIELD.forEach(([h, j, z], k) => { const x = vx - 2.2 - k * 1.1; H(h, { expr: 'shock', gallop: gal(f, k), swish: 0.5, neck: -6 }, [x, 0, z - 0.6], { who: j, opts: { expr: 'shock', R: 'up' } }); });
      if (n === 25) crowd(['shock', 'shock', 'angry', 'shock'], (k) => ({ R: 'mouth', L: k % 2 ? 'mouth' : 'up' }));
      break;
    }
    case 's26': crowd(['shock', 'angry', 'shock', 'nervous'], (k) => ({ R: k % 2 ? 'holdUp' : 'mouth', propR: k % 2 ? 'ticket' : null, L: k % 3 ? 'mouth' : 'up' })); break;
    case 's31': {
      P('official', 5, { expr: 'think', look: 0.5, R: 'holdUp', propR: 'magnifier', L: 'hip' }, [6.2, 0, -0.9]);
      P('rep1', 6, { expr: 'shock', look: -0.4, R: 'holdUp', propR: 'mic', L: 'point' }, [5.0, 0, -0.4]);
      P('rep2', 7, { expr: 'grin', look: -0.5, R: 'holdUp', propR: 'phone', L: 'up' }, [7.4, 0, -0.5], 0.65, true);
      P('y3', 8, { expr: 'think', look: -0.3, R: 'chin' }, [8.4, 0, -1.0]);
      break;
    }
    case 's36': case 's37': {
      H('volponi', { expr: n === 37 && f > 2095 ? 'beam' : 'smile', look: -0.3, swish: q(Math.sin(f * 0.12), 1), headTilt: q(5 * Math.sin(f * 0.06), 1), blink: blinkAt(f, 11) }, [-6.0, 0, 3.0], { who: 'jockey', opts: { expr: 'beam', R: wave(f, 'up', 'wave', 0.4), L: 'hang' } });
      break;
    }
    // ---------------- OTB ----------------
    case 's06': P('clerk', 10, { expr: 'smile', look: 0.4, R: 'holdUp', propR: 'ticket', L: 'hip', talk: talkAt(f, f > 300) }, [119.6, 0, -4.0]); break;
    case 's12': P('clerk', 11, { expr: f < 670 ? 'bored' : 'sleepy', look: -0.5, R: f < 680 ? 'holdUp' : 'mouth', propR: f < 680 ? 'ticket' : null, L: 'hip' }, [119.4, 0, -4.0]); break;
    case 's13': P('clerk', 12, { expr: f < 760 ? 'sleepy' : 'smile', look: -0.6, R: f > 762 ? 'point' : 'hang', L: 'hip' }, [119.4, 0, -4.0]); break;
    case 's27': P('clerk', 13, { expr: f < 1580 ? 'think' : 'shock', look: 0.6, R: 'mouth', L: f > 1582 ? 'mouth' : 'hip' }, [119.7, 0, -4.0]); break;
    case 's32': case 's33': {
      P('official', 14, { expr: n === 32 ? 'think' : f < 1885 ? 'think' : 'angry', look: 0.6, R: 'holdUp', propR: 'magnifier', L: n === 33 && f > 1890 ? 'point' : 'hip', headTilt: n === 33 && f > 1885 ? 8 : 0 }, [122.0, 0, 0.75]);
      break;
    }
    // ---------------- lab ----------------
    case 's02': P('chris', 30, { pose: 'sit', expr: f < 70 ? 'sly' : 'laugh', look: 0.3, R: f > 66 ? 'up' : 'hang', L: f > 66 ? 'up' : 'hang' }, [240.0, 0, -2.4]); break;
    case 's09': P('chris', 31, { pose: 'sit', expr: 'smugsmile', look: -0.2, R: wave(f, 'hold', 'holdUp', 1.6), L: wave(f + 3, 'hold', 'holdUp', 1.4) }, [240.0, 0, -2.4]); break;
    case 's10': P('chris', 32, { expr: 'think', look: -0.6, R: 'point', L: 'chin' }, [236.9, 0, -1.6], 0.65, true); break;
    case 's14': P('chris', 33, { pose: 'sit', expr: 'sly', look: 0.3, R: 'holdUp', propR: 'phone', L: 'hang', talk: talkAt(f, f > 790) }, [240.0, 0, -2.4]); break;
    case 's19': P('chris', 34, { pose: 'sit', expr: 'sly', look: -0.2, R: wave(f, 'hold', 'holdUp', 1.9), L: wave(f + 4, 'hold', 'holdUp', 1.7) }, [240.0, 0, -2.4]); break;
    // ---------------- den ----------------
    case 's15': {
      P('derrick', 40, { pose: 'sit', expr: f < 835 ? 'neutral' : 'grin', look: 0.4, R: 'holdUp', propR: 'phone', L: 'hang', talk: talkAt(f, f > 840) }, [359.6, 0, -3.3]);
      P('glen', 41, { pose: 'sit', expr: 'think', look: -0.4, R: 'chin', L: 'hang' }, [360.45, 0, -3.3]);
      break;
    }
    case 's16': case 's17': {
      P('derrick', 42, { pose: 'sit', expr: n === 17 ? 'grin' : 'think', look: 0.3, R: 'holdUp', propR: 'phone', L: 'hang' }, [359.6, 0, -3.3]);
      P('glen', 43, { pose: 'sit', expr: n === 17 ? (f < 990 ? 'shock' : 'laugh') : 'neutral', look: -0.4, R: n === 17 ? 'up' : 'hang', L: n === 17 ? 'up' : 'hang' }, [360.45, 0, -3.3]);
      break;
    }
    case 's28': case 's29': case 's30': {
      const party = n !== 29;
      P('derrick', 44, { expr: n === 30 ? 'laugh' : 'beam', look: 0.4, R: party ? 'up' : 'holdUp', propR: n === 30 ? 'ticket' : null, L: 'up' }, [359.6, party ? hop(f, 0, 0.2, 0.55) : 0, -2.9]);
      P('glen', 45, { expr: n === 30 ? 'laugh' : 'beam', look: -0.4, R: wave(f, 'up', 'wave', 0.9), L: 'up' }, [360.45, party ? hop(f, 2, 0.24, 0.55) : 0, -2.9]);
      break;
    }
    // ---------------- classroom ----------------
    case 's21': {
      P('official', 50, { expr: 'stern', look: 0.4, R: f > 1228 ? 'point' : 'holdUp', propR: f > 1228 ? null : 'book', L: 'hip', talk: talkAt(f, f > 1228 && f < 1272) }, [479.0, 0, -3.8]);
      P('chris', 51, { pose: 'sit', expr: f < 1262 ? 'sly' : 'smugsmile', look: -0.5, R: wave(f, 'hold', 'holdUp', 2.2), L: 'hang' }, [481.0, 0, -0.65]);
      break;
    }
    // ---------------- court ----------------
    case 's34': case 's35': {
      const lost = n === 35 && f > 2030;
      P('judge', 60, { expr: 'stern', look: 0.2, R: n === 35 && f > 2006 && f < 2030 ? 'up' : 'hip', L: 'hip' }, [600.0, 1.0, -4.55], 0.68);
      P('chris', 61, { expr: lost ? 'sleepy' : 'nervous', look: -0.3, R: lost ? 'hang' : 'chin', L: 'hang', headTilt: lost ? 14 : 0 }, [600.0, lost ? -0.06 : 0, -0.9]);
      P('derrick', 62, { expr: lost ? 'shock' : 'nervous', look: 0.3, R: lost ? 'mouth' : 'hang', L: 'hang' }, [599.25, 0, -0.95]);
      P('glen', 63, { expr: lost ? 'shock' : 'nervous', look: -0.4, R: 'hang', L: lost ? 'mouth' : 'hip' }, [600.75, 0, -0.95]);
      break;
    }
    default: break;
  }
  return out;
};
