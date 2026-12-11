"""Production patch: continuous tapered human limbs using the V2 drawing approach.
Preserves existing scene IK, role costumes and audio-driven facial animation.
"""
import pathlib,sys
root=pathlib.Path(sys.argv[1])
p=root/'andare_adult.py'
s=p.read_text()
start=s.index('def limb(c,r,k,e,widths,col):')
end=s.index('\ndef ',start+1)
new="""def limb(c,r,k,e,widths,col):
    # A single continuous outline with both joints on the authored IK skeleton.
    n1=perp(r,k);n2=perp(k,e)
    n=((n1[0]+n2[0])/2,(n1[1]+n2[1])/2)
    length=math.hypot(*n)
    n=(n[0]/length,n[1]/length) if length>.15 else n1
    a,b,z=[offset(p,q,w) for p,q,w in zip((r,k,e),(n1,n,n2),widths)]
    aa,bb,zz=[offset(p,q,-w) for p,q,w in zip((r,k,e),(n1,n,n2),widths)]
    sh(c,[('M',*a),('Q',*mix(a,b,.55),*b),('Q',*mix(b,z,.55),*z),('Q',*e,*zz),('Q',*mix(zz,bb,.55),*bb),('Q',*mix(bb,aa,.55),*aa),('Q',*r,*a),('Z',)],col,INK,.9)
    sh(c,[('M',*mix(aa,bb,.45)),('Q',*bb,*mix(bb,zz,.65))],None,DARK,.55)
"""
s=s[:start]+new+s[end:]
compile(s,str(p),'exec');p.write_text(s)
p=root/'cast_vector_v3.py'
s=p.read_text()
s=s.replace("walking=p.get('motion') in ('walk','depth_walk')","walking=p.get('motion') in ('walk','depth_walk','run')")
compile(s,str(p),'exec');p.write_text(s)
print('Integrated continuous human limb contours with original role-specific rig')

# Replace the actual actor dispatch, not merely the old renderer's outlines.
import shutil, subprocess
new_renderer=pathlib.Path(__file__).with_name('live_cast_v3.py')
shutil.copy2(new_renderer,root/'live_cast_v3.py')
p=root/'heritage_people.py'
s=p.read_text()
start=s.rindex('\ndef draw(c,p,role):')
s=s[:start]+"""
def draw(c,p,role):
 import live_cast_v3
 return live_cast_v3.draw(c,p,role)
"""
compile(s,str(p),'exec');p.write_text(s)
p=root/'ambient_people.py'
s=p.read_text()
start=s.rindex('\ndef draw(c,p):')
s=s[:start]+"""
def draw(c,p):
 import live_cast_v3
 return live_cast_v3.draw(c,p,p['npc_design'],DESIGNS[p['npc_design']])
"""
compile(s,str(p),'exec');p.write_text(s)
p=root/'daily_comedy.py'
s=p.read_text()
assert "character_renderer='heritage_v2'" in s
s=s.replace("character_renderer='heritage_v2',cast_design=cast_vector_v3.VERSION","character_renderer='live_human_v3_pose_adapter',cast_design='live_human_v3_pose_adapter'")
compile(s,str(p),'exec');p.write_text(s)
# Render a full cast sheet through the actual production dispatch before any movie.
test="""
import cairo
import heritage_people,ambient_people,live_cast_v3
from motion import pose
from pathlib import Path
roles=['andare','king','villager','farmer','wife','mother','elderwoman','son','girl']
views=['front','right','back','left']
surface=cairo.ImageSurface(cairo.FORMAT_RGB24,1200,1080)
c=cairo.Context(surface);c.set_source_rgb(.91,.88,.81);c.paint()
for i,role in enumerate(roles):
 for j,view in enumerate(views):
  x=65+(i%5)*238+(j%2)*112;y=255+(i//5)*530+(j//2)*250
  p=pose(x,y,j*90,j*90,.7);p.update(view=view,head_view=view,mouth=.5 if j!=2 else 0,royal=True)
  heritage_people.draw(c,p,role)
# Exercise all background variants with the new dispatch too.
for key in ambient_people.DESIGNS:
 p=pose(500,500,90,90,.7);p.update(view='right',head_view='right',npc_design=key)
 probe=cairo.ImageSurface(cairo.FORMAT_ARGB32,640,640);ambient_people.draw(cairo.Context(probe),p)
out=Path('daily_output');out.mkdir(exist_ok=True);surface.write_to_png(str(out/'live_cast_preflight.png'))
print('LIVE_CAST_PASS',live_cast_v3.VERSION,len(roles)*len(views),len(ambient_people.DESIGNS))
"""
subprocess.run([sys.executable,'-c',test],cwd=root,check=True)
