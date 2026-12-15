"""Original non-graphic adaptation of the supplied story. Reuses Living World rig."""
import argparse, asyncio, io, json, math, os, pathlib, subprocess, sys, types
import cairosvg
from PIL import Image
import film as F
from art import DEFS,path,ell,box,g
ROOT=pathlib.Path(__file__).resolve().parent
OUT=ROOT/'cattle_episode_output'
W,H,FPS=1280,720,24
INK='#302b29'
# Scene labels, minimum visual durations, and original adapted narration.
SCENES=[
 ('village',9,[('narrator','මේ කොළඹට නුහුරු, හේන් ගොවිතැනින් ජීවත් වුණු දුෂ්කර ගමක්. දෙමව්පියෝ හේනට ගියාම වැඩිමල් දුව පොඩි දරුවන් බලාගත්තා.')]),
 ('school',8,[('narrator','දරුවන් පාසලටත් ගියා. විවේක කාලයේ ලැබෙන බිස්කට් ඔවුන්ට ලොකු සතුටක් වුණා.')]),
 ('night',9,[('narrator','කැලේ ජීවත් වුණු කුසගින්නෙන් පෙළුණු තරුණයෙක් රෑට ගමේ හරක් හොරකම් කළා. ඒවා විකුණන්න නොව, කෑමටයි.')]),
 ('arrest',8,[('narrator','එදා රෑ එළිවෙනකම් රැක සිටි පොලිස් නිලධාරීන් ඔහුව අල්ලා ගත්තා. උදේ වන විට ඔහු සිටියේ බොහොම අසරණ තත්ත්වයක.')]),
 ('bus_stop',8,[('narrator','හරක් හමක් ඔහුගේ පිටට දමා, ගම හරහා උදේ බස් රථය වෙත ගෙන ගියා. අප්පච්චිත් එක්ක මමත් ඒ බස් එකට නැග්ගා.')]),
 ('bus',12,[('narrator','ඔහු බස් රථයේ ඉදිරිපස බැටරි පෙට්ටිය අසල බිම වාඩි කර තිබුණා. බස් එක ගැස්සෙන හැම වෙලාවෙම ඔහු අමාරුවෙන් සමබරතාව රැකගත්තා.'),('narrator','නිලධාරීන් දෙන්නා එකිනෙකා දෙස බලා හිනා වුණා. ඒ දර්ශනය මට අමතක වුණේ නැහැ.')])
]
def head(role,turn=0,mouth=0,t=0,expression='neutral'):
 skin={'thief':'#a97249','father':'#c18b5d','child':'#d7a575','girl':'#d7a575','mother':'#bf8c60'}.get(role,'#c38f65')
 eyes_closed=(t+len(role)*.29)%4.1<.10
 s=path('M-39 -71 Q-43 -111 -13 -126 Q20 -138 42 -112 Q51 -96 46 -60 Q43 -25 12 -13 Q-15 -12 -32 -35Z',skin,INK,3.5)
 s+=ell(-38,-68,8,12,skin,INK,2)+ell(43,-68,8,12,skin,INK,2)
 s+=path('M-40 -76 Q-50 -120 -19 -133 Q9 -144 34 -128 Q50 -115 45 -83 L31 -111 L18 -102 L4 -115 L-12 -103 L-26 -113 L-36 -75Z','#272b29',INK,3)
 if role in ('mother','girl'):
  s=path('M-31 -99 Q-76 -106 -61 -47 Q-53 -21 -42 -25 L-31 -55Z','#2c2927',INK,3)+s
 if role.startswith('police'):
  s+=path('M-45 -108 Q-47 -145 -8 -147 Q30 -153 47 -111Z','#947a48',INK,3)+box(-43,-115,88,13,'#5c4b32',3,INK,2)+path('M-39 -103 Q0 -92 49 -105 Q50 -99 31 -94 L-31 -96Z','#483b2e',INK,2)+ell(0,-128,6,7,'#d5b56c',INK,1.5)
 for i,x in enumerate((-17,19)):
  x+=turn*8
  if eyes_closed:s+=path(f'M{x-10} -74 Q{x} -70 {x+10} -74','none',INK,2.7)
  else:s+=ell(x,-74,11,14,'#fff7e5',INK,2)+ell(x+turn*3,-74,4.8,7,INK)
  s+=path(f'M{x-10} {-96 if expression=="worried" else -94} Q{x} {-92 if expression=="worried" else -100} {x+10} -93','none',INK,2.8)
 s+=path(f'M{turn*10} -69 q5 9 0 13','none','#80553c',2)
 if expression=='amused':s+=path('M-14 -44 Q0 -31 15 -45 Q0 -20 -14 -44Z','#63333a',INK,2)
 elif mouth>.25:s+=ell(turn*8,-42,10,8,'#603139',INK,2)
 elif expression=='worried':s+=path('M-13 -39 Q0 -49 13 -39','none',INK,3)
 else:s+=path('M-12 -43 Q0 -40 12 -43','none',INK,2.5)
 if role in ('father','police1','police2'):s+=path('M-15 -49 Q-6 -55 0 -50 Q6 -55 15 -49 L12 -46 L0 -48 L-12 -46Z','#38312c','none')
 return s
