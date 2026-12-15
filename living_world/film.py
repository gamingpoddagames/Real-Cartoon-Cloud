"""Sprite-based living 2D world. Fixed foot contacts, independently layered cut-outs."""
import argparse, json, math, pathlib, random, subprocess, sys, io
import cairosvg
from PIL import Image
from art import DEFS, path, ell, box, g, export, PARTS
ROOT=pathlib.Path(__file__).resolve().parent
OUT=ROOT/'output'
W,H,FPS=1280,720,24
INK='#242438'
ASSETS={}
def load():
 folder=export()
 for name in PARTS:
  ASSETS[name]=(folder/(name+'.svg')).read_text(encoding='utf8').split('</defs>',1)[1].rsplit('</svg>',1)[0]
def sprite(name,x,y,angle=0,scale=1):
 return g(ASSETS[name],f'translate({x:.3f} {y:.3f}) rotate({angle:.3f}) scale({scale:.4f})')
def smooth(t):
 t=max(0,min(1,t));return t*t*(3-2*t)
def mix(a,b,f):return a+(b-a)*smooth(f)
def segment(name,a,b):
 dx,dy=b[0]-a[0],b[1]-a[1]
 angle=math.degrees(math.atan2(-dx,dy))
 return g(ASSETS[name],f'translate({a[0]} {a[1]}) rotate({angle}) scale(1 {math.hypot(dx,dy)/50})')
def joint(a,b,l1,l2,sign=1):
 dx,dy=b[0]-a[0],b[1]-a[1];d=math.hypot(dx,dy)
 if not abs(l1-l2)<d<l1+l2:raise ValueError(('unreachable',a,b,d))
 along=(l1*l1-l2*l2+d*d)/(2*d);off=math.sqrt(max(0,l1*l1-along*along))
 return a[0]+dx/d*along-dy/d*off*sign,a[1]+dy/d*along+dx/d*off*sign
STEP=60;STEPS=6;START=315
PUDDLE_X=800;PUDDLE_RX=55
def gait(d):
 d=max(0,min(STEP*STEPS,d));k=min(STEPS-1,int(d/STEP));f=d/STEP-k
 feet=[None,None];plant=1-k%2;move=k%2
 feet[plant]=(k*STEP+STEP/2-d,0)
 feet[move]=(k*STEP-STEP/2+2*STEP*smooth(f)-d,0 if f in (0,1) else -20*math.sin(math.pi*f)**2)
 return feet
def pose(name,travel=0,mode='stand'):
 walking=mode=='walk';sit=mode=='sit';slip=mode=='slip'
 bob=3*math.sin(math.pi*travel/STEP)**2 if walking else 0
 neck=-223-bob if not sit else -108
 hip=neck+88
 feet=gait(travel) if walking else [(-30,0),(30,0)]
 if sit:feet=[(45,0),(100,0)]
 if slip:feet=[(-45,-48),(38,0)]
 hands=[]
 for i,side in enumerate([-1,1]):
  swing=-feet[i][0]*.65 if walking else 0
  end=(side*66+swing,neck+88-abs(swing)*.2)
  if mode=='point' and i==1:end=(116,neck+46)
  if slip:end=(side*102,neck+12)
  if sit:end=(side*74,neck+89 if i==0 else neck+28)
  if mode=='laugh' and i==1:end=(55,neck-30)
  hands.append(end)
 return dict(neck=neck,feet=feet,hands=hands,lean=-18 if slip else -9 if sit else 0)
def blend_pose(a,b,f):
 return dict(neck=mix(a['neck'],b['neck'],f),lean=mix(a['lean'],b['lean'],f),
             feet=[tuple(mix(x,y,f) for x,y in zip(p,q)) for p,q in zip(a['feet'],b['feet'])],
             hands=[tuple(mix(x,y,f) for x,y in zip(p,q)) for p,q in zip(a['hands'],b['hands'])])
def rig(name,pose):
 neck=pose['neck'];hip=neck+88
 legs=[];arms=[]
 for i,(fx,fy) in enumerate(pose['feet']):
  h=((-12,12)[i],hip);a=(fx,fy-17)
  # Right-facing knees bend toward positive X, never backward.
  k=joint(h,a,65,65,-1)
  legs.append((h,k,a))
 for i,side in enumerate([-1,1]):
  start=(side*(37 if name=='ruwan' else 28),neck+24)
  end=pose['hands'][i]
  # Fixed bones; shoulder, elbow, wrist all share the same coordinate space.
  elbow=joint(start,end,49,47,side)
  arms.append((start,elbow,end))
 return legs,arms
