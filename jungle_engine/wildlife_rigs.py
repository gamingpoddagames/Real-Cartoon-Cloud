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
 k=min(1,max(0,v)/75);q=t*math.tau*rate+phase
 return (0 if depth else 18*k*math.cos(q),-13*k*max(0,math.sin(q)))
def paw(c,x,y,dx,dy,w,pal,hoof=False):
 fx=x+dx
 p(c,[('M',x-w,y),('C',x-w*1.25,y*.65,fx-w*.65,dy-18,fx-w,dy-7),('C',fx-w*1.3,dy,fx+w,dy+1,fx+w*1.3,dy-4),('C',fx+w,dy-17,fx+w*.55,y*.5,x+w,y),('Z',)],pal,10,100)
 if hoof:
  p(c,[('M',fx-w,dy-8),('L',fx+w,dy-8),('L',fx+w*1.25,dy),('L',fx-w*1.25,dy),('Z',)],('#83786b','#494137','#302d29'),2,20)
  stroke(c,[('M',fx,dy-7),('L',fx,dy)],'#2b2927',.8)
 else:
  for k in (-1,0,1):stroke(c,[('M',fx+k*w*.52,dy-5),('L',fx+k*w*.52,dy-1)],pal[2],.8)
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
 for k,xx in enumerate((-50,42) if not d else (-24,24)):
  dx,dy=gait(t,v,k*math.pi+math.pi,1.55,d);paw(c,xx,-73,dx,dy-8,5,('#a57d57','#825332','#583924'),True)
 if d:blob(c,0,-81,31,45,pal,7,250)
 else:p(c,[('M',-74,-91),('C',-71,-117,-42,-116,-16,-105),('C',14,-95,44,-110,58,-94),('C',70,-77,44,-62,18,-64),('C',-18,-56,-67,-60,-74,-91),('Z',)],pal,8,420)
 for k,xx in enumerate((-56,40) if not d else (-17,17)):
  dx,dy=gait(t,v,k*math.pi,1.55,d);paw(c,xx,-74,dx,dy,6,pal,True)
 if not rear:
  p(c,[('M',hx-18,-79),('C',hx-7,-94,hx-14,-130,hx-8,-142),('C',hx+5,-153,hx+23,-131,hx+20,-113),('C',hx+19,-96,hx+25,-88,hx+12,-76),('Z',)],cream,5,220)
 else:blob(c,0,-119,21,27,pal,8)
 for k in range(19):
  xx=(-49+k%7*12) if not d else (k%5-2)*8;yy=-98+(k//7)*10
  ell(c,xx,yy,2.5,1.8,'#e9d3b0')
 if not d:blob(c,-69,-90,11,8,cream,6)
 hy=-145;ears(c,hx,hy-9,pal,t,'point',rear)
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
 for k,xx in enumerate((-43,40) if not d else (-27,27)):
  dx,dy=gait(t,v,k*math.pi+math.pi,1.6,d);paw(c,xx,-52,dx,dy-8,8,dark,True)
 if d:blob(c,0,-69,39,45,pal,6,500)
 else:p(c,[('M',-73,-62),('C',-78,-114,-36,-128,1,-117),('C',48,-122,70,-96,65,-67),('C',60,-42,-52,-36,-73,-62),('Z',)],pal,7,680)
 for k,xx in enumerate((-49,38) if not d else (-21,21)):
  dx,dy=gait(t,v,k*math.pi,1.6,d);paw(c,xx,-55,dx,dy,9,dark,True)
 hx=0 if d else 50;hy=-82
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
def tiger(c,x,y,t,z,v,m,view):
 d=view in ('front','rear');rear=view=='rear';pal=('#f4bd71','#cf8034','#8e4b23');cream=('#fff4dd','#d9bf9d','#a38d73')
 begin(c,x,y,z,view,76)
 if not d:
  tail=9*math.sin(t*2.6);stroke(c,[('M',-68,-76),('C',-104,-62,-128,-43,-143,-65-tail)],'#ba7132',10)
  for k in range(5):stroke(c,[('M',-85-k*10,-67+k*2),('L',-89-k*10,-76+k*2)],'#493426',4)
 for k,xx in enumerate((-47,45) if not d else (-30,30)):
  dx,dy=gait(t,v,k*math.pi+math.pi,1.35,d);paw(c,xx,-68,dx,dy-8,10,('#c08e58','#945c2c','#664024'))
 if d:blob(c,0,-78,40,49,pal,3,330)
 else:p(c,[('M',-77,-84),('C',-71,-112,-28,-113,1,-106),('C',30,-108,65,-118,77,-88),('C',81,-64,55,-47,7,-51),('C',-28,-48,-79,-57,-77,-84),('Z',)],pal,2,540)
 for k in range(8):
  xx=(-66+k*17 if not d else -32+k*9);stroke(c,[('M',xx,-102),('C',xx+12,-87,xx+4,-73,xx+8,-63)],'#3a2d26',3.7)
 for k,xx in enumerate((-53,44) if not d else (-21,21)):
  dx,dy=gait(t,v,k*math.pi,1.35,d);paw(c,xx,-70,dx,dy,11,pal)
  for j in range(3):stroke(c,[('M',xx-8+dx*.4,-48+j*10),('L',xx+8+dx*.4,-45+j*10)],'#423027',2.6)
  blob(c,xx+dx,dy-5,11,6,cream,8,40)
 hx=0 if d else 63;hy=-112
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
 for k,xx in enumerate((-48,47) if not d else (-32,32)):
  dx,dy=gait(t,v,k*math.pi+math.pi,1.05,d);paw(c,xx,-71,dx,dy-8,12,('#947355','#62452f','#3a2a20'))
 if d:blob(c,0,-83,49,58,pal,3,640)
 else:p(c,[('M',-81,-83),('C',-86,-117,-61,-132,-25,-125),('C',14,-140,55,-126,78,-95),('C',99,-60,55,-44,9,-49),('C',-24,-47,-75,-48,-81,-83),('Z',)],pal,2,950)
 for k,xx in enumerate((-53,40) if not d else (-23,23)):
  dx,dy=gait(t,v,k*math.pi,1.05,d);paw(c,xx,-73,dx,dy,14,pal)
 hx=0 if d else 55;hy=-115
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
 for j,xx in enumerate((-47,40) if not d else (-27,27)):
  dx,dy=gait(t,v,j*math.pi,1.45,d);paw(c,xx,-30,dx,dy-6,9,pal)
 if d:blob(c,0,-42,36,35,pal,3)
 else:p(c,[('M',-67,-40),('C',-51,-74,43,-77,65,-42),('C',75,-18,23,-14,-27,-17),('C',-52,-13,-72,-24,-67,-40),('Z',)],pal,2,240)
 for j,xx in enumerate((-49,36) if not d else (-19,19)):
  dx,dy=gait(t,v,j*math.pi+math.pi,1.45,d);paw(c,xx,-32,dx,dy,11,pal)
 for j in range(10):
  xx=(-58+j*12 if not d else -26+j*5)
  shape(c,[('M',xx,-57),('L',xx+5,-68),('L',xx+12,-57),('Z',)],'#435e3b')
 hx=0 if d else 53;hy=-54;blob(c,hx,hy,33,31,pal,8,150)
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
 d=view in ('front','rear');rear=view=='rear';pal=('#d4e68a','#88aa4b','#486631')
 c.save();c.translate(x,y);c.scale(-z if view=='left' else z,z)
 k=min(1,v/60);q=t*4*k+.4*math.sin(t*2)
 pts=[]
 for j in range(32):
  u=j/31;xx=(-150+150*u if not d else 35*math.sin(u*math.tau*1.7+q)*(1-u*.5));yy=(-13+10*math.sin(u*math.tau*2-q) if not d else -u*33)
  pts.append((xx,yy))
 line(c,pts,pal[2],23);line(c,pts,pal[1],18)
 for j,(xx,yy) in enumerate(pts[::2]):ell(c,xx,yy-3,5,3,pal[0])
 hx=0;hy=-55+3*math.sin(t*3)
 stroke(c,[('M',0,-14),('C',-7,-24,8,-36,0,hy)],pal[2],27);stroke(c,[('M',0,-14),('C',-7,-24,8,-36,0,hy)],pal[1],21)
 blob(c,hx,hy,27,24,pal,6,65)
 if not rear:
  eyes(c,hx,hy-6,t,d,iris='#a99132',r=8);mx=0 if d else 9
  blob(c,mx,hy+10,19,11,('#edf2a0','#c5d773','#839c46'),7,35);mouth(c,mx,hy+17,m,13)
  for sg in (-1,1):ell(c,mx+sg*4,hy+8,1.6,2,'#41552b')
  if m<.05 and t%3.4<.23:stroke(c,[('M',mx,hy+18),('L',mx+16,hy+23)],'#b65e63',1.5)
 c.restore()
def parrot(c,x,y,t,z,v,m,view):
 d=view in ('front','rear');rear=view=='rear';pal=('#b4cf66','#6b963d','#365d36');blue=('#75c7bb','#3d8c86','#285365')
 c.save();c.translate(x,y);c.scale(-z if view=='left' else z,z)
 k=min(1,v/50);flap=math.sin(t*math.tau*3.4)*k
 for j in range(5):
  p(c,[('M',-10+j*3,4),('C',-25+j*5,20,-42+j*6,43,-47+j*6,54),('C',-31+j*5,48,-8+j*5,30,2+j*3,5),('Z',)],blue,j,50)
 blob(c,0,0,25,37,pal,1,280)
 if not rear:blob(c,9,6,16,26,('#f7d886','#dcb04b','#ad7034'),2,190)
 for sg in ((-1,1) if d else (-1,)):
  c.save();c.translate(sg*13,-9);c.rotate(sg*flap*.95)
  p(c,[('M',0,-8),('C',sg*21,-22,sg*48,-17,sg*62,1),('C',sg*38,15,sg*20,31,0,23),('Z',)],pal,3,180)
  for j in range(7):
   blob(c,sg*(17+j*5),12+j*.6,5,16,blue,j,35)
  c.restore()
 hx=0 if d else 17;hy=-39+2*math.sin(t*3);blob(c,hx,hy,23,25,pal,5,220)
 if not rear:
  eyes(c,hx,hy-4,t,d,iris='#ae8a35',r=7);bx=hx+(0 if d else 18)
  p(c,[('M',bx-6,hy-3),('C',bx+24,hy-16,bx+28,hy+10,bx+9,hy+21),('C',bx+15,hy+5,bx+1,hy+6,bx-6,hy-3),('Z',)],('#f4d17c','#d09b36','#956128'),8,35)
  if m>.04:ell(c,bx+4,hy+16,8,2+5*m,'#4d392f')
 c.restore()
def peacock(c,x,y,t,z,v,m,view):
 d=view in ('front','rear');rear=view=='rear';pal=('#68a8db','#235c9f','#172e65');green=('#81ba77','#327a5e','#245243')
 begin(c,x,y,z,view,47)
 spread=.84+.12*math.sin(t*1.8)
 for j in range(19):
  a=(j-9)*.10*spread+(.58 if not d else 0)
  c.save();c.translate(-12 if not d else 0,-31);c.rotate(a)
  p(c,[('M',-5,0),('C',-15,-44,-14,-98,0,-112),('C',18,-96,16,-41,5,0),('Z',)],green,j,90)
  blob(c,0,-90,9,13,('#d7a65c','#bf9148','#6c7747'),3,12);blob(c,0,-90,5.5,8,('#499abe','#295a9b','#233b6d'),4,5);ell(c,0,-90,3,5,'#182a59');c.restore()
 for sg in (-1,1):
  dx,dy=gait(t,v,sg*math.pi*.5,1.6,d);stroke(c,[('M',sg*9,-35),('L',sg*9+dx*.4,-16),('L',sg*9+dx,dy)],'#886340',4)
  for k in (-1,0,1):stroke(c,[('M',sg*9+dx,dy),('L',sg*9+dx+k*5+4,dy+1)],'#886340',2)
 blob(c,0,-45,27,33,pal,6,200)
 if not rear:blob(c,-13,-46,16,24,green,7,150)
 hx=0 if d else 15
 p(c,[('M',hx-14,-50),('C',hx-20,-78,hx-12,-103,hx-6,-112),('C',hx+4,-125,hx+18,-109,hx+13,-84),('C',hx+9,-63,hx+19,-50,hx+15,-39),('Z',)],pal,8,190)
 blob(c,hx,-112,16,20,pal,9,120)
 for j in range(5):
  xx=hx+(j-2)*5+2*math.sin(t*4);stroke(c,[('M',hx,-128),('L',xx,-150)],'#526e81',1.3);ell(c,xx,-150,3,4,'#266c9f')
 if not rear:
  eyes(c,hx,-115,t,d,r=5.5);bx=hx+(0 if d else 13)
  shape(c,[('M',bx-5,-107),('L',bx+19,-102),('L',bx-4,-97-4*m),('Z',)],'#d1a051','#8e692f',.8)
 c.restore()
RIGS={'deer':deer,'boar':boar,'tiger':tiger,'bear':bear,'crocodile':crocodile,'snake':snake,'parrot':parrot,'peacock':peacock}
