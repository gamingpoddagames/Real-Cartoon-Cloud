"""Original species-specific curved silhouette rigs. No source photo pixels.
Shared drawing primitives only; individual anatomy and locomotion per species.
"""
import math,random,cairo
from jungle_animals import h,shape,line,ell,shaded
from rabbit_rig import paint,oval,stroke
from reference_drawn_rigs import eye,mouth
def p(c,ops,pal,seed=1,detail=120):paint(c,ops,pal,seed,detail)
def blob(c,x,y,rx,ry,pal,seed=1,detail=100):
 k=.55228475
 p(c,[('M',x-rx,y),('C',x-rx,y-k*ry,x-k*rx,y-ry,x,y-ry),('C',x+k*rx,y-ry,x+rx,y-k*ry,x+rx,y),('C',x+rx,y+k*ry,x+k*rx,y+ry,x,y+ry),('C',x-k*rx,y+ry,x-rx,y+k*ry,x-rx,y),('Z',)],pal,seed,detail)
def begin(c,x,y,z,view,w):
 h.animals.shadow(c,x,y,w*z,6*z);c.save();c.translate(x,y);c.scale(-z if view=='left' else z,z)
def gait(t,v,phase,rate=1.5,depth=False):
 k=min(1,max(0,v)/75);q=(t*rate+phase/math.tau)%1
 # A stance interval and a smooth swing interval, with planted toes at both ends.
 if q<.65:
  dx=19*(1-2*q/.65);dy=0
 else:
  u=(q-.65)/.35;dx=-19+38*(u*u*(3-2*u));dy=-17*math.sin(math.pi*u)**2
 return (0 if depth else dx*k,dy*k)
def paw(c,x,y,dx,dy,w,pal,hoof=False,hind=False,depth=False):
 # Hip/shoulder, knee/hock and foot: deform a single continuous silhouette.
 fx=x+dx;kx=x+dx*.40+(-w*.95 if hind and not depth else w*.6 if not depth else 0)
 ky=y*.48+dy*.22;kw=w*.66 if hoof else w*.83;fw=w*.63 if hoof else w*.98
 p(c,[('M',x-w,y),('C',x-w*1.15,y*.82,kx-kw*1.15,ky-7,kx-kw,ky),
 ('C',kx-kw*.75,ky+7,fx-fw,dy-16,fx-fw,dy-6),
 ('C',fx-fw*1.3,dy,fx+fw*1.3,dy,fx+fw*1.3,dy-4),
 ('C',fx+fw,dy-15,kx+kw*.75,ky+8,kx+kw,ky),
 ('C',kx+kw*1.15,ky-8,x+w*1.12,y*.83,x+w,y),('Z',)],pal,10,150)
 if hoof:
  p(c,[('M',fx-fw,dy-8),('L',fx+fw,dy-8),('L',fx+fw*1.25,dy),('L',fx-fw*1.25,dy),('Z',)],('#83786b','#494137','#302d29'),2,20)
  stroke(c,[('M',fx,dy-7),('L',fx,dy)],'#2b2927',.8)
 else:
  for k in (-1,0,1):stroke(c,[('M',fx+k*fw*.52,dy-5),('L',fx+k*fw*.52,dy-1)],pal[2],.8)
def ears(c,x,y,pal,t,kind='round',rear=False):
 for sg in (-1,1):
  c.save();c.translate(x+sg*19,y);c.rotate(sg*(.26+.065*math.sin(t*6+sg)))
  if kind=='point':
   p(c,[('M',-8,5),('C',-22,-7,-16,-27,0,-34),('C',13,-25,19,-6,8,5),('Z',)],pal,3)
   if not rear:blob(c,0,-12,7,15,('#cda18c','#a57b6b','#775546'),4)
  else:
   blob(c,0,-8,12,14,pal,4)
   if not rear:blob(c,0,-8,7,9,('#d1ac8d','#a87859','#72503a'),5)
  c.restore()
def eyes(c,x,y,t,depth,iris='#805227',r=7):
 # eye centers track target subtly; blink in shared eye primitive
 gaze=1.5*math.sin(t*2.5)
 for ex in ([x-12,x+12] if depth else [x+9]):
  eye(c,ex+gaze,y,t,r,iris)
