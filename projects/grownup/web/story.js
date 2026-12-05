// "Grown Up": 27-shot timeline, timed to work/voice_tight.wav (81.5 s at 1.1x) -> 2,446 frames.
// World coordinates: three.js Y-up metres. Set X offsets: bedroom 0, apartment 120, office 240, concept stage 360, street 480.
// Inside a set the camera never cuts: a shot continues from the previous shot's last pose. Set changes are moving dissolves.
import { clamp, lerp, ramp, camFromKeys, idle, blinkAt, q, M } from './motion.js';
import { CAST } from './cast.js';

export const FPS = 30, TOTAL = 2446;
const sh = (id, a, b, set, xf = 0) => ({ id, a, b, set, xf });
export const SHOTS = [
  sh('s01', 0, 95, 'bedroom'), sh('s02', 96, 197, 'bedroom'), sh('s03', 198, 262, 'bedroom'), sh('s04', 263, 360, 'bedroom'),
  sh('s05', 361, 411, 'bedroom'), sh('s06', 412, 461, 'bedroom'), sh('s07', 462, 507, 'bedroom'), sh('s08', 508, 558, 'bedroom'),
  sh('s09', 559, 647, 'bedroom'), sh('s10', 648, 753, 'bedroom'), sh('s11', 754, 846, 'bedroom', 10),
  sh('s12', 847, 919, 'apartment'), sh('s13', 920, 948, 'apartment'), sh('s14', 949, 1003, 'apt_night'), sh('s15', 1004, 1047, 'apt_night'),
  sh('s16', 1048, 1113, 'apt_night'), sh('s17', 1114, 1236, 'apt_night', 10),
  sh('s18', 1237, 1358, 'office'), sh('s19', 1359, 1542, 'office', 10),
  sh('s20', 1543, 1714, 'concept'), sh('s21', 1715, 1798, 'concept'), sh('s22', 1799, 1917, 'concept_night'), sh('s23', 1918, 2032, 'concept_night', 10),
  sh('s24', 2033, 2122, 'office', 10),
  sh('s25', 2123, 2251, 'street'), sh('s26', 2252, 2355, 'street', 10),
  sh('s27', 2356, 2445, 'bedroom_night'),
];
export const shotAt = (f) => SHOTS.find((s) => f >= s.a && f <= s.b) || SHOTS[SHOTS.length - 1];
const byId = (id) => SHOTS.find((s) => s.id === id);
const GROUP = { bedroom: 'bedroom', bedroom_night: 'bedroom', apartment: 'apartment', apt_night: 'apartment', office: 'office', concept: 'concept', concept_night: 'concept', street: 'street' };
const SAME = (a, b) => GROUP[a] === GROUP[b];

// ---------- countdown numbers shown on the calendar ----------
const FLURRY = ['3652', '3651', '3650', '3649', '3648', '3500', '3001', '2500', '2001', '1500', '1001', '500', '101', '30', '2', '1'];
// a cycle every 6 frames: X slashes on (frames 0-2), the page flips away (3-5), next number underneath
const flurry = (f, f0, f1, i0, i1) => {
  const n = Math.floor((f - f0) / 6), ph = ((f - f0) % 6) / 6, k = Math.min(i1, i0 + n), last = k >= i1 || f > f1;
  return { cal: FLURRY[k], calprev: FLURRY[Math.max(0, k - 1)], x: last ? 0 : clamp(ph * 3), flip: n > 0 && !last && ph < 0.5 ? ph * 2 : -1, prevx: 1 };
};

