"""Original canopy camera and connected perches; all geometry drawn by Cairo."""
import math,random,cairo
from jungle_animals import shape,ell,line
from animate import gradient
from animal_rigs import draw_animal
def perch(c,x,y,z,t):
 # Branch joined to a visible trunk, with exact foot contact at the destination.
 foot=y+41*z;side=1 if x>640 else -1;root=x+side*110
 shape(c,[('M',root-13,foot+85),('C',root-9,foot+32,root-16,foot-75,root-21,foot-135),('L',root+15,foot-135),('C',root+12,foot-50,root+20,foot+32,root+18,foot+85),('Z',)],'#66523b','#493a2e',2)
 shape(c,[('M',root,foot+16),('C',root-side*44,foot+12,x+side*20,foot+7,x-side*32,foot+2),('L',x-side*33,foot-3),('C',x+side*29,foot-3,root-side*27,foot-3,root,foot-4),('Z',)],'#785c3e','#483a2c',1.8)
 for k in range(5):
  yy=foot-17-k*24
  shape(c,[('M',root-6,yy),('Q',root-2,yy-9,root-8,yy-19)],None,'#978060',1.1)
def panorama(t,progress,face):
 s=cairo.ImageSurface(cairo.FORMAT_RGB24,1280,720);c=cairo.Context(s)
 direction=1 if face=='right' else -1
 shift=direction*progress*145
 gradient(c,0,0,0,720,[(0,'#7fb5cd'),(.39,'#e1e7ce'),(1,'#48784e')]);c.paint()
 # Vast distant mountain ranges, a misty valley and a cascading waterfall.
 for j,col in enumerate(('#b4c9c4','#9fbeb5','#7fa79c','#638d80','#477b65')):
  y=220+j*51;d=shift*(j+1)*.14
  shape(c,[('M',-200,y+35),('C',-20+d,y-130,125+d,y-140,270+d,y-25),('C',370+d,y-100,420+d,y-165,575+d,y-47),('C',720+d,y-175,810+d,y-130,920+d,y-13),('C',1090+d,y-130,1200+d,y-65,1480,y+15),('L',1480,720),('L',-200,720),('Z',)],col)
 # Rocky escarpment across the valley, white water flowing into a winding river.
 x=985-shift*.6
 shape(c,[('M',x-120,330),('L',x+110,315),('L',x+82,475),('L',x-95,490),('Z',)],'#61796b')
 for k in range(6):
  xx=x-80+k*33
  shape(c,[('M',xx,340),('L',xx-11,472)],None,'#435e58',2)
 shape(c,[('M',x-25,323),('C',x-23,365,x-45,420,x-37,467),('L',x-5,481),('C',x-12,421,x+8,360,x+1,320),('Z',)],'#b8dfe2')
 for k in range(9):
  yy=332+(k*17+t*42)%143
  line(c,[(x-18,yy),(x-27,yy+15)],'#eff9eb',2)
 shape(c,[('M',x-40,476),('C',x-145,490,680,505,650,550),('C',590,595,780,630,600,720),('L',760,720),('C',890,627,700,594,733,551),('C',780,511,x-25,502,x+12,475),('Z',)],'#87b7b9')
 for k in range(12):
  ell(c,x-23+9*math.sin(k*2.3),477+k%3*3,12,3,'#dcece2')
 # Crowns in three perspective bands; the river and waterfall remain visible in the valley.
 for layer in range(3):
  rng=random.Random(615+layer)
  for j in range(35):
   xx=j*43-100-shift*(.3+layer*.32);yy=410+layer*110+rng.uniform(-28,35)
   if 600<xx<800 and layer<2 or x-90<xx<x+60 and layer==0:continue
   for k in range(9):
    dx=rng.uniform(-45,45);dy=rng.uniform(-22,22)
    ell(c,xx+dx,yy+dy,rng.uniform(13,38)+layer*5,rng.uniform(10,24)+layer*3,rng.choice((('#659579','#7ba386','#8bb18d'),('#3b7854','#528b5f','#6b9a69'),('#285c43','#3a744c','#55874e'))[layer]))
 return s,c
def canopy(t,progress,view='right',landing=False,mouth=0,pov=False):
 q=max(0,min(1,progress));s,c=panorama(t,q,view)
 if pov:s.flush();return s
 sign=1 if view=='right' else -1
 # Fly above the nearest crowns. Start and land in the actual direction of travel.
 if landing:
  u=q*q*(3-2*q);x0=150 if sign==1 else 1130;dest=920 if sign==1 else 360
  x=x0+(dest-x0)*u;y=180+235*u-75*math.sin(math.pi*q)
  perch(c,dest,415,1.25,t)
  v=75*min(1,max(0,(1-q)*8))
 else:
  x=150+980*q if sign==1 else 1130-980*q;y=135+15*math.sin(t*3);v=75
 draw_animal(c,'parrot',x,y,t,1.25,v,mouth,view)
 s.flush();return s
