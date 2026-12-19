"""Blender 4.3 CPU look development. Pass -- movie|natural output_directory frames fps width."""
import bpy as b,random,sys,math,os
from math import sin,cos,pi,exp
from mathutils import Vector
style,out,N,F,W=sys.argv[sys.argv.index('--')+1:]
real=style=='natural'
assert style in ('movie','natural')
N,F,W=map(int,(N,F,W))
b.ops.wm.read_factory_settings(use_empty=True)
sc=b.context.scene
sc.render.engine='CYCLES';sc.cycles.samples=9 if real else 7;sc.cycles.use_denoising=False
sc.cycles.max_bounces=3;sc.cycles.seed=18
sc.render.resolution_x=W;sc.render.resolution_y=W*9//16;sc.render.resolution_percentage=100
sc.render.fps=F;sc.render.use_persistent_data=True
sc.view_settings.look='AgX - Medium High Contrast'
sc.world=b.data.worlds.new('Sky');sc.world.use_nodes=True
sc.world.node_tree.nodes['Background'].inputs[0].default_value=(.47,.64,.86,1)
sc.world.node_tree.nodes['Background'].inputs[1].default_value=.40
rng=random.Random(94);u=rng.uniform
def mat(name,col,rough=.65,noise=0):
 m=b.data.materials.new(name);m.use_nodes=True;t=m.node_tree;p=t.nodes.get('Principled BSDF')
 p.inputs['Base Color'].default_value=(*col,1);p.inputs['Roughness'].default_value=rough
 if noise:
  n=t.nodes.new('ShaderNodeTexNoise');n.inputs['Scale'].default_value=noise;n.inputs['Detail'].default_value=3
  mix=t.nodes.new('ShaderNodeValToRGB');a,z=mix.color_ramp.elements
  a.position=.31;z.position=.7;a.color=(*(v*.48 for v in col),1);z.color=(*(v*1.45 for v in col),1)
  t.links.new(n.outputs['Fac'],mix.inputs[0]);t.links.new(mix.outputs['Color'],p.inputs[0])
  bump=t.nodes.new('ShaderNodeBump');bump.inputs['Strength'].default_value=.32;bump.inputs['Distance'].default_value=.018
  t.links.new(n.outputs['Fac'],bump.inputs['Height']);t.links.new(bump.outputs[0],p.inputs['Normal'])
 return m
coat=mat('Chestnut',(.30,.16,.084) if real else (.62,.285,.096),.8,28 if real else 0)
cream=mat('Ivory',(.96,.79,.54),.72,45 if real else 0)
pink=mat('Blush',(.77,.24,.19));black=mat('Dark',(.012,.005,.004),.18)
iris=mat('Iris',(.13,.052,.018) if real else (.028,.24,.31),.23)
white=mat('Glint',(1,1,.95),.1);pinknose=mat('Rose',(.19,.065,.046),.4)
moss=mat('Moss',(.095,.17,.039),.9,75);earth=mat('Bark',(.095,.052,.021),.87,9)
leaf=[mat('Fern',c) for c in [(.027,.14,.054),(.12,.29,.038),(.34,.52,.055),(.026,.091,.045)]]
gold=mat('Marigold',(1,.44,.018));blue=mat('Morpho',(.012,.43,.96),.35)
def group(loc,parent=None):
 o=b.data.objects.new('Pivot',None);sc.collection.objects.link(o);o.parent=parent;o.location=loc;return o
