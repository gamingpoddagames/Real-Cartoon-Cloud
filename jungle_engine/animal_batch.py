import asyncio, subprocess,json,os,math
from pathlib import Path
import world_tumbling_hare as h
import sinhala_dub
from jungle_animals import jungle_world,hop_travel
from animal_rigs import draw_animal
from rabbit_rig import rabbit as dedicated_rabbit
from wildlife_rigs import draw_rear
out=Path('animal_batch');out.mkdir(exist_ok=True)
animals=['lion','hare','monkey','deer','boar','snake','parrot','tiger','bear','crocodile','peacock','elephant']
names=['සිංහයා','හාවා','වඳුරා','මුවා','වල් ඌරා','සර්පයා','ගිරවා','කොටියා','වලසා','කිඹුලා','මොනරා','අලියා']
selected=os.environ.get('ANIMAL_REVIEW_SET','lion,hare,monkey').split(',')
chosen=[(sp,name) for sp,name in zip(animals,names) if sp in selected]
assert chosen and len(chosen)==len(set(selected)),selected
animals,names=map(list,zip(*chosen))
a=h.a;a.OUT=out;a.LAUGH_BEATS={}
a.STORY=[(str(i),[('farmer','hello','ආයුබෝවන්! මම '+name+'.')]) for i,name in enumerate(names)]
duration,cues,bounds=asyncio.run(sinhala_dub.audio(a))
assert len(cues)==len(animals) and all(q['backend']=='voice-studio-v4-piper' for q in cues)
# Four separate directional shots and a dedicated spoken line per animal.
for i,(species,(_,lo,hi)) in enumerate(zip(animals,bounds)):
 length=max(1,hi-lo);lead=18 if species=='hare' else 14;frames=round((lead+length)*30)
 dest=out/(species+'.mp4')
 proc=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pixel_format','bgr0','-video_size','1280x720','-framerate','30','-i','-','-ss',str(lo),'-t',str(length),'-i',str(out/'dialogue.wav'),'-filter_complex',f'[1:a]adelay={lead*1000}:all=1,apad[a]','-map','0:v','-map','[a]','-t',str(frames/30),'-c:v','libx264','-preset','veryfast','-pix_fmt','yuv420p','-c:a','aac','-movflags','+faststart',str(dest)],stdin=subprocess.PIPE)
 local=[dict(q,start=q['start']-lo,end=q['end']-lo) for q in cues if q['scene']==bounds[i][0]]
 for j in range(frames):
  t=j/30;shot=min(4,int(t/3));u=t-shot*3
  view=['right','left','front','rear','front'][shot]
  x=640;y=620;z=2.5;v=0;m=0;q=None;action='auto'
  if species in ('crocodile','tiger','lion'):z=2.0
  if species=='tiger':z=1.8
  if species=='elephant':z=1.65
  if species=='deer':z=1.9
  if species=='hare':z=1.8
  if shot<4:
   if shot<2:
    xa,xb=(450,830) if shot==0 else (830,450)
    if species=='hare':x,v,q=hop_travel(u,0,3,xa,xb)
    else:x,v=h.travel(u,0,3,xa,xb)
   else:
    if species=='hare':y,v,q=hop_travel(u,0,3,470 if shot==2 else 650,650 if shot==2 else 470)
    else:y,v=h.travel(u,0,3,470 if shot==2 else 650,650 if shot==2 else 470)
    z=1.6+(y-470)/180
    if species in ('crocodile','tiger','lion','deer'):z*=.8
    if species=='elephant':z*=.65
    if species=='hare':z*=.70
    if species=='tiger':z*=.9
  else:
   if species=='hare' and t<lead:
    action='sniff' if t<14 else ('groom' if t<16 else 'stand')
    view='right' if action=='sniff' else 'front'
   else:m=h.say(local,'farmer',t-lead) if t>=lead else 0
  if species=='parrot':
   # Landing and perching after four directional flight shots.
   flight=1 if t<12 else max(0,1-(t-12)/1.5)
   y-=42*z+flight*(170+10*math.sin(t*4))
   if 12<=t<13.5:v=45*flight
  s,c=jungle_world(0,t)
  if species=='hare' and view=='rear':draw_rear(c,species,x,y,t,z,v,q)
  elif species=='hare':dedicated_rabbit(c,x,y,t,z,v,m,view,q=q,action=action)
  else:draw_animal(c,species,x,y,t,z,v,m,view)
  s.flush()
  if j%90==45:s.write_to_png(str(out/f'{species}_{j//90}.png'))
  frame=bytes(s.get_data());assert len(frame)==1280*720*4
  assert proc.stdin.write(frame)==len(frame)
 proc.stdin.close();assert proc.wait()==0
 subprocess.run(['ffmpeg','-v','error','-xerror','-i',str(dest),'-f','null','-'],check=True)
 print('Verified decode:',species,flush=True)
(out/'verification.json').write_text(json.dumps(dict(animals=animals,views=['right','left','front','rear','talk'],visual_review_required=True,voice='si-LK',rabbit_actions=['hop','blink','gaze','ear_twitch','breathing','sniff','groom','stand','talk'])))
