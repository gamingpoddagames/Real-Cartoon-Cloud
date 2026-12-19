"""Seeded branching tree geometry with tapered limbs, roots and leaf clusters."""
import math,random,cairo
def tree(c,x,y,height,seed=1):
 r=random.Random(seed)
 def limb(x,y,angle,length,w,depth):
  dx=math.cos(angle);dy=math.sin(angle);ex=x+dx*length;ey=y+dy*length
  bend=r.uniform(-.18,.18)*length;nx=-dy;ny=dx
  mx=(x+ex)/2+nx*bend;my=(y+ey)/2+ny*bend
  c.new_path();c.move_to(x+nx*w,y+ny*w)
  c.curve_to(mx+nx*w*.8,my+ny*w*.8,ex+nx*w*.38,ey+ny*w*.38,ex+nx*w*.38,ey+ny*w*.38)
  c.line_to(ex-nx*w*.38,ey-ny*w*.38)
  c.curve_to(mx-nx*w*.65,my-ny*w*.65,x-nx*w,y-ny*w,x-nx*w,y-ny*w);c.close_path()
  g=cairo.LinearGradient(x+nx*w,y+ny*w,x-nx*w,y-ny*w)
  g.add_color_stop_rgb(0,.37,.31,.20);g.add_color_stop_rgb(.45,.24,.22,.13);g.add_color_stop_rgb(1,.12,.16,.09)
  c.set_source(g);c.fill_preserve();c.save();c.clip()
  if w>2:
   for k in range(max(3,int(w))):
    u=r.uniform(-.8,.8);f=r.uniform(.25,.9)
    c.move_to(x+nx*w*u,y+ny*w*u)
    c.curve_to(mx+nx*w*u*.7,my+ny*w*u*.7,x+dx*length*f+nx*w*u*.4,y+dy*length*f+ny*w*u*.4,x+dx*length*f+nx*w*u*.4,y+dy*length*f+ny*w*u*.4)
    c.set_source_rgba(.09,.12,.07,.35);c.set_line_width(.65);c.stroke()
  c.restore()
  if depth:
   for i in range(3 if depth>2 else 2):
    f=.65+i*.16;bx=(1-f)**2*x+2*(1-f)*f*mx+f*f*ex;by=(1-f)**2*y+2*(1-f)*f*my+f*f*ey
    a=angle+(-1 if i%2==0 else 1)*r.uniform(.28,.82)
    limb(bx,by,a,length*r.uniform(.48,.73),w*.48,depth-1)
  else:
   for j in range(18):
    a=r.uniform(0,math.tau);d=r.uniform(0,length*.55);lx=ex+math.cos(a)*d;ly=ey+math.sin(a)*d
    sz=r.uniform(3,8)*height/300
    c.save();c.translate(lx,ly);c.rotate(a)
    c.move_to(-sz,0);c.curve_to(-sz*.3,-sz*.65,sz*.6,-sz*.55,sz,0);c.curve_to(sz*.3,sz*.55,-sz*.5,sz*.6,-sz,0)
    v=r.uniform(.16,.42);c.set_source_rgb(v*.62,v,v*.45);c.fill();c.move_to(-sz*.85,0);c.line_to(sz*.85,0);c.set_source_rgba(.7,.8,.38,.45);c.set_line_width(.45);c.stroke();c.restore()
 for side in (-1,1):
  for j in range(3):
   c.move_to(x,y-height*.08);c.curve_to(x+side*height*.04,y,x+side*height*.06,y+j*3,x+side*height*(.065+j*.018),y+8+j*3)
   c.set_source_rgb(.23,.22,.13);c.set_line_width(height*(.035-j*.007));c.set_line_cap(cairo.LINE_CAP_ROUND);c.stroke()
 limb(x,y,-math.pi/2+r.uniform(-.12,.12),height*.55,height*.045,4)
