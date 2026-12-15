"""Reusable screenplay-to-film compiler. No episode-specific renderer functions.
Strict supported vocabulary; reject unknown actions rather than invent broken motion.
"""
import argparse, asyncio, io, json, math, os, pathlib, subprocess, sys, types
import cairosvg
from PIL import Image,ImageChops
import film as F
import cattle_episode as C
import bus_cabin as B
from art import DEFS,box,path,ell,g
ROOT=pathlib.Path(__file__).resolve().parent
OUT=ROOT/'studio_output'
W,H,FPS=1280,720,24
SCENE_TYPES={'village','forest','night','bus_stop','bus'}
CAST={'ruwan':'andare','mala':'wife','father':'farmer','passenger':'villager','conductor':'villager','driver':'farmer','police1':'king','police2':'villager','thief':'andare','mother':'mother','girl':'girl','child':'son'}
ACTIONS={'stand','walk','sit','drive','shock','kick_slip'}
PROPS={'bag','banana','ticket'}
def require(ok,msg):
 if not ok:raise ValueError(msg)
def compile_script(doc):
 require(isinstance(doc,dict) and isinstance(doc.get('scenes'),list),'Expected a screenplay with scenes')
 require(isinstance(doc.get('title'),str) and doc['title'].strip(),'Title required')
 require(1<=len(doc['scenes'])<=30,'Scene count 1..30')
 prev={};previous_location=None
 for i,s in enumerate(doc['scenes']):
  require(isinstance(s,dict),f'Scene {i+1} must be an object')
  loc=s.get('location');require(loc in SCENE_TYPES,f'Scene {i+1}: unsupported location {loc}')
  s['id']=f'scene_{i+1:02}'
  d=s.setdefault('seconds',6);require(isinstance(d,(int,float)) and 2<=d<=40,'Scene duration 2..40 seconds')
  people=s.get('actors',[]);require(isinstance(people,list),'Actors must be a list')
  exits=s.get('exits',[]);require(isinstance(exits,list) and all(x in CAST for x in exits),'Invalid exit list')
  if loc=='bus' and previous_location=='bus':
   present={a.get('role') for a in people}
   for role,old in prev.items():
    if old['action'] in ('sit','drive') and role not in present and role not in exits:
     people.append(dict(old))
  require(1<=len(people)<=7,'1..7 actors per scene')
  ids=set();occupied=set()
  for a in people:
   role=a.get('role');require(role in CAST and role not in ids,f'Invalid or repeated actor {role}')
   ids.add(role);action=a.setdefault('action','stand');require(action in ACTIONS,f'Unsupported action: {action}')
   require(action!='shock' or role=='mala','Shock rig currently supports Mala')
   require(action!='kick_slip' or (role=='ruwan' and loc in ('village','forest')),'Kick-slip action requires Ruwan in a dry outdoor setting')
   if role=='driver':require(action=='drive' and loc=='bus','Driver must occupy driver station')
   if action=='drive':require(role=='driver' and loc=='bus','Driving requires bus driver')
   if action=='sit':
    seat=a.get('seat');require(loc=='bus' and type(seat) is int and 0<=seat<len(B.SEATS),'Sitting needs a real seat')
    require(seat not in occupied,'Two actors on the same seat');occupied.add(seat)
   elif action!='drive':
    x=a.get('x');require(isinstance(x,(int,float)) and 75<=x<=1200,f'{role}: x outside stage')
    if action=='kick_slip':require(130<=x<=1050,'Kick and fall must stay in frame')
    if action=='walk':
     require(loc!='bus','Bus passengers cannot walk while bus is moving in this rig')
     end=a.get('to');require(isinstance(end,(int,float)) and x<=end<=min(x+300,1200),'Walk must go right, maximum 360px')
  standing=[a for a in people if a['action'] in ('stand','walk','shock','kick_slip')]
  for a,b in zip(sorted(standing,key=lambda a:a['x']),sorted(standing,key=lambda a:a['x'])[1:]):
   require(max(a['x'],a.get('to',a['x']),a['x']+115 if a['action']=='kick_slip' else a['x'])+115<=b['x'],'Overlapping actor paths')
  for line in s.get('dialogue',[]):
   require(isinstance(line,dict) and line.get('speaker') in (ids|{'narrator'}),'Dialogue speaker absent from scene')
   text=line.get('text','');require(isinstance(text,str) and any('\u0d80'<=c<='\u0dff' for c in text) and len(text)<=350,'Dialogue must be Sinhala, max 350 characters')
  for p in s.get('props',[]):
   require(not (p.get('kind')=='banana' and any(a['action']=='kick_slip' for a in people)),'Kick-slip includes its own attached banana prop')
   require(p.get('kind') in PROPS,'Unsupported prop')
   place=p.get('place')
   if place=='seat':
    require(loc=='bus' and type(p.get('seat')) is int and 0<=p['seat']<len(B.SEATS),'Prop seat unavailable')
    require(p['seat'] not in occupied,'Prop overlaps occupied seat; use lap')
   elif place=='lap':
    require(any(a['role']==p.get('actor') and a['action']=='sit' for a in people),'Lap requires seated actor')
   elif place=='ground':
    require(isinstance(p.get('x'),(int,float)) and 30<=p['x']<=1250,'Prop outside stage')
   else:raise ValueError('Unsupported prop attachment')
  prev={a['role']:a for a in people};previous_location=loc
 return doc
