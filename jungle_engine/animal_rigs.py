"""Procedural animal rigs; no generated images or external art assets."""
import math
from jungle_animals import *
# body length, height, shoulder height, head radius, limb width, coat palette
SPEC={
 'lion':(66,32,64,26,8,'#edc078','#bd874b','#80532e'),
 'hare':(33,26,31,20,6,'#ead6b9','#b99a73','#806346'),
 'monkey':(32,28,43,24,7,'#d7ad7c','#a47650','#67472f'),
 'deer':(59,26,72,18,5,'#e7bb83','#b17e50','#775033'),
 'boar':(53,34,39,24,9,'#ad9583','#796454','#493d35'),
 'tiger':(72,30,57,26,9,'#ffc478','#d98b39','#905125'),
 'bear':(61,42,47,29,12,'#a88a6c','#74543d','#45362b'),
 'crocodile':(85,17,19,19,7,'#a6b77b','#687b48','#344e34'),
}
def mammal(c,species,x,y,t,z,v,m,view):
 L,H,S,R,W,hi,mid,lo=SPEC[species];edge=lo
 strength=min(1,max(0,v)/45);phase=t/(.55 if species=='hare' else .95)
 depth=view in ('front','rear');front=view=='front'
 face=-1 if view=='left' else 1
 h.animals.shadow(c,x,y,(L if not depth else L*.6)*z,7*z)
 c.save();c.translate(x,y);c.scale(z*face,z)
 if species=='hare':c.translate(0,-18*strength*math.sin(math.pi*(phase%1))**2)
 def coat(xx,yy,rx,ry,rot=0):shaded(c,xx,yy,rx,ry,hi,mid,lo,edge,rot)
 def limb(xx,p,far=False):
  q=(phase+p)%1;dx=0 if depth else 13*strength*math.cos(math.tau*q)
  lift=12*strength*max(0,math.sin(math.tau*q));fy=-lift-(12 if far and depth else 0)
  col=lo if far else mid
  shape(c,[('M',xx-W,-S),('C',xx-W*1.5,-S*.65,xx+dx-W,fy-14,xx+dx-W,fy-4),('Q',xx+dx-W,fy,xx+dx+W,fy),('C',xx+dx+W*1.5,fy-8,xx+W,-S*.6,xx+W,-S),('Z',)],col,edge,1)
  ell(c,xx+dx,fy-3,W*1.2,4,hi if species=='deer' else col,edge,.7)
  for k in (-1,1):line(c,[(xx+dx+k*W*.35,fy-5),(xx+dx+k*W*.35,fy-1)],lo,.6)
 bx=L*.63 if not depth else H*.67
 for k,xx in enumerate((-bx,bx)):limb(xx,.5+k*.5,True)
 if not depth:
  if species in ('lion','tiger','monkey','crocodile'):
   length=65 if species=='crocodile' else 47
   shape(c,[('M',-L+8,-S),('C',-L-length,-S+15,-L-length,-S-35+10*math.sin(t*2),-L-length*.5,-S-25)],None,mid,13 if species=='crocodile' else 6)
   if species=='lion':coat(-L-length*.5,-S-25,8,12)
  else:coat(-L,-S,8,10)
 coat(0,-S,L if not depth else H*1.03,H)
 for k,xx in enumerate((-bx*.85,bx*.85)):limb(xx,k*.5)
 hx=0 if depth else L*.83;hy=-S-H*.55
 if species=='deer':hy-=16
 if species=='crocodile':hy=-S-7
 if view=='rear':
  coat(0,-S,H,H);coat(0,-S-H*.65,R*.8,R*.78)
  shape(c,[('M',0,-S),('Q',10*math.sin(t*3),-S*.5,5,-S*.3)],None,lo,5)
 else:
  if species=='deer':coat(hx,hy+12,R*.72,28,-.35 if not depth else 0)
  if species=='lion':
   for k in range(14):
    a=k*math.tau/14;shaded(c,hx+math.cos(a)*R*.86,hy+math.sin(a)*R*.86,R*.64,R*.75,'#b88752','#81512e','#53331e',edge,a)
  for sg in (-1,1):
   ex=hx+sg*R*.7;ey=hy-R*.8
   if species=='hare':
    coat(ex,ey-19,7,30,sg*.17);ell(c,ex,ey-19,3.5,23,'#d49b99',rot=sg*.17)
   elif species=='deer':
    coat(ex,ey-4,8,18,sg*.55);ell(c,ex,ey-4,4,12,'#d7aa96',rot=sg*.55)
   else:
    coat(ex,ey,R*.36,R*.42);ell(c,ex,ey,R*.20,R*.24,'#c59a83')
  coat(hx,hy,R,R*.93)
  if species=='crocodile':
   coat(hx+(0 if depth else 25),hy+6,R*(.88 if depth else 1.9),R*.56)
  muzzle=hx+(0 if depth else R*.57)
  my=hy+R*.36
  shaded(c,muzzle,my,R*.68,R*.49,'#f2dfc0',hi,mid,edge)
  ell(c,muzzle,my-R*.26,R*.27,R*.16,lo)
  if m>.07:ell(c,muzzle,my+R*.25,R*.37,2+R*.24*m,'#623b36',edge,.8)
  else:shape(c,[('M',muzzle-R*.35,my+3),('Q',muzzle,my+8,muzzle+R*.35,my+3)],None,lo,1)
  for ex in ([hx-R*.42,hx+R*.42] if depth else [hx+R*.25]):
   h.animals.eye(c,ex,hy-R*.17,t,size=R*.19)
  if species=='boar':
   for sg in (-1,1):shape(c,[('M',muzzle+sg*8,my+6),('Q',muzzle+sg*15,my+8,muzzle+sg*17,my-7),('Q',muzzle+sg*20,my+11,muzzle+sg*8,my+9),('Z',)],'#f6e6cd',edge,.7)
  if species=='tiger':
   for k in range(6):
    xx=-L*.65+k*L*.24 if not depth else -H*.7+k*H*.27
    shape(c,[('M',xx,-S-H*.85),('Q',xx+12,-S-H*.3,xx+3,-S+H*.4),('Q',xx+3,-S-H*.25,xx-5,-S-H*.85),('Z',)],'#513621')
  if species=='deer':
   for k in range(8):ell(c,-L*.6+(k%4)*L*.3,-S-H*.4+(k//4)*9,2.5,2,'#e9c99e')
 c.restore()
def bird_rig(c,species,x,y,t,z,v,m,view):
 face=-1 if view=='left' else 1;depth=view in ('front','rear')
 c.save();c.translate(x,y);c.scale(z*face,z)
 parrot=species=='parrot';mid='#4b9354' if parrot else '#276d83';hi='#a6d77d' if parrot else '#61bac0';lo='#28543c' if parrot else '#244758'
 flap=math.sin(t*math.tau*3)*min(1,v/25)
 if not parrot:
  for k in range(13):
   a=(k-6)*.14;c.save();c.rotate(a);shaded(c,0,-53,9,55,'#7eae69','#43805b','#274f44',lo)
   ell(c,0,-91,6,9,'#d1ab57');ell(c,0,-91,3,5,'#276c92');c.restore()
 else:shape(c,[('M',-9,0),('L',-53,30),('L',-24,-5),('Z',)],lo)
 shaded(c,0,0,24,18,hi,mid,lo,lo)
 for sg in (-1,1) if depth else (-1,):
  shape(c,[('M',0,-7),('Q',sg*35,-25-30*flap,sg*56,-10-38*flap),('Q',sg*35,18,0,10),('Z',)],mid,lo,1)
  for k in range(5):line(c,[(sg*(10+k*5),0),(sg*(17+k*6),-9-20*flap)],lo,.8)
 hx=0 if depth else 20
 shaded(c,hx,-22,13,16,hi,mid,lo,lo)
 if view!='rear':
  for ex in ([hx-5,hx+5] if depth else [hx+5]):h.animals.eye(c,ex,-25,t,size=3.3)
  bx=hx+(0 if depth else 10)
  shape(c,[('M',bx-4,-20),('L',bx+12,-15),('L',bx,-10-4*m),('Z',)],'#dca054',lo,1)
 c.restore()
def snake_rig(c,x,y,t,z,v,m,view):
 if view in ('left','right'):draw_snake(c,x,y,t,-1 if view=='left' else 1,z,v,m);return
 c.save();c.translate(x,y);c.scale(z,z)
 pts=[(18*math.sin(k*.44-t*4*min(1,v/20)),-k*2.1) for k in range(24)]
 line(c,pts,'#35462b',15);line(c,pts,'#819357',11)
 px,py=pts[0] if view=='front' else pts[-1]
 shaded(c,px,py-5,14,11,'#c4cf83','#8ca35e','#4f6940','#35462b')
 if view=='front':
  for sg in (-1,1):h.animals.eye(c,px+sg*6,py-8,t,size=3)
  if m>.1:ell(c,px,py,6,2+3*m,'#713c38')
 c.restore()
def draw_animal(c,species,x,y,t,z,v,m,view):
 assert view in ('left','right','front','rear')
 if species=='elephant':
  if view in ('front','rear'):elephant_depth(c,x,y,t,z,v,m,view=='front')
  else:elephant_reference(c,x,y,t,-1 if view=='left' else 1,z,v,m)
 elif species in SPEC:mammal(c,species,x,y,t,z,v,m,view)
 elif species in ('parrot','peacock'):bird_rig(c,species,x,y,t,z,v,m,view)
 elif species=='snake':snake_rig(c,x,y,t,z,v,m,view)
 else:raise ValueError(species)
