import bpy, mathutils, sys
from mathutils.bvhtree import BVHTree
dg = bpy.context.evaluated_depsgraph_get()
def hidden(ob):
    while ob:
        if ob.hide_render: return True
        ob = ob.parent
    return False
def root(ob):
    while ob.parent: ob = ob.parent
    return ob
def under(ob, g):
    while ob:
        if ob is g: return True
        ob = ob.parent
    return False
def meshes(pred):
    return [o for o in bpy.data.objects if o.type == 'MESH' and not hidden(o) and not o.name.endswith('_ink') and pred(o)]
def verts(obs):
    out = []
    for o in obs:
        e = o.evaluated_get(dg); m = e.to_mesh()
        out += [o.matrix_world @ v.co for v in m.vertices]; e.to_mesh_clear()
    return out
def bvh(obs):
    vs, fs = [], []
    for o in obs:
        e = o.evaluated_get(dg); m = e.to_mesh(); b = len(vs)
        vs += [o.matrix_world @ v.co for v in m.vertices]; fs += [[b + i for i in p.vertices] for p in m.polygons]; e.to_mesh_clear()
    return BVHTree.FromPolygons(vs, fs)
roots = {}
for o in bpy.data.objects:
    r = root(o)
    if not hidden(o): roots[r.name] = r
print('ROOTS', sorted(roots))
G = {n: bpy.data.objects.get(n) for n in sys.argv[sys.argv.index('--') + 1:] if False}
def tool_body(tool_g, body_root, excl):
    t = meshes(lambda o: under(o, tool_g)); b = meshes(lambda o: under(o, body_root) and not any(under(o, x) for x in excl))
    if not t or not b: return None
    tree = bvh(b); best = 9e9
    for v in verts(t):
        r = tree.find_nearest(v)
        if r[0] is not None: best = min(best, (r[0] - v).length)
    return round(best, 3)
f = bpy.context.scene.frame_current
J = bpy.data.objects.get('jasonR_G') or bpy.data.objects.get('jR_G'); M = bpy.data.objects.get('mmR_G')
print('OBJS', [n for n in roots if 'G' in n][:20])
R = bpy.data.objects['ROOT']
print('KIDS', sorted(c.name for c in R.children if not hidden(c))[:60])
print('MACH', [o.name for o in bpy.data.objects if o.name.endswith('_mach') or 'hg2' in o.name or 'hst' in o.name])
