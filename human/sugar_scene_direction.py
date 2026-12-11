"""Shot direction for the acting-only Andare sugar episode.
All camera transforms happen before subtitles/CTA, never on the dialogue layer.
"""
import math,cairo
from motion import pose,ease
from stage import reach,VIEWS,facing
def target(sc,role,key):
 return sc.get('dialogue_targets',{}).get(key) if role else None
def direct(sc,ps,t,cues):
 if not sc.get('sugar_directed'):return
 current=next((q for q in cues if q['start']<=t<q['end'] and q.get('kind')!='laugh'),None)
 # Hold the last authored look across silence; turn once when the story changes partner.
 past=[q for q in cues if q['start']<=t and q.get('kind')!='laugh']
 for n,p in ps.items():
  if p.get('motion') in ('walk','depth_walk','turn','pivot','run'):continue
  previous=sc.get('facing',{}).get(n,p['view']);view=previous;last=None
  for q in past:
   who=q['speaker'];other=target(sc,who,q['text'])
   if who not in ps or other not in ps:continue
   listener=other if n==who else who if n==other else None
   if listener is None or listener==n:continue
   want=facing((p['x'],p['y']),(ps[listener]['x'],ps[listener]['y']))
   if want!=view:previous=view;view=want;last=q['start']
  yaw=VIEWS[view]
  if last is not None and t<last+.52:
   y0=VIEWS[previous];delta=(yaw-y0+180)%360-180;yaw=y0+delta*ease(t,last,last+.52)
  drawn=min(VIEWS,key=lambda v:abs((VIEWS[v]-yaw+180)%360-180))
  if drawn!=p['view'] or abs((yaw-p['yaw']+180)%360-180)>.1:
   fresh=pose(p['x'],p['y'],yaw,yaw,t,bend=p.get('bend',0),happy=p.get('happy',0))
   for k in ('hip','shoulder','neck','head','arms','legs','feet','hands','lean','bend','tilt','ik_error','yaw','look'):p[k]=fresh[k]
   p['view']=p['head_view']=drawn
  if not current or current['speaker']!=n:continue
  gesture=sc.get('gestures',{}).get(current['text'])
  if not gesture:continue
  u=t-current['start'];span=current['end']-current['start']
  w=ease(u,0,min(.45,span*.3))*(1-ease(u,max(span-.45,span*.6),span))
  direction=1 if drawn=='right' else -1 if drawn=='left' else 1
  i=1 if drawn!='left' else 0
  r=p['arms'][i]['root']
  if gesture=='point_down':goal=(r[0]+direction*42,r[1]+56)
  elif gesture=='point':goal=(r[0]+direction*58,r[1]+22)
  elif gesture=='stop':goal=(r[0]+direction*42,r[1]-17)
  elif gesture=='chest':goal=(p['shoulder'][0]+direction*8,p['shoulder'][1]+30)
  else:goal=(r[0]+direction*34,r[1]+28)
  reach(p,i,goal,w);p.setdefault('hand_poses',{})[i]='point' if gesture.startswith('point') else 'open'
def camera(surface,sc,ps,t,cues):
 if not sc.get('sugar_directed'):return surface
 # Travel begins on an establishing shot, then tracks the walkers while preserving road context.
 if sc.get('travel_shot'):
  focus=sum(p['x'] for p in ps.values())/max(1,len(ps));z=1+.30*ease(t,1.0,2.5)
  cx=640+(focus-640)*ease(t,1,2.5);cy=465
 elif sc.get('sugar_stage')=='eat':
  z=1.48;cx=640;cy=465
 else:
  # Wide two/three-shot at the opening, then motivated speaker close-ups.
  z=1.35;cx=sum(p['x'] for p in ps.values())/max(1,len(ps));cy=455
  spoken=[q for q in cues if q.get('kind')!='laugh' and q['speaker'] in ps]
  for q in spoken:
   if t<q['start']:break
   f=ease(t,q['start'],q['start']+.65)
   who=ps[q['speaker']]
   partner=sc.get('dialogue_targets',{}).get(q['text'])
   px=ps[partner]['x'] if partner in ps else cx
   # Medium close-up biased toward the listener, not an isolated floating face.
   targetx=who['x']*.85+px*.15
   cx=cx+(targetx-cx)*f;z=z+(1.85-z)*f
   cy=who['y']-155
  if t<2.0:z=1.35+(z-1.35)*ease(t,.5,2)
 w=1280/z;h=720/z
 x=max(0,min(1280-w,cx-w/2));y=max(0,min(720-h,cy-h/2))
 out=cairo.ImageSurface(cairo.FORMAT_RGB24,1280,720);c=cairo.Context(out);c.scale(z,z);c.set_source_surface(surface,-x,-y);c.get_source().set_filter(cairo.FILTER_BEST);c.paint();out.flush()
 return out
