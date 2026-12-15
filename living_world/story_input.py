"""Plain-text Sinhala screenplay adapter. Never invent missing scene actions."""
import json,re
LOC={'ගම':'village','කැලෑව':'forest','රාත්‍රිය':'night','බස් නැවතුම':'bus_stop','බස් එක':'bus','බස් රථය':'bus'}
ROLE={'රුවන්':'ruwan','මාලා':'mala','තාත්තා':'father','මගියා':'passenger','කොන්දොස්තර':'conductor','රියදුරු':'driver','පොලිස් 1':'police1','පොලිස් 2':'police2','හොරා':'thief','අම්මා':'mother','දුව':'girl','ළමයා':'child'}
ACT={'සිටගෙන':'stand','ඇවිදිනවා':'walk','වාඩිවෙලා':'sit','පදවනවා':'drive','පුදුමයෙන්':'shock'}
def parse_text(raw):
 doc={'title':'සිංහල කාටූන්','scenes':[]};scene=None
 for n,line in enumerate(raw.splitlines(),1):
  line=line.strip()
  if not line or line.startswith('#'):continue
  key,sep,value=line.partition(':')
  if not sep:raise ValueError(f'Line {n}: scene, action or dialogue label required; free prose cannot be reliably staged')
  key=key.strip();value=value.strip()
  if key=='මාතෘකාව':doc['title']=value;continue
  if key=='දර්ශනය':
   loc,_,sec=value.partition('|');loc=LOC.get(loc.strip(),loc.strip())
   scene={'location':loc,'seconds':int(sec.strip()) if sec.strip() else 6,'actors':[],'dialogue':[],'props':[]}
   doc['scenes'].append(scene);continue
  if scene is None:raise ValueError(f'Line {n}: start with දර්ශනය')
  if key=='ක්‍රියාව':
   parts=[x.strip() for x in value.split('|')]
   if len(parts)<2:raise ValueError(f'Line {n}: role | action required')
   role=ROLE.get(parts[0],parts[0]);action=ACT.get(parts[1],parts[1])
   actor={'role':role,'action':action}
   if action=='sit':
    if len(parts)>3:raise ValueError(f'Line {n}: too many seat fields')
    if len(parts)==3:actor['seat']=int(parts[2])-1
   elif action=='drive':
    if len(parts)!=2:raise ValueError(f'Line {n}: no position for driver')
   else:
    if len(parts)>=3:actor['x']=int(parts[2])
    if action=='walk' and len(parts)==4:actor['to']=int(parts[3])
    if len(parts)>4:raise ValueError(f'Line {n}: too many action fields')
   scene['actors'].append(actor);continue
  if key=='වස්තුව':
   parts=[x.strip() for x in value.split('|')]
   if len(parts)!=3:raise ValueError(f'Line {n}: prop | placement | target')
   kind={'බෑගය':'bag','කෙසෙල් ලෙල්ල':'banana','ටිකට්':'ticket'}.get(parts[0],parts[0])
   place={'ආසනය':'seat','ඔඩොක්කුව':'lap','බිම':'ground'}.get(parts[1],parts[1])
   prop={'kind':kind,'place':place}
   if place=='seat':prop['seat']=int(parts[2])-1
   elif place=='lap':prop['actor']=ROLE.get(parts[2],parts[2])
   elif place=='ground':prop['x']=int(parts[2])
   else:raise ValueError(f'Line {n}: unsupported prop placement')
   scene['props'].append(prop);continue
  role=ROLE.get(key,key)
  if role not in ROLE.values():raise ValueError(f'Line {n}: unrecognized speaker {key}')
  if not any(a['role']==role for a in scene['actors']):
   scene['actors'].append({'role':role,'action':'drive' if role=='driver' else 'sit' if scene['location']=='bus' and role!='conductor' else 'stand'})
  scene['dialogue'].append({'speaker':role,'text':value})
 for scene in doc['scenes']:
  auto_layout(scene)
 return doc
def auto_layout(scene):
 people=scene['actors'];loc=scene['location']
 if loc=='bus' and not any(a['role']=='driver' for a in people):
  people.insert(0,{'role':'driver','action':'drive'})
 used={a['seat'] for a in people if a['action']=='sit' and 'seat' in a}
 used.update(p['seat'] for p in scene['props'] if p['place']=='seat')
 for a in people:
  if a['action']=='sit' and 'seat' not in a:
   free=next((i for i in range(4) if i not in used),None)
   if free is None:raise ValueError('No free bus seat')
   a['seat']=free;used.add(free)
 ground=[a for a in people if a['action'] not in ('sit','drive')]
 for i,a in enumerate(ground):
  if 'x' not in a:
   a['x']=(825+130*i if loc=='bus' else round(140+900*i/max(1,len(ground))))
  if a['action']=='walk' and 'to' not in a:a['to']=a['x']+min(180,1200-a['x'])
def load_script(path):
 text=path.read_text(encoding='utf-8-sig').strip()
 if not text:raise ValueError('Empty screenplay')
 if text.startswith('{'):return json.loads(text)
 if any(line.strip().startswith('දර්ශනය:') for line in text.splitlines()):return parse_text(text)
 from story_director import adapt
 return adapt(text)