def position(a,t,d):
 act=a['action']
 if act=='drive':return B.DRIVER_X,B.DRIVER_Y,0
 if act=='sit':return B.SEATS[a['seat']],B.SEAT_Y,0
 x=a['x'];distance=0
 if act=='walk':
  distance=(a['to']-x)*F.smooth(t/d);x+=distance
 return x,650,distance
def background(loc,t):
 if loc=='bus':return B.interior(t)
 if loc=='village':return C.landscape(t)+C.hut(115,365,1.15)+C.hut(875,390,.85)
 if loc=='bus_stop':return C.landscape(t)+C.bus_side(465,255,t)
 night=loc=='night'
 return C.landscape(t,night)+F.broadleaf(210,510,310,21,t)+F.broadleaf(1000,520,325,41,t)
def actor(a,t,d,mouth):
 role=a['role'];act=a['action'];x,y,travel=position(a,t,d)
 if act=='drive':return B.driver(t)
 if act=='sit':return B.seated(role,x,y,t,mouth=mouth,gaze=0)
 if act=='kick_slip':
  # Reuse the proven contact/slide/fall choreography as one parametric clip.
  u=9+6*min(1,max(0,t/d));px,mode,q=F.choreography(u)
  bx,by,angle=F.peel_position(u);gaze,pitch=F.acting_gaze(u)
  art=F.sprite('banana',bx,by,angle,.48)+F.actor(role,px,624,mode=mode,mouth=mouth,t=t,custom=q,gaze=gaze,pitch=pitch)+F.impact_stars(px,q,u)
  return g(art,f'translate({x-675*.88} {y-624*.88}) scale(.88)')
 if role in ('ruwan','mala'):
  mode='walk' if act=='walk' else 'stand'
  q=F.pose(role,travel/.88,mode)
  if act=='shock':
   q,w=F.shock_state(F.LAND_TIME+min(.48,t));mode='shock' if w>.05 else 'stand'
  gaze=0 if mouth>.05 or act!='walk' else 1
  return g(F.actor(role,0,0,mode=mode,t=t,mouth=mouth,custom=q,gaze=gaze),f'translate({x} {y}) scale(.88)')
 return C.person('farmer' if role=='conductor' else role,x,y,t,.86,travel=travel/.86 if act=='walk' else None,mouth=mouth)
def prop(p,actors):
 kind=p['kind'];place=p['place']
 if place=='seat':x,y=B.SEATS[p['seat']]+35,B.SEAT_Y
 elif place=='lap':
  a=next(a for a in actors if a['role']==p['actor']);x,y=B.SEATS[a['seat']]+42,B.SEAT_Y-7
 else:x,y=p['x'],650
 if kind=='banana':return F.sprite('banana',x,y,0,.48)
 if kind=='ticket':return box(x-13,y-17,26,17,'#fff4cf',2,'#947e56',2)
 return g(box(-25,-35,50,36,'#78543b',6,'#423329',3)+path('M-12 -35 V-45 Q0 -52 12 -45 V-35','none','#45352c',4)+box(-4,-20,8,7,'#e1c781',1),f'translate({x} {y})')