CLOTH={'thief':'#aaa18a','police1':'#a48a53','police2':'#a48a53','father':'#e5ded0','mother':'#ad684a','girl':'#a15b69','child':'#f5efe1','farmer':'#ded6c4','driver':'#e3e6dd','passenger':'#6b819a'}
def person(role,x,y,t,scale=1,travel=None,sitting=False,turn=0,expression='neutral',mouth=0,hide=False,lean=0):
 # Keep feet in the same world coordinates during walks. Separate far/near legs.
 q=F.pose('ruwan',travel or 0,'walk' if travel is not None else 'stand')
 if sitting:
  q=F.pose('ruwan',mode='sit')
  q['feet']=[(42,0),(76,0)]
  q['neck']=F.supported_neck(q['feet'],-108)
  F.set_angles('ruwan',q,[(-18,-6),(43,94)])
 neck=q['neck'];hip=neck+88;legs,arms=F.rig('ruwan',q)
 col=CLOTH[role]
 skin='#a97249' if role=='thief' else '#bf8e64'
 s=''
 for i,(a,b,c) in enumerate(legs):
  s+=F.segment('upper_leg',a,b).replace('#323042','#534a3c')+F.segment('lower_leg',b,c).replace('#323042','#534a3c')
  if role in ('thief','farmer'):
   s+=ell(c[0]+7,c[1]+11,18,8,skin,INK,2)
  else:s+=F.sprite('shoe',*c,scale=.76)
 for i,(a,b,c) in enumerate(arms):
  s+=path(f'M{a[0]} {a[1]} L{b[0]} {b[1]} L{c[0]} {c[1]}','none',skin,12)+ell(*c,8,10,skin,INK,2)
 # Distinct clothing, no copied modern comedy costume.
 if role=='thief':
  body=path('M-20 -6 L24 -5 L21 54 L-23 54Z',skin,INK,3)+path('M-26 52 L24 52 L34 91 L14 87 L3 94 L-12 88 L-32 92Z','#9e8c6e',INK,3)
 elif role in ('mother','girl'):
  body=path('M-20 -7 L27 -5 L40 26 L23 38 L17 53 L44 87 Q0 99 -43 87 L-17 53 L-24 36 L-39 26Z',col,INK,3)
 else:
  body=path('M-20 -7 L24 -5 L44 15 L48 34 L30 39 L25 31 L30 88 L-30 88 L-25 31 L-36 39 L-49 28 L-39 8Z',col,INK,3)
  body+=path('M-12 -5 L0 12 L13 -5 M0 12 V85','none','#7d715b',2)
  if role.startswith('police'):
   body+=box(-29,43,22,19,'#8b754b',2,INK,1.5)+box(8,43,22,19,'#8b754b',2,INK,1.5)+box(-32,78,65,9,'#4a3c2c',2,INK,1.5)+box(-5,77,10,10,'#d4b76f',1,INK,1)
   body+=box(-39,9,18,6,'#574a34',1)+box(22,9,18,6,'#574a34',1)
 if hide:
  body+=path('M-25 -3 Q-50 7 -47 32 L-40 71 Q-17 78 -8 60 L2 27 L30 66 Q49 65 44 42 L34 4Z','#876950',INK,3)+path('M-34 12 Q-10 35 -27 57 L-39 38Z','#d4bda0','none')
 s+=g(body,f'translate(0 {neck})')
 s+=g(head(role,turn,mouth,t,expression),f'translate(0 {neck}) scale(.92)')
 # Keep the sitting figure grounded, no head collisions or explicit injuries.
 return ell(x,y+2,35*scale,6*scale,'#6b604c55')+g(s,f'translate({x} {y}) scale({scale}) rotate({lean} 0 {hip})')
