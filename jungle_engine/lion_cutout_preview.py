import asyncio,subprocess,json
from pathlib import Path
import world_tumbling_hare as h
import sinhala_dub
from jungle_animals import jungle_world
from lion_cutout import lion_cutout
out=Path('lion_cutout_preview');out.mkdir(exist_ok=True)
a=h.a;a.OUT=out;a.LAUGH_BEATS={}
a.STORY=[('0',[('farmer','hello','ආයුබෝවන් යාළුවනේ! මම මේ කැලේ සිංහයා. අපි හැමෝම කැලෑව ආරක්ෂා කරමු.')])]
duration,cues,bounds=asyncio.run(sinhala_dub.audio(a))
assert len(cues)==1 and cues[0]['backend']=='voice-studio-v4-piper'
length=8+duration
proc=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pixel_format','bgr0','-video_size','1280x720','-framerate','30','-i','-','-an','-c:v','libx264','-preset','veryfast','-pix_fmt','yuv420p',str(out/'silent.mp4')],stdin=subprocess.PIPE)
for j in range(round(length*30)):
 t=j/30;s,c=jungle_world(0,t)
 if t<4:x,v=h.travel(t,0,4,260,850);face=1;m=0
 elif t<8:x,v=h.travel(t-4,0,4,850,350);face=-1;m=0
 else:x=640;v=0;face=1;m=h.say(cues,'farmer',t-8)
 lion_cutout(c,x,630,t,2.5,v,m,face)
 s.flush()
 if j in (45,165,255):s.write_to_png(str(out/f'frame_{j}.png'))
 frame=bytes(s.get_data());assert len(frame)==1280*720*4
 assert proc.stdin.write(frame)==len(frame)
proc.stdin.close();assert proc.wait()==0
dst=out/'Lion-Cutout-Walk-Talk.mp4'
subprocess.run(['ffmpeg','-v','error','-y','-i',str(out/'silent.mp4'),'-i',str(out/'dialogue.wav'),'-af','adelay=8000:all=1,apad','-t',str(length),'-c:v','copy','-c:a','aac','-movflags','+faststart',str(dst)],check=True)
subprocess.run(['ffmpeg','-v','error','-xerror','-i',str(dst),'-f','null','-'],check=True)
(out/'verification.json').write_text(json.dumps(dict(original_art=True,cutout=True,views=['right','left'],voice='si-LK',manual_review_required=True)))
