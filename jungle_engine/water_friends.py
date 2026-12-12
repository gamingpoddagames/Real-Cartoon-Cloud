import os, asyncio, math, json, wave, subprocess
import numpy as np
import cairo
import world_tumbling_hare as h
import sinhala_dub
from animate import ell
h.ID='jungle-water-friends'
h.TITLE='කැලේ දිය උල්පත'
h.ROWS=[
 [('narrator','morning','වනාන්තරයේ පුංචි හාවා වතුර සොයමින් පැන පැන ගියා.'),
 ('wife','bird','යාළුවේ, ගඟ ළඟ වතුර තියෙනවා.'),
 ('son','reply','එහෙනම් අපි එතැනට යමු.')],
 [('king','lion','හැමෝම සෙමින් ගල් පාර දිගේ එන්න.'),
 ('farmer','boar','හරි, මමත් ඔයාලා එක්ක එන්නම්.'),
 ('villager','snake','බය වෙන්න එපා. මම පාරෙන් අයින් වෙන්නම්.')],
 [('andare','monkey','අන්න වතුර! අපි හැමෝටම ඇති.'),
 ('son','thanks','යාළුවනේ, ඔයාලට ගොඩක් ස්තුතියි.'),
 ('narrator','ending','සතුන් හැමෝම සතුටින් ගඟ අසල විවේක ගත්තා.')]]
h.OUT=h.ROOT/'jungle_water_output';h.OUT.mkdir(exist_ok=True)
a=h.a;a.OUT=h.OUT;a.STORY=[(str(i),r) for i,r in enumerate(h.ROWS)];a.LAUGH_BEATS={}
duration,cues,bounds=asyncio.run(sinhala_dub.audio(a))
assert len(cues)==9 and all(q['backend']=='voice-studio-v4-piper' for q in cues)
assert [(q['speaker'],q['si']) for q in cues]==[(n,si) for rows in h.ROWS for n,_,si in rows]
from jungle_animals import *
def render(i,t,span,local):
 s,c=jungle_world(min(i,1),t)
 entries=[]
 def actor(role,species,xa,xb,y,face=1,begin=0,end=None,z=1.4):
  end=end or span*.85
  if species=='hare':
   x,v,q=hop_travel(t,begin,end,xa,xb)
   # Feed a continuous shared hop clock to the articulated renderer.
   cycles=max(1,round((end-begin)*2.0))
   clock=max(0,min(1,(t-begin)/(end-begin)))*cycles/2.2
  else:x,v=h.travel(t,begin,end,xa,xb);clock=t
  yy=rock_y(x) if i in (1,2) and species!='bird' else y
  assert role!='narrator', 'Narrator must never be assigned to an on-screen animal'
  m=0 if role=='none' else h.say(local,role,t)
  def paint():
   if species=='hare':polished_actor(c,h.hare,'son',x,yy,clock,face,z,v,m)
   elif species=='elephant':polished_actor(c,h.elephant,'farmer',x,yy,t,face,z,v,m)
   elif species=='monkey':polished_actor(c,h.monkey,'andare',x,yy,t,face,z,v,m)
   elif species=='deer':h.deer(c,x,yy,t,face,z,v,m)
   else:{'lion':h.lion,'bird':draw_bird,'boar':draw_boar,'snake':draw_snake}[species](c,x,yy,t,face,z,v,m)
  entries.append((yy,paint))
 if i==0:
  actor('son','hare',130,710,640,z=1.65)
  actor('wife','bird',300,900,310,z=1.4)
 elif i==1:
  actor('king','lion',720,960,610,z=1.45)
  actor('farmer','boar',390,630,610,z=1.35)
  actor('villager','snake',170,330,610,z=1.2)
 else:
  actor('son','hare',170,360,650,z=1.5)
  actor('andare','monkey',450,620,610,z=1.3)
  actor('none','elephant',900,1100,610,z=1.2)
  actor('none','bird',180,1100,220,z=1)
 for _,paint in sorted(entries,key=lambda q:q[0]):paint()
 s.flush();return h.sub.compose(s,t,local)
