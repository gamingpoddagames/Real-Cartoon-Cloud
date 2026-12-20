import bpy as b, math, random, os, sys, wave, array
from mathutils import Vector
from math import sin,cos,pi
out,audio=sys.argv[sys.argv.index('--')+1:]
b.ops.wm.read_factory_settings(use_empty=True)
s=b.context.scene;s.render.engine='CYCLES';s.cycles.samples=12;s.cycles.use_denoising=True
s.render.resolution_x=768;s.render.resolution_y=432;s.render.resolution_percentage=100;s.render.fps=24
s.world=b.data.worlds.new('Overcast sky');s.world.use_nodes=True;s.world.node_tree.nodes['Background'].inputs[0].default_value=(.43,.57,.72,1)
r=random.Random(42)
def mat(n,c,rough=.6):
 m=b.data.materials.new(n);m.diffuse_color=(*c,1);m.use_nodes=True;p=m.node_tree.nodes.get('Principled BSDF');p.inputs['Base Color'].default_value=(*c,1);p.inputs['Roughness'].default_value=rough;return m
soil=mat('Wet earth',(.09,.055,.025)); bark=mat('Bark',(.12,.065,.027)); green=[mat('Leaf'+str(i),(.035+i*.025,.14+i*.055,.025)) for i in range(4)]
fur=mat('Russet fur',(.44,.16,.045)); cream=mat('Cream',(.85,.65,.38)); dark=mat('Eyes',(.008,.005,.003),.15); blue=mat('Kingfisher blue',(.025,.24,.45)); gold=mat('Beak',(.85,.38,.04));water=mat('Creek',(.045,.19,.16),.13)
def ball(n,p,scale,m,parent=None):
 b.ops.mesh.primitive_uv_sphere_add(segments=20,ring_count=12);o=b.context.object;o.name=n;o.parent=parent;o.location=p;o.scale=scale;o.data.materials.append(m)
 for f in o.data.polygons:f.use_smooth=True
 return o
def pivot(n,p,parent=None):
 o=b.data.objects.new(n,None);s.collection.objects.link(o);o.parent=parent;o.location=p;return o
def rod(a,z,rad,m):
 d=Vector(z)-Vector(a);b.ops.mesh.primitive_cone_add(vertices=12,radius1=rad,radius2=rad*.65,depth=d.length,location=(Vector(a)+Vector(z))/2);o=b.context.object;o.rotation_euler=d.to_track_quat('Z','Y').to_euler();o.data.materials.append(m);return o
ball('Forest floor',(0,2,-.5),(12,12,.55),soil)
ball('Creek',(2,0,.025),(1.3,10,.045),water)
for i in range(45):
 x,y=r.uniform(-9,9),r.uniform(3,12);h=r.uniform(4,8);rod((x,y,0),(x+.4,y,h),r.uniform(.13,.35),bark)
 for j in range(3):ball('Canopy',(x+r.uniform(-1,1),y+r.uniform(-1,1),h-r.random()),(1.4,1.1,.7),r.choice(green))
for i in range(170):
 x,y=r.uniform(-6,6),r.uniform(-3,8)
 if abs(x-2)<1.4:continue
 ball('Moss',(x,y,.05),(r.uniform(.1,.35),.22,.1),r.choice(green))
for i in range(20):
 x,y=r.uniform(-5,5),r.uniform(-2,5)
 if abs(x-2)<1.4:continue
 for j in range(5):
  a=j*2*pi/5; o=ball('Fern',(x+.22*cos(a),y+.22*sin(a),.23),(.32,.07,.035),green[2]);o.rotation_euler=(0,-.5,a)
q=pivot('Squirrel',(-1.7,0,0));ball('Body',(0,0,.48),(.25,.38,.43),fur,q);ball('Chest',(0,-.23,.5),(.19,.16,.31),cream,q)
h=pivot('Head',(0,-.16,.93),q);ball('Head',(0,0,0),(.28,.26,.26),fur,h)
for d in [-1,1]:
 ball('Ear',(d*.18,.01,.24),(.075,.055,.15),fur,h);ball('Eye',(d*.16,-.21,.04),(.055,.035,.065),dark,h)
