"""blender -b -P blender/render_shot.py -- SHOT OUTDIR SCALE SAMPLES [frames: all | mid | a,b,c]"""
import bpy, sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
argv = sys.argv[sys.argv.index('--') + 1:]
SHOT, OUT, SCALE, SAMPLES = argv[0], argv[1], float(argv[2]), int(argv[3]); WHICH = argv[4] if len(argv) > 4 else 'all'
bpy.ops.wm.read_factory_settings(use_empty=True)
import timeline, shots
info = {s[0]: s for s in timeline.SHOTS}[SHOT]; _, start, L, H = info
shots.SHOT_FUNCS[SHOT](L)
s = bpy.context.scene
s.render.engine = 'BLENDER_EEVEE'; s.eevee.taa_render_samples = SAMPLES
for a, v in (('use_gtao', True), ('use_bloom', True), ('bloom_intensity', 0.04), ('use_soft_shadows', True), ('shadow_cube_size', '1024'), ('shadow_cascade_size', '2048')):
    try: setattr(s.eevee, a, v)
    except Exception: pass
s.view_settings.view_transform = 'AgX'; s.view_settings.look = 'AgX - Punchy'
s.render.resolution_x, s.render.resolution_y = int(1080 * SCALE) // 2 * 2, int(1920 * SCALE) // 2 * 2
s.render.image_settings.file_format = 'JPEG'; s.render.image_settings.quality = 92
d = os.path.join(OUT, SHOT); os.makedirs(d, exist_ok=True)
if WHICH == 'all': frames = range(0, L + H)
elif WHICH == 'mid': frames = [L // 2]
else: frames = [int(x) for x in WHICH.split(',')]
for f in frames:
    p = os.path.join(d, f'f{f:04d}.jpg')
    if os.environ.get('RESUME') and os.path.exists(p): continue
    s.frame_set(f); s.render.filepath = p; bpy.ops.render.render(write_still=True)
