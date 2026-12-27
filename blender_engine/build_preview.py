import bpy, math
from mathutils import Vector
from rig_math import foot_target
bpy.ops.object.select_all(action='SELECT')
bpy.ops.object.delete(use_global=False)
scene=bpy.context.scene
scene.render.engine='BLENDER_EEVEE'
scene.render.resolution_x=960
scene.render.resolution_y=540
scene.render.resolution_percentage=100
scene.render.fps=24
scene.frame_end=96
def mat(name,color):
    m=bpy.data.materials.new(name); m.diffuse_color=(*color,1); return m
skin=mat('Warm skin',(.62,.28,.12))
cloth=mat('Teal',(.02,.38,.32))
gold=mat('Gold',(.85,.52,.12))
floor=mat('Palace floor',(.45,.24,.13))
def ball(name,loc,scale,m):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=24,ring_count=12,location=loc)
    o=bpy.context.object;o.name=name;o.scale=scale;o.data.materials.append(m)
    for p in o.data.polygons:p.use_smooth=True
    return o
arm=bpy.data.armatures.new('Skeleton')
rig=bpy.data.objects.new('Character rig',arm);scene.collection.objects.link(rig)
bpy.context.view_layer.objects.active=rig;rig.select_set(True)
bpy.ops.object.mode_set(mode='EDIT')
def bone(n,h,t,parent=None):
    b=arm.edit_bones.new(n);b.head=h;b.tail=t
    if parent:b.parent=arm.edit_bones[parent]
bone('pelvis',(0,0,1.03),(0,0,1.2))
bone('spine',(0,0,1.2),(0,0,1.58),'pelvis')
bone('head',(0,0,1.58),(0,0,1.92),'spine')
for s,y in [('L',.16),('R',-.16)]:
    bone('thigh.'+s,(0,y,1.03),(.08,y,.56),'pelvis')
    bone('shin.'+s,(.08,y,.56),(0,y,.12),'thigh.'+s)
    bone('foot.'+s,(0,y,.12),(.23,y,.12),'shin.'+s)
    bone('upper_arm.'+s,(0,y*1.9,1.5),(0,y*2.1,1.23),'spine')
    bone('forearm.'+s,(0,y*2.1,1.23),(.04,y*2.1,.98),'upper_arm.'+s)
bpy.ops.object.mode_set(mode='OBJECT')
def attach(n,loc,scale,m,b):
    o=ball(n,loc,scale,m)
    bpy.context.view_layer.update()
    w=o.matrix_world.copy()
    o.parent=rig;o.parent_type='BONE';o.parent_bone=b
    bpy.context.view_layer.update()
    o.matrix_world=w
    bpy.context.view_layer.update()
    return o
attach('Torso',(0,0,1.36),(.19,.29,.29),cloth,'spine')
attach('Head',(0,0,1.79),(.19,.18,.23),skin,'head')
for s,y in [('L',.16),('R',-.16)]:
    for n,loc,scale,m,b in [('thigh',(.04,y,.79),(.12,.12,.27),cloth,'thigh'),('shin',(.04,y,.34),(.09,.09,.25),skin,'shin'),('sandal',(.10,y,.10),(.19,.105,.065),gold,'foot'),('upper arm',(0,y*2,1.37),(.09,.09,.16),cloth,'upper_arm'),('forearm',(.02,y*2.1,1.10),(.075,.075,.15),skin,'forearm')]:
        attach(n+s,loc,scale,m,b+'.'+s)
    target=bpy.data.objects.new('Foot target '+s,None);scene.collection.objects.link(target)
    target.location=(0,y,.12)
    pole=bpy.data.objects.new('Knee pole '+s,None);scene.collection.objects.link(pole)
    pole.location=(2,y,.55)
    ik=rig.pose.bones['shin.'+s].constraints.new('IK');ik.target=target;ik.chain_count=2
    ik.pole_target=pole
    ik.use_stretch=False
    foot=rig.pose.bones['foot.'+s]
    constraint=foot.constraints.new('COPY_ROTATION')
    constraint.target=target
    constraint.target_space='WORLD';constraint.owner_space='WORLD'
    for f in range(1,97):
        t=(f-1)/24
        x,z=foot_target(t,phase=0 if s=='L' else .5)
        pole.location.x=2+.65*t/1.2;pole.keyframe_insert(data_path='location',frame=f)
        target.location=(x,y,.12+z);target.keyframe_insert(data_path='location',frame=f)
        p=rig.pose.bones['upper_arm.'+s];p.rotation_mode='XYZ';p.rotation_euler.x=.30*math.sin(2*math.pi*t/1.2+(0 if s=='L' else math.pi));p.keyframe_insert(data_path='rotation_euler',frame=f)
for f in range(1,97):
    t=(f-1)/24
    rig.location=(.65*t/1.2-.12,.025*math.sin(2*math.pi*t/1.2),-.04+.018*math.cos(4*math.pi*t/1.2));rig.keyframe_insert(data_path='location',frame=f)
bpy.ops.mesh.primitive_plane_add(size=200);bpy.context.object.data.materials.append(floor)
bpy.ops.object.camera_add(location=(4,-7,3))
cam=bpy.context.object;cam.rotation_euler=(Vector((1,0,1))-cam.location).to_track_quat('-Z','Y').to_euler();scene.camera=cam
bpy.ops.object.light_add(type='AREA',location=(0,-3,5));bpy.context.object.data.energy=1000;bpy.context.object.data.shape='DISK';bpy.context.object.data.size=5
scene.world.color=(.3,.3,.3)
scene.frame_set(1)
bpy.ops.wm.save_as_mainfile(filepath='/tmp/engine-v3-preview.blend')
scene.render.image_settings.file_format='FFMPEG'
scene.render.ffmpeg.format='MPEG4'
scene.render.ffmpeg.codec='H264'
scene.render.filepath='/tmp/engine-v3-preview.mp4'
bpy.ops.render.render(animation=True)