ball('Muzzle',(0,-.23,-.09),(.15,.1,.1),cream,h);ball('Nose',(0,-.32,-.055),(.05,.035,.035),dark,h)
mouth=ball('Mouth',(0,-.31,-.14),(.065,.025,.025),dark,h)
tail=pivot('Tail',(0,.27,.3),q)
for i in range(9):
 t=i/8;ball('Tail fur',(0,.15+.62*sin(t*2.4),.12+t*.83),(.16+.13*sin(t*pi),.19,.19),fur,tail)
legs=[]
for d in [-1,1]:
 for y in [-.22,.23]:
  p=pivot('Leg',(d*.15,y,.31),q);ball('Leg',(0,0,-.12),(.09,.09,.18),fur,p);ball('Paw',(0,-.06,-.25),(.1,.14,.06),cream,p);legs.append(p)
bird=pivot('Bird',(.65,.2,.12));ball('Body',(0,0,.23),(.19,.24,.23),blue,bird);ball('Head',(0,-.13,.46),(.15,.15,.15),blue,bird);ball('Breast',(0,-.17,.23),(.14,.1,.17),cream,bird)
for d in [-1,1]:ball('Eye',(d*.1,-.24,.48),(.03,.025,.035),dark,bird)
beak=ball('Beak',(0,-.31,.43),(.045,.12,.035),gold,bird)
for d in [-1,1]:ball('Wing',(d*.17,0,.25),(.065,.22,.12),blue,bird)
for d in [-1,1]:ball('Foot',(d*.08,-.02,.015),(.045,.1,.025),gold,bird)
drops=[]
for i in range(55):drops.append((ball('Rain',(0,0,0),(.009,.009,.075),water),r.uniform(-4,4),r.uniform(-2,5),r.uniform(0,4)))
def aim(o,p):o.rotation_euler=(Vector(p)-o.location).to_track_quat('-Z','Y').to_euler()
b.ops.object.light_add(type='AREA',location=(-3,-3,6));o=b.context.object;o.data.energy=1200;o.data.shape='DISK';o.data.size=5;aim(o,(0,0,0))
b.ops.object.camera_add(location=(0,-6,2));cam=b.context.object;s.camera=cam;cam.data.lens=42
with wave.open(audio) as w:
 rate=w.getframerate();channels=w.getnchannels();samples=array.array('h',w.readframes(w.getnframes()))
duration=len(samples)/rate/channels;N=max(96,math.ceil(duration*24)+12)
os.makedirs(out,exist_ok=True)
for k in range(N):
 t=k/24;v=min(1,t/1.7);q.location.x=-1.7+.95*(v*v*(3-2*v));q.rotation_euler.z=-.8*(1-v)+.4*v
 for j,p in enumerate(legs):p.rotation_euler.x=.35*sin(t*12+j*pi/2)*sin(pi*v)
 tail.rotation_euler.y=.1*sin(t*2);h.rotation_euler.z=.12*sin(t*2)
 chunk=samples[int(t*rate)*channels:int((t+1/24)*rate)*channels];amp=min(1,(sum(abs(x) for x in chunk)/max(1,len(chunk)))/2200)
 mouth.scale.z=.025+.055*amp*(t<duration*.52);beak.scale.z=.035+.025*amp*(t>=duration*.52)
 bird.rotation_euler.z=-.35+.1*sin(t*2)
 for o,x,y,z in drops:o.location=(x+.12*t,y,(z-t*3)%4)
 if t<duration*.55:cam.location=(-.4+.2*t,-5.8,1.65);aim(cam,(-.35,0,.65))
 else:cam.location=(1.5,-4.5,1.4);aim(cam,(.1,0,.65))
 s.render.filepath=os.path.join(out,'%04d.png'%k);b.ops.render.render(write_still=True)