def cow(x,y,t,scale=1):
 s=''
 for i,xx in enumerate((-54,-22,40,70)):
  s+=path(f'M{xx} -64 L{xx+3} -14 L{xx+6} 0','none','#aa8763',13)+box(xx-3,-5,15,8,'#514539',2)
 s+=ell(0,-85,92,47,'#d1b48b',INK,3)+path('M-45 -115 Q-75 -76 -30 -58 Q-5 -75 -15 -117Z','#8f694d','none')+path('M35 -120 Q19 -98 43 -67 L70 -77 L79 -104Z','#8f694d','none')
 s+=path('M-85 -100 Q-112 -70 -97 -49','none','#8f694d',7)+ell(-97,-45,6,11,'#514539')
 s+=path('M74 -91 L93 -132 Q120 -139 132 -107 L140 -63 L111 -50 L91 -68Z','#d1b48b',INK,3)+ell(126,-69,26,18,'#c99887',INK,2)+ell(135,-70,4,3,INK)+ell(111,-70,4,3,INK)
 s+=path('M100 -127 Q78 -155 89 -158 L109 -132 M121 -129 Q145 -156 152 -149 L134 -120','#f1dcb6',INK,2.5)+ell(100,-116,15,8,'#ab805e',INK,2)+ell(124,-108,8,10,'#fff',INK,2)+ell(127,-108,3,5,INK)
 return g(s,f'translate({x} {y}) scale({scale})')
def landscape(t,night=False):
 s=box(0,0,W,H,'#172c43' if night else 'url(#sky)')+ell(1050,100,45,45,'#dbe8dc' if night else '#ffefad')
 s+=path('M0 365 Q180 220 370 350 Q520 220 760 342 Q1050 175 1280 330 V720 H0Z','#3c635d' if night else '#8cad85','none')
 s+=box(0,365,W,355,'#49634c' if night else '#88ad64')+path('M-80 720 Q350 500 800 490 Q1040 475 1360 615 L1360 720Z','#a6967a' if night else '#d9b47d','none')
 for i,(x,h) in enumerate([(52,240),(258,188),(1062,244),(1212,200)]):s+=F.palm(x,490,h,i,t)
 for x,y,h in [(380,474,190),(886,478,235)]:s+=F.broadleaf(x,y,h,int(x),t)
 return s
def hut(x,y,scale=1):
 s=box(0,0,180,103,'#cba775',0,'#846549',3)+path('M-17 0 L80 -66 L197 0Z','#88744b','#5f5036',3)
 for i in range(12):s+=path(f'M{5+i*15} -2 L{80+i*2} {-62+i*4}','none','#bba17a',2)
 s+=box(72,37,39,66,'#67523c',1)+box(18,26,36,32,'#83694b',2)
 return g(s,f'translate({x} {y}) scale({scale})')
def bus_side(x,y,t):
 s=box(0,0,770,236,'#e8d7b1',25,INK,5)+box(8,127,754,83,'#a84540',4,INK,2)+box(9,112,752,13,'#ebd4a5',2)
 for i in range(6):
  xx=27+i*105;s+=box(xx,25,92,83,'#9ac1cc',7,INK,3)+path(f'M{xx+9} 33 L{xx+40} 91','none','#d8edf1',5)
 s+=box(661,25,88,162,'#aac8cd',8,INK,3)+path('M705 25 V185 M661 112 H749','none',INK,3)
 for xx in (142,618):
  s+=ell(xx,230,50,50,'#363735',INK,4)+ell(xx,230,25,25,'#b9b6ab',INK,3)
 s+=box(736,199,30,15,'#e9d9aa',3)+box(8,201,24,14,'#ba463b',2)
 return g(s,f'translate({x} {y})')
def interior(t):
 # Side cutaway facing the front: proper seats, aisle, battery box,
 # driver seated at the wheel, and passengers seated, not walking.
 s=box(0,0,W,H,'#b1a58e')+path('M0 0 H1280 V132 Q640 75 0 132Z','#d1c4a7',INK,3)
 s+=box(0,390,W,330,'#807a70')+path('M0 520 H1280 L1280 720 H0Z','#a69b89','none')
 for i in range(5):
  x=20+i*226
  s+=box(x,116,206,234,'#a4c8c8',8,INK,4)
  offset=(t*55+i*61)%240
  s+=g(path('M-30 320 Q60 200 150 310 Q210 230 290 320 V350 H-30Z','#70965d','none'),f'translate({x-offset} 0)')
  s+=box(x,115,206,14,'#c3b89f',2)+path(f'M{x+103} 120 V350','none','#665f50',3)
 # Draw seats before occupants; passenger feet meet floor, seat cushion covers hips.
 for x in (135,360,590):
  s+=box(x-55,377,109,129,'#557c78',13,INK,4)+box(x-65,480,128,35,'#6a9990',9,INK,3)+path(f'M{x-40} 514 V570 M{x+40} 514 V570','none','#545a57',7)
 # battery box and vertical rail in front area
 s+=box(870,498,128,102,'#6c7474',5,INK,4)+box(867,493,134,13,'#8e9491',3,INK,2)+path('M1018 112 V640','none','#d6d6c9',9)+path('M1018 112 V640','none','#777b78',2)
 s+=box(1110,350,170,123,'#857965',5,INK,3)
 s+=ell(1120,381,33,25,'none',INK,6)+path('M1120 405 L1146 450','none',INK,6)
 return s
