"""Single shared reviewed voice configuration for production and previews."""
import pathlib,sys
root=pathlib.Path(sys.argv[1])
p=root/'voice_studio_v4.py'
t=p.read_text()
i=t.index('def role_voice(text,role,out,act=')
profiles={
  'narrator':('si_LK-dilu-medium.onnx',-1.8,1.06,'storytelling'),
  'andare':('si_LK-ashoka-medium.onnx',1.4,1.06,'comedy'),
  'king':('si_LK-ashoka-medium.onnx',-3.2,1.02,'royal'),
  'villager':('si_LK-ashoka-medium.onnx',.1,1.01,'neutral'),
  'farmer':('si_LK-ashoka-medium.onnx',-2.0,1.00,'calm'),
  'wife':('si_LK-dilu-medium.onnx',1.1,1.02,'neutral'),
  'mother':('si_LK-dilu-medium.onnx',-.5,.96,'calm'),
  'elderwoman':('si_LK-dilu-medium.onnx',-2.5,.96,'calm'),
  'son':('si_LK-ashoka-medium.onnx',4.5,1.05,'happy'),
  'girl':('si_LK-dilu-medium.onnx',4.2,1.04,'happy'),
  'queen':('si_LK-dilu-medium.onnx',-1.4,.92,'royal'),
  'guard':('si_LK-ashoka-medium.onnx',-1.5,.99,'firm'),
  'dog':('si_LK-ashoka-medium.onnx',.8,1.03,'happy'),
  'cat':('si_LK-dilu-medium.onnx',2.5,1.02,'happy'),
  'rabbit':('si_LK-dilu-medium.onnx',3.1,1.03,'happy'),
  'bear':('si_LK-ashoka-medium.onnx',-3.6,.88,'calm'),
  'duck':('si_LK-ashoka-medium.onnx',3.5,1.03,'happy'),
  'monkey':('si_LK-ashoka-medium.onnx',1.6,1.04,'neutral'),
  'elephant':('si_LK-ashoka-medium.onnx',-2.8,.94,'calm')}
t=t[:i]+'ROLES.update('+repr(profiles)+')\n'+t[i:]
# Use question prosody only for actual questions, not surprise statements.
t=t.replace("'surprised':'question'","'surprised':'excited'")
t=t.replace("result=synthesize(text,MODELS/model,out,style,speed,pitch,role)","style='question' if text.rstrip().endswith('?') else ('neutral' if style=='question' else style)\n result=synthesize(text,MODELS/model,out,style,speed,pitch,role)")
t=t.replace("def role_voice(text,role,out,act='talk'):","PRESETS.update({'storytelling':(.96,.20),'neutral':(1.0,.23),'royal':(1.01,.24),'calm':(1.08,.28),'question':(1.04,.25)})\ndef role_voice(text,role,out,act='talk'):")
assert "'storytelling':(.96,.20)" in t
assert "style='question' if text.rstrip().endswith('?')" in t
t=t.replace('speed=min(1.5,speed*factor)','speed=min(1.12,speed*factor)')
assert 'speed=min(1.12,speed*factor)' in t
# Expand large whole numbers instead of rejecting historical years.
old=" raise ValueError('Write numbers of 1000 or more in Sinhala words.')"
assert old in t
t=t.replace(old, """ for unit,singular,plural in ((10**7,'කෝටිය','කෝටි'),(10**5,'ලක්ෂය','ලක්ෂ'),(1000,'දහස','දහස්')):
  if n>=unit:
   q,r=divmod(n,unit)
   head=singular if q==1 else number(q)+' '+plural
   if q==1 and r:head={1000:'දහස්',100000:'ලක්ෂ',10000000:'කෝටි'}[unit]
   return head+(' '+number(r) if r else '')
 raise ValueError('Invalid number')""")
# Use compound Sinhala number forms for the thousands group.
t=t.replace("head=singular if q==1 else number(q)+' '+plural","head=singular if q==1 else ({2:'දෙදහස්',3:'තුන්දහස්',4:'හාරදහස්',5:'පන්දහස්',6:'හයදහස්',7:'හත්දහස්',8:'අටදහස්',9:'නවදහස්'}.get(q,number(q)+' '+plural) if unit==1000 else number(q)+' '+plural)")
t=t.replace("if q==1 and r:head={1000:'දහස්',100000:'ලක්ෂ',10000000:'කෝටි'}[unit]","if q==1 and r:head={1000:'එක්දහස්',100000:'එක් ලක්ෂ',10000000:'එක් කෝටි'}[unit]")
t=t.replace("return head+(' '+number(r) if r else '')","return head+(' '+number(r) if r else (' යි' if unit==1000 and q>1 else ''))")
t=t.replace(r'(\d{1,3})\s+වන',r'(\d+)\s+වන')
# Validate the real normalizer without loading any model.
namespace={'__file__':str(p),'__name__':'voice_number_preflight'}
exec(compile(t,str(p),'exec'),namespace)
normalize=namespace['normalize_text']
for n in (0,50,999,1000,1923,1924,2026,3000,100000,1000000):
 result=normalize('වසර '+str(n),{})
 assert not any(c.isdecimal() for c in result),result
 print('Number normalization:',n,result)
assert normalize('1923 වන වසර',{}).endswith('වන වසර')

compile(t,str(p),'exec')
p.write_text(t)