// ---------- story events shared with the Blender sets (sets_grownup.py reads them from frames.json 'fx') ----------
export const fxAt = (f, sid = shotAt(f).id) => {
  const S = byId(sid), n = +sid.slice(1), g = GROUP[S.set];
  if (g === 'bedroom') {
    const o = { cal: '3652', x: 0, flip: -1, tape: f >= 22 ? 1 : f >= 8 ? 0.5 : 0, wob: n === 1 ? Math.max(0, 1 - (f - 22) / 30) * (f >= 22 ? 1 : 0) : 0 };
    if (n === 1 && f < 22) o.slap = ramp(f, 0, 22);
    if (n === 2) o.calpulse = ramp(f, 100, 130);
    if (n === 3) Object.assign(o, flurry(f, 214, 262, 0, 4));
    if (n === 4) Object.assign(o, { cal: '3648', x: 1, xwob: f >= 300 ? 1 : 0 });
    if (n >= 5 && n <= 10) Object.assign(o, { cal: '3648', x: 1 });
    o.list = n === 6 ? 1 : n === 7 ? 2 : n >= 8 && n <= 11 ? 3 : 0; o.listpop = n === 6 ? ramp(f, 412, 424) : n === 7 ? ramp(f, 462, 474) : n === 8 ? ramp(f, 508, 520) : 1;
    if (n === 7) o.papers = ramp(f, 478, 507);
    o.pages = (n === 3 && f >= 214) || (n === 11 && f >= 811) ? 1 : 0;
    if (n === 11) Object.assign(o, f >= 811 ? flurry(f, 811, 846, 4, 15) : { cal: '3648', x: 1 });
    if (n === 4) o.poof = ramp(f, 263, 281);
    if (n === 5) o.poof = ramp(f, 361, 379);
    if (n === 10) o.creak = f >= 704 && f < 724 ? ramp(f, 704, 724) : -1;
    if (n === 8 || n === 9) o.bedbounce = 1;
    if (n === 27) Object.assign(o, { cal: '2914', x: f >= 2401 ? M.back(ramp(f, 2401, 2409)) : 0, flip: -1, night: 1, slam: f >= 2401 ? ramp(f, 2401, 2416) : -1 });
    if (n === 27 && f >= 2428) Object.assign(o, { cal: '2913', calprev: '2914', flip: ramp(f, 2428, 2440), x: 0, prevx: 1 });
    return o;
  }
  if (g === 'apartment') {
    const o = { cal: '1', night: n >= 14 ? 1 : 0 };
    if (n === 12) { o.cal = f >= 866 ? '0' : '1'; o.calprev = '1'; o.flip = f >= 866 && f < 884 ? ramp(f, 866, 882) : -1; o.tear = f >= 866 ? ramp(f, 866, 900) : -1; }
    if (n >= 13) o.cal = '0';
    if (n === 13) o.confetti = ramp(f, 922, 948);
    o.tubs = n === 14 ? 0 : n === 15 ? Math.min(3, Math.floor(ramp(f, 1004, 1040) * 4)) : n >= 16 ? 3 : 0;
    o.clockspin = n === 15 ? ramp(f, 1004, 1030) : 0;
    o.mail = n === 16 ? ramp(f, 1050, 1072) : -1;
    if (n === 17) { o.alarm = f < 1185 ? 0 : f < 1207 ? ramp(f, 1185, 1205) : 1; o.ring = f >= 1207 ? 1 : 0; o.zz = f < 1205 ? 1 : 0; }
    return o;
  }
  if (g === 'office') {
    const o = {};
    if (n === 18) { o.stack = ramp(f, 1237, 1247); o.star = f >= 1309 ? ramp(f, 1309, 1345) : -1; o.typing = f >= 1258 && f < 1300 ? 1 : 0; }
    if (n === 19) { o.stack = 1; o.stars = 1; o.blinds = f >= 1483 ? ramp(f, 1483, 1505) : 0; }
    if (n === 24) { o.stack = 1; o.stars = 1; o.atwindow = 1; }
    return o;
  }
  if (g === 'concept') {
    const o = { tip: n === 21 ? M.smooth(ramp(f, 1722, 1752)) : n >= 22 ? 1 : 0, night: n >= 22 ? ramp(f, 1799, 1815) : 0 };
    o.moth = n === 20 && f < 1600 ? ramp(f, 1550, 1600) : -1;
    o.sun = n === 20 ? M.smooth(ramp(f, 1631, 1655)) : n === 21 ? 1 - ramp(f, 1715, 1740) : 0;
    o.banner = n === 20 && f >= 1640 ? M.back(ramp(f, 1640, 1656)) : n === 21 && f < 1740 ? 1 - ramp(f, 1715, 1740) : -1;
    o.rent = n === 20 && f >= 1668 ? ramp(f, 1668, 1714) : -1;
    o.coins = n === 21 ? ramp(f, 1715, 1760) : -1;
    o.sandL = 1; o.sandR = n < 21 ? 0.85 : n === 21 ? 0.85 * (1 - M.smooth(ramp(f, 1750, 1790))) : 0.02;
    o.glowL = n === 20 && f >= 1587 && f < 1640 ? 1 : 0;
    o.cloud = n === 22 && f >= 1850 ? ramp(f, 1850, 1866) : n === 23 ? 0 : -1;
    o.orbit = n === 22 && f >= 1850 ? 1 : 0;
    o.stars = n >= 22 ? 1 : 0; o.onpan = n === 23 ? 0 : 1;
    return o;
  }
  if (g === 'street') return { kick: 1, window: 1 };
  return {};
};

