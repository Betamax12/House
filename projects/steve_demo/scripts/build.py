import bpy, math, os
from mathutils import Vector, Euler
D=os.path.dirname(bpy.data.filepath) if False else '/tmp/claude-0/-home-user-House/bd22fcd5-2d40-58bf-b0eb-7b1b260df24d/scratchpad/steve'
s=bpy.context.scene
s.use_nodes=False; s.render.use_compositing=False
s.render.engine='BLENDER_EEVEE'; s.eevee.taa_render_samples=16
s.eevee.use_gtao=True; s.eevee.use_soft_shadows=True; s.eevee.shadow_cube_size='1024'; s.eevee.shadow_cascade_size='2048'
s.render.fps=24; s.frame_start=0; s.frame_end=479
s.render.resolution_x=1920; s.render.resolution_y=1080
s.view_settings.view_transform='Filmic'; s.view_settings.look='Medium High Contrast'
# ---- textures
def img(path):
    i=bpy.data.images.load(path,check_existing=True); return i
def retex(mat,path):
    for n in mat.node_tree.nodes:
        if n.type=='TEX_IMAGE': n.image=img(path); n.interpolation='Closest'
retex(bpy.data.materials['Material.001'],D+'/tex/skin.png')
retex(bpy.data.materials['Material.005'],D+'/tex/grass.png')
retex(bpy.data.materials['Material.007'],D+'/tex/wood.png')
# leaves: rebuild as alpha-clip
m=bpy.data.materials['Material.008']; nt=m.node_tree; nt.nodes.clear()
o=nt.nodes.new('ShaderNodeOutputMaterial'); b=nt.nodes.new('ShaderNodeBsdfPrincipled'); t=nt.nodes.new('ShaderNodeTexImage')
t.image=img(D+'/tex/leaves.png'); t.interpolation='Closest'
nt.links.new(t.outputs['Color'],b.inputs['Base Color']); nt.links.new(t.outputs['Alpha'],b.inputs['Alpha']); nt.links.new(b.outputs[0],o.inputs[0])
b.inputs['Roughness'].default_value=0.8
m.blend_method='CLIP'; m.shadow_method='CLIP'; m.use_backface_culling=False
for mn in ('Material.001','Material.005','Material.007'):
    for n in bpy.data.materials[mn].node_tree.nodes:
        if n.type=='BSDF_PRINCIPLED': n.inputs['Roughness'].default_value=0.85
# ---- set dressing
tr=bpy.data.objects['Cube.008']; lv=bpy.data.objects['Cube.009']
off=Vector((15,10,0))-Vector((118.4,-18.9,3.9))
tr.location+=off; lv.location+=off
gb=bpy.data.objects['Cube.007']; gb.location=Vector((-40.13,28.39,1.89))+Vector((-9+40.2,7-28.4,0))
for i,(x,y,z) in enumerate([(-9,11.2,0),(-13.2,7,0),(-9,7,4.1),(22,-2,0),(26.2,-2,0)]):
    c=gb.copy(); c.location=gb.location+Vector((x+9,y-7,z)); s.collection.objects.link(c)
# ground
bpy.ops.mesh.primitive_plane_add(size=200,location=(0,0,0)); g=bpy.context.active_object; g.name='Ground'
gm=bpy.data.materials.new('GroundMat'); gm.use_nodes=True; nt=gm.node_tree
bs=nt.nodes['Principled BSDF']; bs.inputs['Roughness'].default_value=0.9
tx=nt.nodes.new('ShaderNodeTexImage'); tx.image=img(D+'/tex/grass.png'); tx.interpolation='Closest'
tc=nt.nodes.new('ShaderNodeTexCoord'); mp=nt.nodes.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value=(50,50,1)
nt.links.new(tc.outputs['UV'],mp.inputs[0]); nt.links.new(mp.outputs[0],tx.inputs[0]); nt.links.new(tx.outputs['Color'],bs.inputs['Base Color'])
g.data.materials.append(gm)
# world sky
w=s.world; w.use_nodes=True; bg=w.node_tree.nodes.get('Background')
sky=w.node_tree.nodes.new('ShaderNodeTexSky'); sky.sky_type='HOSEK_WILKIE'; sky.sun_direction=(0.4,-0.5,0.75); sky.turbidity=2.5
w.node_tree.links.new(sky.outputs[0],bg.inputs[0]); bg.inputs[1].default_value=0.9
sun=bpy.data.objects['Sun']; sun.data.energy=4.0; sun.data.angle=math.radians(3); sun.data.color=(1,0.96,0.88)
sun.rotation_euler=Euler((math.radians(50),0,math.radians(35)))
s.eevee.use_bloom=False
# ---- animation
A=bpy.data.objects['Armature']; A.hide_render=True
P=A.pose.bones
for pb in P: pb.rotation_mode='XYZ'
TORSO,HEAD,ARM_L,ARM_R,LEG_L,LEG_R='Bone.001','Bone.002','Bone.003','Bone.010','Bone.006','Bone.008'
BASEZ=A.location.z
def kpose(f,**r):
    for name,rot in r.items():
        pb=P[name]; pb.rotation_euler=rot; pb.keyframe_insert('rotation_euler',frame=f)
