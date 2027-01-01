#!/usr/bin/env python3
"""Build house.html from a Stencyl export.

usage: python3 build.py data.zip graphics.zip [out.html]

Decodes the binary .mbs tables (rooms, actors, animations, collision boxes),
packs only the sprites the game uses, and inlines everything into one file.
The art is NOT stored in this repo: it comes from the two zips you pass in.
"""
import base64, io, json, os, re, struct, sys, zipfile
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))

# sprite ids referenced by game.js in addition to everything placed in the house
EXTRA = """1 3 89 823 268 310 175 220 208 218 246 284 322 415 575 779
142 155 158 292 119 491 189 301 350 335 378 383 341 443
16 99 193 385 222 282 286 324 432 577 99 177 234 200 343 250 339 428 244
65 278 280 252 254 520 495 542 722 724 726 728 234 10 8 171 187""".split()


class Mbs:
    """Just enough of Stencyl's MBS container: big-endian records + string table."""
    def __init__(self, raw):
        self.d, self.p = raw, struct.unpack('>i', raw[12:16])[0]
        self.n = self.i(self.p)
    def i(self, o): return struct.unpack('>i', self.d[o:o + 4])[0]
    def f(self, o): return struct.unpack('>f', self.d[o:o + 4])[0]
    def s(self, k):
        if not 0 < k < self.n: return ''
        o = self.i(self.p + 4 + 4 * k)
        return self.d[o + 4:o + 4 + self.i(o)].decode('utf8', 'replace')


def boxes(m, p):
    """Collision polygons of one animation (all are axis-aligned boxes)."""
    count = m.i(p)
    if not 0 < count < 80: return []
    first = None
    for q in range(p, min(p + count * 60 + 20, len(m.d) - 12)):
        a = m.i(q)
        if p < a < p + 4000 and 3 <= m.i(a) <= 12 and m.i(a + 4) == 0x28:
            first = a if first is None else min(first, a)
    out, a = [], first
    while a and len(out) < count and a + 44 < len(m.d) and m.i(a) == 4 and m.i(a + 4) == 0x28:
        v = [m.f(a + 8 + 4 * k) for k in range(8)]
        x, y = min(v[::2]), min(v[1::2])
        out.append([round(x), round(y), round(max(v[::2]) - x), round(max(v[1::2]) - y)])
        a += 44
    return out


def resources(raw):
    m, types, sprites = Mbs(raw), {}, {}
    for k in range(m.i(0x1c)):
        t, o = m.i(0x24 + 8 * k), m.i(0x28 + 8 * k)
        rid, name = m.i(o + 8), m.s(m.i(o + 12))
        if t == 15:
            types[rid] = dict(name=name, sprite=m.i(o + 61))
        elif t == 16:
            lst, anims = m.i(o + 29), {}
            for j in range(m.i(lst)):
                q = lst + 8 + 50 * j
                dur = m.i(q + 8)
                anims[m.i(q + 16)] = dict(
                    c=m.i(q), r=m.i(q + 4), w=m.i(q + 42) // m.i(q), h=m.i(q + 12) // m.i(q + 4),
                    n=m.i(q + 25), ox=m.i(q + 29), oy=m.i(q + 33), loop=m.d[q + 20],
                    d=[m.i(dur + 8 + 4 * x) for x in range(m.i(dur))], b=boxes(m, m.i(q + 46)))
            sprites[rid] = dict(name=name, def_=m.i(o + 16), a=anims)
    return types, sprites


