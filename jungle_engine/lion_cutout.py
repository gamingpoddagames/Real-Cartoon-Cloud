"""Original layered lion cutout sprites and hierarchical joint transforms.
No external image assets; PNG parts are generated once from original vector art.
"""
import math, random
from pathlib import Path
import cairo
from jungle_animals import shaded,shape,ell,line,h
OUT=Path('lion_cutout_parts')
def make(name,w,h,origin,draw):
 OUT.mkdir(exist_ok=True)
 s=cairo.ImageSurface(cairo.FORMAT_ARGB32,w,h);c=cairo.Context(s)
 c.translate(*origin);draw(c);s.flush();s.write_to_png(str(OUT/(name+'.png')))
 return (s,origin)
def build():
 parts={}
 def p(n,w,h,o,f):parts[n]=make(n,w,h,o,f)
 def body(c):
  shaded(c,0,0,79,37,'#f4ce8b','#ce9856','#986132','#76502f')
  shaded(c,46,-4,34,43,'#f0c07a','#cb9050','#956030','#76502f')
  shaded(c,-47,2,31,34,'#e9bd7c','#c28a4c','#97612f','#76502f')
  for k in range(35):
   x=random.Random(k).uniform(-65,65);y=-24+8*math.sin(k)
   shape(c,[('M',x,y),('Q',x+3,y+3,x+6,y+1)],None,'#e8b779',.6)
 def mane(c):
  for k in range(28):
   a=k*math.tau/28;rx=39+4*math.sin(k*2)
   shaded(c,math.cos(a)*rx,math.sin(a)*rx,16,24,'#bd8951','#89512e','#4b2c20','#654026',a+math.pi/2)
  shaded(c,0,0,39,42,'#c18a4c','#95592f','#5c3924','#654026')
 def head(c):
  for x in (-24,24):
   shaded(c,x,-25,11,13,'#f0bd7b','#c48b4b','#986132','#76502f')
   ell(c,x,-25,6,7,'#b37b65')
  shaded(c,0,0,32,31,'#f7d69a','#d7a05c','#996332','#76502f')
  shaded(c,15,13,22,14,'#fff0cd','#ebcc98','#c29a63','#976b42')
  ell(c,27,8,8,5,'#594036')
 def upper(c):
  shaded(c,0,18,13,24,'#edbe7d','#c58d4d','#926032','#76502f')
 def lower(c):
  shape(c,[('M',-8,-4),('C',-11,12,-8,25,-9,34),('Q',-12,40,2,42),('Q',16,42,13,35),('C',9,24,10,6,8,-4),('Z',)],'#c58d4d','#76502f',1)
  shaded(c,4,37,13,7,'#edbe7d','#c58d4d','#926032','#76502f')
  for k in range(3):line(c,[(2+k*4,36),(3+k*4,41)],'#916035',.8)
 def tail(c):
  shape(c,[('M',0,0),('C',-30,13,-42,-17,-61,-21)],None,'#966035',10)
  shaded(c,-64,-22,11,15,'#a36b3d','#75432a','#4a2e22','#654026',-.6)
 p('body',220,120,(110,60),body);p('mane',150,150,(75,75),mane)
 p('head',100,100,(50,50),head);p('upper',40,64,(20,10),upper)
 p('lower',44,60,(20,7),lower);p('tail',180,100,(90,50),tail)
 return parts
PARTS=None
def lion_cutout(c,x,y,t,z,v,m,face=1):
 global PARTS
 if PARTS is None:PARTS=build()
 def sprite(n,x,y,angle=0):
  s,o=PARTS[n];c.save();c.translate(x,y);c.rotate(angle);c.set_source_surface(s,-o[0],-o[1]);c.paint();c.restore()
 h.animals.shadow(c,x,y,90*z,8*z);c.save();c.translate(x,y);c.scale(face*z,z)
 strength=min(1,max(0,v)/70);phase=t*math.tau*1.4
 bob=2*strength*math.cos(phase*2)
 def leg(x,p):
  a=.33*strength*math.sin(phase+p);b=.48*strength*max(0,math.cos(phase+p))
  c.save();c.translate(x,-76+bob);c.rotate(a)
  sprite('upper',0,0);c.translate(0,37);c.rotate(-b);sprite('lower',0,0);c.restore()
 sprite('tail',-69,-88+bob,.14*math.sin(t*3))
 leg(-39,math.pi);leg(49,0);sprite('body',0,-86+bob)
 leg(-53,0);leg(35,math.pi)
 c.save();c.translate(65,-113+bob);c.rotate(.035*math.sin(t*3))
 sprite('mane',0,0);sprite('head',14,-3)
 h.animals.eye(c,25,-12,t,size=5.4)
 if m>.06:ell(c,33,22,10,2+7*m,'#653834','#583a2c',1)
 else:shape(c,[('M',22,20),('Q',34,26,43,19)],None,'#76502f',1.4)
 c.restore();c.restore()