def kobj(f,loc=None,rz=None):
    if loc is not None: A.location=(loc[0],loc[1],BASEZ+loc[2]); A.keyframe_insert('location',frame=f)
    if rz is not None: A.rotation_euler=(0,0,rz); A.keyframe_insert('rotation_euler',frame=f)
import json
SW=json.loads(os.environ.get('SIGNS','{}'))
SL=SW.get('leg',1); SA=SW.get('arm',1); SAS=SW.get('armside',1)
Z=(0,0,0)
def stand(f,head=(0,0,0),torso=(0,0,0),al=(0,0,0),ar=(0,0,0),ll=(0,0,0),lr=(0,0,0)):
    kpose(f,**{HEAD:head,TORSO:torso,ARM_L:al,ARM_R:ar,LEG_L:ll,LEG_R:lr})
# idle 0-60: breathing, look around
for f,h,a in [(0,(0,0,0),0.05),(15,(0,0.5,0),0.08),(30,(0.1,0,0),0.05),(45,(0,-0.5,0),0.08),(60,(0,0,0),0.05)]:
    stand(f,head=h,al=(SA*a,0,SAS*0.06),ar=(-SA*a,0,-SAS*0.06))
kobj(0,(0,0,0),0); kobj(60,(0,0,0),0); kobj(72,(0,0,0),math.pi/2)
# walk 72-192 along +x to x=10
cyc=30; amp=0.55
for i in range(0,121,cyc//2):
    f=72+i; ph=1 if (i//(cyc//2))%2==0 else -1
    if i==0 or i==120: ph=0
    stand(f,head=(0,0,0),torso=(0,0,0),al=(SA*amp*ph,0,0),ar=(-SA*amp*ph,0,0),ll=(-SL*amp*ph,0,0),lr=(SL*amp*ph,0,0))
for i in range(0,121,cyc//4):
    f=72+i; x=10*i/120; up=0.12 if (i//(cyc//4))%2==1 else 0.0
    kobj(f,(x,0,up))
kobj(192,(10,0,0),math.pi/2); kobj(204,(10,0,0),0)
# wave 204-264 (right arm sideways up, wiggle)
stand(204)
for k,f in enumerate(range(212,264,8)):
    wig=0.35 if k%2==0 else -0.1
    stand(f,head=(0,0.12*(1 if k%2 else -1),0),ar=(0,0,-SAS*(1.8+wig)),al=(0,0,SAS*0.08))
stand(266)
# jump 266-320: crouch, leap+spin, land
kobj(266,(10,0,0),0)
stand(272,ll=(-SL*0.5,0,0),lr=(-SL*0.5,0,0),al=(SA*0.6,0,0),ar=(SA*0.6,0,0)); kobj(272,(10,0,-0.35))
stand(280,al=(0,0,SAS*2.3),ar=(0,0,-SAS*2.3),ll=(SL*0.2,0,0),lr=(-SL*0.2,0,0)); kobj(280,(10,0,1.5))
kobj(290,(10,0,3.2),math.pi); kobj(300,(10,0,1.5),2*math.pi)
stand(300,al=(0,0,SAS*1.2),ar=(0,0,-SAS*1.2))
stand(306,ll=(-SL*0.4,0,0),lr=(-SL*0.4,0,0)); kobj(306,(10,0,-0.3))
stand(314); kobj(314,(10,0,0),2*math.pi)
# dance 320-420
for k,f in enumerate(range(320,421,10)):
    sgn=1 if k%2==0 else -1
    stand(f,head=(0.15 if k%2 else -0.05,0.25*sgn,0),torso=(0,0.12*sgn,0),
          al=(0,0,SAS*(2.25 if sgn>0 else 0.4)),ar=(0,0,-SAS*(0.4 if sgn>0 else 2.25)),
          ll=(SL*0.15*sgn,0,0),lr=(-SL*0.15*sgn,0,0))
    kobj(f,(10,0,0.15 if k%2 else 0.0),2*math.pi+0.25*sgn)
# finale 420-479: wave both & settle facing camera
kobj(432,(10,0,0),2*math.pi)
stand(432); stand(444,al=(0,0,SAS*2.0),ar=(0,0,-SAS*2.0),head=(-0.1,0,0)); stand(456,al=(0,0,SAS*1.75),ar=(0,0,-SAS*1.75)); stand(468,al=(0,0,SAS*2.0),ar=(0,0,-SAS*2.0)); stand(479,al=(0,0,SAS*2.0),ar=(0,0,-SAS*2.0))
# ---- camera
cam=bpy.data.objects['Camera']; cam.data.lens=35; cam.data.clip_end=1000
tgt=bpy.data.objects.new('CamTarget',None); s.collection.objects.link(tgt)
for c in list(cam.constraints): cam.constraints.remove(c)
cam.rotation_euler=(0,0,0)
tc=cam.constraints.new('TRACK_TO'); tc.target=tgt; tc.track_axis='TRACK_NEGATIVE_Z'; tc.up_axis='UP_Y'
def kc(f,pos,look,lens=None):
    cam.location=pos; cam.keyframe_insert('location',frame=f); tgt.location=look; tgt.keyframe_insert('location',frame=f)
    if lens: cam.data.lens=lens; cam.data.keyframe_insert('lens',frame=f)
kc(0,(-9,-13,4.5),(0,0,3.6),35)
kc(60,(4,-12,5.0),(0,0,3.8),35)
kc(110,(1,-12.5,3.6),(3.5,0,3.3),32)
kc(160,(9,-11,4.2),(8,0,3.4),32)
kc(200,(12.5,-11,4.8),(10,0,3.6),35)
kc(232,(11.8,-10.5,4.6),(10,0,4.3),36)
kc(264,(13,-11,3.4),(10,0,3.8),35)
kc(292,(15,-13,2.2),(10,0,5.0),30)
kc(320,(12,-13,4.0),(10,0,3.8),32)
kc(370,(5,-12,5.0),(10,0,3.8),32)
kc(420,(15,-11,4.0),(10,0,3.6),35)
kc(479,(6,-22,9.0),(11,2,5.0),30)
for ob in (cam,tgt,A):
    ad=ob.animation_data
    if ad and ad.action:
        for fc in ad.action.fcurves:
            for kp in fc.keyframe_points: kp.interpolation='BEZIER'; kp.handle_left_type=kp.handle_right_type='AUTO_CLAMPED'
s.camera=cam
for im in list(bpy.data.images):
    if im.name!='Render Result' and not os.path.exists(bpy.path.abspath(im.filepath)) and im.users==0 or im.name.startswith(('4-46664','9dbd46','Grass.jpg','leafe','skin-.png','wooo')):
        if im.name.startswith(('4-46664','9dbd46')):
            for mt in bpy.data.materials:
                if mt.node_tree:
                    for n in mt.node_tree.nodes:
                        if n.type=='TEX_IMAGE' and n.image==im: n.image=None
        if im.users==0: bpy.data.images.remove(im)
for im in bpy.data.images:
    if im.name!='Render Result' and im.filepath and not im.packed_file and os.path.exists(bpy.path.abspath(im.filepath)): im.pack()
bpy.ops.wm.save_as_mainfile(filepath=D+'/steve_demo.blend')
print("BUILT")
