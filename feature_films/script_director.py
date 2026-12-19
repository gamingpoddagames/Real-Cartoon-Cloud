"""Sinhala dialogue-to-action baseline; explicit authored actions override inference."""
import unicodedata
RULES=[
 (('තල්ලු',),'push','branch',True),
 (('අදිමු','ඇදලා','අදින්න'),'pull','vine',True),
 (('අයින් කරමු','ඉවත් කරමු'),'push','branch',True),
 (('වැලක්','අල්ලා','අල්ලන්න'),'reach','vine',False),
 (('උඩින් බලන්නම්','බලන්න යමු','දැක්කා','පරිස්සමෙන්'),'inspect','location',False),
 (('සාර්ථක','දක්ෂයි','එකමුතුකම'),'celebrate','group',True),
 (('රැකගමු',),'inspect','location',False),
]
def direct(story):
 report=[]
 for i,sc in enumerate(story['scenes']):
  actors={a[0]:a for a in sc['actors']}
  events=[]
  for j,row in enumerate(sc['rows']):
   line=unicodedata.normalize('NFC',row['si'])
   rule=next((r for r in RULES if any(k in line for k in r[0])),None)
   if not rule:
    report.append({'scene':i,'cue':j,'status':'needs_direction','text':line})
    continue
   _,action,obj,group=rule
   roles=list(actors) if group else [row['n']]
   for role in roles:
    if role not in actors:continue
    a=actors[role]
    if a[1]=='parrot' and action in ('push','pull','reach'):continue
    target=[640,550] if obj in ('branch','vine') else [a[2],a[3]-65]
    events.append({'role':role,'cue':j,'action':action,'target':target,'object':obj})
   report.append({'scene':i,'cue':j,'status':'inferred','action':action,'object':obj})
  authored=sc.get('actions',[])
  keys={(e['role'],e['cue']) for e in authored}
  sc['actions']=authored+[e for e in events if (e['role'],e['cue']) not in keys]
 return report