def scene_frame(key,t,duration,mouth=0):
 u=max(0,min(1,t/max(.1,duration)));s=''
 if key=='village':
  s=landscape(t)+hut(100,366,1.15)+hut(840,385,.85)
  s+=person('mother',350+90*F.smooth(u),612,t,.78,travel=90*F.smooth(u))
  s+=person('farmer',510+120*F.smooth(u),612,t,.8,travel=120*F.smooth(u))
  s+=person('girl',210,550,t,.55)+person('child',145,557,t,.40)+person('child',265,562,t,.34)
 elif key=='school':
  s=landscape(t)+hut(430,285,2.25)
  s+=box(470,374,310,170,'#e9d2a2',4,INK,3)
  s+=box(510,390,86,74,'#6d8c93',3,INK,2)+box(652,390,86,74,'#6d8c93',3,INK,2)
  for i in range(4):
   x=330+i*130;s+=person('child',x,620,t,.56,travel=60*F.smooth(u))
   if u>.4:s+=box(x+24,492,15,11,'#d2a352',2,'#a27236',1)
 elif key=='night':
  s=landscape(t,True)+hut(260,365,1)+cow(815,582,t,.92)
  d=180*F.smooth(u);s+=person('thief',390+d,600,t,.82,travel=d,expression='worried')
  s+='<rect width="1280" height="720" fill="#142e50" opacity=".25"/>'
 elif key=='arrest':
  s=landscape(t)+cow(1010,560,t,.72)
  s+=person('police1',520,620,t,.86,turn=1)+person('thief',655,620,t,.80,expression='worried')+person('police2',785,620,t,.88,turn=-1)
  # Capture is shown, not violent punishment.
 elif key=='bus_stop':
  s=landscape(t)+bus_side(465,258,t)
  d=120*F.smooth(u)
  s+=person('police1',215+d,632,t,.80,travel=d)+person('thief',327+d,632,t,.79,travel=d,expression='worried',hide=True)+person('police2',427+d,632,t,.83,travel=d)
  s+=person('father',95,603,t,.83)+person('child',151,605,t,.49)
 elif key=='bus':
  s=interior(t)
  s+=person('father',135,568,t,.68,sitting=True,expression='worried')+person('child',360,568,t,.46,sitting=True,expression='worried')+person('passenger',590,568,t,.70,sitting=True,expression='worried')
  s+=person('driver',1145,518,t,.66,sitting=True,turn=-1)
  s+=person('thief',805,650,t,.77,sitting=True,hide=True,expression='worried',lean=3*math.sin(t*4.2))
  s+=person('police1',670,650,t,.70,expression='amused' if u>.62 else 'neutral',turn=1)+person('police2',1060,650,t,.72,expression='amused' if u>.62 else 'neutral',turn=-1)
  s+=path('M853 648 Q885 661 907 641','none','#8f9491',3)
 else:raise ValueError(key)
 return f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}"><defs>{DEFS}</defs>{s}</svg>'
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
   cues.append(dict(scene=key,start=cursor,end=cursor+len(audio)/24000,text=line,backend=backend,voice=voice_id))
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
def verify():
 OUT.mkdir(exist_ok=True)
 for key,minimum,_ in SCENES:
  for i,f in enumerate((0,.25,.5,.75,1)):
   data=cairosvg.svg2png(bytestring=scene_frame(key,minimum*f,minimum).encode())
   assert Image.open(io.BytesIO(data)).size==(W,H)
   if i in (0,2,4):(OUT/f'{key}_{i}.png').write_bytes(data)
 print('30 scene renders verified; visual review still required')
def render(voiced):
 OUT.mkdir(exist_ok=True)
 if voiced:duration,scenes=voice(OUT)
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
 final=OUT/('Cattle_Thief_Sinhala.mp4' if voiced else 'Cattle_Thief_Visual.mp4')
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