def actor(name,x,y,travel=0,mode='stand',mouth=0,t=0,custom=None):
 q=custom if custom is not None else pose(name,travel,mode)
 neck=q['neck'];hip=neck+88
 legs,arms=rig(name,q)
 leg=[segment('upper_leg',h,k)+segment('lower_leg',k,a)+sprite('shoe',*a) for h,k,a in legs]
 arm=[segment('upper_arm',a,b)+segment('lower_arm',b,c)+sprite('hand',*c) for a,b,c in arms]
 face='eyes_shocked' if mode=='slip' else 'eyes_blink' if (t+(0 if name=='ruwan' else 1.3))%3.8<.12 or mode=='laugh' else 'eyes_open'
 lip='mouth_o' if mode=='slip' else 'mouth_open' if mouth>.16 or mode=='laugh' else 'mouth_smile'
 upper=arm[0]+sprite(name+'_body',0,neck)+arm[1]+sprite(name+'_head',0,neck)+sprite(face,0,neck)+sprite(lip,0,neck)
 # Lean only upper body, never rotate planted shoes around the hip.
 upper=g(upper,f"rotate({q['lean']} 0 {hip})")
 local=leg[0]+leg[1]+upper
 return ell(x,y+3,57,10,'#65543866')+g(local,f'translate({x} {y})')
CONTACT_TIME=9.45
FALL_TIME=9.85
LAND_TIME=10.60
def step_into_puddle(u):
 # Rear foot stays planted until the leading foot lands.
 f=max(0,min(1,(u-9)/(CONTACT_TIME-9)))
 x=mix(START+STEP*STEPS,700,f)
 q=pose('ruwan',mode='point')
 q['feet']=[(START+STEP*STEPS-30-x,0),
            (mix(START+STEP*STEPS+30,765,f)-x,
             0 if f in (0,1) else -20*math.sin(math.pi*f)**2)]
 q['hands']=blend_pose(pose('ruwan',mode='point'),pose('ruwan'),f)['hands']
 return x,q
def choreography(u):
 d=STEP*STEPS*smooth(u/6);x=START+d
 if u<6:return x,'walk',pose('ruwan',d,'walk')
 if u<6.5:return x,'point',blend_pose(pose('ruwan',STEP*STEPS,'walk'),pose('ruwan',mode='point'),(u-6)/.5)
 if u<9:return x,'point',pose('ruwan',mode='point')
 if u<CONTACT_TIME:
  x,q=step_into_puddle(u)
  return x,'point',q
 if u<FALL_TIME:
  f=(u-CONTACT_TIME)/(FALL_TIME-CONTACT_TIME)
  x=mix(700,750,f)
  q=blend_pose(step_into_puddle(CONTACT_TIME)[1],pose('ruwan',mode='slip'),f)
  return x,'slip',q
 if u<LAND_TIME:
  f=(u-FALL_TIME)/(LAND_TIME-FALL_TIME)
  x=mix(750,785,f)
  return x,'slip',blend_pose(pose('ruwan',mode='slip'),pose('ruwan',mode='sit'),f)
 return 785,'sit',pose('ruwan',mode='sit')
def house(x,y,scale,col):
 s=box(0,0,175,106,col,2,'#9d856b',2)+path('M-14 0 L70 -65 L190 0Z','#d27850','#915033',3)
 for i in range(7):s+=path(f'M{6+i*24} -4 L{70+i*9} {-60+i*8}','none','#b05e40',2)
 s+=box(70,47,34,59,'#79563e',3)+box(19,28,32,32,'#a5dded',3,'#79563e',3)+box(125,28,32,32,'#a5dded',3,'#79563e',3)
 s+=path('M35 30 V58 M20 44 H50 M141 30 V58 M127 44 H155','none','#fff2d5',2)
 return g(s,f'translate({x} {y}) scale({scale})')
