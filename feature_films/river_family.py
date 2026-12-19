"""Run python3 river_family.py on Linux with python3-cairo, python3-numpy and ffmpeg installed. Uses sibling river_scene.py."""
from river_scene import *
import math
class h:
    def start(c,x,y,face,z):
        c.save();c.translate(x,y);c.scale(face*z,z)
def shape(c,cmd,fill,stroke=None,w=1):
    for k,*p in cmd:
        dict(M=c.move_to,L=c.line_to,C=c.curve_to,Z=c.close_path)[k](*p)
    if fill:c.set_source_rgb(*rgb(fill));c.fill_preserve()
    if stroke:c.set_source_rgb(*rgb(stroke));c.set_line_width(w);c.stroke()
    c.new_path()
def ell(c,x,y,w,h,f,s=None,l=1):
    c.save();c.translate(x,y);c.scale(w,h);c.arc(0,0,1,0,2*pi);c.restore()
    shape(c,[],f,s,l)
def shaded(c,x,y,rx,ry,light,mid,dark,edge,rot=0):
 c.save();c.translate(x,y);c.rotate(rot);c.scale(rx,ry)
 g=cairo.RadialGradient(-.30,-.38,.04,0,0,1.12)
 for p,col in [(0,light),(.57,mid),(1,dark)]:
  g.add_color_stop_rgb(p,*[int(col[k:k+2],16)/255 for k in (1,3,5)])
 c.arc(0,0,1,0,math.tau);c.set_source(g);c.fill_preserve();c.restore()
 c.set_source_rgb(*[int(edge[k:k+2],16)/255 for k in (1,3,5)]);c.set_line_width(1.1);c.stroke()
import multiprocessing as mp,sys
def smooth(x):
    x=max(0,min(1,x))
    return x*x*(3-2*x)