def mouth_for(cues,role,t):
 for c in cues:
  if c['speaker']==role and c['start']<=t<c['end']:
   m=c['mouth'];return m[min(len(m)-1,int((t-c['start'])/(c['end']-c['start'])*len(m)))]
 return 0
def frame(scene,t,d,cues=(),absolute=0):
 s=background(scene['location'],t)
 # Far seated figures before aisle actors. Props on laps are rendered last.
 for a in sorted(scene['actors'],key=lambda a:a['action'] not in ('sit','drive')):
  s+=actor(a,t,d,mouth_for(cues,a['role'],absolute))
 for p in scene.get('props',[]):s+=prop(p,scene['actors'])
 return f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}"><defs>{DEFS}</defs>{s}</svg>'
def preflight(doc):
 B.validate();OUT.mkdir(exist_ok=True)
 for scene in doc['scenes']:
  d=scene['seconds'];prev=None
  for i in range(9):
   t=d*i/8
   svg=frame(scene,t,d)
   img=Image.open(io.BytesIO(cairosvg.svg2png(bytestring=svg.encode()))).convert('RGB')
   require(img.size==(W,H),'Wrong frame size')
   require(len(img.getcolors(50000) or [])!=1,'Blank frame')
   if i in (0,4,8):img.save(OUT/f"{scene['id']}_{i}.png")
   prev=img
 print('Preflight: supported actions, seat/prop constraints and raster samples passed')
def make_voice(doc):
 import numpy as np
 src=pathlib.Path(os.environ['ORIGINAL_CARTOON_VOICE_SOURCE']).resolve()
 sys.path.insert(0,str(src));os.environ['CARTOON_VOICE_STUDIO_V4']='1'
 import sinhala_dub
 sys.path.insert(0,str(ROOT.parent/'stick_preview'))
 from voice_batch import model,write
 bank=pathlib.Path(os.environ['CARTOON_VOICE_STUDIO_MODELS'])
 for role in ('ruwan','mala'):model(role,bank)
 def pcm(p):return np.frombuffer(subprocess.check_output(['ffmpeg','-v','error','-i',str(p),'-ac','1','-ar','24000','-f','f32le','-']),dtype='<f4').copy()
 stub=types.SimpleNamespace(SR=24000,old=types.SimpleNamespace(read_pcm=pcm,write_wav=write),OUT=OUT)
 cues=[];clips=[];timeline=[];cursor=0
 for s in doc['scenes']:
  start=cursor;cursor+=.35
  for row in s.get('dialogue',[]):
   role=row['speaker'];line=row['text']
   audio,voice_id,backend=asyncio.run(sinhala_dub.synth(stub,line,'narrator' if role=='narrator' else CAST[role],OUT/f'line_{len(cues):03}.wav','talk'))
   require(backend=='voice-studio-v4-piper' and len(audio)>0,'Original voice failed')
   env=[min(1,float(np.sqrt(np.mean(audio[j:j+800]**2)))*7) for j in range(0,len(audio),800)]
   cues.append(dict(speaker=role,scene=s['id'],start=cursor,end=cursor+len(audio)/24000,text=line,mouth=env))
   clips.append(audio);cursor=cues[-1]['end']+.45
  cursor=max(cursor,start+s['seconds']);timeline.append((s,start,cursor))
 duration=math.ceil(cursor);audio=np.zeros(duration*24000,np.float32)
 for cue,clip in zip(cues,clips):
  i=round(cue['start']*24000);audio[i:i+len(clip)]+=clip
 if np.max(np.abs(audio))>.92:audio*=.92/np.max(np.abs(audio))
 write(OUT/'voice.wav',audio)
 (OUT/'cues.json').write_text(json.dumps(cues,ensure_ascii=False,indent=2),encoding='utf8')
 (OUT/'captions.srt').write_text('\n'.join(f"{i+1}\n{C.st(c['start'])} --> {C.st(c['end'])}\n{c['text']}\n" for i,c in enumerate(cues)),encoding='utf8')
 return duration,timeline,cues
