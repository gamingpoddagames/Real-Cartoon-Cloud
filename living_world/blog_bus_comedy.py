"""Original bus-seat comedy inspired by a premise found in the supplied blog.
Original dialogue and a different payoff; not a copy of the published story.
"""
import argparse, asyncio, io, json, math, os, pathlib, subprocess, sys, types
import cairosvg
from PIL import Image
import film as F
import cattle_episode as C
import bus_cabin as B
from art import DEFS,path,ell,box,g
ROOT=pathlib.Path(__file__).resolve().parent
OUT=ROOT/'bus_comedy_output'
W,H,FPS=1280,720,24
CUES=[]
SOURCE={'blog':'https://sricomedy.blogspot.com/2012/03/blog-post.html','category':'https://sricomedy.blogspot.com/search/label/Sinhala%20funny%20stories','premise':'Passenger reserves a seat with a bag; original fare-ticket punchline.'}
SCENES=[
 ('arrival',6,[('andare','අද නම් ඉස්සරහ සීට් එකක් අල්ලගන්න ඕනෑ!')]),
 ('reserve',7,[('andare','බෑග් එක මෙතන තියලා මම වතුර බෝතලයක් අරගෙන එන්නම්.')]),
 ('woman',6,[('wife','අනේ වාඩිවෙන්න තැනක් තියෙනවා. මේ බෑග් එක කාගේද?')]),
 ('return',7,[('andare','නෝනා, මගේ බෑග් එකට සීට් එක අල්ලලා ගියේ!')]),
 ('reply',7,[('wife','බෑග් එකට වාඩිවෙන්න පුළුවන්ද මහත්තයෝ?')]),
 ('conductor',7,[('villager','හරි හරි, බෑග් එකත් මගියෙක් නම් ටිකට් දෙකක් ගන්න!')]),
 ('punch',7,[('andare','අම්මෝ, එහෙනම් මේක මගේ ඔඩොක්කුවේ ඉඳීවි!')]),
 ('ending',6,[('wife','දැන් හරි. බෑග් එකටත් සල්ලි ඉතුරුයි!')])
]
def active(key,t,role):
 rows=[c for c in CUES if c['scene']==key]
 if not rows:return .7 if any(r==role for k,_,lines in SCENES if k==key for r,_ in lines) and int(t*6)%3 else 0
 origin=min(c['start'] for c in rows)-.4
 for c in rows:
  at=t+origin
  if c['speaker']==role and c['start']<=at<c['end']:
   m=c['mouth'];return m[min(len(m)-1,int((at-c['start'])/(c['end']-c['start'])*len(m)))]
 return 0
def bag(x,y,angle=0):
 s=box(-25,-35,50,36,'#78543b',6,'#423329',3)+path('M-12 -35 V-45 Q0 -52 12 -45 V-35','none','#45352c',4)+path('M-25 -17 H25','none','#ad8155',2)+box(-4,-20,8,7,'#e1c781',1)
 return g(s,f'translate({x} {y}) rotate({angle})')
def character(name,x,y,t,scale=.74,sit=False,travel=None,speaking=0,gaze=0):
 mode='sit' if sit else 'walk' if travel is not None else 'stand'
 q=F.pose(name,travel or 0,mode)
 if sit:
  q['feet']=[(38,0),(75,0)];q['neck']=F.supported_neck(q['feet'],-108)
  F.set_angles(name,q,[(-12,-5),(36,85)])
 q['yaw']=0 if sit else q['yaw']
 return g(F.actor(name,0,0,mode=mode,t=t,mouth=speaking,custom=q,gaze=gaze),f'translate({x} {y}) scale({scale})')
