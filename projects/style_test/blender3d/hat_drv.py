import json
CAST = json.load(open(os.path.join(C3_TEX, '..', 'cast.json')))['chars']
W.node_tree.nodes['Background'].inputs[0].default_value = hexc('#7fb2ec')
d = bpy.data.lights.new('s', 'SUN'); d.energy = 4; o = bpy.data.objects.new('s', d); S.collection.objects.link(o); o.rotation_euler = (0.8, 0, 0.6)
camd = bpy.data.cameras.new('cam'); cam = bpy.data.objects.new('cam', camd); S.collection.objects.link(cam); S.camera = cam; camd.lens = 50
c = Char3D(dict(CAST['boss'], name='boss'), 'b'); c.place(0, 0, 0, 0); c.pose(card_pose(dict(expr='smirk'), 0, 0))
for i, (loc, rot) in enumerate([((0, -3.0, 1.75), (1.45, 0, 0)), ((2.2, -2.2, 2.3), (1.2, 0, 0.78))]):
    cam.location = loc; cam.rotation_euler = rot; S.render.filepath = os.path.join(OUT, f'hat{i}.jpg'); bpy.ops.render.render(write_still=True)
