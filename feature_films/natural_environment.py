"""Procedural connected terrain and watercourse, independent of characters."""
import math,random,cairo
from freeform_drawing import trace,smooth
from object_materials import rock
def fill(c,points,col):
 trace(c,smooth(points,True));c.set_source_rgb(*col);c.fill()
def landscape(c,t,seed=17):
 r=random.Random(seed)
 # Continuous cliff rises from pool to upper catchment.
 fill(c,[(710,490),(690,350),(740,210),(790,125),(870,92),(1010,100),(1120,180),(1210,330),(1280,490),(1280,560),(750,560)],(.25,.32,.27))
 for j in range(23):
  y=155+j*14+r.uniform(-18,18)
  x=r.choice((805,1060,1150))+r.uniform(-45,45)
  rock(c,x,y,r.uniform(65,120),r.uniform(45,85),seed+j)

 # Upper stream leads into the lip of the cliff.
 fill(c,[(690,0),(820,0),(890,45),(1020,95),(1000,140),(875,125),(830,75),(760,38)],(.25,.32,.27))
 fill(c,[(755,0),(798,0),(853,45),(920,78),(1000,140),(875,125),(830,75),(780,38)],(.32,.61,.64))
 for j in range(9):
  c.move_to(710+j*8,0);c.curve_to(790+j*7,45,840+j*9,62,880+j*13,130)
  c.set_source_rgba(.78,.91,.88,.28);c.set_line_width(2);c.stroke()
 # Water curtain follows a curved trajectory from the lip to the basin.
 trace(c,[('M',875,125),('C',890,160,870,250,862,330),('C',850,410,830,460,800,500),('C',850,525,985,525,1030,500),('C',990,450,980,350,980,260),('C',980,200,1000,160,1000,140),('Z',)])
 g=cairo.LinearGradient(850,130,1020,510)
 for p,col in [(0,(.68,.84,.83)),(.5,(.42,.68,.73)),(1,(.86,.94,.93))]:g.add_color_stop_rgb(p,*col)
 c.set_source(g);c.fill_preserve();c.save();c.clip()
 for j in range(85):
  x=875+j*1.45;age=(t+j*.137)%1.65;y=130+35*age+115*age*age
  x+=(x-935)*.0009*(y-130)
  c.set_source_rgba(.94,.99,1,.12+.30*math.sin(j)**2);c.set_line_width(.6+j%3*.55)
  c.move_to(x,y);c.curve_to(x-5,y+25,x+3,y+48,x-9,y+35+age*35);c.stroke()
 c.restore()
def basin(c,t,foreground=False):
 top=570 if foreground else 485
 trace(c,[('M',0,top+38),('C',250,top+8,490,top+28,700,top+5),('C',880,top-12,1080,top+5,1280,top+28),('L',1280,720),('L',0,720),('Z',)])
 g=cairo.LinearGradient(0,top,0,720)
 g.add_color_stop_rgba(0,.31,.57,.55,.72);g.add_color_stop_rgba(1,.12,.32,.36,.96)
 c.set_source(g);c.fill_preserve();c.save();c.clip()
 for j in range(48):
  y=top+((j*37+t*12)%max(1,720-top));x=(j*139+t*18)%1280
  c.set_source_rgba(.72,.88,.82,.25);c.set_line_width(1.5)
  c.move_to(x,y);c.curve_to(x+18,y-4,x+43,y+4,x+75,y);c.stroke()
 if not foreground:
  for j in range(36):
   u=(t*.8+j*.13)%1;x=910+math.sin(j*2.4)*115*u;y=505+math.cos(j*1.7)*18*u
   c.set_source_rgba(.94,.98,.95,.55*(1-u));c.arc(x,y,2+7*u,0,math.tau);c.fill()
 c.restore()

def elephant_contacts(x,y,z,t,v=0,face=1):
 # Same phase and local foot coordinates as elephant_reference.
 for xx,phase in ((-37,.5),(52,0),(-68,0),(18,.5)):
  q=(t/1.05+phase)%1;strength=min(1,max(0,v)/55)
  dx=16*strength*math.sin(math.tau*q)
  lift=9*strength*max(0,math.sin(math.tau*q))
  yield x+face*z*(xx+dx),y-z*lift
