"""A dialogue-free acting study using the channel's actual vector rabbit."""
import math,os,sys
from pathlib import Path
from math import sin,cos,pi
sys.path[:0]=[str(Path(__file__).resolve().parents[1]/d) for d in ('feature_films','jungle_engine')]
from painted_forest import jungle_world
from rabbit_rig import rabbit,oval
out,N,F,W=sys.argv[1:];N,F,W=map(int,(N,F,W));os.makedirs(out,exist_ok=True)
for k in range(N):
 t=k/F;a=t*2*pi/5
 x=846+122*cos(a);y=324-103*sin(2*a)-13*cos(5*a)
 s,c=jungle_world(0,t)
 c.save()
 c.translate(530,625);c.scale(1.06+.12*(1-cos(a/2)),1.06+.12*(1-cos(a/2)));c.translate(-530,-625)
 rabbit(c,495,620,t,2.02,0,0,'right',focus=(.73+.19*cos(a),(y-400)/580))
 c.restore()
 c.save();c.translate(x,y);c.rotate(.27*sin(a)-.29)
 for d in [-1,1]:
  c.save();c.scale(d*(.12+.88*abs(cos(3.1*pi*t))),1)
  for X,Y,R,H in [(23,-14,23,18),(16,12,16,12)]:
   oval(c,X,Y,R,H,'#142544');oval(c,X,Y,R*.82,H*.77,'#08accb');oval(c,X*1.44,Y,4,3,'#ffe9ab')
  c.restore()
 oval(c,0,0,4,19,'#251732');c.restore()
 s.write_to_png(os.path.join(out,'%04d.png'%k))