def palm(x,y,h,phase,t):
 # Leaves sway around crown; trunk stays fixed.
 s=path(f'M{x-9} {y} Q{x-10} {y-h*.6} {x+14} {y-h} L{x+25} {y-h} Q{x+3} {y-h*.6} {x+9} {y}Z','url(#wood)','#725941',2)
 top=y-h;cx=x+20
 leaves=''
 for i in range(7):
  a=-155+i*43
  leaves+=g(path('M0 0 Q45 -31 100 -7 Q64 -2 39 13 Q17 3 0 0Z','url(#leaf)','#42834b',2)+path('M0 0 Q45 -13 89 -7','none','#a1c96b',2),f'rotate({a})')
 return s+g(leaves,f'translate({cx} {top}) rotate({3*math.sin(t*1.6+phase)}) scale({h/200})')
def shop():
 s=box(913,290,320,226,'#dfb079',3,'#80543b',4)+box(934,313,276,114,'#634938',2)
 s+=box(925,438,300,72,'#458d97',3,'#32616d',3)
 for i in range(12):s+=path(f'M{930+i*25} 440 V508','none','#32727e',2)
 s+=box(906,423,335,18,'#d9aa70',5,'#835733',3)
 for x in [965,1040,1120]:
  s+=box(x,360,52,60,'#d7f2e9',8,'#718d87',3)+box(x-1,353,54,10,'#9da8a0',3)
  for j in range(6):s+=ell(x+10+j%3*15,391+j//3*13,7,5,'#d5a04d','#a77a37',1)
 s+=path('M886 305 L942 237 L1222 237 L1275 305Z','#d76745','#804432',4)
 for i in range(13):s+=path(f'M{946+i*22} 242 l-15 59','none','#a64b36',3)
 s+=box(984,264,175,36,'#f8df9e',4,'#6a432a',3)+'<text x="1072" y="288" text-anchor="middle" font-family="DejaVu Sans" font-size="19" font-weight="bold" fill="#624125">TEA SHOP</text>'
 for x in [977,1192]:s+=path(f'M{x-18} 521 l-6 44 M{x+18} 521 l6 44','none','#704929',7)+box(x-29,512,58,12,'#d29c55',4,'#704929',2)
 return s
def world(t):
 s=box(0,0,W,H,'url(#sky)')+ell(1085,88,49,49,'#fff2ac')
 for x,y in [(110,95),(475,72),(875,126)]:
  x=(x+t*4)%1500-75
  s+=ell(x,y,61,20,'#ffffffcc')+ell(x-32,y-11,39,25,'#fff')+ell(x+10,y-17,47,32,'#fff')+ell(x+49,y,39,18,'#fff')
 s+=path('M0 346 Q145 202 344 319 Q540 163 741 306 Q1030 179 1280 315 V720 H0Z','#8dbda0','none')+path('M0 393 Q210 273 466 370 Q712 248 1280 356 V720 H0Z','url(#ground)','none')
 for i,(x,y,h) in enumerate([(35,438,222),(210,420,188),(427,420,212),(806,429,228),(1265,467,264)]):s+=palm(x,y,h,i,t)
 for x,y,z,c in [(114,345,.86,'#ffe4bf'),(360,326,.72,'#fff0cf'),(592,356,.62,'#fce6cf')]:s+=house(x,y,z,c)
 s+=path('M-90 720 Q115 539 420 466 Q680 397 930 457 Q1150 516 1370 720Z','url(#road)','none')
 s+=path('M-60 720 Q125 540 420 466 M1360 720 Q1150 516 930 457','none','#c5a16c',4)
 rng=random.Random(2026)
 for i in range(150):
  x=rng.randrange(W);y=rng.randrange(485,720)
  s+=ell(x,y,rng.uniform(1,4),rng.uniform(.7,2),'#b99164')
 for x in range(78,900,44):
  y=455+6*math.sin(x*.015);s+=path(f'M{x} {y} V{y-42}','none','#a87d49',6)
 s+=path('M75 426 Q490 412 898 433','none','#b99259',5)
 s+=shop()
 # Animated birds and butterflies in distinct depth planes.
 for i in range(3):
  x=(100+i*90+t*43)%1480-90;y=125+i*19+8*math.sin(t*2+i)
  s+=g(ASSETS['bird'],f'translate({x} {y}) scale(.62 {0.35+.28*abs(math.sin(t*10+i))})')
 return s
def foreground(t):
 s=''
 for i,x in enumerate([12,48,94,122,1188,1230,1270]):
  y=711-6*(i%2)
  s+=sprite('leaf_cluster',x,y,3*math.sin(t*2+i),.75)
 for i in range(2):
  x=111+84*i+28*math.sin(t*1.3+i);y=571+17*math.sin(t*2.1+i)
  s+=g(ASSETS['butterfly'],f'translate({x} {y}) scale({.15+.25*abs(math.sin(t*13+i))} .4)')
 return s
DOG_START=135
DOG_DISTANCE=240
def puppy_paws(distance):
 # Four staggered stance/swing phases driven by distance, not clock time.
 stride=40
 paws=[]
 for offset in (0,.5,.75,.25):
  phase=(distance/stride+offset)%1
  if phase<.65:shift=13-stride*phase;lift=0
  else:
   f=(phase-.65)/.35
   shift=13-stride*phase+stride*smooth(f)
   lift=10*math.sin(math.pi*f)**2
  lift*=smooth(distance/20)*smooth((DOG_DISTANCE-distance)/20)
  paws.append((shift,lift))
 return paws
def puppy(x,y,t,distance=0):
 tail=path('M-35 -32 Q-69 -57 -57 -72','none','#9f622f',10)
 tail=g(tail,f'rotate({12*math.sin(t*9)} -35 -32)')
 s=tail
 for dx,(shift,lift) in zip([-29,-8,18,35],puppy_paws(distance)):
  fx=dx+shift;fy=-6-lift
  s+=path(f'M{dx} -27 Q{(dx+fx)/2} -17 {fx} {fy}','none','#a16537',11)+ell(fx,fy,10,6,'#f7d7a6',INK,2)
 s+=ell(-3,-37,43,25,'#cf884a',INK,3)+ell(34,-59,31,29,'#e7ad6b',INK,3)+ell(14,-60,13,24,'#94572e',INK,3)+ell(57,-48,21,14,'#ffe7c3',INK,3)+ell(64,-53,8,6,INK)+ell(42,-66,10,12,'#fff',INK,2)+ell(46,-65,4,7,INK)
 s+=path('M10 -33 L29 -38','none','#d9494b',6)+ell(26,-31,6,6,'#ffd05c',INK,2)+path('M43 -43 Q55 -33 64 -44','none',INK,2)
 return ell(x,y,51,8,'#76613e66')+g(s,f'translate({x} {y})')
DIALOGUE=[('ruwan','මම තමයි මේ ගමේ වැඩකාරයා!','comedy'),('mala','හරි හරි, පාර බලාගෙන යන්න.','neutral'),('ruwan','මේ කෙසෙල් ලෙල්ල මට සුළු දෙයක්!','happy'),('ruwan','අයියෝ!','fear'),('mala','ලෙල්ල මඟ හැරියා. වතුර වළ මඟ හැරුණේ නෑ නේ!','comedy')]
def mouth_levels(t,cues):
 talk={'ruwan':0,'mala':0}
 for cue in cues:
  if cue['start']<=t<cue['end']:
   samples=cue['mouth']
   i=min(len(samples)-1,int((t-cue['start'])/(cue['end']-cue['start'])*len(samples)))
   talk[cue['speaker']]=samples[i]
 return talk
def frame(t,u,cues):
 x,m,ruwan_pose=choreography(u)
 talk=mouth_levels(t,cues)
 s=world(t)+ell(PUDDLE_X,625,PUDDLE_RX,20,'#678ca4','#597683',2)+ell(PUDDLE_X-5,621,44,10,'#add5e3')
 for i in range(3):
  rr=10+(t*19+i*17)%40;s+=ell(PUDDLE_X,625,rr,rr*.18,'none','#d3edf0',1)
 s+=sprite('banana',885,648,0,.83)
 mq=blend_pose(pose('mala'),pose('mala',mode='laugh'),(u-LAND_TIME)/.5)
 s+=actor('mala',252,604,mode='laugh' if u>LAND_TIME+.5 else 'stand',mouth=talk['mala'],t=t,custom=mq)
 s+=actor('ruwan',x,624,mode=m,mouth=talk['ruwan'],t=t,custom=ruwan_pose)
 dog_distance=DOG_DISTANCE*smooth(u/6)
 s+=puppy(DOG_START+dog_distance,674,t,dog_distance)
 if CONTACT_TIME<=u<LAND_TIME:
  contact=abs(ruwan_pose['feet'][1][1])<1e-6 and x+ruwan_pose['feet'][1][0]+39>=PUDDLE_X-PUDDLE_RX
  f=(smooth((u-CONTACT_TIME)/.19)*(1-smooth((u-9.95)/.65))) if contact else 0
  if f>0:
   for i in range(10):
    a=math.pi*i/9;s+=ell(PUDDLE_X+math.cos(a)*80*f,624-math.sin(a)*110*f,5,10,'#a2dcef','#527e98',1)
 s+=foreground(t)
 # Modest camera movement with no crop of characters.
 zoom=1+.025*smooth(u/15)
 s=g(s,f'translate({640*(1-zoom)} {360*(1-zoom)}) scale({zoom})')
 return f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}"><defs>{DEFS}</defs>{s}</svg>'