def ball(loc,size,m,parent=None,rot=(0,0,0),seg=28):
 b.ops.mesh.primitive_uv_sphere_add(segments=seg,ring_count=max(6,seg//2))
 o=b.context.object;o.parent=parent;o.location=loc;o.scale=size;o.rotation_euler=rot;o.data.materials.append(m)
 for p in o.data.polygons:p.use_smooth=True
 return o
def lines(points,thick,m,parent):
 d=b.data.curves.new('Whiskers','CURVE');d.dimensions='3D';d.bevel_depth=thick;d.bevel_resolution=1
 s=d.splines.new('POLY');s.points.add(len(points)-1)
 for p,v in zip(s.points,points):p.co=(*v,1)
 o=b.data.objects.new('Stroke',d);o.parent=parent;sc.collection.objects.link(o);o.data.materials.append(m)
def fur(o,n,length):
 if not real:return
 verts=[];faces=[];indices=[]
 for i in range(n):
  h=u(-1,1);a=u(0,2*pi);r=math.sqrt(1-h*h);v=Vector((r*cos(a),r*sin(a),h))
  side=Vector((-sin(a),cos(a),0))*.003
  tip=v+length*u(.5,1.4)*(v+Vector((u(-.2,.2),.46,-.65)))
  verts.extend([v*.998-side,v*.998+side,tip]);faces.append((3*i,3*i+1,3*i+2));indices.append(rng.randrange(3))
 mesh=b.data.meshes.new('Guard hairs');mesh.from_pydata(verts,[],faces)
 hair=b.data.objects.new('Fur',mesh);sc.collection.objects.link(hair);hair.parent=o
 for f in hairs:mesh.materials.append(f)
 mesh.polygons.foreach_set('material_index',indices)
hairs=[mat('Fibre',col) for col in [(.15,.078,.041),(.38,.22,.12),(.51,.32,.18)]]
# A seated rabbit, with the front feet planted and independently jointed ears.
body=group((-.57,0,0));body.rotation_euler.z=.69
fur(ball((0,.12,.68),(.54,.66,.69),coat,body,(-.28,0,0)),25000,.057)
ball((0,-.36,.68),(.385,.24,.49),cream,body)
ball((-.16,.84,.48),(.21,.23,.225),cream,body)
for d in (-1,1):
 fur(ball((.385*d,.2,.425),(.278,.48,.39),coat,body),6800,.062)
 ball((.39*d,-.155,.138),(.185,.41,.128),cream,body)
 ball((.195*d,-.475,.46),(.136,.147,.387),coat,body,(-.32,0,0))
 ball((.197*d,-.64,.118),(.142,.215,.115),cream,body)
head=group((0,-.28,1.37),body)
if real:head.scale=(.80,1.03,.83)
fur(ball((0,0,.095),(.635,.55,.584),coat,head,seg=48),38000,.036)
ears=[];eyes=[]
for d in (-1,1):
 e=group((d*.23,.05,.48),head);ears.append(e)
 ball((0,0,.575),(.19,.125,.69),coat,e,seg=40)
 ball((0,-.061,.608),(.133,.077,.56),pink,e,seg=36)
 eye=group((d*(.397 if real else .29),-.406 if real else -.474,.152),head);eyes.append(eye);eye.rotation_euler.z=d*(.83 if real else .51)
 if real:eye.scale=(.65,.65,.59)
 ball((0,0,0),(.155,.082,.20),black,eye,seg=36)
 ball((.007,-.033,.001),(.14,.062,.173),iris,eye)
 ball((.016,-.055,.012),(.111,.052,.148),black,eye)
 ball((-.025,-.107,.079),(.037,.018,.037),white,eye,seg=16)
 ball((.071,-.102,-.033),(.014,.01,.014),white,eye,seg=12)
 ball((d*.136,-.491,-.105),(.194,.181,.154),cream,head)
 for i in range(3):
  lines([(d*(.19+.53*t),-.646-.075*t,-.10+.04*i+(.11*i-.16)*t-.07*t*t) for t in [0,.25,.5,.75,1]],.0026,cream,head)
nose=ball((0,-.658,-.025),(.079,.046,.051),pinknose,head)
ball((0,-.518,-.215),(.111,.064,.062),pinknose,head)
# Ground and sunlit glade.
b.ops.mesh.primitive_plane_add(size=60);b.context.object.data.materials.append(moss)
rng.seed(214)
for i in range(72 if real else 34):
 x,y=u(-10,10),u(3.8,14)
 ball((x,y,3),(.2+u(0,.4),.41,6),earth,rot=(0,u(-.27,.27),0),seg=12)
 for j in range(0 if real else 3):ball((x+u(-1,1),y,u(1.8,5)),(1.7,1.4,1.1),rng.choice(leaf),seg=12)
for i in range(90):
 x,y=u(-7,7),u(1.6,7)
 ball((x,y,.16),(u(.23,1),.62,u(.08,.29) if real else u(.2,1.1)),rng.choice(leaf),seg=10)
# Batch grass blades, arched tips.
vs=[];fs=[]
for i in range(6200):
 x,y=u(-4.5,4.5),u(-2.6,5);h=u(.04,.33)*(.27 if abs(x)<1.6 and y<.9 and y>-1.7 else 1)
 w=h*.075;dx=u(-.6,.6)*h;k=len(vs)
 vs.extend([(x-w,y,0),(x+w,y,0),(x+dx*.38+w*.66,y,h*.67),(x+dx*.38-w*.66,y,h*.67),(x+dx,y,h)])
 fs.extend([(k,k+1,k+2,k+3),(k+3,k+2,k+4)])
me=b.data.meshes.new('Meadow');me.from_pydata(vs,[],fs);ob=b.data.objects.new('Grass',me);sc.collection.objects.link(ob)
for m in leaf:me.materials.append(m)
for p in me.polygons:p.material_index=(p.index//2)%4
for i in range(28):
 x,y=u(-3.6,3.6),u(-1.9,2.8)
 if abs(x)<1.3 and y<1:continue
 h=u(.17,.54);lines([(x,y,0),(x,y,h)],.009,leaf[1],None)
 for j in range(7):
  a=j*2*pi/7;ball((x+.084*cos(a),y+.084*sin(a),h),(.066,.034,.025),cream if i%2 else gold,rot=(0,-.22,a),seg=10)
 ball((x,y,h+.018),(.058,.058,.038),gold,seg=10)
bug=group((0,0,0));wings=[];bug.scale=(1.25,1.25,1.25)
ball((0,0,0),(.025,.146,.026),black,bug)
for d in [-1,1]:
 a=group((0,0,0),bug);wings.append(a)
 for y,z in [(-.08,.128),(.077,.091)]:
  ball((d*z,y,0),(z,.092,.014),black,a)
  ball((d*z*.96,y,.002),(z*.85,.078,.015),blue,a)
  ball((d*z*1.53,y,.012),(.019,.019,.006),white,a,seg=10)
def aim(o,v):o.rotation_euler=(Vector(v)-o.location).to_track_quat('-Z','Y').to_euler()
for loc,power,size,col in [((-3,2,5),900,2.1,(1,.72,.4)),((2,-4,5),490,4,(1,.92,.82)),((-4,-1,2),210,3,(.54,.79,1))]:
 b.ops.object.light_add(type='AREA',location=loc);o=b.context.object;o.data.energy=power;o.data.shape='DISK';o.data.size=size;o.data.color=col;aim(o,(0,0,1))
b.ops.object.camera_add(location=(0,-8,2));cam=b.context.object;sc.camera=cam;cam.data.lens=39;cam.data.dof.use_dof=True;cam.data.dof.focus_object=head;cam.data.dof.aperture_fstop=.23 if real else .42
os.makedirs(out,exist_ok=True)
for k in range(N):
 t=k/F;ph=t*2*pi/5
 bug.location=(1.05+.52*cos(ph),-.54+.24*sin(ph),1.64+.46*sin(ph*2)+.08*cos(5*ph))
 bug.rotation_euler=(.72,.17*sin(ph),.7+.41*cos(ph))
 for j,a in enumerate(wings):a.rotation_euler.y=(1-2*j)*(.33+.92*sin(2*pi*3.1*t))
 head.rotation_euler=(-.06-.19*sin(2*ph-.35),.115*sin(ph),.23-.14*cos(ph-.2))
 head.location.z=1.37+.018*sin(2*ph)
 for j,e in enumerate(ears):e.rotation_euler=(.06+.13*sin(ph*2-.5*j),(-1+2*j)*(.26+.25*exp(-((t-1.7-.19*j)/.15)**2)+.06*sin(3*ph+j)),.06)
 for eye in eyes:eye.scale.z=(.59 if real else 1)*max(.042,1-exp(-((t-1.41)/.071)**2)-exp(-((t-4.21)/.073)**2))
 nose.location.z=-.025+.01*sin(22*t)
 cam.location=(.35*sin(.65*ph),-7.95+.22*(1-cos(.5*ph)),1.72+.12*cos(ph));aim(cam,(0,0,1.47))
 sc.render.filepath=os.path.join(out,'%04d.png'%k);b.ops.render.render(write_still=True)
