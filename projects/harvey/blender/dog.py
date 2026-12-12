# Cartoon dog (Ricks look: flat toon colour, thick ink, white dot eyes with black pupils, floppy ears). Y-up, faces +z.
# make_dog(name, col, parent, size, eye='#ffffff') -> dict(root, head, tail, legs) ; pose_dog(d, t, walk=0, wag=1, look=0, jaw=0)
def make_dog(name, col, parent=None, size=1.0, belly=None, collar='#d8342c'):
    M = mat_toon(col, 0.55, 0.2); MB = mat_toon(belly or col, 0.6, 0.1); INK = mat_toon('#16141a', 0.5, 0.2)
    R = grp(name, (0, 0, 0), (0, 0, 0), parent); B_ = grp(name + '_b', (0, 0, 0), (0, 0, 0), R); B_.scale = (size, size, size)
    body = obj(name + 'body', g_sphere(0.26, 20, 14), M, (0, 0.52, 0), parent=B_, ink=0.012, smooth=True); body.scale = (0.95, 0.85, 1.65)
    obj(name + 'chest', g_sphere(0.2, 16, 12), MB, (0, 0.5, 0.26), parent=B_, ink=0.008, smooth=True)
    legs = []
    for sx in (-0.13, 0.13):
        for sz in (-0.27, 0.27):
            lg = grp(name + 'leg', (sx, 0.42, sz), (0, 0, 0), B_)
            obj(name + 'l', g_cyl(0.055, 0.05, 0.4, 10), M, (0, -0.2, 0), parent=lg, ink=0.008)
            obj(name + 'p', g_sphere(0.07, 10, 8), M, (0, -0.4, 0.03), parent=lg, ink=0.008, smooth=True)
            legs.append(lg)
    H = grp(name + '_h', (0, 0.8, 0.42), (0, 0, 0), B_)
    obj(name + 'head', g_sphere(0.2, 18, 14), M, (0, 0, 0), parent=H, ink=0.012, smooth=True)
    sn = obj(name + 'snout', g_sphere(0.12, 14, 10), M, (0, -0.05, 0.17), parent=H, ink=0.01, smooth=True); sn.scale = (1.0, 0.8, 1.15)
    obj(name + 'nose', g_sphere(0.045, 10, 8), INK, (0, -0.01, 0.3), parent=H, ink=0, smooth=True)
    for sx in (-1, 1):
        obj(name + 'eyew', g_sphere(0.055, 12, 10), mat_toon('#ffffff', 0.4, 0.3), (sx * 0.08, 0.06, 0.15), parent=H, ink=0.006, smooth=True)
        obj(name + 'eyep', g_sphere(0.026, 10, 8), INK, (sx * 0.082, 0.06, 0.2), parent=H, ink=0, smooth=True)
        ear = grp(name + 'ear', (sx * 0.15, 0.1, -0.02), (0, 0, sx * 0.35), H)
        e = obj(name + 'earm', g_sphere(0.09, 12, 10), M, (0, -0.1, 0), parent=ear, ink=0.008, smooth=True); e.scale = (0.45, 1.25, 0.9)
    obj(name + 'collar', g_cyl(0.15, 0.15, 0.05, 18), mat_toon(collar, 0.4, 0.3), (0, 0.66, 0.35), (0.9, 0, 0), B_, ink=0.006)
    T = grp(name + '_t', (0, 0.62, -0.4), (0, 0, 0), B_)
    obj(name + 'tail', g_cone(0.05, 0.38, 10), M, (0, 0.06, -0.17), (-2.0, 0, 0), T, ink=0.008)
    return {'root': R, 'head': H, 'tail': T, 'legs': legs, 'body': B_}
def pose_dog(d, t, walk=0.0, wag=1.0, look=0.0, jaw=0.0, sit=0.0):
    d['tail'].rotation_euler = (0.3 * sit, 0.9 * wag * math.sin(t * 14), 0)
    d['head'].rotation_euler = (-0.15 + 0.06 * math.sin(t * 2.1) + 0.3 * sit, look, 0)
    for i, lg in enumerate(d['legs']):
        ph = 0 if i in (0, 3) else math.pi
        lg.rotation_euler = (0.5 * walk * math.sin(t * 9 + ph), 0, 0)
    d['body'].rotation_euler = (-0.45 * sit, 0, 0)
    d['body'].location = (0, 0.03 * walk * abs(math.sin(t * 9)) - 0.12 * sit, 0)