// ---------- cameras ----------
// key = [frame, pos, look, fov, roll?, ease?]. Inside a set the first key of a shot repeats the previous shot's last pose (no cut).
const K = (f, pos, look, fov, roll = 0, ease = 'smooth') => ({ f, pos, look, fov, roll, ease });
const CALB = [0.3, 1.15, -3.97], CALA = [120.9, 1.45, -3.97];
const CAM = {
  // hook: mid-slap, Milo tapes the countdown to his wall; fast pull back to the bedroom
  s01: [K(0, [0.75, 1.15, -3.05], [0.32, 1.1, -3.97], 42, -2), K(26, [0.95, 1.05, -2.35], [0.22, 0.9, -3.6], 46, 1.5, 'easeOut'), K(62, [1.7, 1.55, -0.6], [-0.1, 0.95, -3.4], 56, -1.5, 'easeOut'),
        K(95, [1.45, 1.45, -0.75], [0.0, 0.95, -3.4], 54, 1)],
  // 3,652 days (macro on the number) ... until he's a grown-up (Milo cheers)
  s02: [K(120, [0.38, 1.17, -3.1], CALB, 42, 1.5, 'easeOut'), K(150, [0.3, 1.15, -3.15], CALB, 40, -1.5), K(172, [1.0, 1.05, -2.15], [0.2, 0.85, -3.35], 48, -1.5, 'easeOut'), K(197, [0.8, 1.05, -2.0], [0.2, 0.85, -3.35], 50, 1.5)],
  // he crosses off every single one (orbit while the pages fly)
  s03: [K(214, [-0.45, 1.2, -2.45], [0.25, 1.05, -3.8], 48, 2, 'easeOut'), K(240, [-0.3, 1.3, -2.2], [0.28, 1.05, -3.8], 50, -1.5), K(262, [0.05, 1.4, -1.9], [0.35, 1.05, -3.8], 52, 1.5)],
  // ...then thirty years wishing he could un-cross them (grown-up Milo poofs in with an eraser)
  s04: [K(284, [1.6, 1.45, -1.45], [0.55, 1.1, -3.55], 52, 1.5, 'easeOut'), K(318, [1.55, 1.5, -1.6], [0.6, 1.15, -3.5], 50, -1.5), K(338, [1.25, 1.55, -2.35], [0.8, 1.42, -3.3], 46, -1.5, 'easeOut'),
        K(360, [1.15, 1.52, -2.45], [0.78, 1.4, -3.3], 44, 1)],
  // you see, Milo has a list (whip to the poster)
  s05: [K(380, [0.95, 1.3, -1.75], [1.4, 1.3, -3.7], 50, -1.5, 'easeOut'), K(411, [1.35, 1.38, -2.0], [1.5, 1.35, -3.8], 46, 1.5)],
  // ice cream for dinner: line 1, then down to Milo with the cone
  s06: [K(424, [1.45, 1.6, -2.75], [1.6, 1.78, -3.97], 42, 1, 'easeOut'), K(444, [0.55, 1.1, -2.05], [1.05, 0.9, -3.3], 46, -1.5, 'easeOut'), K(461, [0.6, 1.05, -2.1], [1.05, 0.88, -3.3], 44, 1)],
  // never do homework: line 2, then the sheets fly
  s07: [K(474, [1.35, 1.55, -2.7], [1.6, 1.58, -3.97], 42, -1.5, 'easeOut'), K(492, [0.45, 1.3, -1.7], [1.1, 1.05, -3.3], 50, 1.5, 'easeOut'), K(507, [0.35, 1.35, -1.6], [1.05, 1.1, -3.3], 52, -1)],
  // no bedtime: line 3, then swing to the bed where he bounces
  s08: [K(518, [1.35, 1.48, -2.75], [1.6, 1.38, -3.97], 42, 1, 'easeOut'), K(540, [0.25, 1.3, -1.45], [-1.6, 0.95, -3.3], 52, -2, 'easeOut'), K(558, [0.0, 1.25, -1.4], [-1.65, 1.0, -3.3], 50, 1.5)],
  // mom laughs at the door: over Milo's shoulder, then closer
  s09: [K(578, [-0.9, 1.45, -2.6], [2.7, 1.35, -0.85], 46, -1.5, 'easeOut'), K(606, [-0.6, 1.5, -2.45], [2.7, 1.38, -0.85], 44, 1.5), K(628, [1.45, 1.5, -1.65], [2.7, 1.4, -0.85], 42, 1.5, 'easeOut'), K(647, [1.6, 1.48, -1.6], [2.7, 1.4, -0.85], 40, -1)],
  // grandpa: his creaky knees (low), then he points
  s10: [K(668, [1.15, 1.5, -1.3], [2.45, 1.3, -0.45], 48, 1.5, 'easeOut'), K(690, [0.8, 1.4, -1.8], [2.4, 1.15, -0.4], 50, -1), K(708, [1.0, 0.9, -1.75], [2.35, 0.85, -0.4], 52, -2, 'easeOut'),
        K(732, [1.35, 1.4, -1.35], [2.35, 1.38, -0.4], 44, 1.5, 'easeOut'), K(753, [1.15, 1.45, -1.55], [2.2, 1.3, -0.5], 46, -1)],
  // Milo isn't trading anything ... ten years later (push into the calendar while the pages fly)
  s11: [K(772, [-0.55, 1.15, -1.65], [-1.65, 1.0, -3.3], 46, -1.5, 'easeOut'), K(800, [-0.7, 1.1, -1.75], [-1.65, 1.0, -3.3], 44, 1.5), K(818, [-0.1, 1.2, -2.3], [0.3, 1.12, -3.9], 46, 1.5, 'easeOut'),
        K(846, [0.3, 1.16, -3.05], CALB, 40, -1, 'easeIn')],
  // ---- apartment: day 3,652 (tear off the last page)
  s12: [K(847, [120.9, 1.47, -3.05], CALA, 40, 1), K(872, [121.25, 1.48, -2.6], [120.85, 1.4, -3.7], 44, -1.5, 'easeOut'), K(900, [121.7, 1.5, -1.85], [120.75, 1.3, -3.4], 50, 1.5, 'easeOut'),
        K(919, [121.55, 1.45, -1.75], [120.7, 1.3, -3.4], 50, -1)],
  // he's free! (low hero angle)
  s13: [K(934, [121.85, 0.95, -1.55], [120.65, 1.35, -3.3], 56, -2, 'easeOut'), K(948, [121.75, 1.0, -1.5], [120.65, 1.4, -3.3], 58, 1.5)],
  // first night: ice cream for dinner on the couch
  s14: [K(968, [119.95, 1.25, -1.55], [119.2, 0.95, -3.2], 50, 1.5, 'easeOut'), K(1003, [119.65, 1.15, -1.85], [119.2, 0.95, -3.2], 46, -1.5)],
  // second night: tubs pile up
  s15: [K(1022, [118.55, 1.12, -2.0], [119.2, 0.9, -3.2], 46, -1.5, 'easeOut'), K(1047, [118.65, 1.15, -1.9], [119.3, 0.92, -3.2], 44, 1)],
  // the electric bill slides under the door (floor level), then unrolls in his hands
  s16: [K(1048, [120.95, 1.3, -0.35], [122.0, 0.75, -2.5], 56, -1), K(1064, [121.0, 1.35, -0.1], [122.3, 0.65, -2.1], 58, 2, 'easeOut'), K(1080, [121.45, 1.2, -0.4], [122.45, 0.75, -2.05], 52, -1), K(1096, [121.55, 1.45, -1.05], [122.35, 1.25, -2.2], 46, -1.5, 'easeOut'),
        K(1113, [121.6, 1.42, -1.1], [122.35, 1.25, -2.2], 44, 1.5)],
  // week three: asleep at 9:15 (clock macro), hands spin to 5:40, ring!
  s17: [K(1136, [121.4, 0.95, -1.85], [122.2, 0.6, -3.25], 50, 1.5, 'easeOut'), K(1162, [121.45, 1.05, -1.95], [122.2, 0.8, -3.25], 56, -1.5, 'easeOut'), K(1198, [121.55, 1.0, -2.1], [122.2, 0.8, -3.25], 52, 1.5),
        K(1222, [121.25, 1.2, -1.65], [122.0, 0.72, -3.25], 54, -2, 'easeOut'), K(1236, [121.2, 1.22, -1.6], [122.0, 0.75, -3.25], 56, 1.5)],
  // ---- office: homework? the stack lands; for a boss (low on the boss); the gold star goes to the boss's own chart
  s18: [K(1237, [239.15, 1.35, -1.45], [238.85, 0.98, -2.85], 48, -1.5), K(1256, [239.35, 1.3, -1.55], [238.9, 1.02, -2.85], 46, 1.5, 'easeOut'), K(1280, [239.1, 1.25, -1.7], [238.9, 1.05, -2.9], 44, -1),
        K(1300, [238.3, 1.25, -0.9], [239.5, 1.4, -2.45], 50, -2, 'easeOut'), K(1328, [239.7, 1.65, -1.3], [240.7, 1.65, -3.7], 48, 1.5, 'easeOut'), K(1358, [239.05, 1.45, -1.5], [238.85, 1.05, -2.9], 46, -1.5, 'easeOut')],
  // wait... no bedtime (clock), no rules (rules poster), nobody telling him what to do (boss behind him), less free (blinds like bars)
  s19: [K(1376, [239.0, 1.3, -1.8], [238.85, 1.05, -2.95], 44, 1.5, 'easeOut'), K(1396, [239.45, 1.7, -2.45], [239.9, 2.15, -3.97], 44, -1.5, 'easeOut'), K(1422, [240.2, 1.5, -2.2], [240.7, 1.45, -3.38], 44, 1.5, 'easeOut'),
        K(1452, [239.95, 1.4, -1.3], [239.15, 1.2, -2.7], 50, -1.5, 'easeOut'), K(1480, [239.75, 1.38, -1.45], [239.0, 1.15, -2.75], 48, 1.5), K(1506, [238.0, 1.25, -1.85], [238.85, 1.05, -2.95], 46, -1.5, 'easeOut'),
        K(1542, [238.35, 1.2, -2.2], [238.85, 1.1, -2.95], 42, 1.5, 'easeIn')],
  // ---- concept stage: kids are broke (empty piggy), rich in time (giant hourglass), twelve-week summers, nobody's rent
  s20: [K(1543, [359.1, 1.95, 0.3], [358.4, 1.55, -2.6], 52, 1.5), K(1572, [358.95, 1.75, -0.95], [358.25, 1.5, -2.6], 46, -1.5, 'easeOut'), K(1612, [357.35, 1.85, -0.85], [357.6, 1.65, -2.6], 46, 1.5, 'easeOut'),
        K(1652, [358.6, 2.0, 0.6], [358.0, 2.3, -3.6], 54, -1.5, 'easeOut'), K(1690, [359.3, 1.65, -0.55], [358.3, 1.45, -2.6], 48, 1.5, 'easeOut'), K(1714, [359.6, 1.85, 0.05], [359.0, 1.45, -2.6], 52, -1.5)],
  // grown-ups get the money (coins rain, the scale tips) ... and lose the time (his hourglass drains)
  s21: [K(1732, [361.0, 2.25, 0.4], [361.7, 1.25, -2.6], 52, 1.5, 'easeOut'), K(1762, [361.55, 1.6, -0.75], [362.0, 1.3, -2.6], 50, -1.5, 'easeOut'), K(1780, [361.35, 1.65, -0.55], [361.6, 1.3, -2.6], 52, 0.5, 'easeOut'), K(1798, [361.0, 1.7, -0.3], [361.5, 1.35, -2.6], 54, 1.5, 'easeOut')],
  // freedom: the kid under the stars, carefree ... the grown-up under a cloud of bills
  s22: [K(1818, [358.6, 1.75, 0.15], [358.2, 1.75, -2.6], 48, -1.5, 'easeOut'), K(1846, [358.05, 1.55, -0.85], [358.2, 1.6, -2.6], 44, 1.5), K(1863, [360.0, 3.2, 2.8], [360.0, 1.5, -2.6], 64, -1, 'easeOut'), K(1880, [361.45, 1.85, -0.5], [361.8, 1.15, -2.6], 48, -1.5, 'easeOut'),
        K(1917, [361.9, 1.8, -0.4], [361.8, 1.2, -2.6], 46, 1.5)],
  // the vacation he wants to hurry up (beach chair, watch) ... then back to work!
  s23: [K(1936, [362.95, 1.3, 0.6], [363.6, 0.85, -1.2], 48, 1.5, 'easeOut'), K(1966, [363.25, 1.0, -0.2], [363.6, 0.75, -1.2], 44, -1.5), K(2005, [362.55, 1.5, 0.95], [363.6, 1.1, -1.2], 52, 1.5, 'easeOut'),
        K(2032, [362.35, 1.5, 1.15], [363.6, 1.1, -1.2], 54, -1.5)],
  // ---- office: now thirty-four, he stands at the window
  s24: [K(2033, [239.1, 1.55, 0.45], [237.1, 1.25, -1.25], 50, -1.5), K(2068, [238.55, 1.45, 0.2], [237.15, 1.25, -1.25], 50, 1.5, 'easeOut'), K(2104, [238.15, 1.5, 0.25], [236.95, 1.3, -1.3], 48, -1.5, 'easeOut'),
        K(2122, [237.35, 1.58, -0.55], [236.2, 1.3, -1.5], 42, 1.5, 'easeIn')],
  // ---- street: from his window down to the kid kicking a ball against a wall, then tilt back up
  s25: [K(2123, [481.0, 6.35, 2.75], [480.3, 0.6, -2.3], 50, -1.5), K(2164, [481.4, 3.0, 0.6], [480.3, 0.6, -2.4], 50, 1.5, 'easeOut'), K(2198, [481.25, 1.0, -0.65], [480.35, 0.75, -2.55], 48, -1.5, 'easeOut'),
        K(2230, [479.45, 1.2, -0.7], [480.3, 0.85, -2.4], 50, 1.5, 'easeOut'), K(2251, [479.9, 2.4, 0.3], [480.8, 4.0, 3.6], 52, -1.5, 'easeIn')],
  // he'd give his whole paycheck for one more Saturday like that
  s26: [K(2276, [481.0, 5.95, 1.55], [481.0, 6.2, 3.8], 48, 1.5, 'easeOut'), K(2318, [481.05, 6.05, 2.15], [481.0, 6.25, 3.8], 44, -1.5), K(2340, [480.75, 6.1, 2.3], [481.0, 6.22, 3.8], 42, 1.5, 'easeOut'),
        K(2355, [480.8, 6.12, 2.4], [481.0, 6.22, 3.8], 40, -1, 'easeIn')],
  // ---- somewhere, an eight-year-old crosses off another day
  s27: [K(2356, [0.2, 1.35, -1.2], [0.6, 1.0, -3.5], 54, 1.5), K(2392, [0.75, 1.2, -2.0], [0.6, 1.05, -3.7], 50, -1.5, 'easeOut'), K(2420, [0.45, 1.17, -2.9], [0.28, 1.13, -3.97], 42, 1.5, 'easeOut'),
        K(2445, [0.36, 1.16, -3.05], CALB, 40, -1)],
};
const hand = (f, a = 0.03) => [a * Math.sin(f * 0.13) + a * 0.5 * Math.sin(f * 0.31), a * 0.7 * Math.sin(f * 0.17 + 1), a * 0.5 * Math.sin(f * 0.11 + 2)];
const add3 = (a, b) => a.map((v, i) => v + b[i]);
function keysFor(sid) {
  const S = byId(sid), i = SHOTS.indexOf(S), prev = SHOTS[i - 1];
  let keys = CAM[sid];
  if (prev && SAME(prev.set, S.set) && keys[0].f > S.a) { const pk = keysFor(prev.id), last = pk[pk.length - 1]; keys = [{ ...last, f: S.a }, ...keys]; }
  return keys;
}
const KICKS = [{ f: 22, a: 0.014 }, { f: 263, a: 0.012 }, { f: 922, a: 0.016 }, { f: 1059, a: 0.01 }, { f: 1207, a: 0.018 }, { f: 1240, a: 0.02 }, { f: 1722, a: 0.012 }, { f: 2401, a: 0.016 }];
const MACRO = new Set(['s02', 's17']);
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
const walkTo = (f, f0, f1, a, b, lift = 0.05) => { const t = M.smooth(ramp(f, f0, f1)); return [lerp(a[0], b[0], t), lerp(a[1], b[1], t) + Math.abs(Math.sin(t * Math.PI * 6)) * lift * (t > 0 && t < 1 ? 1 : 0), lerp(a[2], b[2], t)]; };
const kidS = 0.62, SEAT = 0.46;
// bedroom marks
const B_CAL = [0.12, 0, -3.35], B_LIST = [1.1, 0, -3.3], B_BED = [-1.65, 0.45, -3.3], B_MOM = [2.7, 0, -0.85], B_PA = [2.35, 0, -0.35];
// concept stage pans (scale tips toward the grown-up's money)
const panY = (side, tip) => 0.95 + side * 0.38 * tip;

