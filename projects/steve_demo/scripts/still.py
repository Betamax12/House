import bpy,sys
s=bpy.context.scene; s.render.resolution_percentage=40; s.eevee.taa_render_samples=8
fr=[int(x) for x in sys.argv[sys.argv.index('--')+1].split(',')]
for f in fr:
    s.frame_set(f); s.render.filepath='//st/f%03d.png'%f; bpy.ops.render.render(write_still=True)
