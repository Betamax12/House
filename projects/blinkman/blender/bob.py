# Under-Bed Bob: round furry purple under-bed monster (Ricks look: flat toon colour, thick ink, big white eyes, flat teeth).
# Y-up, faces +z. make_bob(name, parent, size) -> dict ; pose_bob(b, t, jaw=0, look=0, reach=0, squash=0, blink=0)
def make_bob(name='bob', parent=None, size=1.0):
    M = mat_toon('#7a4fc4', 0.7, 0.1); MD = mat_toon('#5d3a9e', 0.75, 0.05); INK = mat_toon('#16141a', 0.5, 0.2)
    MOUTH = mat_toon('#3a0f22', 0.6, 0.1); TOOTH = mat_toon('#fbf8ee', 0.4, 0.3); WHITE = mat_toon('#ffffff', 0.4, 0.3)
    R = grp(name, (0, 0, 0), (0, 0, 0), parent); B_ = grp(name + '_b', (0, 0, 0), (0, 0, 0), R); B_.scale = (size, size, size)
    body = obj(name + 'body', g_sphere(0.42, 28, 18), M, (0, 0.27, 0), parent=B_, ink=0.014, smooth=True); body.scale = (1.25, 0.66, 1.0)
    # fur tufts round the top and sides
    import random as _r; rr = _r.Random(7)
    for i in range(34):
        a = rr.uniform(0, 2 * math.pi); el = rr.uniform(0.25, 1.2)
        x, y, z = 0.52 * math.cos(a) * math.cos(el * 0.9), 0.27 + 0.28 * math.sin(el), 0.42 * math.sin(a) * math.cos(el * 0.9)
        if z > 0.2 and y < 0.42: continue   # keep the face clear
        n = Vector((x / 1.25, (y - 0.27) / 0.66, z)).normalized()
        q = Vector((0, 1, 0)).rotation_difference(n).to_euler()
        obj(name + 'fur', g_cone(0.05, 0.13, 6), M if i % 3 else MD, (x, y, z), (q.x, q.y, q.z), B_, ink=0.006)
    # eyes on top of the body
    eyes = []
    for sx in (-1, 1):
        E = grp(name + '_e', (sx * 0.17, 0.5, 0.2), (0, 0, 0), B_)
        obj(name + 'eyew', g_sphere(0.11, 16, 12), WHITE, (0, 0, 0), parent=E, ink=0.008, smooth=True)
        p = obj(name + 'eyep', g_sphere(0.045, 12, 8), INK, (0, 0.0, 0.095), parent=E, ink=0, smooth=True)
        lid = obj(name + 'lid', g_sphere(0.116, 16, 12), M, (0, 0, 0), parent=E, ink=0.008, smooth=True); lid.scale = (1, 0.05, 1)
        eyes.append((E, p, lid))
    # antennae with little balls
    ants = []
    for sx in (-1, 1):
        A = grp(name + '_a', (sx * 0.08, 0.55, 0.02), (0, 0, sx * -0.35), B_)
        obj(name + 'ant', g_cyl(0.014, 0.018, 0.22, 8), MD, (0, 0.11, 0), parent=A, ink=0.004)
        obj(name + 'antb', g_sphere(0.04, 10, 8), mat_toon('#f5c518', 0.5, 0.2), (0, 0.23, 0), parent=A, ink=0.005, smooth=True)
        ants.append(A)
    # wide mouth: dark inside, flat top teeth, a jaw that drops with its own teeth
    m = obj(name + 'mouth', g_sphere(0.2, 20, 12), MOUTH, (0, 0.24, 0.34), parent=B_, ink=0.008, smooth=True); m.scale = (1.55, 0.25, 0.45)
    for k in range(-4, 5):
        obj(name + 'tt', g_box(0.05, 0.055, 0.03), TOOTH, (k * 0.058, 0.27, 0.41 - 0.0035 * k * k), parent=B_, ink=0.004)
    J = grp(name + '_j', (0, 0.24, 0.0), (0, 0, 0), B_)
    ch_ = obj(name + 'chin', g_sphere(0.2, 20, 12), M, (0, -0.06, 0.3), parent=J, ink=0.01, smooth=True); ch_.scale = (1.5, 0.32, 0.5)
    for k in range(-3, 4):
        obj(name + 'tb', g_box(0.05, 0.045, 0.03), TOOTH, (k * 0.062, -0.02, 0.385 - 0.0035 * k * k), parent=J, ink=0.004)
    # little arms (long reach when grabbing)
    arms = []
    for sx in (-1, 1):
        Ar = grp(name + '_arm', (sx * 0.48, 0.22, 0.1), (0, 0, sx * -1.1), B_)
        obj(name + 'arm', g_cyl(0.035, 0.04, 0.3, 8), M, (0, -0.15, 0), parent=Ar, ink=0.006)
        h = obj(name + 'hand', g_sphere(0.065, 10, 8), M, (0, -0.32, 0), parent=Ar, ink=0.006, smooth=True); h.scale = (1, 0.8, 1.2)
        arms.append(Ar)
    # the sock hat: a lost striped sock, toe flopped over
    S_ = grp(name + '_sock', (-0.2, 0.43, -0.12), (0.1, 0, 0.35), B_)
    cols = ('#f2efe8', '#d8342c')
    for i in range(5):
        obj(name + 'sk', g_cyl(0.12 - 0.006 * i, 0.125 - 0.006 * i, 0.055, 14), mat_toon(cols[i % 2], 0.6, 0.1), (0, 0.027 + 0.055 * i, 0), parent=S_, ink=0.006)
    obj(name + 'toe', g_sphere(0.1, 12, 10), mat_toon('#d8342c', 0.6, 0.1), (0.09, 0.3, 0), parent=S_, ink=0.006, smooth=True)
    return {'root': R, 'body': B_, 'eyes': eyes, 'ants': ants, 'jaw': J, 'arms': arms, 'sock': S_}

def pose_bob(b, t, jaw=0.0, look=0.0, reach=0.0, squash=0.0, blink=0.0, chew=0.0):
    j = jaw + chew * (0.5 + 0.5 * math.sin(t * 16))
    b['jaw'].location = (0, 0.24 - 0.13 * j, 0)
    b['body'].scale = tuple(v * s for v, s in zip((1, 1, 1), (1 + 0.08 * squash, 1 - 0.15 * squash + 0.02 * math.sin(t * 2.4), 1 + 0.06 * squash)))
    for i, (E, p, lid) in enumerate(b['eyes']):
        p.location = (0.04 * look, 0.0, 0.095)
        lid.scale = (1, max(0.02, blink), 1); lid.location = (0, 0.11 * (1 - blink), 0); lid.hide_render = blink < 0.05
    for i, A in enumerate(b['ants']):
        sx = -1 if i == 0 else 1
        A.rotation_euler = (0.15 * math.sin(t * 3 + i), 0, sx * -0.35 + 0.12 * math.sin(t * 4.2 + i * 1.3))
    for i, Ar in enumerate(b['arms']):
        sx = -1 if i == 0 else 1
        Ar.rotation_euler = (-1.4 * reach, 0, sx * (-1.1 + 0.7 * reach))
        Ar.scale = (1, 1 + 2.2 * reach, 1)
    b['sock'].rotation_euler = (0.1, 0, 0.35 + 0.06 * math.sin(t * 2.0))
