"""Posable semi-realistic character (design-sheet look) with pose-to-pose keying.
Character faces -Y in its own space; +X is the character's LEFT (side=+1 -> 'L').
Poses are incremental: c.pose(f, lean=10, head=(5, -20, 0), L=dict(t=(x, y, z)), face='happy') snaps (in T frames,
ease-out-back overshoot) into the new pose and holds. Arm targets are wrist positions in the character's root space."""
import bpy, math
from mathutils import Vector, Matrix, Euler, Quaternion
from lib import *

def _frame_from(z_axis_dir, fold_dir):
    """Rotation whose local -Z = z_axis_dir and local -Y ~ fold_dir."""
    Z = -z_axis_dir.normalized(); Y = -(fold_dir - fold_dir.dot(Z) * Z)
    if Y.length < 1e-5: Y = Vector((0, 1, 0)) - Vector((0, 1, 0)).dot(Z) * Z
    Y.normalize(); X = Y.cross(Z)
    return Matrix((X, Y, Z)).transposed()

class Char:
    def __init__(self, name, P, loc=(0, 0, 0), yaw=0.0, state=None):
        self.name = name; self.P = P = dict(P); self.poses = []; self.moves = []
        h = P['h']; hr = P['hr']; k = self.k = h / 1.5; self.hr = hr
        self.root = root = empty(name, loc); root.rotation_euler = (0, 0, math.radians(yaw))
        base = state or P['face']
        self.fm = face_mat(name, P['skin'], base); skp = self.skp = mat(P['skin'], 0.6, 0.2)
        hz = h - hr * 1.05; nz = hz - hr * 0.95; sz = nz - 0.1 * k; wz = sz - 0.32 * k; shw = P.get('shw', 0.16) * k
        hip = wz - 0.04 * k; self.hipz = hip; self.sz = sz; self.shw = shw; self.wz = wz
        top = mat(P['top']); bot = mat(P['bottom']); arm = mat(P.get('sleeve', P['top']))
        # pelvis -> chest -> neck -> head
        self.pelvis = pel = empty(name + '_pelvis', (0, 0, hip), root)
        self.chest = ch = empty(name + '_chest', (0, 0, wz - hip), pel)
        cz = lambda z: z - wz          # chest-local z
        ob(name + '_torso', 'cyl', (0, 0, cz((sz + wz) / 2 - 0.01)), (shw * 0.92, 0.095 * k, (sz - wz) + 0.1 * k), m=top, parent=ch, sub=2, seg=20)
        ob(name + '_chestb', 'sph', (0, 0, cz(sz - 0.04 * k)), (shw * 1.02, 0.1 * k, 0.09 * k), m=top, parent=ch, sub=2, seg=20)
        self.neck = nk = empty(name + '_neck', (0, 0.01, cz(nz)), ch)
        limb(name + '_neckm', (0, 0, -0.08 * k), (0, 0, 0.05), 0.042 * k, 0.038 * k, skp, nk)
        self.head = hd = empty(name + '_head', (0, 0, 0.02), nk)
        hzl = hz - nz - 0.02
        self.headm = ob(name + '_headm', 'sph', (0, 0, hzl), (hr * 0.84, hr * 0.86, hr), m=self.fm, parent=hd, sub=2, seg=40)
        if P.get('swell') or (state and 'sick' in state) or (state and 'glow' in state):
            ob(name + '_swell', 'sph', (-hr * 0.42, -hr * 0.42, hzl - hr * 0.35), (hr * 0.3, hr * 0.25, hr * 0.3), m=skp, parent=hd, sub=2)
        for sx in (-1, 1): ob(name + '_ear', 'sph', (sx * hr * 0.86, 0.0, hzl - hr * 0.05), (hr * 0.1, hr * 0.06, hr * 0.17), m=skp, parent=hd, sub=1)
        ob(name + '_nose', 'sph', (0, -hr * 0.8, hzl - hr * 0.36), (hr * 0.07, hr * 0.07, hr * 0.11), m=skp, parent=hd, sub=1)
        self._hair(P, hd, hzl, hr, k)
        # skirt / legs
        self.skirt_std = []; self.skirt_sit = []
        if P.get('skirt'):
            s_ = ob(name + '_skirt', 'cone', (0, 0, -hip + (wz / 2 + 0.03)), m=bot, parent=pel, sub=0, seg=40, r1=0.27 * k, r2=0.13 * k); s_.scale = (1, 0.85, wz + 0.02)
            self.skirt_std.append(s_)
            if P.get('apron'):
                a1 = ob(name + '_apron', 'cube', (0, -0.165 * k, -hip + wz * 0.55), (0.24 * k, 0.012, wz * 0.95), (math.radians(-12), 0, 0), m=mat(P['apron'], 0.9), parent=pel, sub=0)
                self.skirt_std.append(a1)
                ob(name + '_bib', 'cube', (0, -0.1 * k, cz(wz + 0.11 * k)), (0.15 * k, 0.012, 0.16 * k), m=mat(P['apron'], 0.9), parent=ch, sub=0)
            # seated version: lap + drape from the knees
            lap = ob(name + '_lap', 'sph', (0, -0.2 * k, 0.0), (0.17 * k, 0.26 * k, 0.09 * k), m=bot, parent=pel, sub=2)
            dr = ob(name + '_drape', 'cone', (0, -0.4 * k, -hip * 0.5 + 0.02), m=bot, parent=pel, sub=0, seg=32, r1=0.2 * k, r2=0.15 * k); dr.scale = (1, 0.7, hip * 0.62 + 0.04)
            self.skirt_sit += [lap, dr]
            if P.get('apron'): self.skirt_sit.append(ob(name + '_aplap', 'cube', (0, -0.3 * k, 0.07 * k), (0.22 * k, 0.3 * k, 0.012), m=mat(P['apron'], 0.9), parent=pel, sub=0))
            for o in self.skirt_sit: o.hide_render = True; o.hide_viewport = True
            for sx in (-1, 1): ob(name + '_boot', 'sph', (sx * 0.06 * k, -0.05 * k, -hip + 0.03), (0.04 * k, 0.08 * k, 0.035 * k), m=mat('#2a1d16', 0.5), parent=pel, sub=1)
            self.legs = {}
        else:
            self.legs = {}
            kz = hip * 0.5 - 0.02; Lt = hip - kz; Ls = kz - 0.07
            for sx, nm in ((1, 'L'), (-1, 'R')):
                hp = empty(name + '_hip' + nm, (sx * 0.072 * k, 0, 0), pel)
                limb(name + '_th' + nm, (0, 0, 0), (0, -0.005, -Lt), 0.06 * k, 0.05 * k, bot, hp)
                kn = empty(name + '_knee' + nm, (0, -0.005, -Lt), hp)
                limb(name + '_sh' + nm, (0, 0, 0), (0, 0, -Ls), 0.045 * k, 0.038 * k, mat(P.get('socks', P['bottom'])), kn)
                ob(name + '_boot' + nm, 'sph', (0, -0.04 * k, -Ls - 0.03), (0.045 * k, 0.09 * k, 0.04 * k), m=mat(P.get('shoes', '#2a1d16'), 0.5), parent=kn, sub=1)
                self.legs[nm] = (hp, kn)
            ob(name + '_hips', 'sph', (0, 0, 0.03), (shw * 0.85, 0.09 * k, 0.09 * k), m=bot, parent=pel, sub=2)
        # arms
        self.Lu = 0.25 * k; self.Lf = 0.25 * k; self.arms = {}
        for sx, nm in ((1, 'L'), (-1, 'R')):
            sh = empty(name + '_sho' + nm, (sx * shw, 0, cz(sz - 0.02 * k)), ch); sh.rotation_mode = 'QUATERNION'
            limb(name + '_ua' + nm, (0, 0, 0), (0, 0, -self.Lu), 0.045 * k, 0.038 * k, arm, sh)
            el = empty(name + '_elb' + nm, (0, 0, -self.Lu), sh); el.rotation_mode = 'QUATERNION'
            limb(name + '_fa' + nm, (0, 0, 0), (0, 0, -self.Lf), 0.037 * k, 0.03 * k, arm, el)
            wr = empty(name + '_wri' + nm, (0, 0, -self.Lf), el); wr.rotation_mode = 'QUATERNION'
            ob(name + '_cuff' + nm, 'sph', (0, 0, 0), (0.032 * k,) * 3, m=arm, parent=wr, sub=1, seg=14)
            fist = P.get('fist') == nm
            hand(name + '_hand' + nm, sx, skp, wr, k * 0.95, fist=fist)
            self.arms[nm] = (sh, el, wr, sx)
        if P.get('shawl'): ob(name + '_shawl', 'sph', (0, 0.0, cz(sz - 0.03 * k)), (shw * 1.25, 0.14 * k, 0.12 * k), m=mat(P['shawl'], 0.95), parent=ch, sub=2)
        if P.get('braces'):
            for sx in (-1, 1): ob(name + '_brace', 'cube', (sx * 0.05 * k, -0.098 * k, cz((sz + wz) / 2)), (0.014 * k, 0.01, sz - wz), m=mat('#3a2a20'), parent=ch, sub=0)
        if P.get('waistcoat'):
            ob(name + '_vest', 'cyl', (0, -0.006, cz((sz + wz) / 2 - 0.02)), (shw * 0.8, 0.093 * k, (sz - wz) * 0.9), m=mat(P['waistcoat'], 0.7), parent=ch, sub=2, seg=20)
            ob(name + '_shirt', 'cube', (0, -0.104 * k, cz(sz - 0.06 * k)), (0.06 * k, 0.01, 0.12 * k), m=mat('#eeeae0'), parent=ch, sub=0)
        if P.get('coat'):
            c_ = ob(name + '_coat', 'cone', (0, 0, cz(wz - 0.12 * k)), m=mat(P['coat'], 0.7), parent=ch, sub=0, seg=32, r1=0.2 * k, r2=0.17 * k); c_.scale = (1, 0.75, 0.3 * k)
        if P.get('vest_hv'):
            ob(name + '_hv', 'cyl', (0, -0.004, cz((sz + wz) / 2)), (shw * 0.95, 0.1 * k, (sz - wz) * 0.85), m=mat('#e8ff3a', 0.6, emit='#c8e020', es=0.3), parent=ch, sub=2, seg=20)
            for z in (0.35, 0.6): ob(name + '_hvs', 'cyl', (0, -0.002, cz(wz + (sz - wz) * z)), (shw * 0.97, 0.103 * k, 0.012 * k), m=mat('#d8d8d8', 0.2, metal=0.6), parent=ch, sub=0, seg=20)
        self.mask = None
        if P.get('respirator'):
            self.mask = ob(name + '_mask', 'sph', (0, -hr * 0.78, hzl - hr * 0.55), (hr * 0.42, hr * 0.3, hr * 0.32), m=mat('#3a3d44', 0.5), parent=hd, sub=2)
            for sx in (-1, 1): ob(name + '_filt', 'cyl', (sx * hr * 0.3, -hr * 0.95, hzl - hr * 0.62), (hr * 0.15, hr * 0.15, hr * 0.12), (math.pi / 2, 0, sx * 0.5), m=mat('#c84a2a', 0.5), parent=hd, sub=1)
        if P.get('specs'):
            for sx in (-1, 1): ob(name + '_spec', 'tor', (sx * hr * 0.33, -hr * 0.86, hzl - hr * 0.02), (hr * 0.17, hr * 0.17, hr * 0.17), (math.pi / 2, 0, 0), m=mat('#c0a060', 0.3, metal=1.0), parent=hd, sub=0, seg=20, r1=0.1)
        self.cur = self._rest()
        self.poses.append((0, dict(self.cur), 1))

    def _hair(self, P, hd, hzl, hr, k):
        name = self.name; hc = mat(P['hair'], 0.55, 0.4); st = P.get('hairstyle', 'boy')
        if st in ('bun', 'girl', 'loose'):
            ob(name + '_hair', 'sph', (0, hr * 0.1, hzl + hr * 0.2), (hr * 0.9, hr * 0.94, hr * 0.92), (math.radians(14), 0, 0), m=hc, parent=hd, sub=2)
            for sx in (-1, 1): ob(name + '_side', 'sph', (sx * hr * 0.6, -hr * 0.25, hzl + hr * 0.5), (hr * 0.36, hr * 0.4, hr * 0.26), (0, sx * 0.6, 0), m=hc, parent=hd, sub=2)
            if st != 'loose': ob(name + '_bun', 'sph', (0, hr * 0.85, hzl + hr * 0.25), (hr * 0.38,) * 3, m=hc, parent=hd, sub=2)
            else: ob(name + '_back', 'sph', (0, hr * 0.45, hzl - hr * 0.45), (hr * 0.8, hr * 0.5, hr * 0.9), m=hc, parent=hd, sub=2)
            if st == 'girl':
                for sx in (-1, 1): ob(name + '_lock', 'sph', (sx * hr * 0.82, -hr * 0.25, hzl - hr * 0.5), (hr * 0.12, hr * 0.12, hr * 0.45), (0, -sx * 0.15, 0), m=hc, parent=hd, sub=2)
                if P.get('scarf'): ob(name + '_scarf', 'sph', (0, hr * 0.3, hzl + hr * 0.45), (hr * 0.94, hr * 0.85, hr * 0.62), (math.radians(30), 0, 0), m=mat(P['scarf'], 0.9), parent=hd, sub=2)
        elif st == 'boy':
            ob(name + '_hair', 'sph', (0, hr * 0.1, hzl + hr * 0.2), (hr * 0.9, hr * 0.94, hr * 0.9), (math.radians(14), 0, 0), m=hc, parent=hd, sub=2)
        elif st == 'grey':
            ob(name + '_hair', 'sph', (0, hr * 0.3, hzl + hr * 0.05), (hr * 0.92, hr * 0.8, hr * 0.75), (math.radians(20), 0, 0), m=hc, parent=hd, sub=2)
        hat = P.get('hat')
        if hat == 'flatcap':
            hm = mat(P['hatc'], 0.9)
            ob(name + '_cap', 'sph', (0, 0.0, hzl + hr * 0.6), (hr * 1.0, hr * 1.05, hr * 0.42), m=hm, parent=hd, sub=2)
            ob(name + '_peak', 'sph', (0, -hr * 0.85, hzl + hr * 0.5), (hr * 0.6, hr * 0.35, hr * 0.08), (0.15, 0, 0), m=hm, parent=hd, sub=2)
        elif hat == 'bowler':
            hm = mat('#1d1a1a', 0.45, 0.2)
            ob(name + '_crown', 'sph', (0, 0, hzl + hr * 0.72), (hr * 0.82, hr * 0.85, hr * 0.62), m=hm, parent=hd, sub=2)
            ob(name + '_brim', 'cyl', (0, 0, hzl + hr * 0.52), (hr * 1.15, hr * 1.2, 0.012), m=hm, parent=hd, sub=1)
            ob(name + '_band', 'cyl', (0, 0, hzl + hr * 0.6), (hr * 0.84, hr * 0.87, 0.03), m=mat('#4a1e1e', 0.6), parent=hd, sub=0)
        elif hat == 'hardhat':
            hm = mat(P.get('hatc', '#f0f0f0'), 0.3)
            ob(name + '_hh', 'sph', (0, 0, hzl + hr * 0.5), (hr * 0.98, hr * 1.02, hr * 0.7), m=hm, parent=hd, sub=2)
            ob(name + '_hhb', 'cyl', (0, -hr * 0.1, hzl + hr * 0.42), (hr * 1.1, hr * 1.2, 0.01), m=hm, parent=hd, sub=1)
        elif hat == 'bonnet':
            hm = mat(P.get('hatc', '#3a3036'), 0.9)
            ob(name + '_bon', 'sph', (0, hr * 0.15, hzl + hr * 0.25), (hr * 1.02, hr * 1.0, hr * 1.0), (math.radians(20), 0, 0), m=hm, parent=hd, sub=2)

    # ---------------- posing ----------------
    def _rest(self):
        k = self.k
        return dict(lean=0.0, twist=0.0, tilt=0.0, head=(0.0, 0.0, 0.0), dz=0.0, sit=0, face=0,
                    L=dict(t=(self.shw + 0.05 * k, -0.03, self.sz - 0.52 * k), palm=None), R=dict(t=(-self.shw - 0.05 * k, -0.03, self.sz - 0.52 * k), palm=None),
                    lgL=(0.0, 0.0), lgR=(0.0, 0.0), knL=0.0, knR=0.0, glow=1.0)
    def pose(self, f, T=5, **kw):
        if 'face' in kw and isinstance(kw['face'], str): kw['face'] = EXPR.index(kw['face'])
        for s in ('L', 'R'):
            if s in kw and kw[s] is not None and 'palm' not in kw[s]: kw[s] = dict(kw[s], palm=None)
        self.cur = dict(self.cur, **kw); self.poses.append((f, dict(self.cur), T))
    def move(self, f0, f1, loc=None, yaw=None, interp='BEZIER'):
        self.moves.append((f0, f1, loc, yaw, interp))
    # chest-space helpers
    def _chest_mat(self, p):
        pm = Matrix.Translation((0, 0, self.hipz + p['dz']))
        cm = Matrix.Translation((0, 0, self.wz - self.hipz)) @ Euler((math.radians(p['lean']), math.radians(p['tilt']), math.radians(p['twist'])), 'XYZ').to_matrix().to_4x4()
        return pm @ cm
    def _arm(self, p, nm):
        sh, el, wr, sx = self.arms[nm]; spec = p[nm]
        C = self._chest_mat(p); S = Vector(sh.location)
        T = C.inverted() @ Vector(spec['t'])            # target in chest space
        d = T - S; D = d.length; Lu, Lf = self.Lu, self.Lf
        D = min(max(D, abs(Lu - Lf) + 1e-3), Lu + Lf - 1e-4)
        dn = d.normalized()
        pole = C.inverted().to_3x3() @ Vector(spec.get('pole', (sx * 0.6, 0.8, -0.2)))   # elbows point out/back
        pp = (pole - pole.dot(dn) * dn); pp = pp.normalized() if pp.length > 1e-5 else Vector((sx, 0, 0))
        a = math.acos(max(-1, min(1, (Lu * Lu + D * D - Lf * Lf) / (2 * Lu * D))))
        E = S + (dn * math.cos(a) + pp * math.sin(a)) * Lu
        R1 = _frame_from(E - S, (T - E))                  # upper arm frame (local -Y = fold side)
        q1 = R1.to_quaternion()
        fore = (R1.inverted() @ (T - E)).normalized()     # forearm in shoulder-local frame
        q2 = Vector((0, 0, -1)).rotation_difference(fore)
        q3 = Quaternion()
        if spec.get('palm') is not None:                  # twist the wrist about the forearm so the palm faces 'palm'
            Rw = (R1 @ q2.to_matrix()); pw = Rw.inverted() @ (C.inverted().to_3x3() @ Vector(spec['palm']))
            cur = Vector((-sx, 0, 0)); pw.z = 0
            if pw.length > 1e-4:
                ang = math.atan2(cur.x * pw.y - cur.y * pw.x, cur.dot(pw)); q3 = Quaternion((0, 0, 1), ang)
        if spec.get('wr'): q3 = q3 @ Euler([math.radians(v) for v in spec['wr']], 'XYZ').to_quaternion()
        return q1, q2, q3
    def bake(self):
        P = sorted(self.poses, key=lambda x: x[0]); prev = None
        for f, p, T in P:
            if prev is not None and T > 1:
                self._key(f, prev, 'BACK'); self._key(f + T, p, 'CONSTANT')
            else: self._key(f, p, 'CONSTANT')
            prev = p
        for f0, f1, loc, yaw, interp in self.moves:
            r = self.root
            for ff in (f0,):
                key(r, 'location', ff, None, interp); key(r, 'rotation_euler', ff, None, interp)
            if loc is not None: r.location = loc
            if yaw is not None: r.rotation_euler = (0, 0, math.radians(yaw))
            key(r, 'location', f1, None, interp); key(r, 'rotation_euler', f1, None, interp)
    def _key(self, f, p, interp):
        ch, hd, pel = self.chest, self.head, self.pelvis
        ch.rotation_euler = (math.radians(p['lean']), math.radians(p['tilt']), math.radians(p['twist'])); key(ch, 'rotation_euler', f, None, interp, easing='EASE_OUT')
        hd.rotation_euler = tuple(math.radians(v) for v in p['head']); key(hd, 'rotation_euler', f, None, interp, easing='EASE_OUT')
        pel.location = (0, 0, self.hipz + p['dz']); key(pel, 'location', f, None, interp, easing='EASE_OUT')
        for nm in ('L', 'R'):
            sh, el, wr, sx = self.arms[nm]; q1, q2, q3 = self._arm(p, nm)
            sh.rotation_quaternion = q1; el.rotation_quaternion = q2; wr.rotation_quaternion = q3
            for o in (sh, el, wr): key(o, 'rotation_quaternion', f, None, interp, easing='EASE_OUT')
        for nm, (hp, kn) in self.legs.items():
            fw, out = p['lg' + nm]; sx = 1 if nm == 'L' else -1
            hp.rotation_euler = (math.radians(-fw), math.radians(-sx * out), 0); kn.rotation_euler = (math.radians(p['kn' + nm]), 0, 0)
            key(hp, 'rotation_euler', f, None, interp, easing='EASE_OUT'); key(kn, 'rotation_euler', f, None, interp, easing='EASE_OUT')
        node_key(self.fm, 'expr', f, float(p['face']))
        if 'glow' in self.fm.node_tree.nodes: node_key(self.fm, 'glow', f, float(p['glow']), 'LINEAR')
        for o in self.skirt_std: o.hide_render = bool(p['sit']); o.keyframe_insert('hide_render', frame=f)
        for o in self.skirt_sit: o.hide_render = not p['sit']; o.keyframe_insert('hide_render', frame=f)
    def blinks(self, f0, f1, every=70, phase=0):
        """Natural blinks (3 frames) on top of the held expression."""
        P = sorted(self.poses, key=lambda x: x[0])
        def face_at(f):
            fc = 0
            for ff, p, T in P:
                if ff <= f: fc = p['face']
            return fc
        f = f0 + 12 + phase
        while f < f1 - 4:
            fc = face_at(f)
            if fc in (0, 1, 2):
                node_key(self.fm, 'expr', f, 5.0); node_key(self.fm, 'expr', f + 3, float(fc))
                # make sure a later pose key still lands after the blink
            f += every + (17 * ((f // 7) % 3) - 17)
    # world-space helpers
    def wpos(self, local):
        r = self.root; M = Matrix.Translation(r.location) @ r.rotation_euler.to_matrix().to_4x4()
        return M @ Vector(local)
    def head_world(self, f=None):
        return self.root.matrix_world @ Vector((0, 0, self.P['h'] - self.hr * 1.05))
