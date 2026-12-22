OCC = []
def hide_occluders():
    """Set pieces between the camera and a character's head/chest are hidden for this frame (never the floor, walls or door)."""
    for o_ in OCC: o_.hide_render = False
    OCC.clear()
    if 'shack' not in SETS: return
    setobjs = set(SETS['shack'].children_recursive)
    bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get(); co = cam.matrix_world.translation.copy()
    keep = ('sfloor', 'sseam', 'sfound', 'swf', 'swb', 'swe', 'sww', 'sdoor', 'sceil', 'sroof', 'sgable', 'srug', 'strail', 'sgrass', 'sground', 'sclear', 'spfur', 'spsn', 'spear', 'sptuft', 'smb', 'smg', 'sl', 'sflame', 'sfire', 'ssky', 'smoon', 'spath', 'sstain', 'sbed', 'smatt', 'spillow', 'sblank', 'sporch', 'swfr', 'swg', 'ftslam', 'fthide', 'fpath', 'fleaf', 'fx_')
    tg = []
    for k, D in RIGS.items():
        if D['G'].hide_render or D['G'].location.z < -20 or all(c_.hide_render for c_ in D['G'].children): continue
        for part in ('head', 'chest'): tg.append(D[part].matrix_world.translation.copy())
        for sd in 'LR': tg.append(D['hand'][sd].matrix_world.translation.copy())
    for p_ in tg:
        d_ = p_ - co; L_ = d_.length
        if L_ < 1e-3: continue
        d_.normalize(); org = co.copy(); left = L_ - 0.15
        for _ in range(8):
            hit, loc, nrm, idx, ob, mw = bpy.context.scene.ray_cast(dg, org, d_, distance=max(0.0, left))
            if not hit: break
            src = ob.original if hasattr(ob, 'original') else ob
            if src in setobjs and not src.name.startswith(keep) and not src.hide_render:
                src.hide_render = True; OCC.append(src)
                for c_ in src.children_recursive:
                    if not c_.hide_render: c_.hide_render = True; OCC.append(c_)
            step = (loc - org).length + 1e-3; org = loc + d_ * 1e-3; left -= step
            if left <= 0: break
