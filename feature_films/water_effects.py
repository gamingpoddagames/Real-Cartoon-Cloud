"""Procedural waterfall and shallow-water effects, in 1280x720 scene coordinates."""
import math,random
from freeform_drawing import trace,smooth
def waterfall(c,t,x=880,y=95,width=180,bottom=470):
 c.save()
 # Irregular cliff silhouette, not a rectangular backdrop.
 pts=[(x-85,bottom+15),(x-105,y+130),(x-66,y+55),(x-30,y-24),(x+width*.35,y-38),(x+width*.78,y-18),(x+width+55,y+12),(x+width+83,y+160),(x+width+65,bottom+12)]
 trace(c,smooth(pts,closed=True))
 import cairo
 g=cairo.LinearGradient(x-85,y,x+width+80,bottom)
 g.add_color_stop_rgb(0,.43,.49,.39);g.add_color_stop_rgb(1,.17,.26,.23)
 c.set_source(g);c.fill()
 for k in range(12):
  yy=y+25+k*(bottom-y)/13
  c.set_source_rgba(.13,.22,.17,.35);c.set_line_width(2)
  c.move_to(x-60,yy);c.curve_to(x-38,yy-15,x-23,yy+10,x-8,yy-4);c.stroke()
 for k in range(32):
  u=k/31;xx=x+u*width
  c.set_source_rgba(.72+.22*u,.88,.96,.45+.4*math.sin(math.pi*u))
  c.set_line_width(7)
  c.move_to(xx,y);c.curve_to(xx+9*math.sin(t*3+k),y+100,xx-12,bottom-60,xx+12,bottom);c.stroke()
 for k in range(38):
  u=(t*.8+k*.137)%1;xx=x+width/2+math.sin(k*2.4)*u*width*.9
  c.set_source_rgba(.93,.98,1,(1-u)*.65)
  c.arc(xx,bottom-42*math.sin(math.pi*u),3+u*8,0,math.tau);c.fill()
 c.restore()
def pool(c,t,top=470):
 c.save();c.set_source_rgba(.19,.53,.64,.88)
 trace(c,[('M',0,top+8),('C',190,top-9,340,top+12,540,top),('C',760,top-8,1000,top+9,1280,top-3),('L',1280,720),('L',0,720),('Z')]);c.fill()
 for k in range(35):
  y=top+((k*29+t*14)%max(1,720-top));x=(k*137+t*30)%1280
  c.set_source_rgba(.75,.94,.96,.35);c.set_line_width(2)
  c.move_to(x,y);c.curve_to(x+20,y-3,x+45,y+3,x+70,y);c.stroke()
 c.restore()
def water_contact(c,t,x,y,scale=1):
 c.save()
 for k in range(4):
  u=(t*.65+k/4)%1
  c.save();c.translate(x,y);c.scale(1,.23)
  c.set_source_rgba(.87,.97,1,.7*(1-u));c.set_line_width(2)
  c.arc(0,0,(25+95*u)*scale,0,math.tau);c.stroke();c.restore()
 for k in range(12):
  u=(t*1.4+k/12)%1;sg=(-1)**k
  c.set_source_rgba(.85,.97,1,1-u)
  c.arc(x+sg*(18+65*u)*scale,y-60*math.sin(math.pi*u)*scale,3*scale,0,math.tau);c.fill()
 c.restore()
