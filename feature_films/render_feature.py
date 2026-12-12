"""Two new feature-length Sinhala cartoons, with the existing human and animal rigs."""
import asyncio,json,math,os,subprocess,hashlib,wave
from pathlib import Path
import numpy as np
import cairo
from PIL import Image,ImageDraw,ImageFont,features
import world_tumbling_hare as h
import sinhala_dub
import daily_comedy as daily
from jungle_animals import jungle_world,hop_travel,rock_y,shape,line,ell
from animal_rigs import draw_animal
from rabbit_rig import rabbit
from wildlife_rigs import draw_rear
MODE=os.environ['FEATURE_KIND']
STORY=json.loads(Path('feature_stories.json').read_text(encoding='utf-8'))[MODE]
OUT=Path('feature_output');OUT.mkdir(exist_ok=True)
a=h.a;a.OUT=OUT
FPS=30
scenes=STORY['scenes']
assert len(scenes)>=5
if MODE=='andare':
 for sc in scenes:
  if 'route' not in sc:
   sc['facing']={n:('right' if x<sum(sc['positions'])/len(sc['positions']) else 'left') for n,x in zip(sc['cast'],sc['positions'])}
   if sc['rows'][0]['n']=='narrator' and sc['env'] in ('road_side','well','field','mud_house'):
    if 'andare' in sc['cast']:sc['entrance']='andare';sc['walk_distance']=125
 daily.validate(STORY);daily.OUT=OUT;daily.configure(STORY)
a.OUT=OUT
a.STORY=[(str(i),[(r['n'],r['en'],r['si']) for r in sc['rows']]) for i,sc in enumerate(scenes)]
a.LAUGH_BEATS={}
a.SI_ACTIONS={r['en']:r['act'] for sc in scenes for r in sc['rows']}
duration,cues,bounds=asyncio.run(sinhala_dub.audio(a))
assert len(bounds)==len(scenes) and duration>300, ('Actual speech duration too short',duration)
assert [(q['speaker'],q['si']) for q in cues]==[(r['n'],r['si']) for sc in scenes for r in sc['rows']]
assert all(q['backend']=='voice-studio-v4-piper' and q['language']=='si-LK' and q['end']>q['start'] for q in cues)
local=[[dict(q,start=q['start']-lo,end=q['end']-lo) for q in cues if q['scene']==name] for name,lo,hi in bounds]
ENV={'clearing':0,'burrow':2,'river':1,'ridge':3,'grove':4}
def jungle(i,t,span,qs):
 sc=scenes[i];env=ENV[sc['env']]
 s,c=jungle_world(env,t)
 # Different camera locations use the matching terrain and safe riverbank.
 active=next((q for q in qs if q['start']<=t<q['end']),None)
 narr=next((q for q in qs if q['speaker']=='narrator'),None)
 first_end=min(6.,narr['end']) if narr else 3.
 rows=sc['actors'];entries=[]
 for k,(role,species,x,y,z) in enumerate(rows):
  assert role!='narrator'
  # Approach during opening narration. Stop before dialogue; avoid crossing other actors.
  other=[r for r in rows if r[0]!=role]
  target=next((r[2] for r in other if active and r[0]==active['speaker']),sum(r[2] for r in other)/len(other))
  face='right' if target>x else 'left'
  offset=(-90 if x<640 else 90)
  xa=max(140,min(1140,x+offset))
  walk_end=max(.9,first_end-.1)
  q=None
  if species=='hare':xx,v,q=hop_travel(t,0,walk_end,xa,x)
  else:xx,v=h.travel(t,0,walk_end,xa,x)
  if v>.1:face='right' if x>xa else 'left'
  yy=rock_y(xx) if env==1 and species!='parrot' else y
  if species=='parrot':
   # Approach by flight, then perch on a drawn branch beside the other actors.
   flight=max(0,1-t/max(.9,walk_end))
   yy=y-40*math.sin(math.pi*min(1,t/walk_end))
   v=max(v,65*flight)
   if t>=walk_end:
    foot=yy+42*z
    line(c,[(xx-55,foot+4),(xx+55,foot)],'#645039',12)
  m=h.say(qs,role,t)
  assert m==0 or (active and active['speaker']==role)
  entries.append((yy,role,species,xx,z,v,m,face,q))
 for yy,role,species,xx,z,v,m,face,q in sorted(entries,key=lambda u:u[0]):
  if species=='hare':rabbit(c,xx,yy,t,z,v,m,face,q=q)
  else:draw_animal(c,species,xx,yy,t,z,v,m,face)
 s.flush()
 return h.sub.compose(s,t,qs)
def render(i,t):
 _,lo,hi=bounds[i]
 return daily.draw(scenes[i],t,local[i],STORY['genre']) if MODE=='andare' else jungle(i,t,hi-lo,local[i])
