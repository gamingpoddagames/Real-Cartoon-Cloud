"""Reusable deterministic material and irregular rock geometry for procedural 2D scenes."""
import math,random,cairo
from freeform_drawing import trace,smooth,ink
def polygon(c,pts):
 c.new_path();c.move_to(*pts[0])
 for p in pts[1:]:c.line_to(*p)
 c.close_path()
def rock(c,x,y,w,h,seed=1):
 r=random.Random(seed)
 pts=[(x+math.cos(a)*w*r.uniform(.76,1.08),y+math.sin(a)*h*r.uniform(.78,1.06)) for a in [k*math.tau/13 for k in range(13)]]
 c.save();trace(c,smooth(pts,closed=True));c.clip()
 g=cairo.LinearGradient(x-w,y-h,x+w,y+h)
 for p,col in [(0,(.61,.64,.57)),(.4,(.43,.47,.43)),(1,(.19,.25,.24))]:g.add_color_stop_rgb(p,*col)
 c.set_source(g);c.paint()
 for k in range(13):
  a=pts[k];b=pts[(k+1)%13];mid=(x+r.uniform(-w*.35,w*.35),y+r.uniform(-h*.35,h*.35))
  polygon(c,[a,b,mid]);v=r.uniform(.2,.8);c.set_source_rgba(v,v*.98,v*.9,.16);c.fill()
 for k in range(90):
  xx=x+r.uniform(-w,w);yy=y+r.uniform(-h,h)
  c.set_source_rgba(.12,.19,.16,r.uniform(.08,.32));c.arc(xx,yy,r.uniform(.5,2.6),0,math.tau);c.fill()
 for k in range(6):
  xx=x+r.uniform(-w,w);yy=y+r.uniform(-h,h)
  c.move_to(xx,yy)
  for j in range(4):xx+=r.uniform(3,12);yy+=r.uniform(-9,8);c.line_to(xx,yy)
  c.set_source_rgba(.13,.19,.18,.45);c.set_line_width(r.uniform(.7,2));c.stroke()
 for k in range(65):
  xx=x+r.uniform(-w,w);yy=y+r.uniform(-h,-h*.25)
  c.set_source_rgba(.32,.47,.18,r.uniform(.1,.5));c.arc(xx,yy,r.uniform(1,5),0,math.tau);c.fill()
 c.restore()
