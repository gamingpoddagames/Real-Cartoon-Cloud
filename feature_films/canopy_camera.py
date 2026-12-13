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
def canopy(t,progress,view='right',landing=False,mouth=0):
 s=cairo.ImageSurface(cairo.FORMAT_RGB24,1280,720);c=cairo.Context(s)
 gradient(c,0,0,0,720,[(0,'#99c7d0'),(.46,'#d5e2bc'),(1,'#648a5d')]);c.paint()
 # Distant ridge, layered crowns, light and depth.
 for j in range(4):
  col=['#9cbd9d','#7da888','#638c70','#427250'][j]
  shape(c,[('M',0,290+j*83),('C',270,155+j*90,400,310+j*65,640,215+j*90),('C',820,125+j*95,1090,315+j*65,1280,230+j*85),('L',1280,720),('L',0,720),('Z',)],col)
 for layer in range(3):
  rng=random.Random(731+layer);offset=math.sin(progress*.8)*layer*38
  for j in range(19):
   x=j*85-100+offset+rng.uniform(-42,42);y=375+layer*105+rng.uniform(-65,65)
   for k in range(15):
    xx=x+rng.uniform(-66,66);yy=y+rng.uniform(-45,45)
    ell(c,xx,yy,rng.uniform(20,65),rng.uniform(13,34),rng.choice([['#729b77','#82a87a','#9ab687'],['#3f784c','#568853','#78a05b'],['#326348','#4d7c45','#72954f']][layer]),rot=.06*math.sin(t+k))
 # Near tree and branch. The bird's feet meet the same branch surface at landing.
 if landing:
  q=min(1,max(0,progress));ease=q*q*(3-2*q);x=150+760*ease;y=200+215*ease-80*math.sin(math.pi*q)
  perch(c,910,415,1.5,t)
  moving=q<.999;v=75 if moving else 0
 else:
  x=150+980*progress;y=240-55*math.sin(math.pi*progress)+8*math.sin(t*4);v=75
 if view=='left':x=1280-x
 draw_animal(c,'parrot',x,y,t,1.5,v,mouth,view)
 # Foreground leaves frame the composition rather than covering actors.
 for side in (-1,1):
  x=35 if side==-1 else 1245
  for j in range(7):
   xx=x-side*j*12;yy=690-j*8
   shape(c,[('M',x,720),('Q',xx-side*40,yy-100,xx-side*95,yy-90),('Q',xx-side*30,yy-5,x,720),('Z',)],['#28583c','#427849','#6d994f'][j%3])
 s.flush();return s
