"""Bridge to the exact pinned Andare/Jungle voice generator; no alternate TTS."""
import asyncio, hashlib, json, os, pathlib, sys, subprocess, types, math
import numpy as np
ROOT=pathlib.Path(__file__).resolve().parent
SR=24000
PIN='c16e57f16e2e69ca075199f81ce20ca507348b05'
def build_voice(dialogue,out):
 source=pathlib.Path(os.environ['ORIGINAL_CARTOON_VOICE_SOURCE']).resolve()
 assert source.is_dir()
 sys.path.insert(0,str(source))
 os.environ['CARTOON_VOICE_STUDIO_V4']='1'
 os.environ['CARTOON_VOICE_STUDIO_RATE']='1.08'
 os.environ['CARTOON_TIGHT_SCENES']='1'
 import sinhala_dub,voice_studio_v4
 for mod in (sinhala_dub,voice_studio_v4):
  assert pathlib.Path(mod.__file__).parent==source
 sys.path.insert(0,str(ROOT.parent/'stick_preview'))
 from voice_batch import model,write,stamp
 bank=pathlib.Path(os.environ['CARTOON_VOICE_STUDIO_MODELS'])
 for speaker in ('ruwan','mala'):model(speaker,bank)
 roles={'ruwan':'andare','mala':'wife'}
 reverse={v:k for k,v in roles.items()}
 acts={'fear':'surprised','comedy':'talk','happy':'talk','neutral':'talk','laugh':'excited'}
 def read_pcm(path):
  return np.frombuffer(subprocess.check_output(['ffmpeg','-v','error','-i',str(path),'-ac','1','-ar',str(SR),'-f','f32le','-']),dtype='<f4').copy()
 rows=[(roles[speaker],str(i),text) for i,(speaker,text,_) in enumerate(dialogue)]
 stub=types.SimpleNamespace(STORY=[('comedy',rows)],SR=SR,OUT=out,LAUGH_BEATS={},SI_ACTIONS={str(i):acts.get(style,'talk') for i,(_,_,style) in enumerate(dialogue)},old=types.SimpleNamespace(read_pcm=read_pcm,write_wav=write))
 _,cues,_=asyncio.run(sinhala_dub.audio(stub))
 assert len(cues)==len(dialogue)
 assert all(c['backend']=='voice-studio-v4-piper' and c['language']=='si-LK' for c in cues)
 # Leave deliberate visual pauses before and after the gag.
 cursor=.45;clips=[]
 for i,c in enumerate(cues):
  pcm=read_pcm(out/f'si_line_{i:03}.wav')
  c['speaker']=reverse[c['speaker']]
  c['start']=cursor;c['end']=cursor+len(pcm)/SR
  # The final reaction is a nonverbal laugh, not another spoken joke.
  # Keep the original V4 voice; mark the synthesized laugh separately.
  if dialogue[i][2]=='laugh':
   c['kind']='laugh'
   c['text']='';c['si']=''
  else:
   c['kind']='speech';c['text']=c['si']
  clips.append(pcm)
  cursor=c['end']+([.42,.42,.75,.85,.45][i] if i<5 else .42)
 duration=math.ceil(cursor+1.25)
 samples=np.zeros(duration*SR,np.float32)
 for c,pcm in zip(cues,clips):
  j=round(c['start']*SR);samples[j:j+len(pcm)]+=pcm
 peak=float(np.max(np.abs(samples)))
 if peak>.92:samples*=.92/peak
 write(out/'mixed.wav',samples)
 (out/'cues.json').write_text(json.dumps(cues,ensure_ascii=False,indent=2),encoding='utf8')
 (out/'voice_source.json').write_text(json.dumps({'commit':PIN,'rate':1.08,'roles':roles,'modules':{m.__name__:hashlib.sha256(pathlib.Path(m.__file__).read_bytes()).hexdigest() for m in (sinhala_dub,voice_studio_v4)},'backends':[c['backend'] for c in cues]},indent=2))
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
 (out/'sinhala.ass').write_text(header+'\n'.join(f"Dialogue: 0,{stamp(c['start'])},{stamp(c['end'])},Default,,0,0,0,,{c['si']}" for c in cues if c.get('kind')!='laugh')+'\n',encoding='utf8')
 return duration,cues