def deer(c,x,y,t,z,v,m,view):
 d=view in ('front','rear');rear=view=='rear';pal=('#d9a476','#ac734a','#71452e');cream=('#fff0d4','#d9b795','#a47c57')
 begin(c,x,y,z,view,70);hx=0 if d else 51
 for k,xx in enumerate((-39,29) if not d else (-24,24)):
  dx,dy=gait(t,v,k*math.pi+math.pi,1.55,d);paw(c,xx,-73,dx,dy-8,5,('#a57d57','#825332','#583924'),True,k==0,d)
 if d:blob(c,0,-81,31,45,pal,7,250)
 else:p(c,[('M',-74,-91),('C',-71,-117,-42,-116,-16,-105),('C',14,-95,44,-110,58,-94),('C',70,-77,44,-62,18,-64),('C',-18,-56,-67,-60,-74,-91),('Z',)],pal,8,420)
 for k,xx in enumerate((-56,40) if not d else (-17,17)):
  dx,dy=gait(t,v,k*math.pi,1.55,d);paw(c,xx,-74,dx,dy,6,pal,True,k==0,d)
 if not rear:
  p(c,[('M',hx-18,-79),('C',hx-7,-94,hx-14,-130,hx-8,-142),('C',hx+5,-153,hx+23,-131,hx+20,-113),('C',hx+19,-96,hx+25,-88,hx+12,-76),('Z',)],cream,5,220)
 else:blob(c,0,-119,21,27,pal,8)
 for k in range(19):
  xx=(-49+k%7*12) if not d else (k%5-2)*8;yy=-98+(k//7)*10
  ell(c,xx,yy,2.5,1.8,'#e9d3b0')
 if not d:blob(c,-69,-90,11,8,cream,6)
 hy=-145+2*math.sin(t*4)+2*m;ears(c,hx,hy-9,pal,t,'point',rear)
 for sg in (-1,1):
  bx=hx+sg*12
  stroke(c,[('M',bx,hy-17),('C',bx+sg*11,hy-37,bx+sg*24,hy-46,bx+sg*22,hy-64)],'#a18669',4)
  stroke(c,[('M',bx+sg*16,hy-43),('L',bx+sg*32,hy-50)],'#a18669',3)
  stroke(c,[('M',bx+sg*10,hy-34),('L',bx+sg*5,hy-51)],'#a18669',3)
 blob(c,hx,hy,22,24,pal,9,230)
 if not rear:
  mx=hx+(0 if d else 15);blob(c,mx,hy+12,17,10,cream,8);eyes(c,hx,hy-6,t,d,r=6);ell(c,mx+3,hy+8,6,4,'#4d352b');mouth(c,mx,hy+18,m,8)
 c.restore()
def boar(c,x,y,t,z,v,m,view):
 d=view in ('front','rear');rear=view=='rear';pal=('#a69c8b','#736d62','#3a3835');dark=('#746b5f','#4e4942','#292827')
 begin(c,x,y,z,view,66)
 for k,xx in enumerate((-32,29) if not d else (-27,27)):
  dx,dy=gait(t,v,k*math.pi+math.pi,1.6,d);paw(c,xx,-52,dx,dy-8,8,dark,True,k==0,d)
 if d:blob(c,0,-69,39,45,pal,6,500)
 else:p(c,[('M',-73,-62),('C',-78,-114,-36,-128,1,-117),('C',48,-122,70,-96,65,-67),('C',60,-42,-52,-36,-73,-62),('Z',)],pal,7,680)
 for k,xx in enumerate((-49,38) if not d else (-21,21)):
  dx,dy=gait(t,v,k*math.pi,1.6,d);paw(c,xx,-55,dx,dy,9,dark,True,k==0,d)
 hx=0 if d else 50;hy=-82+2.5*math.sin(t*3)+2*m
 for k in range(12):
  xx=(-58+k*9 if not d else -28+k*5)
  stroke(c,[('M',xx,-110),('L',xx-5,-122-4*math.sin(k+t))],'#393934',1.8)
 ears(c,hx,hy-18,dark,t,'point',rear);blob(c,hx,hy,32,32,pal,9,450)
 if rear:
  stroke(c,[('M',0,-74),('C',18,-59,18,-45,2,-43)],'#4b463f',5)
 else:
  mx=hx+(0 if d else 32);my=hy+19
  p(c,[('M',hx-15,hy-7),('C',hx+12,hy-8,mx+17,my-17,mx+19,my),('C',mx+17,my+18,mx-21,my+21,hx-16,hy+21),('Z',)],pal,11,180)
  blob(c,mx,my,20,13,dark,12);ell(c,mx-7,my-1,4,5,'#252423');ell(c,mx+7,my-1,4,5,'#252423')
  eyes(c,hx,hy-8,t,d,r=5);mouth(c,mx,my+15,m,12)
  for sg in (-1,1):
   p(c,[('M',mx+sg*15,my+12),('C',mx+sg*30,my+12,mx+sg*33,my-4,mx+sg*31,my-15),('C',mx+sg*44,my+1,mx+sg*37,my+25,mx+sg*14,my+18),('Z',)],('#fff1cc','#e3c48f','#a78a61'),3,18)
 c.restore()
def tiger_leg(c,xx,dx,dy,pal,cream,hind=False,depth=False):
 # Curved upper limb and lower limb joined at an animated hock/elbow.
 foot=xx+dx;knee=xx+dx*.38+(-10 if hind and not depth else 4 if not depth else 0)
 top=-73;ky=-37+dy*.30
 p(c,[('M',xx-12,top),('C',xx-17,top+16,knee-15,ky-6,knee-9,ky),('C',knee-5,ky+9,foot-10,dy-20,foot-10,dy-7),('C',foot-15,dy+1,foot+13,dy+2,foot+13,dy-5),('C',foot+12,dy-16,knee+8,ky+8,knee+10,ky),('C',knee+15,ky-12,xx+13,top+12,xx+12,top),('Z',)],pal,22,170)
 for a in (.20,.45,.70):
  cx=knee+(foot-knee)*a;cy=ky+(dy-7-ky)*a
  stroke(c,[('M',cx-7,cy-2),('C',cx-2,cy+1,cx+4,cy+2,cx+8,cy-1)],'#493025',2.3)
 blob(c,foot+2,dy-4,12,5.5,cream,12,50)
 for j in range(3):stroke(c,[('M',foot-5+j*5,dy-6),('L',foot-4+j*5,dy-1)],cream[2],.6)
def tiger(c,x,y,t,z,v,m,view):
 d=view in ('front','rear');rear=view=='rear';pal=('#f4bd71','#cf8034','#8e4b23');cream=('#fff4dd','#d9bf9d','#a38d73')
 begin(c,x,y,z,view,76)
 if not d:
  tail=9*math.sin(t*2.6);stroke(c,[('M',-68,-76),('C',-104,-62,-128,-43,-143,-65-tail)],'#ba7132',10)
  for k in range(5):stroke(c,[('M',-85-k*10,-67+k*2),('L',-89-k*10,-76+k*2)],'#493426',4)
 for k,xx in enumerate((-47,45) if not d else (-30,30)):
  dx,dy=gait(t,v,k*math.pi+math.pi,1.35,d);tiger_leg(c,xx,dx,dy-8,('#c08e58','#945c2c','#664024'),cream,k==0,d)
 if d:blob(c,0,-78,40,49,pal,3,330)
 else:p(c,[('M',-77,-84),('C',-71,-112,-28,-113,1,-106),('C',30,-108,65,-118,77,-88),('C',81,-64,55,-47,7,-51),('C',-28,-48,-79,-57,-77,-84),('Z',)],pal,2,540)
 for k in range(8):
  xx=(-65+k*17 if not d else -30+k*8);p(c,[('M',xx,-102),('C',xx+11,-90,xx+4,-73,xx+8,-63),('C',xx+1,-73,xx+3,-89,xx-4,-102),('Z',)],('#5a4230','#372a23','#28221e'),k,12)
 for k,xx in enumerate((-53,44) if not d else (-21,21)):
  dx,dy=gait(t,v,k*math.pi,1.35,d);tiger_leg(c,xx,dx,dy,pal,cream,k==0,d)
 hx=0 if d else 63;hy=-112+2*math.sin(t*math.tau*1.35)*min(1,v/65)
 ears(c,hx,hy-17,('#d99f61','#7c563c','#302a25'),t,rear=rear);blob(c,hx,hy,34,34,pal,8,450)
 for sg in (-1,1):
  for j in range(3):stroke(c,[('M',hx+sg*(12+j*6),hy-29+j*9),('C',hx+sg*(19+j*5),hy-20+j*9,hx+sg*18,hy-13+j*9,hx+sg*26,hy-9+j*9)],'#312a26',3)
 if not rear:
  mx=hx+(0 if d else 10);blob(c,mx,hy+14,26,17,cream,11,160);eyes(c,hx,hy-5,t,d,iris='#ad7e35',r=7);ell(c,mx,hy+8,9,6,'#754838');mouth(c,mx,hy+25,m,13)
 else:stroke(c,[('M',0,-80),('C',12,-66,15*math.sin(t*3),-43,16*math.sin(t*3),-34)],'#9f592c',8)
 c.restore()
def bear(c,x,y,t,z,v,m,view):
 d=view in ('front','rear');rear=view=='rear';pal=('#b18b62','#795333','#483023');cream=('#d8b78b','#a77a50','#715034')
 begin(c,x,y,z,view,75)
 for k,xx in enumerate((-36,33) if not d else (-32,32)):
  dx,dy=gait(t,v,k*math.pi+math.pi,1.05,d);paw(c,xx,-71,dx,dy-8,12,('#947355','#62452f','#3a2a20'),False,k==0,d)
 if d:blob(c,0,-83,49,58,pal,3,640)
 else:p(c,[('M',-81,-83),('C',-86,-117,-61,-132,-25,-125),('C',14,-140,55,-126,78,-95),('C',99,-60,55,-44,9,-49),('C',-24,-47,-75,-48,-81,-83),('Z',)],pal,2,950)
 for k,xx in enumerate((-53,40) if not d else (-23,23)):
  dx,dy=gait(t,v,k*math.pi,1.05,d);paw(c,xx,-73,dx,dy,14,pal,False,k==0,d)
 hx=0 if d else 55;hy=-115+3*math.sin(t*3)*min(1,v/60)+1.5*math.sin(t*2)
 ears(c,hx,hy-19,pal,t,rear=rear);blob(c,hx,hy,36,36,pal,9,500)
 if not rear:
  mx=hx+(0 if d else 14);blob(c,mx,hy+14,22,18,cream,6,220);eyes(c,hx,hy-8,t,d,r=5.7);ell(c,mx,hy+8,11,7,'#332824');mouth(c,mx,hy+24,m,11)
 else:blob(c,0,-57,13,12,pal,2)
 c.restore()
def crocodile(c,x,y,t,z,v,m,view):
 d=view in ('front','rear');rear=view=='rear';pal=('#a9bb7f','#607e4b','#334e34');cream=('#e1d49b','#b5a371','#766c49')
 begin(c,x,y,z,view,76)
 k=min(1,v/65);sway=10*math.sin(t*4)
 if not d:
  p(c,[('M',-48,-43),('C',-101,-56,-142,-30+sway,-174,-31+sway),('C',-139,-12+sway,-90,-18,-48,-18),('Z',)],pal,2,100)
 else:stroke(c,[('M',0,-32),('C',sway,-27,-sway,-12,0,0)],pal[1],18)
 for j,xx in enumerate((-36,29) if not d else (-27,27)):
  dx,dy=gait(t,v,j*math.pi,1.45,d);paw(c,xx,-30,dx,dy-6,9,pal,False,j==0,d)
 if d:blob(c,0,-42,36,35,pal,3)
 else:p(c,[('M',-67,-40),('C',-51,-74,43,-77,65,-42),('C',75,-18,23,-14,-27,-17),('C',-52,-13,-72,-24,-67,-40),('Z',)],pal,2,240)
 for j,xx in enumerate((-49,36) if not d else (-19,19)):
  dx,dy=gait(t,v,j*math.pi+math.pi,1.45,d);paw(c,xx,-32,dx,dy,11,pal,False,j==0,d)
 for j in range(10):
  xx=(-58+j*12 if not d else -26+j*5)
  shape(c,[('M',xx,-57),('L',xx+5,-68),('L',xx+12,-57),('Z',)],'#435e3b')
 hx=0 if d else 53;hy=-54+1.5*math.sin(t*3);blob(c,hx,hy,33,31,pal,8,150)
 if not rear:
  mx=hx+(0 if d else 40);w=36 if d else 45
  blob(c,mx,hy+23+9*m,w,13,cream,4,120)
  if m>.04:ell(c,mx,hy+17,w*.88,3+8*m,'#4a3028')
  blob(c,mx,hy+8,w,15,pal,5,200)
  for j in range(7):shape(c,[('M',mx-w*.75+j*w*.24,hy+17),('L',mx-w*.66+j*w*.24,hy+23+4*m),('L',mx-w*.57+j*w*.24,hy+17),('Z',)],'#f3e5c7')
  for sg in (-1,1):ell(c,mx+sg*12,hy+2,4,2.8,'#32472c')
  eyes(c,hx,hy-12,t,d,iris='#c6ae3e',r=8)
 c.restore()
def snake(c,x,y,t,z,v,m,view):
 depth=view in ('front','rear');rear=view=='rear'
 pal=('#d4e68a','#88aa4b','#486631')
 c.save();c.translate(x,y);c.scale(-z if view=='left' else z,z)
 k=min(1,max(0,v)/60);q=t*math.tau*1.5
 # One continuous centreline from a fine tail to the raised head, in ground perspective.
 pts=[]
 for j in range(70):
  u=j/69
  if depth:
   yy=-62*u if rear else -62*(1-u)
   xx=34*math.sin(u*math.tau*1.65-q)*(.4+.6*k)*(1-u)
  else:
   xx=-166+166*u;yy=-10+7*math.sin(u*math.tau*1.8-q)*(.5+.5*k)
  if u>.78:
   a=(u-.78)/.22
   xx=xx*(1-a)+5*a;yy=yy*(1-a)+(-48+2*math.sin(t*3))*a
  pts.append((xx,yy))
 # Offset both edges using local tangents: no blunt end, no separate hanging neck.
 widths=[1.0+11.5*(j/69)**.65 for j in range(70)]
 edges=[[],[]]
 for j,(xx,yy) in enumerate(pts):
  ax,ay=pts[max(0,j-1)];bx,by=pts[min(69,j+1)]
  norm=max(.001,math.hypot(bx-ax,by-ay));nx=-(by-ay)/norm;ny=(bx-ax)/norm
  for i,sg in enumerate((-1,1)):edges[i].append((xx+sg*nx*widths[j],yy+sg*ny*widths[j]))
 contour=edges[0]+edges[1][::-1]
 ops=[('M',*contour[0])]+[('L',*q) for q in contour[1:]]+[('Z',)]
 p(c,ops,pal,11,180)
 for j in range(3,66,3):
  xx,yy=pts[j];ax,ay=pts[j-1];bx,by=pts[j+1];ang=math.atan2(by-ay,bx-ax)
  c.save();c.translate(xx,yy);c.rotate(ang)
  for sg in (-1,1):
   stroke(c,[('M',-3,sg*widths[j]*.76),('C',2,sg*widths[j]*.72,4,sg*widths[j]*.25,1,0)],'#65863a',.65)
  c.restore()
 hx,hy=pts[-1]
 c.save();c.translate(hx,hy);c.rotate(.045*math.sin(t*3))
 p(c,[('M',-22,-3),('C',-31,-28,-12,-34,0,-25),('C',13,-35,32,-20,29,-3),('C',29,17,12,25,0,21),('C',-18,25,-29,10,-22,-3),('Z',)],pal,6,150)
 if not rear:
  mx=0 if depth else 8
  eyes(c,0,-8,t,depth,iris='#a99132',r=8)
  blob(c,mx,9,20,10,('#edf2a0','#c5d773','#839c46'),7,60)
  for sg in (-1,1):ell(c,mx+sg*4,7,1.7,2,'#41552b')
  mouth(c,mx,16,m,12)
  if m<.05 and t%3.4<.23:stroke(c,[('M',mx,17),('L',mx+12,22),('L',mx+17,19)],'#b65e63',1.5)
 c.restore();c.restore()
def parrot(c,x,y,t,z,v,m,view):
 d=view in ('front','rear');rear=view=='rear';pal=('#b4cf66','#6b963d','#365d36');blue=('#75c7bb','#3d8c86','#285365')
 c.save();c.translate(x,y);c.scale(-z if view=='left' else z,z)
 k=min(1,max(0,v)/50);flap=math.sin(t*math.tau*3.4)*k
 # Toes grip when perched, tuck behind the body during flight.
 for sg in (-1,1):
  fx=sg*8;fy=39-15*k
  stroke(c,[('M',fx,24),('C',fx,30,fx-3,fy-5,fx,fy)],'#79654b',3)
  for j in (-1,0,1):stroke(c,[('M',fx,fy),('L',fx+j*4+4,fy+2)],'#79654b',1.5)
 for j in range(5):
  p(c,[('M',-10+j*3,4),('C',-25+j*5,20,-42+j*6,43,-47+j*6,54),('C',-31+j*5,48,-8+j*5,30,2+j*3,5),('Z',)],blue,j,50)
 blob(c,0,0,25,37,pal,1,280)
 if not rear:blob(c,9,6,16,26,('#f7d886','#dcb04b','#ad7034'),2,190)
 for sg in ((-1,1) if d else (-1,)):
  c.save();c.translate(sg*13,-9);c.rotate(sg*(flap*1.05+(1-k)*1.15))
  p(c,[('M',0,-8),('C',sg*21,-22,sg*48,-17,sg*62,1),('C',sg*38,15,sg*20,31,0,23),('Z',)],pal,3,180)
  for j in range(7):
   blob(c,sg*(17+j*5),12+j*.6,5,16,blue,j,35)
  c.restore()
 hx=(0 if d else 17)+2*math.sin(t*2.7);hy=-39+2*math.sin(t*3);blob(c,hx,hy,23,25,pal,5,220)
 if not rear:
  eyes(c,hx,hy-4,t,d,iris='#ae8a35',r=7);bx=hx+(0 if d else 18)
  p(c,[('M',bx-6,hy-3),('C',bx+24,hy-16,bx+28,hy+10,bx+9,hy+21),('C',bx+15,hy+5,bx+1,hy+6,bx-6,hy-3),('Z',)],('#f4d17c','#d09b36','#956128'),8,35)
  if m>.04:ell(c,bx+4,hy+16,8,2+5*m,'#4d392f')
 c.restore()
def peacock(c,x,y,t,z,v,m,view):
 d=view in ('front','rear');rear=view=='rear';pal=('#68a8db','#235c9f','#172e65');green=('#81ba77','#327a5e','#245243')
 begin(c,x,y,z,view,47)
 # Train trails behind the rump during locomotion; a display opens only at rest.
 display=max(0,min(1,(t-8.2)/1.5)) if v<1 and view=='front' else 0
 for j in range(23):
  u=(j-11)/11
  a=(1-display)*(-1.30+.12*u if not d else .12*u)+display*u*1.23
  c.save();c.translate(-15 if not d else 0,-39);c.rotate(a)
  L=105+14*(1-abs(u));W=6+4*display
  p(c,[('M',-3,0),('C',-W,-L*.40,-W*1.5,-L*.85,0,-L),('C',W*1.5,-L*.85,W,-L*.40,3,0),('Z',)],green,j,55)
  stroke(c,[('M',0,0),('L',0,-L+8)],'#649b62',.7)
  blob(c,0,-L+16,7,10,('#d7a65c','#bf9148','#6c7747'),3,12);blob(c,0,-L+16,4.5,6,('#499abe','#295a9b','#233b6d'),4,5);ell(c,0,-L+16,2.5,4,'#182a59');c.restore()
 for i,sg in enumerate((-1,1)):
  dx,dy=gait(t,v,i*math.pi,1.6,d)
  hip=sg*9 if d else sg*7;ank=hip+dx
  knee=hip-5+dx*.25
  stroke(c,[('M',hip,-40),('C',hip,-28,knee,-24,knee,-18),('L',ank,dy-3)],'#765439',5)
  for k in (-1,0,1):stroke(c,[('M',ank,dy-3),('L',ank+k*4+5,dy)],'#886340',2)
 bob=2*math.sin(t*math.tau*1.6)*min(1,v/60)
 c.translate(0,bob)
 blob(c,0,-45,29,33,pal,6,200)
 for sg in (-1,1) if d else (-1,):
  c.save();c.translate(sg*13,-49);c.rotate(.035*math.sin(t*3+sg))
  p(c,[('M',-13,-9),('C',-21,14,-7,33,15,18),('C',19,2,12,-14,-13,-9),('Z',)],green,7,160)
  for j in range(5):stroke(c,[('M',-8+j*4,1),('L',-11+j*4,18)],'#3d6e57',.8)
  c.restore()
 hx=0 if d else 15;hx+=2*math.sin(t*3.2)
 p(c,[('M',hx-14,-50),('C',hx-20,-78,hx-12,-103,hx-6,-112),('C',hx+4,-125,hx+18,-109,hx+13,-84),('C',hx+9,-63,hx+19,-50,hx+15,-39),('Z',)],pal,8,190)
 blob(c,hx,-112,16,20,pal,9,120)
 for j in range(5):
  xx=hx+(j-2)*5+2*math.sin(t*4+j*.3);stroke(c,[('M',hx,-128),('L',xx,-150)],'#526e81',1.3);ell(c,xx,-150,3,4,'#266c9f')
 if not rear:
  eyes(c,hx,-115,t,d,r=5.5);bx=hx+(0 if d else 13)
  shape(c,[('M',bx-5,-107),('L',bx+19,-102),('L',bx-4,-97-4*m),('Z',)],'#d1a051','#8e692f',.8)
 c.restore()
RIGS={'deer':deer,'boar':boar,'tiger':tiger,'bear':bear,'crocodile':crocodile,'snake':snake,'parrot':parrot,'peacock':peacock}
