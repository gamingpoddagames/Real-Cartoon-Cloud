"""Reusable freehand vector paths with smooth curves and variable-width ink."""
import math,cairo
def trace(c,commands):
 c.new_path()
 for op,*v in commands:
  if op=='M':c.move_to(*v)
  elif op=='L':c.line_to(*v)
  elif op=='C':c.curve_to(*v)
  elif op=='Q':
   x,y=c.get_current_point();a,b,X,Y=v
   c.curve_to(x+2*(a-x)/3,y+2*(b-y)/3,X+2*(a-X)/3,Y+2*(b-Y)/3,X,Y)
  elif op=='Z':c.close_path()
  else:raise ValueError('Unknown path command '+op)
def smooth(points,closed=False):
 if len(points)<2:raise ValueError('Need two points')
 p=list(points);n=len(p);out=[('M',*p[0])]
 for i in range(n if closed else n-1):
  a=p[(i-1)%n] if closed or i else p[0];b=p[i];d=p[(i+1)%n];e=p[(i+2)%n] if closed or i+2<n else p[-1]
  out.append(('C',b[0]+(d[0]-a[0])/6,b[1]+(d[1]-a[1])/6,d[0]-(e[0]-b[0])/6,d[1]-(e[1]-b[1])/6,*d))
 if closed:out.append(('Z',))
 return out
def ink(c,points,color=(.15,.18,.14),width=2):
 c.save();c.set_source_rgb(*color);c.set_line_cap(cairo.LINE_CAP_ROUND)
 for i in range(len(points)-1):
  a,b=points[i:i+2];pressure=(a[2]+b[2])/2 if len(a)>2 and len(b)>2 else 1
  c.set_line_width(max(.1,width*pressure));c.move_to(*a[:2]);c.line_to(*b[:2]);c.stroke()
 c.restore()
