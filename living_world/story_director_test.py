"""No-network deterministic tests for source preservation and fail-closed plans."""
import copy
from story_director import assemble,segments
from story_machine import compile_script
from story_input import auto_layout
text='රුවන් ගමේ පාර දිගේ ඇවිදගෙන ගියා. මාලා ඔහු දෙස බැලුවා.'
source=segments(text)
assert len(source)==2
plan={'title':'ගම','scenes':[{'source_ids':[1,2],'location':'village','seconds':8,'actors':[{'role':'ruwan','action':'walk','x':150,'to':330},{'role':'mala','action':'stand','x':700}],'props':[],'unsupported':[]}]}
doc=assemble(copy.deepcopy(plan),source,auto_layout,compile_script)
assert [d['text'] for s in doc['scenes'] for d in s['dialogue']]==source
assert all(d['speaker']=='narrator' for s in doc['scenes'] for d in s['dialogue'])
for change in ('omission','unsupported','bad_action','duplicates'):
 bad=copy.deepcopy(plan)
 if change=='omission':bad['scenes'][0]['source_ids']=[1]
 if change=='duplicates':bad['scenes'][0]['source_ids']=[1,1,2]
 if change=='unsupported':bad['scenes'][0]['unsupported']=['flying helicopter']
 if change=='bad_action':bad['scenes'][0]['actors'][0]['action']='fly'
 try:assemble(bad,source,auto_layout,compile_script)
 except ValueError:pass
 else:raise AssertionError(change)
print('Director source preservation, unsupported action and coverage tests passed')
