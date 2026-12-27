def actors(f, sid):
    out = []
    for a in raw_actors(f):
        a = smooth_jumps(a, f)
        for j in range(f, f - INB, -1):
            pa = next((b for b in raw_actors(j - 1) if b['who'] == a['who']), None) if j >= 1 else None
            ca = next((b for b in raw_actors(j) if b['who'] == a['who']), None)
            if not pa or not ca: break
            if _jump(pa['opts'], ca['opts']):
                a = dict(a); o = dict(a['opts']); po = pa['opts']
                o['arms_prev'] = po.get('arms', 'hands'); o['hands_prev'] = po.get('hands')
                o['arms_u'] = pose_c((f - j + 1) / float(INB + 1)); a['opts'] = o
                break
        out.append(a)
    return out