def verify():
 for k in range(STEPS):
  for j in range(101):
   d=(k+j/100)*STEP;feet=gait(d)
   if j<100:assert abs(d+feet[1-k%2][0]-(k*STEP+STEP/2))<1e-6
   legs,arms=rig('ruwan',pose('ruwan',d,'walk'))
   for a,b,c in legs:
    assert abs(math.dist(a,b)-65)<1e-6 and abs(math.dist(b,c)-65)<1e-6
   for a,b,c in arms:
    assert abs(math.dist(a,b)-49)<1e-6 and abs(math.dist(b,c)-47)<1e-6
 assert gait(0)==gait(STEP*STEPS)
 x,_,q=choreography(8.99)
 assert max(x+fx+39 for fx,fy in q['feet'])<PUDDLE_X-PUDDLE_RX
 x,_,q=choreography(CONTACT_TIME)
 assert q['feet'][1][1]==0 and x+q['feet'][1][0]+39>=PUDDLE_X-PUDDLE_RX
 for j in range(1,100):
  t=9+(CONTACT_TIME-9)*j/100
  x,q=step_into_puddle(t)
  assert abs(x+q['feet'][0][0]-(START+STEP*STEPS-30))<1e-7
  assert q['feet'][1][1]<0
 for j in range(1200):
  d=j*.2
  for i,offset in enumerate((0,.5,.75,.25)):
   phase=(d/40+offset)%1
   if phase<.64:
    a=puppy_paws(d)[i];b=puppy_paws(d+.01)[i]
    assert abs((d+a[0])-(d+.01+b[0]))<1e-6 and a[1]==b[1]==0
 assert all(y==0 for _,y in puppy_paws(0)+puppy_paws(DOG_DISTANCE))
 assert pose('ruwan',mode='sit')['neck']+88==-20
 OUT.mkdir(exist_ok=True)
 # Every video frame gets geometry checks, including transitions and both characters.
 prev=None
 for n in range(15*FPS+1):
  u=n/FPS;x,m,q=choreography(u)
  mq=blend_pose(pose('mala'),pose('mala',mode='laugh'),(u-LAND_TIME)/.5)
  for name,state in [('ruwan',q),('mala',mq)]:
   legs,arms=rig(name,state)
   for group,lengths in [(legs,(65,65)),(arms,(49,47))]:
    for a,b,c in group:
     assert abs(math.dist(a,b)-lengths[0])<1e-6 and abs(math.dist(b,c)-lengths[1])<1e-6
   assert max(y for _,y in state['feet'])<=1e-6
  if prev:
   px,pq=prev
   assert abs(x-px)<10 and abs(q['neck']-pq['neck'])<15
   assert max(math.dist(a,b) for a,b in zip(q['hands'],pq['hands']))<20
  prev=x,q
 for i,t in enumerate([0,.5,1,1.5,2,3,4,5.5,6,6.25,7.5,9.2,CONTACT_TIME,FALL_TIME,10.2,LAND_TIME,12,15]):
  data=cairosvg.svg2png(bytestring=frame(t,t,[]).encode())
  im=Image.open(io.BytesIO(data));assert im.size==(W,H)
  (OUT/f'pose_{i:02}.png').write_bytes(data)
 # Regression: a nonempty cue list used to overwrite the character pose.
 # Synthetic envelopes test the real rendering path, not the speech model.
 test_cues=[dict(speaker=speaker,start=1+i*2.7,end=2+i*2.7,mouth=[0,.4,.85,.1])
            for i,(speaker,_,_) in enumerate(DIALOGUE)]
 assert mouth_levels(0,test_cues)=={'ruwan':0,'mala':0}
 for cue in test_cues:
  levels=mouth_levels(cue['start']+.6,test_cues)
  assert levels[cue['speaker']]==.85
  assert all(value==0 for name,value in levels.items() if name!=cue['speaker'])
 for n in range(15*FPS+1):
  t=n/FPS
  svg=frame(t,t,test_cues)
  assert svg.startswith('<svg') and svg.endswith('</svg>')
 for i,t in enumerate([0,1.6,4.3,7,9.7,12.4,15]):
  data=cairosvg.svg2png(bytestring=frame(t,t,test_cues).encode())
  assert Image.open(io.BytesIO(data)).size==(W,H)
  (OUT/f'voice_regression_{i:02}.png').write_bytes(data)
 print('606 gait samples, 361 geometry checks, 18 poses, 361 cue-bearing frames, 7 raster regressions, puddle contact and four-paw stance checks passed')
