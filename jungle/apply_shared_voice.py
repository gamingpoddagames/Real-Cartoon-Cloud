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
compile(t,str(p),'exec')
p.write_text(t)
