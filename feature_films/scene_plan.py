"""Scene planning contract: separate environment, actors, actions and visible effects.
Unsupported capabilities are explicit rather than silently replaced by dialogue.
"""
import json
ENVIRONMENTS={'forest','river','waterfall','clearing','cave','village','lake'}
ACTIONS={'idle','walk','run','fly','reach','pull','push','inspect','celebrate','wade','bathe','drink','swim','climb','jump','sit','eat','carry'}
SUPPORTED={'idle','walk','fly','reach','pull','push','inspect','celebrate'}
def validate(plan):
 if not isinstance(plan.get('scenes'),list) or not plan['scenes']:raise ValueError('No scenes')
 missing=[]
 for i,s in enumerate(plan['scenes']):
  if s['environment'] not in ENVIRONMENTS:missing.append([i,'environment',s['environment']])
  elif s['environment'] not in {'forest','river','clearing'}:missing.append([i,'environment renderer',s['environment']])
  roles={a['id'] for a in s['actors']}
  if len(roles)!=len(s['actors']):raise ValueError('Duplicate actor id')
  for a in s['actors']:
   if a.get('species') not in {'monkey','bear','tiger','parrot','elephant','hare','deer','lion','boar','snake','crocodile','peacock'}:missing.append([i,'species',a.get('species')])
  for e in s['actions']:
   if e['actor'] not in roles:raise ValueError('Unknown actor')
   if not 0<=e['start']<e['end']<=s['duration']:raise ValueError('Invalid action timing')
   if e['action'] not in SUPPORTED:missing.append([i,'action renderer',e['action']])
 return missing
def example():
 return {'scenes':[{'environment':'waterfall','duration':8,'actors':[{'id':'elephant','species':'elephant','position':[640,550]}],'objects':[{'id':'pool','type':'water'}],'actions':[{'actor':'elephant','action':'bathe','start':0,'end':8,'target':'pool'}],'effects':['falling_water','ripples','splashes'],'camera':'wide'}]}
if __name__=='__main__':
 import sys
 plan=json.load(open(sys.argv[1],encoding='utf-8')) if len(sys.argv)>1 else example()
 missing=validate(plan)
 print(json.dumps({'plan':plan,'unsupported':missing},ensure_ascii=False,indent=2))
 if missing:raise SystemExit(2)
