"""Real Sinhala Voice Studio V4 offline inference core; embedded for cartoon batch jobs."""
import array, importlib.util, json, math, os, pathlib, re, subprocess, sys, tempfile, unicodedata, wave
ROOT=pathlib.Path(__file__).resolve().parent
DICT=ROOT/'pronunciation.json'
PRESETS={'neutral':(1.0,.22),'happy':(.92,.16),'sad':(1.16,.38),'angry':(.90,.16),'calm':(1.10,.32),'question':(1.03,.27),'news':(1.04,.30),'comedy':(.97,.23),'royal':(1.08,.42),'firm':(.96,.25),'fear':(1.08,.30),'excited':(.92,.16),'love':(1.08,.34)}
ONES=['බිංදුව','එක','දෙක','තුන','හතර','පහ','හය','හත','අට','නවය','දහය','එකොළහ','දොළහ','දහතුන','දාහතර','පහළොව','දහසය','දාහත','දහඅට','දහනවය']
TENS=['','','විස්ස','තිහ','හතළිහ','පනහ','හැට','හැත්තෑව','අසූව','අනූව']
PREFIX=['','','විසි','තිස්','හතළිස්','පනස්','හැට','හැත්තෑ','අසූ','අනූ']
HUND=['','සිය','දෙසිය','තුන්සිය','හාරසිය','පන්සිය','හයසිය','හත්සිය','අටසිය','නවසිය']
def number(n):
 if n<20:return ONES[n]
 if n<100:return TENS[n//10] if n%10==0 else PREFIX[n//10]+' '+ONES[n%10]
 if n<1000:return HUND[n//100]+(' '+number(n%100) if n%100 else 'ය')
 raise ValueError('Write numbers of 1000 or more in Sinhala words.')
def normalize_text(text,rules=None):
 text=unicodedata.normalize('NFC',text).replace('\u200b','').replace('\ufeff','').replace('\r\n','\n')
 if not any('\u0d80'<=c<='\u0dff' for c in text):raise ValueError('Enter Sinhala text.')
 if rules is None:rules=json.loads(DICT.read_text(encoding='utf-8')) if DICT.exists() else {}
 if not isinstance(rules,dict):raise ValueError('Pronunciation dictionary must be a JSON object.')
 for a,b in sorted(rules.items(),key=lambda p:len(p[0]),reverse=True):
  if not a or not isinstance(b,str):raise ValueError('Invalid pronunciation dictionary entry.')
  text=re.sub(r'(?<![\w\u0d80-\u0dff])'+re.escape(a)+r'(?![\w\u0d80-\u0dff])',lambda _:b,text)
 def ordinal(m):
  n=int(m[1]);return {20:'විසි',30:'තිස්',40:'හතළිස්',50:'පනස්',60:'හැට',70:'හැත්තෑ',80:'අසූ',90:'අනූ'}.get(n,number(n))+' වන'
 if re.search(r'\d\s*[-/:.,]\s*\d|\d\s*%|[₹$€]\s*\d',text):raise ValueError('Write dates, times, decimals, money and percentages as spoken Sinhala words.')
 text=re.sub(r'(?<!\d)(\d{1,3})\s+වන(?![\u0d80-\u0dff])',ordinal,text)
 text=re.sub(r'\d+',lambda m:number(int(m[0])),text)
 return re.sub(r'[ \t]+',' ',text).strip()
def inspect_wav(path,min_seconds=.15):
 with wave.open(str(path),'rb') as w:
  if w.getsampwidth()!=2 or w.getnchannels()!=1:raise ValueError('Expected mono PCM16 WAV.')
  rate=w.getframerate();data=array.array('h',w.readframes(w.getnframes()))
 if sys.byteorder!='little':data.byteswap()
 duration=len(data)/rate
 if duration<min_seconds:raise ValueError('Audio too short or empty.')
 peak=max(map(abs,data));rms=math.sqrt(sum(x*x for x in data)/len(data));clipping=sum(abs(x)>=32760 for x in data)/len(data)
 if rms<12 or peak<100:raise ValueError('Silent or near-silent WAV.')
 return {'duration':round(duration,3),'rate':rate,'peak':peak,'rms':round(rms,2),'clipping_fraction':round(clipping,5)}
def piper_module():
 for name in ('piper','piper_tts'):
  if importlib.util.find_spec(name):return name
 raise RuntimeError('Piper is missing. Install piper-tts.')
def shift_pitch(source,dest,semitones):
 if not -6<=semitones<=6:raise ValueError('Pitch must be between -6 and +6 semitones.')
 import numpy as np
 with wave.open(str(source),'rb') as w:
  params=w.getparams();samples=np.frombuffer(w.readframes(w.getnframes()),dtype='<i2').astype(np.float64)
 if params.nchannels!=1 or params.sampwidth!=2:raise ValueError('Expected mono PCM16 WAV.')
 ratio=2**(semitones/12)
 if ratio>1:
  taps=np.arange(-32,33);cutoff=.46/ratio
  kernel=2*cutoff*np.sinc(2*cutoff*taps)*np.hamming(len(taps));kernel/=kernel.sum()
  if len(samples)>=len(kernel):samples=np.convolve(samples,kernel,mode='same')
 positions=np.arange(0,len(samples),ratio);shifted=np.interp(positions,np.arange(len(samples)),samples)
 with wave.open(str(dest),'wb') as w:
  w.setparams(params);w.writeframes(np.clip(np.rint(shifted),-32768,32767).astype('<i2').tobytes())
def synthesize(text,model,out,emotion='neutral',speed=1.0,pitch=0.0,character='custom'):
 model=pathlib.Path(model).resolve();out=pathlib.Path(out).resolve();config=pathlib.Path(str(model)+'.json')
 if not model.is_file() or not config.is_file():raise FileNotFoundError('Select an ONNX model and its matching .onnx.json config.')
 if emotion not in PRESETS or not .6<=speed<=1.5:raise ValueError('Invalid speaking style or speed.')
 json.loads(config.read_text(encoding='utf-8'));text=normalize_text(text)
 if not -6<=pitch<=6:raise ValueError('Pitch must be between -6 and +6 semitones.')
 length,pause=PRESETS[emotion];ratio=2**(pitch/12);length=length/speed*ratio;pause*=ratio
 module=piper_module();out.parent.mkdir(parents=True,exist_ok=True)
 with tempfile.TemporaryDirectory(dir=out.parent) as d:
  d=pathlib.Path(d);tmp=d/'voice.wav'
  env={**os.environ,'PYTHONUTF8':'1','PYTHONIOENCODING':'utf-8'}
  args=[sys.executable,'-m',module,'--model',str(model),'--config',str(config),'--output-file',str(tmp),'--length-scale',str(length),'--sentence-silence',str(pause)]
  result=subprocess.run(args,input=(text+'\n').encode('utf-8'),stdout=subprocess.PIPE,stderr=subprocess.PIPE,env=env,timeout=300)
  log=out.with_suffix('.log');log.write_text(result.stderr.decode('utf-8','replace')+'\n'+result.stdout.decode('utf-8','replace'),encoding='utf-8')
  if result.returncode or not tmp.exists():raise RuntimeError(f'Piper failed; see {log}: {log.read_text(encoding="utf-8")[-3000:]}')
  inspect_wav(tmp)
  if pitch:
   adjusted=d/'adjusted.wav';shift_pitch(tmp,adjusted,pitch);tmp=adjusted
  report=inspect_wav(tmp);tmp.replace(out)
 report.update({'text':text,'model':model.name,'style':emotion,'speed':speed,'character':character,'pitch_semitones':pitch,'style_type':'base neural voice with rate, pause and pitch approximation; not independently trained character or learned emotion'})
 out.with_suffix('.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8')
 return report