def elephant_reference(c,x,y,t,face,z,v,m=0):
 # Original procedural art, no raster images or AI inference.
 h.start(c,x,y,face,z)
 c.set_line_cap(cairo.LINE_CAP_ROUND);c.set_line_join(cairo.LINE_JOIN_ROUND)
 edge='#554941';mid='#9b8b7e';light='#cdbeb0';dark='#65594e'
 def skin(cmd,bounds,hi=light,base=mid,lo=dark):
  shape(c,cmd,None,edge,1.1)
  # shape() clears or strokes the path, so rebuild it explicitly for clipping.
  c.new_path()
  for op,*p in cmd:
   if op=='M':c.move_to(*p)
   elif op=='C':c.curve_to(*p)
   elif op=='L':c.line_to(*p)
   else:c.close_path()
  c.save();c.clip()
  ax,ay,bx,by=bounds
  g=cairo.LinearGradient(ax,ay,bx,by)
  for q,col in [(0,hi),(.48,base),(1,lo)]:g.add_color_stop_rgb(q,*[int(col[k:k+2],16)/255 for k in (1,3,5)])
  c.set_source(g);c.paint()
  rng=random.Random(71)
  for k in range(240):
   xx=rng.uniform(-115,185);yy=rng.uniform(-180,4)
   c.set_source_rgba(.24,.18,.14,.21);c.set_line_width(.42)
   c.move_to(xx,yy);c.curve_to(xx+3,yy-2,xx+6,yy+2,xx+9,yy);c.stroke()
   c.set_source_rgba(.94,.87,.75,.12);c.move_to(xx,yy+1);c.curve_to(xx+3,yy-1,xx+6,yy+3,xx+9,yy+1);c.stroke()
  c.restore()
 def leg(xx,phase,far):
  q=(t/1.05+phase)%1;strength=min(1,max(0,v)/55)
  dx=16*strength*math.sin(math.tau*q);lift=9*strength*max(0,math.sin(math.tau*q))
  foot=xx+dx;fy=-lift
  if not far:
   c.push_group()
  skin([('M',xx-16,-91),('C',xx-21,-66,foot-15,-32,foot-17,fy-12),('C',foot-22,fy-1,foot-9,fy+1,foot+14,fy),('C',foot+21,fy-2,foot+17,fy-13,foot+16,fy-24),('C',foot+11,-54,xx+24,-75,xx+19,-91),('Z',)],(xx-20,-80,xx+25,0), '#9c8d80' if far else light,'#786b60' if far else mid,dark)
  if not far:
   c.pop_group_to_source()
   blend=cairo.LinearGradient(0,-91,0,-65)
   blend.add_color_stop_rgba(0,0,0,0,0)
   blend.add_color_stop_rgba(1,0,0,0,1)
   c.mask(blend)
  for k in range(3):ell(c,foot-10+k*9,fy-4,4,4,'#c8b7a4',edge,.65)
  for k in range(4):
   yy=fy-15-k*5;shape(c,[('M',foot-12,yy),('C',foot-5,yy+3,foot+7,yy+3,foot+12,yy)],None,'#77695d',.75)
 # Tail attaches behind the rump and follows the body.
 sway=8*math.sin(t*2)
 shape(c,[('M',-87,-112),('C',-116,-97,-109+sway,-61,-108+sway,-40)],None,dark,4)
 shaded(c,-108+sway,-36,5,12,'#8a7560','#54443a','#392e27',edge,.15)
 leg(-37,.5,True);leg(52,0,True)
 skin([('M',-92,-98),('C',-106,-133,-77,-167,-37,-164),('C',8,-174,53,-150,67,-118),('C',83,-75,37,-61,-12,-65),('C',-61,-58,-96,-67,-92,-98),('Z',)],(-50,-170,10,-59))
 leg(-68,0,False);leg(18,.5,False)
 # Far ear, head and near ear are individually attached.
 skin([('M',64,-160),('C',110,-184,141,-149,125,-111),('C',110,-91,88,-107,71,-132),('Z',)],(75,-168,125,-100),'#c0a095','#a77f72','#705950')
 skin([('M',34,-145),('C',36,-177,80,-186,104,-164),('C',127,-147,126,-111,103,-96),('C',80,-80,46,-96,34,-119),('Z',)],(55,-176,112,-92))
 c.save();c.translate(44,-145);c.rotate(.115*math.sin(t*2.1))
 skin([('M',12,-15),('C',-26,-45,-60,-34,-61,-4),('C',-66,29,-37,59,-9,55),('C',15,50,30,13,12,-15),('Z',)],(-50,-28,15,48),'#d6b6a5','#b58c7f','#7a6258')
 for k in range(7):
  yy=-17+k*8;shape(c,[('M',-45,yy),('C',-25,yy-7,-14,yy+4,-5,yy+12)],None,'#967267',.8)
 c.restore()
 # Expressive eye, brow, smile and ivory tusk.
 blink=min(abs(t-b) for b in (1.05,3.87,6.84))
 opening=min(1,max(.07,blink/.12))
 ell(c,88,-145,11,9*opening,'#f6e7d2',edge,1.2)
 if opening>.25:
  ell(c,91,-145,5.8,7*opening,'#74492e');ell(c,92,-145,3,4.8*opening,'#29221e');ell(c,89,-148,2,2*opening,'#ffffff')
 shape(c,[('M',76,-157),('C',84,-163,93,-161,100,-156)],None,edge,2.4)
 if m>.06:ell(c,99,-112,12,2+5*m,'#68433e',edge,1)
 else:shape(c,[('M',89,-111),('C',94,-105,101,-105,108,-110)],None,edge,1.5)
 shape(c,[('M',96,-119),('C',101,-95,115,-86,129,-92),('C',115,-91,111,-107,107,-121),('Z',)],'#f5e7ca','#ad9880',1)

 delay=0 if face==1 else .58
 time=t-delay
 q=smooth((time-.42-delay)/1.92)*(1-smooth((time-5.04+delay*.4)/1.84))
 target=445-47*sin(pi*max(0,min(1,(time-2.91)/2.05)))**2
 tx=(151+5*sin(t*2))*(1-q)+q*((659 if face==1 else 675)-x)*face/z
 ty=(-53+5*cos(t*3))*(1-q)+q*(target-y)/z
 bend=-39+5*q
 skin([('M',105,-150),('C',127,-150,129,-119,126,-96),
       ('C',122,bend-21,tx-14,bend-9,tx-8,ty),
       ('C',tx-7,ty-11,tx+9,ty-11,tx+8,ty+2),
       ('C',tx+5,bend+22,103,bend+13,103,-80),
       ('C',101,-99,104,-116,97,-129),('Z',)],(105,-148,155,-32))
 for k in range(9):
  yy=-136+k*7;xx=112+max(0,k-6)*.55
  shape(c,[('M',xx-7,yy),('C',xx,yy+3,xx+8,yy+3,xx+13,yy)],None,'#77695d',.8)
 ell(c,tx,ty-4,4.2,2.7,'#504238')
 c.restore()
