import bpy, mathutils
sc = bpy.context.scene; dg = bpy.context.evaluated_depsgraph_get()
cam = sc.camera; o0 = cam.matrix_world.translation.copy()
def hidden(ob):
    while ob:
        if ob.hide_render: return True
        ob = ob.parent
    return False
for dx in [x*0.06 for x in range(-6,7)]:
    for dy in [y*0.1 for y in range(-9,10)]:
        d = cam.matrix_world.to_quaternion() @ mathutils.Vector((dx, dy, -1)); d.normalize(); o = o0.copy()
        for _ in range(40):
            hit, loc, n, i, ob, m = sc.ray_cast(dg, o, d)
            if not hit: print('RAY', dx, dy, None); break
            if hidden(ob) or ob.name.endswith('_ink'): o = loc + d * 1e-3; continue
            print('RAY', dx, dy, ob.name, round((loc - o0).length, 2)); break
