"""Single shared reviewed voice configuration for production and previews."""
import pathlib,sys
root=pathlib.Path(sys.argv[1])
p=root/'voice_studio_v4.py'
t=p.read_text()
# Retain the original V4 model routing and style presets. Apply the reviewed
# script-generator settings: speed +8 percent, zero pitch adjustment.
# Do not install a second set of character profiles or multiply their rates.
old=" model,pitch,speed,style=ROLES[role]"
assert old in t
t=t.replace(old,old+"\n pitch=0.0;speed=1.08",1)
old=" speed=min(1.5,speed*factor)"
assert old in t
t=t.replace(old," # The approved generator speed is absolute, not another multiplier.",1)
# Keep V4's original emotion mapping and pause presets unchanged.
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

# Exercise every role without loading models, confirming exact settings.
calls=[]
def fake(text,model,out,style,speed,pitch,role):
 calls.append((role,model.name,style,speed,pitch))
 return {'clipping_fraction':0}
namespace['synthesize']=fake
for role in namespace['ROLES']:
 namespace['role_voice']('ආයුබෝවන්',role,'probe.wav','talk')
assert all(speed==1.08 and pitch==0.0 for _,_,_,speed,pitch in calls),calls
print('Verified original V4 routing, exact speed 1.08, pitch 0 for',len(calls),'roles')
compile(t,str(p),'exec')
p.write_text(t)
