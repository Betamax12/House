exec(open('work/dbg_contact.py').read().split("roots = {}")[0])
def pre(p, excl=()):
    ex = [bpy.data.objects[e] for e in excl]
    return meshes(lambda o: o.name.startswith(p) and not any(under(o, x) for x in ex))
def mind(t, b):
    if not t or not b: return None
    tree = bvh(b); best = 9e9; bp = None
    for v in verts(t):
        r = tree.find_nearest(v)
        if r[0] is not None and (r[0] - v).length < best: best = (r[0] - v).length; bp = r[0]
    return round(best, 3), tuple(round(c, 2) for c in bp) if bp else None
f = bpy.context.scene.frame_current
hatch = meshes(lambda o: under(o, bpy.data.objects['jasR_mach'])); knife = meshes(lambda o: under(o, bpy.data.objects['mmR_mach']))
hg2 = meshes(lambda o: under(o, bpy.data.objects['jasR_hg2']))
mbody = pre('mmR', ('mmR_mach',)); jbody = pre('jasR', ('jasR_mach', 'jasR_hg2'))
hands = [bpy.data.objects['jasR_wrL']]
print('HANDNAMES', [h.name for h in hands][:8])
hl = [o for o in meshes(lambda o: o.name.startswith('jasR')) if any(under(o, h) for h in hands)]
print('CONTACT', f, 'hatchet->M', mind(hatch, mbody), 'knife->J', mind(knife, jbody), 'hg2->M', mind(hg2, mbody), 'handL->M', mind(hl, mbody), 'hst', not hidden(bpy.data.objects['mmR_hst']))
