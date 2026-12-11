"""Physical sugar eating, driven by actual dialogue boundaries and intentional silence."""
import math
from motion import pose,ease
from stage import reach
def apply(c,sc,ps,t,cues,mat,world_point):
 stage=sc['sugar_stage']
 start=next((q['end'] for q in cues if q['text']=='Eat the sand'),1e6)
 stop=next((q['start'] for q in cues if q['text']=='Stop eating'),start+12)
 amount=1.0 if stage=='full' else .12 if stage=='empty' else 1-.88*max(0,min(1,(t-start)/max(.1,stop-start)))
 mat(c,620,638,amount)
 if stage!='eat' or not start<=t<stop:return []
 hands=[]
 for n,offset in [('andare',0),('son',.34)]:
  p=ps[n];direction=1 if p['view']=='right' else -1
  active=next((q for q in cues if q['speaker']==n and q['start']<=t<q['end']),None)
  weight=ease(t,start,start+.55)*(1-ease(t,stop-.45,stop))
  q=pose(p['x'],p['y'],p['yaw'],p['look'],t,bend=.95*weight,happy=0)
  for k in ('hip','shoulder','neck','head','arms','legs','feet','hands','lean','bend','tilt','ik_error'):p[k]=q[k]
  phase=((t-start)/2.0+offset)%1
  sx=p['scale']*p['body_width'];sy=p['scale'];px,py=p['x'],p['y']
  root=p['arms'][1]['root'];hx,hy=p['head']
  # Ground contact stays on the woven mat. Convert the actual reachable target into rig coordinates.
  low=(px+(px+direction*82-px)/sx,py+(624-py)/sy)
  head_scale=.78 if n=='son' else .54
  mouth=(hx+direction*21*head_scale,hy+20*head_scale)
  if active:
   # When speaking, rest the hand and use the recorded speech envelope, not a chew cycle.
   continue
  if phase<.22:target=low;held=False
  elif phase<.52:
   u=ease(phase,.22,.52);target=tuple(a+(b-a)*u for a,b in zip(low,mouth));held=True
  elif phase<.73:target=mouth;held=phase<.59
  else:
   u=ease(phase,.73,1);target=tuple(a+(b-a)*u for a,b in zip(mouth,low));held=False
  reach(p,1,target,weight)
  p['hand_poses']={1:'grip'}
  p['mouth']=.25+.35*abs(math.sin(t*19)) if .51<phase<.79 else 0.
  if held:
   x,y=world_point(p,p['arms'][1]['end'])
   hands.append((x,y,5))
 return hands
