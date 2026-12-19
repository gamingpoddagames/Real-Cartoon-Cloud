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
