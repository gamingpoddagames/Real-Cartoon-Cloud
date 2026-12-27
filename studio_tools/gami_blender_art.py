"""Offline Blender artwork stage. Run blender -b -t 4 -P this_file -- output_dir."""
import bpy, math, random, sys
from pathlib import Path
from mathutils import Vector
from math import sin,cos,pi
OUT=Path(sys.argv[sys.argv.index('--')+1] if '--' in sys.argv else 'gami_artwork')
OUT.mkdir(parents=True,exist_ok=True)
def mat(name,rgb):
    m=bpy.data.materials.new(name);m.diffuse_color=(*rgb,1);return m
def mesh(name,verts,faces,m):
    me=bpy.data.meshes.new(name);me.from_pydata(verts,[],faces);me.update()
    ob=bpy.data.objects.new(name,me);bpy.context.collection.objects.link(ob);ob.data.materials.append(m);return ob
def cube(name,p,s,m):
    bpy.ops.mesh.primitive_cube_add(size=1,location=p);o=bpy.context.object;o.name=name;o.scale=s;o.data.materials.append(m);return o
def ball(name,p,s,m):
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2,radius=1,location=p);o=bpy.context.object;o.name=name;o.scale=s;o.data.materials.append(m);return o
def branch(a,b,r,m):
    d=Vector(b)-Vector(a);bpy.ops.mesh.primitive_cone_add(vertices=8,radius1=r,radius2=r*.65,depth=d.length,location=(Vector(a)+Vector(b))/2)
    o=bpy.context.object;o.rotation_euler=d.to_track_quat('Z','Y').to_euler();o.data.materials.append(m)
def leaf(root,tip,width,m):
    a=Vector(root);b=Vector(tip);d=b-a;side=Vector((-d.y,d.x,0)).normalized()*width
    mid=a+d*.5+Vector((0,0,width*.35))
    return mesh('leaf',[a,mid+side,b,mid-side,mid],[(0,1,4),(1,2,4),(2,3,4),(3,0,4)],m)
