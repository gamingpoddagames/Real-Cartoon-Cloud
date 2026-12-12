import asyncio, subprocess, json
import cairo
import world_tumbling_hare as h
import sinhala_dub
from jungle_animals import elephant_reference,directional_view,jungle_world
from pathlib import Path
out=Path('elephant_all_sides');out.mkdir(exist_ok=True)
a=h.a;a.OUT=out;a.LAUGH_BEATS={}
a.STORY=[(str(i),[('farmer',key,si)]) for i,(key,si) in enumerate([
 ('right','මම කැලේ පාර දිගේ යනවා.'),
 ('left','දැන් මම ආපහු එනවා.'),
 ('front','ආයුබෝවන් යාළුවනේ!'),
 ('rear','මම දැන් ගඟ ළඟට යනවා.'),
 ('talk','අපි හැමෝම කැලෑව ආරක්ෂා කරමු.')])]
duration,cues,bounds=asyncio.run(sinhala_dub.audio(a))
assert len(cues)==5 and all(q['speaker']=='farmer' and q['backend']=='voice-studio-v4-piper' for q in cues)
local=[[dict(q,start=q['start']-lo,end=q['end']-lo) for q in cues if q['scene']==name] for name,lo,hi in bounds]
proc=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pixel_format','bgr0','-video_size','1280x720','-framerate','30','-i','-','-an','-c:v','libx264','-preset','veryfast','-pix_fmt','yuv420p',str(out/'silent.mp4')],stdin=subprocess.PIPE)
i=0
for j in range(duration*30):
 t=j/30
 while i+1<len(bounds) and t>=bounds[i+1][1]:i+=1
 _,lo,hi=bounds[i];u=max(0,t-lo);span=hi-lo;end=max(.5,span-.4)
 s,c=jungle_world(0,u);m=h.say(local[i],'farmer',u)
 if i in (0,1):
  x,v=h.travel(u,0,end,260 if i==0 else 940,850 if i==0 else 400)
  elephant_reference(c,x,650,u,1 if i==0 else -1,2.2,v,m)
 elif i in (2,3):
  yy,v=h.travel(u,0,end,520 if i==2 else 650,650 if i==2 else 520)
  directional_view(c,'farmer',640,yy,u,1.6+(yy-520)/130*.7,v,m,i==2)
 else:elephant_reference(c,540,650,u,1,2.7,0,m)
 s.flush()
 if j==round(lo*30)+15:s.write_to_png(str(out/f'view_{i}.png'))
 frame=bytes(s.get_data());assert len(frame)==1280*720*4
 assert proc.stdin.write(frame)==len(frame)
proc.stdin.close();assert proc.wait()==0
dst=out/'Elephant-Walk-Talk.mp4'
subprocess.run(['ffmpeg','-v','error','-y','-i',str(out/'silent.mp4'),'-i',str(out/'dialogue.wav'),'-c:v','copy','-c:a','aac','-movflags','+faststart',str(dst)],check=True)
subprocess.run(['ffmpeg','-v','error','-xerror','-i',str(dst),'-f','null','-'],check=True)
(out/'verification.json').write_text(json.dumps(dict(views=['right','left','front','rear','talk'],voice='si-LK',duration=duration,manual_review_required=True)))
