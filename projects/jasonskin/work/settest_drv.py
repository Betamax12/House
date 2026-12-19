FXS = {}
import json
for k_, g_ in SETS.items(): g_.hide_render = (g_ != SETS['boat']); [setattr(c, 'hide_render', g_ != SETS['boat']) for c in g_.children_recursive]
OXB = 840
def look(sn):
    c_, s_, e_, col_ = SET_LOOK[sn]; bg.inputs[0].default_value = hexc(c_); bg.inputs[1].default_value = s_; sun.data.energy = e_; sun.data.color = col_
    fill.location = (OXB, -9, 4)
JS = make_jason('jason'); blood_jason(JS, 'jason'); SKW = make_skin('skin')
camd.sensor_fit = 'VERTICAL'
VIEWS = [('boat', (0.0, 1.6, -2.6), (0.0, 1.2, 2.5), 60, 0), ('boat', (2.8, 1.5, 2.6), (-2.0, 1.2, -1.0), 60, 0), ('boat', (0.0, 0.6, 0.0), (0.4, 3.0, 0.2), 70, 0),
         ('boat', (3.0, 2.5, 16.0), (0.0, 1.0, 3.0), 50, 0), ('boatdawn', (5.0, 2.0, 10.0), (-2.0, 1.0, -10.0), 55, 0), ('boat', (-2.5, 1.4, 2.0), (-3.6, 1.4, 0.6), 60, 0.3)]
S.render.resolution_x, S.render.resolution_y = 540, 960
for i, (sn, cp, lk, fov, snap) in enumerate(VIEWS):
    look(sn); FXS.clear(); FXS.update({'radio': 1.0, 'door': 0 if i else 100, 'snap': snap if snap else None, 'horn': 0.5 if i == 3 else None})
    if not snap: FXS.pop('snap')
    if i != 3: FXS.pop('horn')
    animate_sets(i, sn)
    pose_jason(JS, (OXB + 0.0, 0, -0.6), 180, 0.5, arms='raise'); set_blood(JS, 0.8)
    pose_jason(SKW, (OXB + 0.0, 0, 1.4), 180, 0.5, arms='hands', hands=[[-0.34, 1.2, 0.5], [0.4, 1.28, 0.52]], hunch=0.7, crouch=0.45); set_skin_face(SKW, 'smile'); set_skin_cuts(SKW, 0)
    cam.location = B((cp[0] + OXB, cp[1], cp[2])); d = B((lk[0] + OXB, lk[1], lk[2])) - cam.location
    cam.rotation_mode = 'QUATERNION'; cam.rotation_quaternion = d.to_track_quat('-Z', 'Y'); camd.angle_y = math.radians(fov)
    S.render.filepath = os.path.join(OUT, f'f{i:04d}.jpg'); bpy.ops.render.render(write_still=True)
print('SETDONE')
