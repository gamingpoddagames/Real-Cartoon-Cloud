"""Offline V4 voice pipeline; source models remain on Hugging Face."""
import json, math, pathlib, subprocess, urllib.request, wave
import numpy as np
from voice_engine import synthesize
SR=24000
SOURCES={'ruwan':('unicef/piper-si_LK-ashoka-medium','si_LK-ashoka-medium',1,1.02,'young_man'),'mala':('chaturadilan/dilu-tts','onnx/si_LK-dilu-medium',0,1.0,'young_woman')}
def model(speaker,root):
 repo,stem,*_=SOURCES[speaker]
 root.mkdir(exist_ok=True,parents=True)
 for ext in ('.onnx.json','.onnx'):
  f=root/(pathlib.Path(stem).name+ext)
  if not f.exists():
   part=f.with_suffix(f.suffix+'.part')
   try:
    with urllib.request.urlopen('https://huggingface.co/'+repo+'/resolve/main/'+stem+ext,timeout=120) as res,part.open('wb') as w:
     import shutil
     shutil.copyfileobj(res,w)
    if ext.endswith('.json'):json.loads(part.read_text(encoding='utf8'))
    elif part.stat().st_size<1000000:raise ValueError('Incomplete model download')
    part.replace(f)
   finally:part.unlink(missing_ok=True)
 return f
def write(path,pcm):
 with wave.open(str(path),'wb') as w:
  w.setparams((1,2,SR,0,'NONE','not compressed'));w.writeframes(np.clip(pcm*32767,-32767,32767).astype('<i2').tobytes())
def stamp(t):
 c=round(t*100);h,c=divmod(c,360000);m,c=divmod(c,6000);s,c=divmod(c,100)
 return f'{h}:{m:02}:{s:02}.{c:02}'
def build_voice(dialogue,out):
 out.mkdir(parents=True,exist_ok=True)
 bank={n:model(n,out.parent/'models') for n in SOURCES}
 cursor=.45;cues=[];clips=[]
 for i,(speaker,text,style) in enumerate(dialogue):
  _,_,pitch,speed,role=SOURCES[speaker]
  path=out/f'line_{i:02}.wav'
  synthesize(text,bank[speaker],path,emotion=style,speed=speed,pitch=pitch,character=role)
  a=np.frombuffer(subprocess.check_output(['ffmpeg','-v','error','-i',str(path),'-ac','1','-ar',str(SR),'-f','f32le','-']),dtype='<f4').copy()
  if not len(a) or not np.isfinite(a).all():raise ValueError('Invalid waveform')
  peak=np.max(np.abs(a));ids=np.flatnonzero(np.abs(a)>max(.002,peak*.015))
  if len(ids)<100:raise ValueError('Silent speech')
  a=a[max(0,ids[0]-int(.08*SR)):min(len(a),ids[-1]+int(.10*SR))].copy()
  a*=min(.8/max(float(peak),.001),.1/max(float(np.sqrt(np.mean(a*a))),.001))
  if not .15<len(a)/SR<20:raise ValueError('Invalid dialogue duration')
  end=cursor+len(a)/SR
  cues.append(dict(speaker=speaker,start=cursor,end=end,text=text,mouth=[min(1,float(np.sqrt(np.mean(a[j:j+1000]**2)))*7) for j in range(0,len(a),1000)]))
  clips.append(a);cursor=end+.4
 duration=math.ceil(cursor+1)
 mix=np.zeros(duration*SR,dtype=np.float32)
 for q,a in zip(cues,clips):
  start=round(q['start']*SR);mix[start:start+len(a)]=a
 write(out/'mixed.wav',mix)
 (out/'cues.json').write_text(json.dumps(cues,ensure_ascii=False,indent=2),encoding='utf8')
 header="""[Script Info]
ScriptType: v4.00+
PlayResX: 1280
PlayResY: 720
[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Default,Noto Sans Sinhala,34,&H00FFFFFF,&H00FFFFFF,&H00202020,&H80000000,0,0,0,0,100,100,0,0,3,4,0,2,60,60,20,1
[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
 lines=[f"Dialogue: 0,{stamp(q['start'])},{stamp(q['end'])},Default,,0,0,0,,{q['text']}" for q in cues]
 (out/'sinhala.ass').write_text(header+'\n'.join(lines)+'\n',encoding='utf8')
 return duration,cues