def render(voiced):
 OUT.mkdir(exist_ok=True)
 if voiced:
  sys.path.insert(0,str(ROOT.parent/'stick_preview'))
  from voice_batch import build_voice
  duration,cues=build_voice(DIALOGUE,OUT)
 else:duration,cues=15,[]
 def timing(t):
  if not cues:return t
  points=[(0,0),(cues[0]['end'],2.8),(cues[1]['end'],6),(cues[2]['end'],9),(cues[3]['end'],LAND_TIME),(duration,15)]
  for (a,x),(b,y) in zip(points,points[1:]):
   if t<=b:return x+(y-x)*max(0,min(1,(t-a)/max(.001,b-a)))
  return 15
 # Validate real voice inputs and exercise the first/last and each active cue
 # before FFmpeg starts. A broken frame must not leave an invalid MP4.
 for cue in cues:
  if cue['speaker'] not in ('ruwan','mala') or not 0<=cue['start']<cue['end']<=duration or not cue['mouth']:
   raise ValueError(f'Invalid speech cue: {cue}')
  if not all(math.isfinite(v) and 0<=v<=1 for v in cue['mouth']):
   raise ValueError('Invalid mouth envelope')
 for t in [0,max(0,duration-1/FPS)]+[(c['start']+c['end'])/2 for c in cues]:
  cairosvg.svg2png(bytestring=frame(t,timing(t),cues).encode())
 temp=OUT/'visual.partial.mp4'
 temp.unlink(missing_ok=True)
 proc=subprocess.Popen(['ffmpeg','-v','error','-y','-f','image2pipe','-vcodec','png','-framerate',str(FPS),'-i','-','-an','-c:v','libx264','-preset','veryfast','-crf','19','-pix_fmt','yuv420p',str(temp)],stdin=subprocess.PIPE)
 frames=math.ceil(duration*FPS)
 try:
  for i in range(frames):
   t=i/FPS
   proc.stdin.write(cairosvg.svg2png(bytestring=frame(t,timing(t),cues).encode()))
  proc.stdin.close()
  if proc.wait():raise RuntimeError('encode failed')
  temp.replace(OUT/'visual.mp4')
 except BaseException:
  if proc.poll() is None:proc.kill()
  proc.wait()
  try:proc.stdin.close()
  except BrokenPipeError:pass
  temp.unlink(missing_ok=True)
  raise
 final=OUT/('Living_World_Sinhala.mp4' if voiced else 'Living_World_Visual.mp4')
 if voiced:
  subprocess.run(['ffmpeg','-v','error','-y','-i','visual.mp4','-i','mixed.wav','-vf','ass=sinhala.ass','-map','0:v','-map','1:a','-c:v','libx264','-pix_fmt','yuv420p','-c:a','aac','-movflags','+faststart',final.name],cwd=OUT,check=True)
 else:(OUT/'visual.mp4').replace(final)
 subprocess.run(['ffmpeg','-v','error','-i',str(final),'-f','null','-'],check=True)
 (OUT/'report.json').write_text(json.dumps({'frames':frames,'duration':duration,'voice':voiced,'asset_count':len(ASSETS),'manual_visual_review_required':True},indent=2))
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--voice',action='store_true');p.add_argument('--selftest',action='store_true');a=p.parse_args();load()
 if a.selftest:verify()
 else:render(a.voice)