def scene_frame(key,t,duration):
 u=F.smooth(t/max(.1,duration));m=active(key,t,'andare');w=active(key,t,'wife');v=active(key,t,'villager')
 if key=='arrival':
  s=C.landscape(t)+C.bus_side(460,255,t)
  d=180*u
  s+=character('ruwan',225+d,628,t,.77,travel=d,speaking=m,gaze=0 if m>.1 else 1)
  s+=bag(225+d+42,580)
 else:
  s=B.interior(t if key=='ending' else 0)
  s+=B.seated('passenger',B.SEATS[0],B.SEAT_Y,t)
  s+=B.seated('father',B.SEATS[1],B.SEAT_Y,t)
  s+=B.driver(t)
  # The reserved bag, the occupied seat and the passenger's lap are
  # three explicit prop attachment points, not arbitrary floor positions.
  seat_x=B.SEATS[2];seat_y=B.SEAT_Y
  if key=='reserve':
   d=65*u
   s+=character('ruwan',835+d,645,t,.84,speaking=m,gaze=0)
   s+=bag(seat_x+35,seat_y)
  elif key=='woman':
   s+=B.seated('mala',seat_x,seat_y,t,mouth=w,gaze=0)
   s+=bag(seat_x+100,B.FLOOR_Y+12)
  else:
   s+=B.seated('mala',seat_x,seat_y,t,mouth=w,gaze=0)
   if key=='ending':
    s+=B.seated('ruwan',B.SEATS[3],seat_y,t,mouth=m,gaze=0)
    s+=bag(B.SEATS[3]+42,seat_y-7)
   else:
    s+=character('ruwan',828,650,t,.86,speaking=m,gaze=0 if m>.1 else -.35)
    if key=='punch':
     s+=bag(F.mix(seat_x+100,864,u),F.mix(B.FLOOR_Y+12,593,u),-8*math.sin(u*math.pi))
    else:s+=bag(seat_x+100,B.FLOOR_Y+12)
   if key in ('conductor','punch','ending'):
    s+=C.person('farmer',947,655,t,.77,turn=-.3,mouth=v)
    s+=box(925,549,22,13,'#fff3d6',1,'#ac9467',1)
    if key=='punch':
     s+=g(F.star_shape(828,330,13+4*math.sin(t*5)**2,t,'#ffda55'),f'translate({15*math.sin(t*3)} {-8*u})')
 return f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}"><defs>{DEFS}</defs>{s}</svg>'
def verify():
 B.validate()
 OUT.mkdir(exist_ok=True)
 for key,n,_ in SCENES:
  for i,f in enumerate((0,.25,.5,.75,1)):
   data=cairosvg.svg2png(bytestring=scene_frame(key,n*f,n).encode())
   assert Image.open(io.BytesIO(data)).size==(W,H)
   if i in (0,2,4):(OUT/f'{key}_{i}.png').write_bytes(data)
 (OUT/'source.json').write_text(json.dumps(SOURCE,ensure_ascii=False,indent=2))
 (OUT/'script.json').write_text(json.dumps(SCENES,ensure_ascii=False,indent=2))
 print('40 scene samples rendered; manual review required')