local=[[dict(q,start=q['start']-lo,end=q['end']-lo) for q in cues if q['scene']==name] for name,lo,hi in bounds]
for i,(_,lo,hi) in enumerate(bounds):render(i,min(3,hi-lo),hi-lo,local[i]).write_to_png(str(h.OUT/f'scene_{i+1}.png'))
# Preserve original narration with quiet original footstep effects; no English fallback.
with wave.open(str(h.OUT/'dialogue.wav'),'rb') as w:
 sr=w.getframerate();assert sr==24000;pcm=np.frombuffer(w.readframes(w.getnframes()),dtype='<i2').astype(np.float32)/32768
rng=np.random.default_rng(88)
for _,lo,hi in bounds:
 for at in np.arange(lo+.2,min(lo+2,hi),.5):
  j=int(at*sr);n=min(int(.12*sr),len(pcm)-j)
  if n>0:
   t=np.arange(n)/sr;pcm[j:j+n]+=.025*rng.normal(0,1,n)*np.exp(-t*40)
# Quiet original synthesized forest ambience, with stream only in river shot.
for i,(_,lo,hi) in enumerate(bounds):
 j=max(0,int(lo*sr));n=min(len(pcm)-j,int((hi-lo)*sr))
 if n<=0:continue
 tt=np.arange(n)/sr;noise=rng.normal(0,1,n)
 breeze=np.convolve(noise,np.ones(32)/32,mode='same')*.012
 fade=np.minimum(1,np.minimum(tt*4,(n/sr-tt)*4))
 bed=breeze
 if i==1:bed=bed+np.convolve(noise,np.ones(9)/9,mode='same')*.018
 for at in np.arange(.7,n/sr-.3,3.1):
  k=int(at*sr);length=min(int(.24*sr),n-k);u=np.arange(length)/sr
  bed[k:k+length]+=.012*np.sin(2*np.pi*(2100*u+450*u*u))*np.sin(np.pi*u/.24)**2
 pcm[j:j+n]+=bed*fade
a.old.write_wav(h.OUT/'mixed.wav',pcm/max(1,float(np.max(np.abs(pcm)))/.96))
proc=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pixel_format','bgr0','-video_size','1280x720','-framerate','30','-i','-','-an','-c:v','libx264','-threads','4','-preset','veryfast','-crf','21','-pix_fmt','yuv420p',str(h.OUT/'silent.mp4')],stdin=subprocess.PIPE)
i=0
for j in range(duration*30):
 t=j/30
 while i+1<len(bounds) and t>=bounds[i+1][1]:i+=1
 _,lo,hi=bounds[i]
 surface=render(i,max(0,t-lo),hi-lo,local[i])
 surface.flush()
 assert surface.get_width()==1280 and surface.get_height()==720
 assert surface.get_stride()==1280*4
 frame=bytes(surface.get_data())
 assert len(frame)==1280*720*4
 written=proc.stdin.write(frame)
 assert written==len(frame), (j,written,len(frame))
 if j%150==0: print('Rendered',j,'/',duration*30,flush=True)
proc.stdin.close();assert proc.wait()==0
dst=h.OUT/'Jungle-Water-Friends.mp4'
subprocess.run(['ffmpeg','-v','error','-y','-i',str(h.OUT/'silent.mp4'),'-i',str(h.OUT/'mixed.wav'),'-map','0:v','-map','1:a','-c:v','copy','-c:a','aac','-movflags','+faststart',str(dst)],check=True)
subprocess.run(['ffmpeg','-v','error','-xerror','-i',str(dst),'-f','null','-'],check=True)
(h.OUT/'verification.json').write_text(json.dumps(dict(id=h.ID,scenes=3,lines=9,language='si-LK',animals_only=True,preview=True,manual_review_required=True,duration=duration),ensure_ascii=False))