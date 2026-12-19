"""Reusable cue-driven physical acting primitives for 2D preview."""
import math
def ease(u):
 u=max(0.,min(1.,u));return u*u*(3-2*u)
def action_state(events,role,t,cues):
 for event in events:
  if event['role']!=role:continue
  q=cues[event['cue']]
  if q['start']<=t<=q['end']:
   u=(t-q['start'])/max(.01,q['end']-q['start'])
   return event['action'],ease(min(u*4,(1-u)*4)),event.get('target'),u
 return 'idle',0.,None,0.
def joint(a,b,l1,l2,side=1):
 dx=b[0]-a[0];dy=b[1]-a[1];d=max(.001,math.hypot(dx,dy))
 d=min(d,l1+l2-.001);d=max(d,abs(l1-l2)+.001)
 along=(l1*l1-l2*l2+d*d)/(2*d)
 height=math.sqrt(max(0,l1*l1-along*along))
 ang=math.atan2(dy,dx)
 return a[0]+along*math.cos(ang)-side*height*math.sin(ang),a[1]+along*math.sin(ang)+side*height*math.cos(ang)
def validate_actions(story):
 allowed={'reach','pull','push','inspect','celebrate'}
 for sc in story['scenes']:
  roles={a[0] for a in sc['actors']}
  for e in sc.get('actions',[]):
   assert e['role'] in roles and e['action'] in allowed
   assert 0<=e['cue']<len(sc['rows'])
   assert len(e.get('target',[]))==2
def acting_transform(c,x,y,action,w,face):
 sign=1 if face=='right' else -1
 c.translate(x,y)
 if action in ('pull','push','inspect','reach'):
  c.rotate(sign*w*({'pull':-.10,'push':.12,'inspect':.09,'reach':.06}[action]))
 elif action=='celebrate':
  c.scale(1-.025*w,1+.035*w)
 c.translate(-x,-y)

def grip_point(origin,target,l1,l2):
 dx=target[0]-origin[0];dy=target[1]-origin[1]
 d=max(.001,math.hypot(dx,dy));reach=min(d,l1+l2-.01)
 return origin[0]+dx*reach/d,origin[1]+dy*reach/d
def monkey_arm(c,shoulder,target,w,side=1):
 from jungle_animals import ell
 rest=(shoulder[0]+side*9,shoulder[1]+48)
 goal=tuple(rest[k]+(target[k]-rest[k])*w for k in range(2))
 hand=grip_point(shoulder,goal,32,30)
 elbow=joint(shoulder,hand,32,30,side)
 c.save();c.set_line_cap(1);c.set_line_join(1)
 for width,col in [(15,(.25,.15,.09)),(11,(.49,.30,.17))]:
  c.set_source_rgb(*col);c.set_line_width(width)
  c.move_to(*shoulder);c.line_to(*elbow);c.line_to(*hand);c.stroke()
 ell(c,*hand,8,7,'#d5a07c','#795135',1)
 c.restore()
 return hand
def monkey(c,x,y,t,z,v,m,face,action,w,target):
 from wildlife_rigs import blob,begin,gait,paw,eyes
 from jungle_animals import ell
 from reference_drawn_rigs import mouth
 pal=('#b38a60','#805336','#493025')
 skin=('#f0c7a0','#ce9871','#906044')
 sign=-1 if face=='left' else 1
 begin(c,x,y,z,face,36)
 c.set_source_rgb(.40,.24,.13);c.set_line_width(8);c.set_line_cap(1)
 c.move_to(-19,-43);c.curve_to(-65,-32,-84,-5,-62,-12+5*math.sin(t*3));c.stroke()
 for j,sg in enumerate((-1,1)):
  dx,dy=gait(t,v,j*math.pi,1.5)
  paw(c,sg*17,-51,dx,dy,9,pal,False,True)
 blob(c,0,-67,29,39,pal,3,180)
 blob(c,5,-64,18,27,skin,4,90)
 for sg in (-1,1):
  shoulder=(sg*22,-91)
  if target and action in ('reach','pull','push'):
   goal=((target[0]-x)*sign/z,(target[1]-y)/z)
  elif action=='celebrate':goal=(sg*46,-128)
  else:goal=(sg*28,-43)
  monkey_arm(c,shoulder,goal,w,sg)
 hx=8;hy=-119+2*math.sin(t*3)
 for sg in (-1,1):
  blob(c,hx+sg*25,hy,10,13,pal,5,50)
  blob(c,hx+sg*25,hy,6,8,skin,6,30)
 blob(c,hx,hy,29,30,pal,7,200)
 blob(c,hx+3,hy+4,23,23,skin,8,100)
 eyes(c,hx,hy-5,t,True,r=5.8)
 ell(c,hx+5,hy+7,5,3,'#805a43')
 mouth(c,hx+5,hy+17,m,10)
 c.restore()