class Family(Ravine):
    def forest(self):
        self.c.save()
        self.c.identity_matrix()
        self.c.set_source_surface(bg.s,0,0)
        self.c.paint()
        self.c.restore()
        self.r.setstate(bg.r.getstate())
    def cliff(self,shore):
        rng=random.Random(89)
        for x,y,h,w,d in [(922,140,147,117,-26),(804,306,154,44,-42),(891,306,154,96,-35),(966,306,154,25,-13)]:
            for i in range(98):
                q=rng.uniform(-.49,.49)
                p=(rng.random()+self.t*.86)%1
                r=min(1,p+rng.uniform(.03,.124))
                dx=d+q*w*.32
                self.path('ffffff' if i%3 else '83c8d6',[(x+w*q+dx*v**1.4,y+h*v*v) for v in (p,(p+r)/2,r)],sin(pi*p)*.55,rng.uniform(.6,3))
            for i in range(42):
                p=(rng.random()+self.t*1.74)%1
                self.haze(x+d+rng.uniform(-.66,.66)*w,y+h-4-75*p*(1-p),9,8,'ffffff',.55*sin(pi*p))
    def ripples(self,x,y,w,h,n,col):
        super().ripples(x+5*sin(2*self.t+x),y+1.3*cos(self.t*3+x),w,h,n,col)
    def wade(self,draw,x,feet,depth):
        super().wade(lambda c,a,b:elephant_reference(c,a,b,self.t+.58,-1,1.22,0),896,558,31)
        super().wade(draw,x,feet,depth)
        for i in range(20):
            u=0.16*self.t+i*1.83
            self.haze(120+i*53+28*sin(u*3),145+95*sin(u*1.7),4,4,'fffbb5',.65*sin(u*7)**2)
def frame(k):
    t=k/24
    s=Family(t,seed=93).render(lambda c,x,y:elephant_reference(c,x,y,t,1,1.96,0),310,625,53)
    return bytes(s.get_data())

def score():
    import numpy as np,wave
    sr=48000
    t=np.arange(sr*8)/sr
    rng=np.random.default_rng(75)
    out=[]
    for side in [-1,1]:
     f=np.fft.rfftfreq(len(t),1/sr)
     waterfall=np.fft.irfft(np.fft.rfft(rng.normal(size=len(t)))*(1+(f/490)**1.2)**-.67*(1-np.exp(-f/80)))
     s=waterfall*(.096+.008*np.sin(t*3+side))
     for start,base,pan in [(.24,2200,1),(1.49,1560,-1),(5.47,1940,-1),(6.62,2280,1)]:
      for i in range(3):
       a=np.clip((t-start-.184*i)/.14,0,1)
       phase=2*np.pi*.14*((base+110*i)*a+560*a*a-595*a**3)
       s+=.034*(1+side*pan*.45)*np.sin(phase)*np.sin(np.pi*a)**2
     for start,n in [(.05,62),(.84,69),(1.7,73),(2.44,76),(2.97,78),(3.04,66),(3.85,81),(4.93,76),(5.65,73),(6.24,69),(6.78,74)]:
      a=np.maximum(0,t-start)
      phase=2*np.pi*440*2**((n-69)/12)*a
      s+=.067*(1-np.exp(-a*90))*np.exp(-a*2.3)*(np.sin(phase)+.29*np.sin(phase*2)+.15*np.sin(phase*4.01)*np.exp(-a*5))
     out.append(s*np.clip(t*6,0,1)*np.clip((8-t)*1.95,0,1))
    with wave.open('river.wav','w') as w:
     w.setparams((2,2,sr,0,'NONE','NONE'))
     w.writeframes((np.array(out).T*55000).clip(-32767,32767).astype('<i2').tobytes())

if __name__ == '__main__':
    import subprocess
    score()
    bg=Ravine(0,seed=93)
    bg.forest()
    bg.cliff(460)
    cmd="ffmpeg -y -loglevel error -f rawvideo -pix_fmt bgra -s 1920x1080 -r 24 -i - -i river.wav -c:v libx264 -threads 4 -crf 17 -preset veryfast -pix_fmt yuv420p -c:a aac -b:a 192k -movflags +faststart River-Family.mp4"
    with mp.get_context("fork").Pool(5) as pool, subprocess.Popen(cmd.split(),stdin=subprocess.PIPE) as encoder:
        for data in pool.imap(frame,range(192)):
            encoder.stdin.write(data)
    if encoder.returncode:
        raise SystemExit(encoder.returncode)