# Before expensive render, test every scene and every dialogue speaker at actual cue midpoint.
checks=0
for i,qs in enumerate(local):
 for q in qs:
  t=(q['start']+q['end'])/2
  s=render(i,t);s.flush()
  assert (s.get_width(),s.get_height())==(1280,720)
  assert len(s.get_data())==1280*720*4
  checks+=1
 s=render(i,min(2,bounds[i][2]-bounds[i][1]));s.write_to_png(str(OUT/f'scene_{i+1:02}.png'))
 print('Scene checks',i+1,len(qs),flush=True)
# Render individual scene chunks with exact integer frame boundaries; no lost dialogue.
clips=[]
for i,(_,lo,hi) in enumerate(bounds):
 first=round(lo*FPS);last=round(hi*FPS) if i+1<len(bounds) else round(duration*FPS)
 if i==0:first=0
 if i+1<len(bounds):last=round(bounds[i+1][1]*FPS)
 dst=OUT/f'chunk_{i:02}.mp4'
 proc=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pixel_format','bgr0','-video_size','1280x720','-framerate',str(FPS),'-i','-','-an','-c:v','libx264','-threads','4','-preset','veryfast','-crf','17','-pix_fmt','yuv420p',str(dst)],stdin=subprocess.PIPE)
 try:
  for j in range(first,last):
   s=render(i,max(0,j/FPS-lo));s.flush()
   data=bytes(s.get_data());assert len(data)==1280*720*4
   assert proc.stdin.write(data)==len(data)
  proc.stdin.close();assert proc.wait()==0
 except BaseException:
  proc.kill();proc.wait();raise
 clips.append(dst)
 print('Rendered scene',i+1,'/',len(bounds),'frames',last-first,flush=True)
(OUT/'concat.txt').write_text(''.join("file '"+p.name+"'\n" for p in clips))
# Existing drawing engine is 720p. Encode an explicitly labelled 2160p upscale.
video=OUT/(STORY['id']+'.mp4')
subprocess.run(['ffmpeg','-v','error','-y','-f','concat','-safe','0','-i',str(OUT/'concat.txt'),'-i',str(OUT/'dialogue.wav'),'-vf','scale=3840:2160:flags=lanczos','-c:v','libx264','-threads','4','-preset','veryfast','-crf','21','-maxrate','13M','-bufsize','26M','-pix_fmt','yuv420p','-c:a','aac','-b:a','192k','-map','0:v','-map','1:a','-movflags','+faststart',str(video)],check=True)
probe=json.loads(subprocess.check_output(['ffprobe','-v','error','-show_streams','-show_format','-of','json',str(video)]))
vs=next(s for s in probe['streams'] if s['codec_type']=='video');aud=next(s for s in probe['streams'] if s['codec_type']=='audio')
assert (vs['width'],vs['height'])==(3840,2160) and int(vs['nb_frames'])==duration*FPS
assert float(probe['format']['duration'])>300 and abs(float(aud['duration'])-duration)<.5
subprocess.run(['ffmpeg','-v','error','-xerror','-i',str(video),'-map','0:v','-map','0:a','-f','null','-'],check=True)
# Thumbnail from an actual scene, not a fabricated image.
thumb=OUT/'thumbnail.jpg';im=Image.open(OUT/'scene_05.png').convert('RGB')
d=ImageDraw.Draw(im);font=ImageFont.truetype(os.environ['CARTOON_SINHALA_FONT'],44,layout_engine=ImageFont.Layout.RAQM)
d.rounded_rectangle((35,30,1245,115),radius=18,fill='#1e2635')
d.text((640,73),STORY['title'],font=font,fill='#fff1be',anchor='mm',language='si')
im.save(thumb,quality=91)
digest=hashlib.sha256(json.dumps(STORY,ensure_ascii=False,sort_keys=True).encode()).hexdigest()
(OUT/'thumbnail_manifest.json').write_text(json.dumps(dict(story_id=STORY['id'],style='actual_scene_title_only',version='story_frame_title_v3',sha256=hashlib.sha256(thumb.read_bytes()).hexdigest())))
(OUT/'youtube_metadata.json').write_text(json.dumps(dict(story_id=STORY['id'],title=STORY['title']+' | Real Cartoon',description=STORY['title']+' — මුල් සිංහල කාටූන් කතාවක්.\n\n#RealCartoon #SinhalaCartoon #CartoonWorld',tags=['Sinhala cartoon','Real Cartoon','සිංහල කාටූන්'],audience='kids',script_sha256=digest,genre_kind='andare' if MODE=='andare' else 'animal'),ensure_ascii=False))
(OUT/'verification.json').write_text(json.dumps(dict(id=STORY['id'],duration=duration,scenes=len(scenes),lines=len(cues),video=video.name,dialogue_language='si-LK',subtitle_style='verified_sinhala_unicode_v3',character_renderer='heritage_v2' if MODE=='andare' else 'original_articulated_animals',speaker_acting_checks=checks,stream_verification=dict(audio=True,frames=int(vs['nb_frames']),width=3840,height=2160),resolution='2160p upscale from 720p',visual_review_required=True,script_sha256=digest),ensure_ascii=False,indent=2))
print('Verified 2160p video',duration,'seconds',len(scenes),'scenes',flush=True)
