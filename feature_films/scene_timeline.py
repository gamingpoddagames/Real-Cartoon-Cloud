"""Compile semantic plans into a renderer-neutral timeline.
This is an intermediate representation, not a video renderer.
"""
import json,math
from scene_plan import validate
def compile_timeline(plan,fps=24):
 missing=validate(plan)
 timeline=[];offset=0
 for i,s in enumerate(plan['scenes']):
  duration=float(s['duration'])
  if not math.isfinite(duration) or duration<=0:raise ValueError('Invalid scene duration')
  frames=round(duration*fps)
  if frames<1:raise ValueError('Scene too short')
  actors={a['id']:a for a in s['actors']}
  objects={o['id']:o for o in s.get('objects',[])}
  tracks={role:[] for role in actors}
  for e in s['actions']:
   target=e.get('target')
   if isinstance(target,str) and target not in actors and target not in objects:
    missing.append([i,'unresolved target',target])
   tracks[e['actor']].append(dict(e,first_frame=round(e['start']*fps),last_frame=round(e['end']*fps)))
  for role,events in tracks.items():
   events.sort(key=lambda e:e['first_frame'])
   for prev,nxt in zip(events,events[1:]):
    if prev['last_frame']>nxt['first_frame']:missing.append([i,'overlapping actions',role])
  dialogue=[]
  for d in s.get('dialogue',[]):
   if d['actor'] not in actors or not 0<=d['start']<d['end']<=duration:raise ValueError('Invalid dialogue cue')
   dialogue.append(dict(d,first_frame=round(d['start']*fps),last_frame=round(d['end']*fps)))
  timeline.append({'scene':i,'offset':offset,'frames':frames,'environment':s['environment'],'actors':actors,'objects':objects,'tracks':tracks,'dialogue':dialogue,'effects':s.get('effects',[]),'camera':s.get('camera','wide')})
  offset+=frames
 return {'fps':fps,'total_frames':offset,'scenes':timeline,'unsupported':missing,'render_ready':False,'reason':'Renderer adapter not implemented'}
if __name__=='__main__':
 import sys,pathlib
 source=json.loads(pathlib.Path(sys.argv[1]).read_text(encoding='utf-8'))
 result=compile_timeline(source.get('plan',source))
 pathlib.Path(sys.argv[2]).write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8')