def voice(out):
 import numpy as np
 src=pathlib.Path(os.environ['ORIGINAL_CARTOON_VOICE_SOURCE']).resolve()
 sys.path.insert(0,str(src))
 os.environ['CARTOON_VOICE_STUDIO_V4']='1';os.environ['CARTOON_TIGHT_SCENES']='1'
 import sinhala_dub
 sys.path.insert(0,str(ROOT.parent/'stick_preview'))
 from voice_batch import model,write,stamp
 bank=pathlib.Path(os.environ['CARTOON_VOICE_STUDIO_MODELS'])
 for role in ('ruwan','mala'):model(role,bank)
 def pcm(p):return np.frombuffer(subprocess.check_output(['ffmpeg','-v','error','-i',str(p),'-ac','1','-ar','24000','-f','f32le','-']),dtype='<f4').copy()
 stub=types.SimpleNamespace(SR=24000,old=types.SimpleNamespace(read_pcm=pcm,write_wav=write),OUT=out)
 cues=[];clips=[];scenes=[];cursor=0
 for key,minimum,rows in SCENES:
  start=cursor
  cursor+=.40
  for role,line in rows:
   audio,voice_id,backend=asyncio.run(sinhala_dub.synth(stub,line,role,out/f'line_{len(cues):03}.wav','talk'))
   assert backend=='voice-studio-v4-piper' and len(audio)>0
   cues.append(dict(scene=key,speaker=role,start=cursor,end=cursor+len(audio)/24000,text=line,backend=backend,voice=voice_id,mouth=[min(1,float(np.sqrt(np.mean(audio[j:j+800]**2)))*7) for j in range(0,len(audio),800)]))
   clips.append(audio);cursor=cues[-1]['end']+.55
  cursor=max(cursor,start+minimum)
  scenes.append((key,start,cursor))
 duration=math.ceil(cursor)
 mixed=np.zeros(duration*24000,np.float32)
 for cue,audio in zip(cues,clips):
  i=round(cue['start']*24000);mixed[i:i+len(audio)]+=audio
 write(out/'narration.wav',mixed)
 (out/'cues.json').write_text(json.dumps(cues,ensure_ascii=False,indent=2),encoding='utf8')
 (out/'narration.srt').write_text('\n'.join(f"{i+1}\n{st(c['start'])} --> {st(c['end'])}\n{c['text']}\n" for i,c in enumerate(cues)),encoding='utf8')
 return duration,scenes
def st(t):
 ms=round(t*1000);h,ms=divmod(ms,3600000);m,ms=divmod(ms,60000);s,ms=divmod(ms,1000)
 return f'{h:02}:{m:02}:{s:02},{ms:03}'
def render(voiced):
 OUT.mkdir(exist_ok=True)
 if voiced:
  duration,scenes=voice(OUT)
  CUES.extend(json.loads((OUT/'cues.json').read_text(encoding='utf8')))
 else:
  scenes=[];duration=0
  for key,n,_ in SCENES:scenes.append((key,duration,duration+n));duration+=n
 tmp=OUT/'silent.partial.mp4'
 proc=subprocess.Popen(['ffmpeg','-v','error','-y','-f','image2pipe','-vcodec','png','-framerate',str(FPS),'-i','-','-an','-c:v','libx264','-preset','veryfast','-crf','20','-pix_fmt','yuv420p',str(tmp)],stdin=subprocess.PIPE)
 try:
  k=0
  for i in range(math.ceil(duration*FPS)):
   t=i/FPS
   while k<len(scenes)-1 and t>=scenes[k][2]:k+=1
   key,start,end=scenes[k]
   proc.stdin.write(cairosvg.svg2png(bytestring=scene_frame(key,t-start,end-start).encode()))
  proc.stdin.close()
  if proc.wait():raise RuntimeError('encoder failed')
 except BaseException:
  if proc.poll() is None:proc.kill()
  proc.wait();tmp.unlink(missing_ok=True);raise
 final=OUT/('Bus_Bag_Comedy_Sinhala.mp4' if voiced else 'Bus_Bag_Comedy_Visual.mp4')
 if voiced:
  subprocess.run(['ffmpeg','-v','error','-y','-i',tmp.name,'-i','narration.wav','-vf',"subtitles=narration.srt:force_style='FontName=Noto Sans Sinhala,FontSize=22,Outline=2,MarginV=16'",'-map','0:v','-map','1:a','-c:v','libx264','-c:a','aac','-pix_fmt','yuv420p','-movflags','+faststart',final.name],cwd=OUT,check=True)
  tmp.unlink()
 else:tmp.replace(final)
 subprocess.run(['ffmpeg','-v','error','-i',str(final),'-f','null','-'],check=True)
 (OUT/'report.json').write_text(json.dumps(dict(duration=duration,scenes=scenes,voiced=voiced,manual_review_required=True),indent=2))
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--voice',action='store_true');p.add_argument('--selftest',action='store_true');a=p.parse_args()
 F.load()
 if a.selftest:verify()
 else:render(a.voice)