def scene(raw):
    m, d = Mbs(raw), raw
    for q in range(0x80, len(d) - 60):
        if m.i(q + 4) != 0x1c or not 0 < m.i(q) < 2000: continue
        acts, x = [], q + 8
        for _ in range(m.i(q)):
            if x + 49 > len(d): break
            f = [m.i(x + 9 + 4 * k) for k in range(10)]
            sx, sy = m.f(x + 21), m.f(x + 25)
            if not (0 < f[2] < m.n and 0 < sx < 50 and 0 < sy < 50): break
            a = dict(id=m.i(x + 4), t=f[1], sx=round(sx, 3), sy=round(sy, 3), x=f[5], y=f[6], l=f[7], o=f[8])
            if d[x + 8] and f[9]:
                for k in range(m.i(f[9])):
                    e = f[9] + 8 + 9 * k
                    props, pp = {}, m.i(e + 5)
                    for j in range(m.i(pp)):
                        z = pp + 8 + 16 * j
                        vt = m.i(z + 8)
                        props[m.i(z)] = (m.s(m.i(z + 12)) if vt == 3 else
                                         bool(d[z + 12]) if vt == 0 else None)
                    if m.i(e + 1) == 17:    # Door Script
                        a['door'] = dict(to=int(props.get(1) or -1), dir=props.get(2), toRoom=props.get(3),
                                         room=props.get(8), lock=bool(props.get(5)), key=props.get(6))
                    if m.i(e + 1) == 32:    # Light script
                        a['light'] = dict(dark=int(props.get(5) or -1), on=bool(props.get(6)), room=props.get(8))
            acts.append(a); x += 49
        if len(acts) == m.i(q): return acts
    return []


def font(txt):
    out = {}
    for l in re.findall(r'<char [^>]+>', txt):
        v = {k: int(n) for k, n in re.findall(r'(\w+)="(-?\d+)"', l)}
        out[v['id']] = [v['x'], v['y'], v['width'], v['height'], v['xoffset'], v['yoffset'], v['xadvance']]
    return out


def main():
    data, gfx = zipfile.ZipFile(sys.argv[1]), zipfile.ZipFile(sys.argv[2])
    out = sys.argv[3] if len(sys.argv) > 3 else os.path.join(HERE, 'dist', 'house.html')
    types, sprites = resources(data.read('data/resources.mbs'))
    acts = scene(data.read('data/scene-1.mbs'))
    use = {int(x) for x in EXTRA}
    for a in acts:
        t = types[a.pop('t')]
        a['n'], a['s'] = t['name'], t['sprite']
        use.add(t['sprite'])
    use &= set(sprites)
    img, spr = {}, {}
    def add(key, raw):
        im = Image.open(io.BytesIO(raw)).convert('RGBA')
        b = io.BytesIO(); im.save(b, 'PNG', optimize=True)
        b = min(raw, b.getvalue(), key=len)
        img[key] = 'data:image/png;base64,' + base64.b64encode(b).decode()
        return im
    for s in sorted(use):
        S = sprites[s]
        spr[s] = dict(name=S['name'], def_=S['def_'], a=S['a'])
        for aid, a in S['a'].items():
            im = add(f'{s}-{aid}', gfx.read(f'graphics/1x/sprite-{s}-{aid}.png'))
            k = a['n'] - 1                       # opaque bounds of first and last frame
            def bb(k):
                x, y = k % a['c'] * a['w'], k // a['c'] * a['h']
                return im.crop((x, y, x + a['w'], y + a['h'])).getbbox()
            a['bb'], a['be'] = bb(0), bb(k)
    add('font', gfx.read('graphics/1x/font-68.png'))
    add('joyO', data.read('data/outer-joystick.png')); add('joyI', data.read('data/inner-joystick.png'))
    blob = json.dumps(dict(acts=acts, spr=spr, font=font(gfx.read('graphics/1x/font-68.fnt').decode()), img=img),
                      separators=(',', ':'))
    html = open(os.path.join(HERE, 'index.html')).read()
    html = html.replace('/*DATA*/', 'window.DATA=' + blob + ';').replace('/*GAME*/', open(os.path.join(HERE, 'game.js')).read())
    os.makedirs(os.path.dirname(os.path.abspath(out)), exist_ok=True)
    open(out, 'w').write(html)
    print(f'{out}: {len(html) / 1e6:.2f} MB, {len(acts)} actors, {len(spr)} sprites, {len(img)} images')

if __name__ == '__main__':
    main()
