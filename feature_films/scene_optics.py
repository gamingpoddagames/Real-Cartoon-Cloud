"""Reusable 2D scene optics and contact geometry. Coordinates are screen-space."""
import math,cairo
def reflection(c,source,waterline,t,width=1280,depth=150):
 c.save()
 c.rectangle(0,waterline,width,depth);c.clip()
 for dy in range(0,depth,3):
  c.save();c.rectangle(0,waterline+dy,width,3);c.clip()
  c.translate(2.8*math.sin(dy*.12+t*2),2*waterline);c.scale(1,-1)
  c.set_source_surface(source,0,0);c.paint_with_alpha(.36*(1-dy/depth)**1.4);c.restore()
 c.restore()
def depth_glaze(c,waterline,bottom=720,width=1280):
 c.save();c.rectangle(0,waterline,width,bottom-waterline);c.clip()
 g=cairo.LinearGradient(0,waterline,0,bottom)
 g.add_color_stop_rgba(0,.25,.53,.47,.08);g.add_color_stop_rgba(.45,.12,.39,.38,.24);g.add_color_stop_rgba(1,.06,.23,.28,.58)
 c.set_source(g);c.paint();c.restore()
def ground_shadow(c,x,y,rx,ry,light=(-.65,-.76)):
 c.save();c.translate(x-light[0]*rx*.3,y-light[1]*ry*.3);c.scale(rx,ry)
 g=cairo.RadialGradient(0,0,0,0,0,1);g.add_color_stop_rgba(0,.06,.12,.09,.42);g.add_color_stop_rgba(1,.06,.12,.09,0)
 c.set_source(g);c.arc(0,0,1,0,math.tau);c.fill();c.restore()
def overlaps(a,b):
 # Axis-aligned broad phase only; no rigid body solver.
 return a[0]<b[2] and a[2]>b[0] and a[1]<b[3] and a[3]>b[1]
def perspective_scale(y,near=650,far=350):
 return max(.35,min(1.3,.35+.65*(y-far)/(near-far)))
