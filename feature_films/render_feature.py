"""Two new feature-length Sinhala cartoons, with the existing human and animal rigs."""
import asyncio,json,math,os,subprocess,hashlib,wave
from pathlib import Path
import numpy as np
import cairo
from PIL import Image,ImageDraw,ImageFont,features
import world_tumbling_hare as h
import sinhala_dub
import daily_comedy as daily
import andare_blocking
import cue_direction as direction
import canopy_camera
_original_plan=andare_blocking.plan
andare_blocking.plan=lambda *args:direction.human_plan(_original_plan,*args)
from jungle_animals import jungle_world,hop_travel,rock_y,shape,line,ell
from animal_rigs import draw_animal
from rabbit_rig import rabbit
from wildlife_rigs import draw_rear
MODE=os.environ['FEATURE_KIND']
STORY=json.loads(Path(os.environ.get('FEATURE_STORY_PATH','feature_stories.json')).read_text(encoding='utf-8'))[MODE]
SHADOW=STORY['id']=='andare-shadow-tax'
OUT=Path('feature_output');OUT.mkdir(exist_ok=True)
a=h.a;a.OUT=OUT
FPS=30
scenes=STORY['scenes']
assert len(scenes)>=5
if MODE=='andare':
 import andare_direction
 andare_direction.install()
 if SHADOW:
  import shadow_comedy
  shadow_comedy.install(STORY)
 for i,sc in enumerate(scenes):
  sc['_feature_scene']=i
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
if MODE=='andare':
 narr={q['voice'] for q in cues if q['speaker']=='narrator'};farmer={q['voice'] for q in cues if q['speaker']=='farmer'}
 assert narr and farmer and narr.isdisjoint(farmer),(narr,farmer)
 print('Distinct narrator and farmer voice models:',narr,farmer,flush=True)
 if not SHADOW:
  lo,hi=direction.window(local[2][0]);p0=daily.people(scenes[2],lo,local[2]);p1=daily.people(scenes[2],lo+min(2,(hi-lo)/2),local[2])
  for role in ('andare','farmer'):
   assert p1[role]['x']>p0[role]['x']+25 and p1[role]['view']=='right',(role,'paddy walk direction')
  assert abs((p1['farmer']['x']-p1['andare']['x'])-(p0['farmer']['x']-p0['andare']['x']))<5,'paired walk out of sync'
  print('Paired paddy walk verified',flush=True)
 else:
  lo,hi=direction.window(local[3][0])
  p0=daily.people(scenes[3],lo,local[3]);p1=daily.people(scenes[3],hi+.01,local[3])
  for role in ('andare','farmer'):
   assert p0[role]['y']-p1[role]['y']>40,(role,'paired walk to palace missing')
  print('Verified both characters travel toward palace',flush=True)
 andare_direction.verify_comedy(scenes,local)
ENV={'clearing':0,'burrow':2,'river':1,'ridge':3,'grove':4}
def jungle(i,t,span,qs):
 sc=scenes[i];env=ENV[sc['env']]
 s,c=jungle_world(env,t)
 # Wide establishing composition: no digital zoom, smaller actors, more environment.
 active=next((q for q in qs if q['start']<=t<q['end']),None)
 rows=sc['actors'];entries=[]
 # One motivated aerial cutaway, AFTER the rabbit's departure has been shown.
 # Dialogue, discovery, landing and group travel remain in the actual ground scene.
 if i==0:
  cue=qs[6];lo,hi=direction.window(cue)
  u=(t-lo)/(hi-lo)
  if .52<=u<1:
   shot=canopy_camera.canopy(t,(u-.52)/.48,'right')
   return h.sub.compose(shot,t,qs)
 # Perches are fixed parts of the location, not props that appear under a bird.
 # Incoming birds have only their destination tree; departures retain the original tree.
 sites={0:[(900,310)],2:[(1000,260)],4:[(495,285)],5:[(920,280)],8:[(1000,275)]}
 for px,py in sites.get(i,[]):
  bird=next((r for r in rows if r[1]=='parrot'),None)
  if bird:canopy_camera.perch(c,px,py,bird[4]*.76,t)
 poses={r[0]:direction.animal_pose(i,r,t,qs) for r in rows}
 for actor in rows:
  role,species,x,y,z=actor
  xx,yy,v,q,face,moving=poses[role]
  other=[r for r in rows if r[0]!=role]
  target=next((poses[r[0]][0] for r in other if active and r[0]==active['speaker']),sum(poses[r[0]][0] for r in other)/len(other))
  if not moving:
   # Keep body direction stable throughout a conversation; eyes and mouth act in place.
   if species=='parrot':
    ground=[r for r in other if r[1]!='parrot']
    target=sum(poses[r[0]][0] for r in ground)/max(1,len(ground))
   else:
    ground=[r for r in other if r[1]!='parrot'] or other
    target=sum(poses[r[0]][0] for r in ground)/max(1,len(ground))
   face='right' if target>xx else 'left'
  if env==1 and species!='parrot':yy=rock_y(xx)
  # Preserve relative animal sizes: hare smaller than deer; elephant visibly largest.
  z*=.76*({'hare':.83,'elephant':1.42,'deer':1.02,'parrot':1.0}.get(species,1.0))
  if species=='parrot' and (xx<-110 or xx>1390):continue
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
 if SHADOW:return shadow_comedy.frame(scenes[i],t,local[i],STORY['genre'])
 return andare_direction.frame(scenes[i],t,local[i],STORY['genre']) if MODE=='andare' else jungle(i,t,hi-lo,local[i])