def render(doc):
 OUT.mkdir(exist_ok=True,parents=True)
 (OUT/'Story_Sinhala.mp4').unlink(missing_ok=True)
 (OUT/'quality.json').unlink(missing_ok=True)
 preflight(doc)
 duration,timeline,cues=make_voice(doc)
 tmp=OUT/'video.partial.mp4';final=OUT/'Story_Sinhala.mp4'
 final.unlink(missing_ok=True)
 proc=subprocess.Popen(['ffmpeg','-v','error','-y','-f','image2pipe','-vcodec','png','-framerate',str(FPS),'-i','-','-an','-c:v','libx264','-preset','veryfast','-crf','19','-pix_fmt','yuv420p',str(tmp)],stdin=subprocess.PIPE)
 try:
  k=0
  for i in range(duration*FPS):
   t=i/FPS
   while k<len(timeline)-1 and t>=timeline[k][2]:k+=1
   s,start,end=timeline[k]
   proc.stdin.write(cairosvg.svg2png(bytestring=frame(s,min(t-start,end-start),end-start,cues,t).encode()))
  proc.stdin.close()
  require(proc.wait()==0,'Encoder failed')
 except BaseException:
  if proc.poll() is None:proc.kill()
  proc.wait();tmp.unlink(missing_ok=True);raise
 subprocess.run(['ffmpeg','-v','error','-y','-i',tmp.name,'-i','voice.wav','-vf',"subtitles=captions.srt:force_style='FontName=Noto Sans Sinhala,FontSize=22,Outline=2,MarginV=16'",'-map','0:v','-map','1:a','-c:v','libx264','-c:a','aac','-pix_fmt','yuv420p','-movflags','+faststart',final.name],cwd=OUT,check=True)
 subprocess.run(['ffmpeg','-v','error','-xerror','-i',str(final),'-f','null','-'],check=True)
 probe=json.loads(subprocess.check_output(['ffprobe','-v','error','-show_streams','-show_format','-of','json',str(final)]))
 require({s['codec_type'] for s in probe['streams']}=={'video','audio'},'Missing stream')
 require(abs(float(probe['format']['duration'])-duration)<.25,'Duration mismatch')
 visual_status='not_checked'
 if os.environ.get('STUDIO_VISUAL_QA')=='1':
  from story_director import review
  # Review frames from the final encoded video, including subtitles and voice timing.
  for scene,start,end in timeline:
   for i,fraction in ((0,.08),(4,.5),(8,.92)):
    at=min(duration-1/FPS,start+(end-start)*fraction)
    subprocess.run(['ffmpeg','-v','error','-y','-ss',str(at),'-i',str(final),'-frames:v','1',str(OUT/f"{scene['id']}_{i}.png")],check=True)
  visual_status=review(OUT,doc)['status']
 (OUT/'quality.json').write_text(json.dumps({'technical_checks':'passed','visual_quality':visual_status,'publish_allowed':False,'duration':duration,'scenes':len(timeline)},indent=2))
 tmp.unlink(missing_ok=True)
def main():
 p=argparse.ArgumentParser();p.add_argument('script');p.add_argument('--check',action='store_true');p.add_argument('--output',type=pathlib.Path);a=p.parse_args()
 global OUT
 if a.output:OUT=a.output.resolve()
 from story_input import load_script
 F.load();doc=compile_script(load_script(pathlib.Path(a.script)))
 require(sum(len(s.get('dialogue',[])) for s in doc['scenes'])>0,'At least one spoken line required')
 OUT.mkdir(exist_ok=True,parents=True);(OUT/'compiled.json').write_text(json.dumps(doc,ensure_ascii=False,indent=2),encoding='utf8')
 if a.check:preflight(doc)
 else:render(doc)
if __name__=='__main__':main()
