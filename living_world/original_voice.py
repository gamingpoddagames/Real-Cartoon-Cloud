"""Bridge to the exact pinned Andare/Jungle voice generator; no alternate TTS."""
import asyncio, hashlib, json, os, pathlib, sys, subprocess, types, math, urllib.request, time
import numpy as np
ROOT=pathlib.Path(__file__).resolve().parent
SR=24000
PIN='c16e57f16e2e69ca075199f81ce20ca507348b05'
LAUGH_URL='https://upload.wikimedia.org/wikipedia/commons/c/c6/Giggle.ogg'
LAUGH_SHA1='11f423fb3de47aa5a5ced96f1e7f6cf1fc76ab17'
LAUGH_SOURCE={'title':'Giggle.ogg','author':'Lomond','license':'CC BY 3.0','license_url':'https://creativecommons.org/licenses/by/3.0/','source':'https://commons.wikimedia.org/wiki/File:Giggle.ogg','changes':'Trimmed, mono resampled, normalized and faded.'}
def recorded_laugh(out,read_pcm):
 dest=out/'recorded_giggle.ogg'
 for attempt in range(3):
  try:
   request=urllib.request.Request(LAUGH_URL,headers={'User-Agent':'RealCartoonStudio/1.0 (animation sound effects; GitHub public project)'})
   with urllib.request.urlopen(request,timeout=35) as response:data=response.read(500000)
   if hashlib.sha1(data).hexdigest()!=LAUGH_SHA1:raise ValueError('Unexpected laugh recording checksum')
   dest.write_bytes(data)
   break
  except Exception:
   if attempt==2:raise
   time.sleep(2**attempt)
 pcm=read_pcm(dest)
 # Start with the first voiced laugh rather than leading silence.
 rms=np.array([np.sqrt(np.mean(pcm[j:j+480]**2)) for j in range(0,len(pcm),480)])
 active=np.flatnonzero(rms>max(.008,float(rms.max())*.10))
 if not len(active):raise ValueError('Laugh recording silent')
 begin=max(0,int(active[0])*480-1200)
 pcm=pcm[begin:begin+int(SR*3.5)].copy()
 if len(pcm)<SR:raise ValueError('Laugh clip too short')
 fade=min(1200,len(pcm)//4)
 pcm[:fade]*=np.linspace(0,1,fade)
 pcm[-fade:]*=np.linspace(1,0,fade)
 pcm*=.72/max(.001,float(np.max(np.abs(pcm))))
 (out/'sound_credits.json').write_text(json.dumps(LAUGH_SOURCE,indent=2),encoding='utf8')
 return pcm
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
 speech=[row for row in dialogue if row[2]!='laugh']
 assert len(speech)==4 and dialogue[-1][2]=='laugh'
 rows=[(roles[speaker],str(i),text) for i,(speaker,text,_) in enumerate(speech)]
 stub=types.SimpleNamespace(STORY=[('comedy',rows)],SR=SR,OUT=out,LAUGH_BEATS={},SI_ACTIONS={str(i):acts.get(style,'talk') for i,(_,_,style) in enumerate(speech)},old=types.SimpleNamespace(read_pcm=read_pcm,write_wav=write))
 _,cues,_=asyncio.run(sinhala_dub.audio(stub))
 assert len(cues)==len(speech)
 assert all(c['backend']=='voice-studio-v4-piper' and c['language']=='si-LK' for c in cues)
 # Leave deliberate visual pauses before and after the gag.
 cursor=.45;clips=[]
 for i,c in enumerate(cues):
  pcm=read_pcm(out/f'si_line_{i:03}.wav')
  c['speaker']=reverse[c['speaker']]
  c['start']=cursor;c['end']=cursor+len(pcm)/SR
  c['kind']='speech';c['text']=c['si']
  clips.append(pcm)
  cursor=c['end']+[.42,.42,.75,.65][i]
 # No TTS-generated laughter. Use a real female laugh recording.
 pcm=recorded_laugh(out,read_pcm)
 env=[min(1,float(np.sqrt(np.mean(pcm[j:j+800]**2)))*8) for j in range(0,len(pcm),800)]
 cues.append(dict(speaker='mala',start=cursor,end=cursor+len(pcm)/SR,text='',si='',kind='laugh',voice='Lomond recording',backend='recorded-laughter',language='nonverbal',mouth=env))
 clips.append(pcm)
 cursor=cues[-1]['end']+.25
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