if os.environ.get('FEATURE_MOTION_SAMPLE')=='1':
 if MODE=='jungle':
  print('Verified jungle travel events:',direction.verify_jungle(scenes,local),flush=True)
 # Exact story narration windows demonstrating movement, not a static montage.
 picks=([(2,0),(2,1),(3,3),(8,6)] if os.environ.get('BODY_REPAIR_REVIEW')=='1' else [(3,3),(3,5),(4,2),(5,1),(8,6)]) if MODE=='andare' else [(0,0),(0,6),(2,6),(4,2),(4,3),(5,6),(7,6),(8,0)]
 if SHADOW:picks=[(0,2),(1,4),(3,0),(5,7),(7,8),(7,9)]
 parts=[]
 for k,(i,j) in enumerate(picks):
  cue=local[i][j];lo=cue['start'];hi=cue['end'];span=hi-lo
  frames=math.ceil(span*24)
  silent=OUT/f'motion_{k}.mp4'
  proc=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pixel_format','bgr0','-video_size','1280x720','-framerate','24','-i','-','-vf','scale=640:360,setsar=1,setdar=16/9','-c:v','libx264','-preset','veryfast','-crf','23','-pix_fmt','yuv420p',str(silent)],stdin=subprocess.PIPE)
  for f in range(frames):
   surface=render(i,lo+f/24);surface.flush()
   data=bytes(surface.get_data());assert proc.stdin.write(data)==len(data)
  proc.stdin.close();assert proc.wait()==0
  clip=OUT/f'sample_{k}.mp4'
  subprocess.run(['ffmpeg','-v','error','-y','-i',str(silent),'-ss',str(bounds[i][1]+lo),'-i',str(OUT/'dialogue.wav'),'-map','0:v','-map','1:a','-t',str(frames/24),'-c:v','copy','-c:a','aac','-b:a','64k',str(clip)],check=True)
  parts.append(clip)
  print('Motion sample',MODE,i,j,'complete',flush=True)
 (OUT/'sample_concat.txt').write_text(''.join("file '"+p.name+"'\n" for p in parts))
 dst=OUT/(MODE+'-motion-review.mp4')
 subprocess.run(['ffmpeg','-v','error','-y','-f','concat','-safe','0','-i',str(OUT/'sample_concat.txt'),'-c','copy','-movflags','+faststart',str(dst)],check=True)
 subprocess.run(['ffmpeg','-v','error','-xerror','-i',str(dst),'-f','null','-'],check=True)
 print('Verified sample',dst,dst.stat().st_size,flush=True)
 raise SystemExit(0)

# Before expensive render, test every scene and every dialogue speaker at actual cue midpoint.
checks=0
if MODE=='jungle':print('Verified story motion events:',direction.verify_jungle(scenes,local),flush=True)
else:
 motion_checks=0
 for i,actors in direction.HUMAN.items():
  for role,(origin,events) in actors.items():
   for j,target in events:
    lo,hi=direction.window(local[i][j])
    before=daily.people(scenes[i],lo,local[i])[role]
    after=daily.people(scenes[i],hi+.01,local[i])[role]
    assert math.dist((before['x'],before['y']),(after['x'],after['y']))>15,(i,role,j,'human movement missing')
    motion_checks+=1
 print('Verified human movement events:',motion_checks,flush=True)
for i,qs in enumerate(local):
 for q in qs:
  t=(q['start']+q['end'])/2
  s=render(i,t);s.flush()
  assert (s.get_width(),s.get_height())==(1280,720)
  assert len(s.get_data())==1280*720*4
  checks+=1
 s=render(i,min(2,bounds[i][2]-bounds[i][1]));s.write_to_png(str(OUT/f'scene_{i+1:02}.png'))
 # Save start/mid/end of a narrated departure for visible motion review.
 for j in (0,len(qs)-1):
  q=qs[j]
  for k,f in enumerate((.12,.50,.88)):
   render(i,q['start']+(q['end']-q['start'])*f).write_to_png(str(OUT/f'action_{i+1:02}_{j}_{k}.png'))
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
subprocess.run(['ffmpeg','-v','error','-y','-f','concat','-safe','0','-i',str(OUT/'concat.txt'),'-i',str(OUT/'dialogue.wav'),'-vf','scale=3840:2160:flags=lanczos,setsar=1,setdar=16/9','-c:v','libx264','-threads','4','-preset','veryfast','-crf','21','-maxrate','13M','-bufsize','26M','-pix_fmt','yuv420p','-aspect','16:9','-c:a','aac','-b:a','192k','-map','0:v','-map','1:a','-movflags','+faststart',str(video)],check=True)
from finalize_feature import finish
finish(OUT,STORY,MODE)
# Separate small mobile MP4, same full story and explicit square pixels.
mobile=OUT/(MODE+'-mobile.mp4')
kbps=max(90,min(400,int(19_000_000*8/duration/1000)-52))
subprocess.run(['ffmpeg','-v','error','-y','-i',str(video),'-vf','scale=640:360:flags=lanczos,setsar=1,setdar=16/9','-r','24','-c:v','libx264','-preset','fast','-b:v',str(kbps)+'k','-maxrate',str(kbps)+'k','-bufsize',str(kbps*2)+'k','-pix_fmt','yuv420p','-aspect','16:9','-c:a','aac','-b:a','48k','-ac','1','-movflags','+faststart',str(mobile)],check=True)
import av
with av.open(str(mobile)) as media:
 assert media.streams.video[0].width==640 and media.streams.video[0].height==360
 assert abs(media.duration/av.time_base-duration)<1 and len(media.streams.audio)>0
 assert media.streams.video[0].sample_aspect_ratio==1
subprocess.run(['ffmpeg','-v','error','-xerror','-i',str(mobile),'-f','null','-'],check=True)