def scene(kind):
    bpy.ops.object.select_all(action='SELECT');bpy.ops.object.delete(use_global=False)
    rng=random.Random(73)
    grass=mat('grass',(.23,.38,.10));soil=mat('earth',(.43,.27,.13));bark=mat('bark',(.27,.16,.07))
    greens=[mat('leaf'+str(i),(.10+i*.025,.24+i*.045,.055+i*.012)) for i in range(5)]
    wall=mat('clay',(.64,.39,.20));roof=mat('tile',(.38,.13,.065));dark=mat('door',(.10,.065,.035));water=mat('water',(.24,.43,.39))
    cube('terrain',(0,10,-.25),(65,65,.5),grass)
    for i in range(9):
        x=-35+i*9;ball('wooded hill',(x,35,-1),(13,11,5+rng.random()*6),greens[1])
    for i in range(100):
        x=rng.uniform(-35,35);y=rng.uniform(17,39);h=rng.uniform(2,5)
        ball('distant crown',(x,y,h),(h*.65,h*.6,h*.8),rng.choice(greens))
    def palm(x,y,h):
        top=(x+.6,y,h);branch((x,y,0),top,.17,bark)
        for j in range(9):
            a=j*2*pi/9;end=(top[0]+cos(a)*h*.45,y+sin(a)*h*.45,h-.65)
            for k in range(1,10):
                u=k/10;p=(top[0]+(end[0]-top[0])*u,y+(end[1]-y)*u,h+sin(pi*u)*.6-.65*u)
                for sign in (-1,1):
                    q=(p[0]+cos(a+sign*.9)*h*.17,p[1]+sin(a+sign*.9)*h*.17,p[2]-.35)
                    leaf(p,q,.10,rng.choice(greens))
    def banana(x,y):
        branch((x,y,0),(x,y,1.8),.12,greens[2])
        for j in range(7):
            a=j*2*pi/7;leaf((x,y,1.7),(x+cos(a)*1.7,y+sin(a)*1.7,2.5),.35,greens[j%5])
    def house(x,y,z):
        cube('clay house',(x,y,1.2*z),(4*z,3*z,2.4*z),wall)
        vs=[(x-2.3*z,y-1.8*z,2.3*z),(x+2.3*z,y-1.8*z,2.3*z),(x+2.3*z,y+1.8*z,2.3*z),(x-2.3*z,y+1.8*z,2.3*z),(x,y-1.8*z,3.8*z),(x,y+1.8*z,3.8*z)]
        mesh('pitched roof',vs,[(0,1,4),(1,2,5,4),(2,3,5),(3,0,4,5)],roof)
        for k in range(18):
            yy=y-1.8*z+k*.21*z
            for sign in (-1,1):branch((x,yy,3.82*z),(x+sign*2.3*z,yy,2.32*z),.035*z,roof)
        cube('door',(x,y-1.51*z,.8*z),(.8*z,.06,1.6*z),dark)
        for dx in (-1.3,1.3):cube('window',(x+dx*z,y-1.52*z,1.4*z),(.65*z,.07,.65*z),dark)
    for x,y in [(-10,5),(10,7),(-7,13),(6,16),(15,12),(-16,12)]:palm(x,y,rng.uniform(5,8))
    for x,y in [(-9,3),(9,5),(-5,12),(7,12),(13,8)]:banana(x,y)
    if kind=='field':
        for row in range(4):
            for col in range(4):
                x=-12+col*8;y=1+row*4
                cube('flooded plot',(x,y,.02),(7.5,3.5,.04),water)
                cube('raised bund',(x,y-1.9,.13),(8,.42,.26),soil)
                verts=[];faces=[]
                for i in range(160):
                    px=x+rng.uniform(-3.5,3.5);py=y+rng.uniform(-1.6,1.6)
                    for k in range(4):
                        h=rng.uniform(.18,.42);n=len(verts);verts.extend([(px-.025,py,.06),(px+.025,py,.06),(px+rng.uniform(-.14,.14),py+rng.uniform(-.14,.14),h)]);faces.append((n,n+1,n+2))
                mesh('rice plants',verts,faces,greens[3])
        house(-8,21,.8);house(9,23,.7)
    else:
        mesh('winding road',[(-6,-8,.02),(6,-8,.02),(3,5,.02),(1,17,.02),(-1,17,.02),(-3,5,.02)],[(0,1,2,3,4,5)],soil)
        house(-7,7,1.1);house(7,12,.9);house(-4,20,.7)
        if kind=='well':
            bpy.ops.mesh.primitive_torus_add(major_radius=1,minor_radius=.22,location=(5,3,.8));bpy.context.object.data.materials.append(soil)
            for x in (4,6):branch((x,3,0),(x,3,2.6),.09,bark)
            branch((4,3,2.6),(6,3,2.6),.09,bark)
        if kind=='market':
            for x in (-5,5):
                for dx in (-1,1):
                    for dy in (-.6,.6):branch((x+dx,4+dy,0),(x+dx,4+dy,2.3),.07,bark)
                cube('stall roof',(x,4,2.35),(2.5,1.7,.15),roof);cube('counter',(x,4,1),(2,1,.15),bark)
                for k in range(20):ball('produce',(x+rng.uniform(-.8,.8),4+rng.uniform(-.4,.4),1.2),(.13,.13,.13),rng.choice(greens))
    sc=bpy.context.scene
    sc.world.color=(.55,.65,.75)
    bpy.ops.object.light_add(type='SUN',location=(-8,-5,12));bpy.context.object.rotation_euler=(.45,-.55,-.4);bpy.context.object.data.energy=2.5
    bpy.ops.object.camera_add(location=(0,-18,7));cam=bpy.context.object;cam.rotation_euler=(Vector((0,9,2.4))-cam.location).to_track_quat('-Z','Y').to_euler();cam.data.type='ORTHO';cam.data.ortho_scale=24;sc.camera=cam
    sc.render.engine='BLENDER_EEVEE_NEXT' if bpy.app.version >= (4,2,0) else 'BLENDER_EEVEE'
    sc.render.resolution_x=1280;sc.render.resolution_y=720;sc.render.resolution_percentage=100
    sc.render.image_settings.file_format='PNG';sc.render.filepath=str(OUT/(kind+'.png'))
    bpy.ops.render.render(write_still=True)
for kind in ('field','mud_house','road_side','well','market'):scene(kind)
