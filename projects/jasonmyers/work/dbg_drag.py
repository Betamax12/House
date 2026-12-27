import bpy
f = bpy.context.scene.frame_current
def W(o): return tuple(round(c, 3) for c in o.matrix_world.translation)
names = ['jasR_wrL', 'jasR_G', 'mmR_G'] + [o.name for o in bpy.data.objects if o.name.startswith('mmR_') and o.name[4:6] in ('bt', 'ft', 'kn', 'sh') and len(o.name) <= 8]
print('DRAG', f, {n: W(bpy.data.objects[n]) for n in names if n in bpy.data.objects})