export const actorsAt = (f, T, sid = shotAt(f).id) => {
  const out = [], n = +sid.slice(1), L = (seed) => life(f, seed), fx = fxAt(f, sid);
  const add = (who, opts, pos, s, flip) => out.push(P_(T, who, opts, pos, s ?? (CAST[who].kid ? kidS : 0.65), flip));
  const P = (who, seed, opts, pos, s, flip, still = false) => { const l = still ? { bob: 0, headTilt: 0, blink: 0 } : L(seed); add(who, { blink: l.blink, headTilt: l.headTilt, ...opts }, [pos[0], pos[1] + l.bob, pos[2]], s, flip); };
  const scrub = (sp = 1.6) => wave(f, 'holdUp', 'point', sp);
  switch (sid) {
    // ---------------- bedroom ----------------
    case 's01': P('milo', 1, { expr: f < 22 ? 'grin' : 'beam', R: f < 22 ? wave(f, 'holdUp', 'point', 0.9) : f < 40 ? 'point' : 'thumb', L: f > 40 ? 'hip' : 'hang', look: -0.6, talk: 0 }, [B_CAL[0], hop(f, 0, f > 30 && f < 70 ? 0.05 : 0, 0.5), B_CAL[2]]); break;
    case 's02': P('milo', 1, { expr: f < 160 ? 'smile' : 'laugh', R: f < 160 ? 'point' : 'up', L: f < 160 ? 'hip' : 'up', look: f < 160 ? -0.6 : 0.2 }, ((p) => [p[0], p[1] + (f >= 172 ? hop(f, 0, 0.12, 0.5) : 0), p[2]])(walkTo(f, 160, 172, [-0.45, 0, -3.35], B_CAL, 0.06))); break;
    case 's03': P('milo', 1, { expr: 'grin', R: wave(f, 'holdUp', 'point', 2.1), propR: 'marker', L: 'hip', look: -0.7 }, B_CAL); break;
    case 's04': {
      P('milo', 1, { expr: f < 300 ? 'shock' : 'think', R: 'holdUp', propR: 'marker', L: f < 300 ? 'mouth' : 'chin', look: 0.6 }, B_CAL);
      if (f >= 268) P('miloG', 2, { expr: f < 313 ? 'nervous' : 'bored', R: scrub(f < 313 ? 1.7 : 0.9), propR: 'eraser', L: f < 313 ? 'hang' : 'chin', look: -0.7, talk: talkAt(f, false) }, [0.78, 0, -3.3], 0.65, true);
      break;
    }
    case 's05': {
      if (f < 368) P('miloG', 2, { expr: 'bored', R: 'holdUp', propR: 'eraser', look: -0.7 }, [0.78, 0, -3.3], 0.65, true);
      const p = walkTo(f, 365, 385, B_CAL, B_LIST);
      P('milo', 1, { expr: f < 386 ? 'smile' : 'smugsmile', R: f < 386 ? 'hang' : 'point', L: 'hip', look: 0.6 }, p);
      break;
    }
    case 's06': P('milo', 1, { expr: f < 440 ? 'beam' : 'laugh', R: 'holdUp', propR: 'icecream', L: f < 440 ? 'point' : 'hip', look: -0.3, talk: talkAt(f, f > 440) }, B_LIST); break;
    case 's07': P('milo', 1, { expr: f < 478 ? 'smugsmile' : 'laugh', R: f < 478 ? 'holdUp' : 'up', propR: f < 478 ? 'sheet' : null, L: f < 478 ? 'hang' : 'up', look: 0.2 }, [B_LIST[0], f >= 478 ? hop(f, 0, 0.08, 0.5) : 0, B_LIST[2]]); break;
    case 's08': {
      const p = walkTo(f, 520, 534, B_LIST, B_BED, 0.12);
      P('milo', 1, { expr: 'laugh', R: 'up', L: 'up', look: 0.3 }, [p[0], p[1] + (f > 534 ? hop(f, 0, 0.22, 0.32) : 0), p[2]]);
      break;
    }
    case 's09': {
      P('milo', 1, { expr: f < 600 ? 'laugh' : 'think', R: f < 600 ? 'up' : 'hip', L: f < 600 ? 'up' : 'hang', look: 0.8 }, [B_BED[0], B_BED[1] + (f < 600 ? hop(f, 0, 0.18 * (1 - ramp(f, 580, 600)), 0.32) : 0), B_BED[2]]);
      P('mom', 3, { expr: f < 600 ? 'laugh' : 'smile', R: f < 600 ? 'mouth' : 'point', L: 'hip', look: -0.7, talk: talkAt(f, f > 600 && f < 638) }, [B_MOM[0], f < 600 ? hop(f, 1, 0.03, 0.55) : 0, B_MOM[2]], 0.65, true);
      break;
    }
    case 's10': {
      P('milo', 1, { expr: 'think', R: 'hip', L: 'hang', look: 0.8 }, B_BED);
      P('mom', 3, { expr: 'smile', R: 'hold', L: 'hip', look: -0.4 }, B_MOM, 0.65, true);
      const pa = walkTo(f, 648, 674, [3.2, 0, -0.1], B_PA), knee = f >= 704 && f < 724;
      P('grandpa', 4, { expr: knee ? 'shock' : f < 721 ? 'smugsmile' : 'laugh', R: knee ? 'hip' : f >= 721 ? 'point' : 'chin', L: knee ? 'hip' : 'thumb', look: -0.7, talk: talkAt(f, f > 678 && f < 750 && !knee) }, [pa[0], pa[1] - (knee ? 0.06 : 0), pa[2]], 0.65, true);
      break;
    }
    case 's11': {
      P('milo', 1, { expr: f < 811 ? 'stern' : 'smugsmile', R: 'cross', L: 'cross', look: 0.5 }, B_BED);
      P('mom', 3, { expr: 'smile', R: 'hold', L: 'hip', look: -0.4 }, B_MOM, 0.65, true);
      P('grandpa', 4, { expr: 'smile', R: 'chin', L: 'hang', look: -0.6 }, B_PA, 0.65, true);
      break;
    }
    // ---------------- apartment ----------------
    case 's12': P('miloT', 5, { expr: f < 866 ? 'grin' : 'shock', R: f < 866 ? 'holdUp' : 'up', L: f < 866 ? 'hang' : 'mouth', look: -0.6 }, [120.5, 0, -3.3]); break;
    case 's13': P('miloT', 5, { expr: 'laugh', R: 'up', L: 'up', look: 0.2, talk: talkAt(f, f > 920 && f < 940) }, [120.5, hop(f, 0, 0.3, 0.3), -3.3]); break;
    case 's14': P('miloT', 5, { pose: 'sit', expr: f < 985 ? 'beam' : 'laugh', R: wave(f, 'hold', 'mouth', 0.5), propR: 'tub', L: f > 985 ? 'thumb' : 'hang', look: 0.3 }, [119.2, SEAT, -3.2]); break;
    case 's15': P('miloT', 5, { pose: 'sit', expr: f < 1030 ? 'smile' : 'bored', R: wave(f, 'hold', 'mouth', 0.25), propR: 'tub', L: 'hang', look: 0.3 }, [119.2, SEAT, -3.2]); break;
    case 's16': if (f < 1080) P('miloT', 5, { expr: 'smile', R: 'hang', L: 'hang', look: 0.6 }, walkTo(f, 1048, 1078, [121.95, 0, -2.75], [122.35, 0, -2.2], 0.06)); else P('miloT', 5, { expr: 'shock', R: 'holdUp', propR: 'bill', L: 'mouth', look: 0.4 }, [122.35, 0, -2.2]); break;
    case 's17': {
      const up = f >= 1207;
      P('miloT', 5, { pose: up ? 'stand' : 'sit', expr: up ? 'shock' : 'sleepy', R: up ? 'up' : 'hang', L: up ? 'up' : 'hang', look: up ? -0.6 : 0 }, up ? [122.3, hop(f, 0, 0.2, 0.5) * (1 - ramp(f, 1222, 1236)), -3.15] : [122.3, 0.32, -3.15]);
      break;
    }
    // ---------------- office ----------------
    case 's18': {
      const typ = fx.typing, star = f >= 1309;
      P('miloG', 6, { pose: 'sit', expr: f < 1258 ? 'shock' : star ? (f < 1340 ? 'beam' : 'bored') : 'nervous', R: typ ? wave(f, 'hold', 'holdUp', 2.2) : star && f < 1340 ? 'up' : 'hold', L: typ ? wave(f + 5, 'hold', 'holdUp', 2.4) : 'hang', look: star ? 0.6 : 0.2 }, [238.85, SEAT, -2.95]);
      P('boss', 7, { expr: f < 1300 ? 'stern' : star ? 'smugsmile' : 'angry', R: f < 1300 ? 'point' : star ? 'holdUp' : 'point', propR: star && f < 1325 ? 'goldstar' : null, L: 'hip', look: -0.7, talk: talkAt(f, f > 1284 && f < 1308) }, [239.6, 0, -2.45], 0.68, true);
      P('cw1', 8, { pose: 'sit', expr: 'bored', R: wave(f, 'hold', 'holdUp', 1.8), L: 'hold', look: -0.3 }, [241.35, SEAT, -3.0]);
      P('cw2', 9, { expr: 'sleepy', R: 'holdUp', propR: 'coffee', L: 'hip', look: -0.5 }, [242.35, 0, -1.7], 0.65, true);
      break;
    }
    case 's19': {
      const bars = f >= 1483;
      P('miloG', 6, { pose: 'sit', expr: f < 1378 ? 'think' : bars ? (f < 1520 ? 'bored' : 'sleepy') : f >= 1435 ? 'nervous' : 'think', R: bars ? 'chin' : 'hold', L: 'hang', look: f < 1435 ? 0.4 : 0.7 }, [238.85, SEAT, -2.95]);
      if (f >= 1430) P('boss', 7, { expr: 'angry', R: 'point', L: 'hip', look: -0.6, talk: talkAt(f, f > 1435 && f < 1482) }, [239.3, 0, -3.35], 0.68, true);
      else P('boss', 7, { expr: 'smugsmile', R: 'hold', propR: 'coffee', L: 'hip', look: 0.4 }, [241.9, 0, -3.3], 0.68);
      P('cw1', 8, { pose: 'sit', expr: 'bored', R: wave(f, 'hold', 'holdUp', 1.8), L: 'hold', look: -0.3 }, [241.35, SEAT, -3.0]);
      P('cw2', 9, { expr: 'sleepy', R: 'holdUp', propR: 'coffee', L: 'hip', look: -0.5 }, [242.35, 0, -1.7], 0.65, true);
      break;
    }
    case 's24': {
      P('miloG', 6, { expr: f < 2080 ? 'bored' : 'sleepy', R: f < 2090 ? 'hang' : 'chin', L: 'hang', look: -0.9 }, [237.1, 0, -1.25], 0.65, true);
      P('cw1', 8, { pose: 'sit', expr: 'bored', R: wave(f, 'hold', 'holdUp', 1.8), L: 'hold', look: -0.3 }, [241.35, SEAT, -3.0]);
      break;
    }
    // ---------------- concept stage ----------------
    case 's20': case 's21': case 's22': case 's23': {
      const tip = fx.tip, yl = panY(1, tip), yr = panY(-1, tip);
      const kidE = n === 20 ? (f < 1587 ? 'nervous' : f < 1668 ? 'beam' : 'smugsmile') : n === 21 ? 'smile' : 'beam';
      const kidR = n === 20 ? (f < 1587 ? 'hip' : f < 1631 ? 'point' : f < 1668 ? 'up' : 'hip') : n === 22 ? 'up' : 'hang';
      P('milo', 1, { pose: n >= 22 ? 'sit' : 'stand', expr: kidE, R: kidR, L: n === 20 && f < 1587 ? 'hip' : n >= 22 ? 'hang' : 'hip', look: n === 22 ? 0.2 : 0.5 }, [358.2, yl + (n >= 22 ? 0.3 : 0.06), -2.6]);
      if (fx.onpan) {
        const rich = n === 21 && f < 1750, gone = (n === 21 && f >= 1750) || n === 22;
        P('miloG', 2, { expr: rich ? 'beam' : gone ? (n === 22 && f >= 1850 ? 'nervous' : 'shock') : 'bored', R: rich ? 'up' : gone ? 'mouth' : 'holdUp', propR: gone || rich ? null : 'briefcase', L: rich ? 'up' : 'hang', look: -0.5 }, [361.8, yr + 0.06, -2.6], 0.65, true);
      } else {
        const go = f >= 1978;
        if (!go) P('miloG', 2, { pose: 'sit', expr: f < 1950 ? 'bored' : 'nervous', R: 'chin', L: wave(f, 'hang', 'hold', 1.4), look: 0.6 }, [363.55, 0.34, -1.15]);
        else P('miloG', 2, { expr: 'laugh', R: 'holdUp', propR: 'briefcase', L: 'up', look: 0.6, talk: talkAt(f, f < 2015) }, walkTo(f, 1985, 2032, [363.55, 0, -1.0], [364.6, 0, -1.6], 0.1));
      }
      break;
    }
    // ---------------- street ----------------
    case 's25': case 's26': {
      const ph = ((f - 2123) % 34) / 34, kick = ph < 0.18;
      P('kid', 10, { expr: kick ? 'laugh' : 'grin', R: kick ? 'up' : 'hip', L: kick ? 'up' : 'hang', look: -0.3 }, [480.15, kick ? 0.04 : hop(f, 2, 0.03, 0.4), -2.15]);
      P('miloG', 6, { expr: n === 25 ? 'bored' : f < 2300 ? 'smile' : 'sleepy', R: n === 26 ? 'holdUp' : 'hang', propR: n === 26 ? 'paycheck' : null, L: n === 26 && f > 2330 ? 'chin' : 'hang', look: 0.3 }, [481.0, 5.12, 3.95]);
      break;
    }
    case 's27': P('kidPJ', 11, { expr: f < 2401 ? 'grin' : 'smugsmile', R: f < 2401 ? wave(f, 'holdUp', 'point', 0.8) : f < 2416 ? 'point' : 'holdUp', propR: 'marker', L: 'hip', look: -0.6 }, [0.85, 0, -3.35], kidS, true); break;
    default: break;
  }
  return out;
};
