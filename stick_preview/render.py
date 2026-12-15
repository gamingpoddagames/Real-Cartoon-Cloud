"""Original vector-drawn village comedy, no generated stills. Render at 24 fps."""
import argparse, json, math, pathlib, random, subprocess, wave
import cairosvg
ROOT=pathlib.Path(__file__).resolve().parent
OUT=ROOT/'stick_comedy_preview'
W,H,FPS=1280,720,24
INK='#172034'
def e(x,y,rx,ry,fill,stroke='none',sw=1):
 return f'<ellipse cx="{x}" cy="{y}" rx="{rx}" ry="{ry}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}"/>'
def p(d,fill='none',stroke=INK,sw=4):
 return f'<path d="{d}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}" stroke-linecap="round" stroke-linejoin="round"/>'
def rect(x,y,w,h,fill,rx=0,stroke='none',sw=1):
 return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}"/>'
def group(s,tr):return f'<g transform="{tr}">{s}</g>'
def smooth(x):x=max(0,min(1,x));return x*x*(3-2*x)
def lerp(a,b,t):return a+(b-a)*smooth(t)
def background():
 s=rect(0,0,W,H,'url(#sky)')+e(1080,88,58,58,'#fff1a4')
 for x,y in [(160,90),(530,66),(830,140)]:
  s+=''.join(e(x+dx,y+dy,rx,ry,'#ffffff') for dx,dy,rx,ry in [(-43,0,45,19),(0,-12,50,32),(48,1,44,19)])
 s+=p('M0 340 Q150 185 340 326 Q500 195 740 324 Q1020 180 1280 310 L1280 550 L0 550Z','#a0d989','none')
 s+=p('M0 390 Q190 260 450 375 Q700 245 1280 365 L1280 720 L0 720Z','#62bd63','none')
 for x,y in [(105,318),(335,303),(535,335)]:
  s+=rect(x,y,125,100,'#fff1cf',3,'#bd9574',3)+p(f'M{x-15} {y} l75 -50 l80 50Z','#c15e40','#873f31',3)+rect(x+48,y+41,31,59,'#906342',2)+rect(x+12,y+24,23,26,'#74bfd8',2)+rect(x+94,y+24,21,26,'#74bfd8',2)
 s+=p('M-60 720 Q115 535 440 449 Q690 383 930 443 Q1170 490 1350 720Z','url(#road)','none')
 s+=p('M-40 720 Q160 526 440 449 M1350 720 Q1140 490 930 443','none','#deb379',5)
 rng=random.Random(18)
 for i in range(140):
  x=rng.randrange(W);y=rng.randrange(475,H)
  s+=e(x,y,rng.uniform(1,4),rng.uniform(.7,2),'#c1a16c' if 140<x<1100 else '#3d9e55')
 # Tea shop at right, front steps, jars, stools, timber, roof.
 s+=rect(940,280,305,225,'#b87c4c',6,'#633f31',5)+rect(960,311,265,123,'#523e34',4)
 for x in range(952,1245,27):s+=rect(x,433,23,70,'#4e9fa9',2,'#337782',2)
 s+=rect(930,422,326,20,'#d9a265',4,'#65442f',3)+rect(928,503,330,19,'#bdaf91',4)
 for x in [997,1080,1163]:
  s+=rect(x,354,52,65,'#d0eff0',9,'#718f94',3)+rect(x+4,347,44,10,'#778d91',3)
  for k in range(6):s+=e(x+12+(k%3)*14,389+(k//3)*13,7,6,'#e8ab59','#c18642',1)
 s+=p('M906 294 L955 232 L1235 232 L1280 294Z','#e48553','#793c2e',5)
 for x in range(951,1250,28):s+=p(f'M{x} 237 l-18 53','none','#ad5038',3)
 s+=rect(1010,261,172,42,'#ffe3ab',5,'#774b2a',3)
 s+='<text x="1096" y="288" font-family="DejaVu Sans" font-weight="bold" font-size="21" text-anchor="middle" fill="#70401e">TEA SHOP</text>'
 for x in [1002,1188]:
  s+=p(f'M{x-18} 511 l-8 45 M{x+18} 511 l8 45','none','#6e482c',7)+rect(x-28,503,56,12,'#c89257',5,'#70482e',3)
 # Left foreground tree and branches.
 s+=p('M36 470 Q90 333 59 122 L125 100 Q130 244 105 286 Q167 212 207 144 L233 166 Q156 314 130 470Z','#9b633c','#633c2a',5)
 s+=p('M77 410 Q113 302 92 157','none','#c88e55',8)
 for x,y,rx,ry in [(20,40,105,85),(120,35,128,82),(231,40,107,83),(90,120,123,60),(222,113,104,65),(340,36,90,55)]:
  s+=e(x,y,rx,ry,'#208a48')+e(x-9,y-17,rx*.83,ry*.72,'#55ba56')+e(x-27,y-26,rx*.45,ry*.40,'#8bd35e')
 for x in [30,75,119,1220,1250]:
  s+=p(f'M{x} 650 q-24 -41 -33 -48 q25 3 33 28 q12 -36 35 -43 q-7 35 -35 63Z','#368f46','none')
 return s
BG=background()
def banana(x,y):
 return group(p('M0 0 Q-12 -24 -34 -20 Q-38 -11 -12 -3 Q-38 -4 -48 14 Q-21 17 0 8 Q18 23 43 13 Q36 -2 13 -5 Q22 -22 12 -32Z','#ffdc39','#8d5a21',3)+p('M-24 4 Q-6 0 4 -14 M5 4 Q23 11 32 12','none','#fff4a0',4),'translate(%s %s)'%(x,y))
def shoe(x,y,angle=0):
 return group(p('M-14 -8 Q-7 -17 5 -12 Q13 -9 22 -5 Q33 -2 30 9 L-17 9 Q-23 4 -14 -8Z','#f9f8f3',INK,4)+p('M-15 7 L28 7','none','#8291a4',3)+p('M1 -8 l9 3 M-5 -5 l9 3','none','#8c9aab',2),f'translate({x} {y}) rotate({angle})')
def hand(x,y):
 return e(x,y,13,12,'#fffdf4',INK,4)+p(f'M{x-5} {y-4} q4 6 10 1','none','#c7bcae',2)
WALK_START=305
WALK_END=753
STEP=56
def gait(distance):
 # World-space planted foot, alternating swing; 8 steps cover 448 pixels.
 d=max(0,min(WALK_END-WALK_START,distance))
 k=min(7,int(d/STEP));f=d/STEP-k
 base=k*STEP
 swing=k%2;plant=1-swing
 feet=[None,None]
 feet[plant]=(base+STEP/2-d,0)
 feet[swing]=(base-STEP/2+2*STEP*smooth(f)-d,0 if f in (0,1) else -18*math.sin(math.pi*f)**2)
 return feet
def knee(hx,hy,ax,ay,length=56):
 dx,dy=ax-hx,ay-hy
 dist=math.hypot(dx,dy)
 if dist>2*length+1e-6:raise ValueError('Unreachable ankle')
 bend=math.sqrt(max(0,length*length-dist*dist/4))
 # Right-facing knee; constant upper/lower leg lengths.
 return (hx+ax)/2+dy/max(dist,.001)*bend,(hy+ay)/2-dx/max(dist,.001)*bend
def walking_arms(feet,shoulder):
 # Three-quarter view: maintain clearance from the torso on both sides.
 # Horizontal swing opposes the corresponding foot's travel.
 return [(-66-.65*feet[0][0],shoulder+66-abs(feet[0][0])*.12),
         (66-.65*feet[1][0],shoulder+66-abs(feet[1][0])*.12)]
def person(x,y,kind,phase,mode='stand',talk=0,t=0):
 # Coordinates are grounded at foot level; upper body and legs share the same hip.
 girl=kind=='mala'; color='#b44fe1' if girl else '#1786ee'; dark='#7837ac' if girl else '#1558b3'
 distance=x-WALK_START
 bob=2.5*math.sin(math.pi*distance/STEP)**2 if mode=='walk' else 0
 hip=-107-bob; shoulder=-184-bob
 if mode=='walk':
  feet=gait(distance)
 else:feet=[(-28,0),(28,0)]
 if mode=='point':arms=[(-65,-119),(95,-98)]
 elif mode=='slip':arms=[(-105,-210),(104,-220)];feet=[(-46,0),(76,-66)]
 elif mode=='sit':hip=-36;shoulder=-102;feet=[(-77,0),(85,0)];arms=[(-65,-14),(60,-96)]
 elif mode=='walk':
  # Opposite arm and leg, both hands swing on the travel axis.
  arms=walking_arms(feet,shoulder)
 elif girl:arms=[(-53,-118),(54,-173)]
 else:arms=[(-52,-114),(60,-191)]
 s=''
 # Back leg, front leg: each has an articulated knee.
 for j,(fx,fy) in enumerate(feet):
  hx=(-14 if j==0 else 14);kx=(hx+fx)*.5;ky=(hip+fy)*.5
  if mode=='walk':kx,ky=knee(hx,hip,fx,fy-10)
  if mode=='sit':ky=-45
  s+=p(f'M{hx} {hip} L{kx} {ky} L{fx} {fy-10}','none',INK,10)+shoe(fx,fy-5,-12 if mode=='slip' and j else 0)
 arm_layers=[]
 for j,(ax,ay) in enumerate(arms):
  side=-1 if j==0 else 1
  sx=side*35;sy=shoulder
  ex=(sx+ax)*.5+side*12;ey=(shoulder+ay)*.5+12
  if mode=='walk':
   # Attach to sleeve hem, not under the middle of the shirt.
   sx=side*41;sy=shoulder+23
   ex=(sx+ax)*.5+side*8;ey=(sy+ay)*.5
  arm_layers.append(p(f'M{sx} {sy} Q{ex} {ey} {ax} {ay}','none',INK,9)+hand(ax,ay))
 # Far arm first; near arm is composited after the torso so it cannot vanish.
 s+=arm_layers[0]
 if mode!='walk':s+=arm_layers[1]
 if girl:
  s+=p(f'M-31 {shoulder-4} Q0 {shoulder-17} 31 {shoulder-4} L22 {hip-35} L48 {hip+8} Q0 {hip+24} -48 {hip+8} L-22 {hip-35}Z',color,INK,4)
  s+=p(f'M0 {hip-32} L-13 {hip+9} M18 {hip-29} L30 {hip+8}','none',dark,3)
 else:
  s+=p(f'M-30 {shoulder-6} L-48 {shoulder+9} L-40 {shoulder+29} L-27 {shoulder+20} L-33 {hip+5} Q0 {hip+17} 33 {hip+5} L27 {shoulder+20} L40 {shoulder+29} L48 {shoulder+9} L30 {shoulder-6}Z',color,INK,4)
  s+=p(f'M-23 {hip+3} Q10 {hip-6} 27 {hip-45}','none',dark,4)
 if mode=='walk':s+=arm_layers[1]
 hy=shoulder-56
 if girl:
  s+=e(-56,hy+2,25,58,'#182130',INK,4)+e(-54,hy-30,16,12,'#b854ea',INK,3)
 s+=e(0,hy,60,57,'url(#skin)',INK,5)
 if girl:
  s+=p(f'M-58 {hy-8} Q-68 {hy-66} 1 {hy-61} Q52 {hy-67} 59 {hy-18} Q25 {hy-33} 8 {hy-48} Q-10 {hy-10} -58 {hy-8}Z','#172034',INK,3)
 else:
  s+=p(f'M-54 {hy-22} Q-55 {hy-68} 2 {hy-70} Q50 {hy-66} 58 {hy-25} L15 {hy-32} L-20 {hy-16}Z','#e93d42',INK,4)
  s+=p(f'M-48 {hy-33} Q-84 {hy-11} -79 {hy+5} Q-66 {hy+13} -39 {hy-20}Z','#e93d42',INK,4)+p(f'M-20 {hy-45} Q5 {hy-65} 31 {hy-48}','none','#ff8780',4)
 blink=(t%3.4<.10)
 for ex in [-22,22]:
  if blink:s+=p(f'M{ex-12} {hy-5} q12 7 24 0','none',INK,4)
  else:s+=e(ex,hy-3,16,21,'#fff',INK,3)+e(ex+(8 if mode=='walk' else 5),hy-1,7,10,INK)+e(ex+(10 if mode=='walk' else 7),hy-5,2.5,3,'white')
  s+=p(f'M{ex-13} {hy-28} q13 -8 26 0','none',INK,4)
 s+=e(-36,hy+19,7,4,'#efa49a')+e(36,hy+19,7,4,'#efa49a')
 if mode=='slip':s+=e(0,hy+24,13,17,'#6f2636',INK,3)
 elif talk>0.10:
  s+=e(0,hy+25,19,5+13*talk,'#602330',INK,3)+e(1,hy+29,10,4,'#f17d85')
 else:s+=p(f'M-20 {hy+17} Q0 {hy+40} 23 {hy+16}','none',INK,4)
 angle=-22 if mode=='slip' else 0
 return e(x,y+3,55,10,'#947f6755')+group(s,f'translate({x} {y}) rotate({angle} 0 -80)')
def dog(x,y,t,walk=True):
 s=e(x,y+1,55,8,'#947f6755')
 q=p('M-40 -40 Q-68 -63 -68 -45 Q-69 -23 -45 -23','none','#8e512d',8)
 for i,dx in enumerate([-31,-12,18,36]):
  # Each paw has a stance interval with a fixed world position.
  stride=40;phase=((x-400)/stride+[0,.5,.75,.25][i])%1
  if phase<.65:shift=13-stride*phase;lift=0
  else:
   f=(phase-.65)/.35;shift=-13+26*smooth(f)-stride*(phase-.65)+14*smooth(f)
   lift=10*math.sin(math.pi*f)**2*min(1,max(0,(880-x)/20))
  q+=p(f'M{dx} -25 L{dx+shift*.75} -15 L{dx+shift} {-6-lift}','none','#8e512d',10)+e(dx+shift,-5-lift,10,6,'#ffe3b2',INK,2)
 q+=e(-7,-39,44,27,'#d9914c',INK,4)+e(33,-61,29,31,'#e9a65e',INK,4)
 q+=e(15,-63,13,26,'#945329',INK,3)+e(55,-49,21,14,'#ffe4be',INK,3)+e(62,-54,8,6,INK)+e(40,-69,9,12,'white',INK,2)+e(44,-69,4,6,INK)
 q+=p('M9 -32 L26 -39','none','#de3541',7)+e(24,-31,7,7,'#ffd64d',INK,2)
 q+=p('M40 -42 Q52 -32 61 -44','none',INK,2)
 return s+group(q,f'translate({x} {y})')
DIALOGUE=[('ruwan','මම තමයි මේ ගමේ වැඩකාරයා!','comedy'),('mala','හරි හරි, පාර බලාගෙන යන්න.','neutral'),('ruwan','මේ කෙසෙල් ලෙල්ල මට සුළු දෙයක්!','happy'),('ruwan','අයියෝ!','fear'),('mala','ලෙල්ල මඟ හැරියා. වතුර වළ මඟ හැරුණේ නෑ නේ!','comedy')]
def frame(t,duration,cues):
 # Keyframed physical action: walk, stop, point, slip, land, reaction.
 u=t/duration*15
 x=lerp(305,753,u/6);m='walk' if u<6 else 'point' if u<9 else 'slip' if u<10.3 else 'sit'
 if u>=9:x=lerp(753,804,(u-9)/1.3)
 speech={n:0 for n in ('ruwan','mala')}
 for q in cues:
  if q['start']<=t<q['end']:speech[q['speaker']]=min(1,max(0,q.get('mouth',[0])[min(len(q.get('mouth',[0]))-1,int((t-q['start'])/max(.001,q['end']-q['start'])*len(q.get('mouth',[0]))))]))
 s=BG+e(800,629,90,18,'#749fbd','#547e9a',3)+e(795,625,65,9,'#a9d5e8')+banana(914,650)
 s+=person(245,610,'mala',0,'stand',speech['mala'],t)
 s+=person(x,628,'ruwan',u*7,m,speech['ruwan'],t)
 s+=dog(lerp(400,880,u/13),662,t,u<13)
 if 9<u<10.6:
  f=smooth((u-9)/.4)*(1-smooth((u-10)/.6))
  for i in range(9):
   a=i*math.pi/8;s+=e(800+math.cos(a)*100*f,627-math.sin(a)*100*f,7,12,'#80cdeb','#4b94b4',2)
 defs='<defs><linearGradient id="sky" x2="0" y2="1"><stop stop-color="#39b7ed"/><stop offset="1" stop-color="#d9f4ff"/></linearGradient><linearGradient id="road" x2="0" y2="1"><stop stop-color="#ffe8b7"/><stop offset="1" stop-color="#efc48d"/></linearGradient><radialGradient id="skin" cx=".35" cy=".26" r=".85"><stop stop-color="#fff6de"/><stop offset="1" stop-color="#efc8a5"/></radialGradient></defs>'
 return f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">{defs}{s}</svg>'
def voice():
 from voice_batch import build_voice
 return build_voice(DIALOGUE,OUT)
def render(with_voice):
 OUT.mkdir(exist_ok=True)
 duration,cues=voice() if with_voice else (15,[])
 # Animate against each dialogue phase rather than scaling entire story blindly.
 # This visual preview uses fixed choreography; voiced edition remaps time from cue boundaries.
 def timing(t):
  if not cues:return t
  points=[(0,0),(cues[0]['end'],2.8),(cues[1]['end'],6),(cues[2]['end'],9),(cues[3]['end'],10.3),(duration,15)]
  for (a,x),(b,y) in zip(points,points[1:]):
   if t<=b:return x+(y-x)*max(0,min(1,(t-a)/max(.01,b-a)))
  return 15
 proc=subprocess.Popen(['ffmpeg','-v','error','-y','-f','image2pipe','-vcodec','png','-framerate',str(FPS),'-i','-','-c:v','libx264','-preset','fast','-pix_fmt','yuv420p',str(OUT/'visual.mp4')],stdin=subprocess.PIPE)
 for i in range(math.ceil(duration*FPS)):
  t=i/FPS
  # preserve mouth activity at true speech time by remapping cues to choreography time
  mapped=[dict(q,start=timing(q['start']),end=timing(q['end'])) for q in cues]
  svg=frame(timing(t),15,mapped)
  png=cairosvg.svg2png(bytestring=svg.encode())
  if i==0 or i==round(duration*FPS*.7): (OUT/f'frame_{i:04}.png').write_bytes(png)
  proc.stdin.write(png)
 proc.stdin.close()
 if proc.wait():raise RuntimeError('Video encode failed')
 final=OUT/('Stick_Comedy_Sinhala.mp4' if with_voice else 'Stick_Comedy_Visual_Preview.mp4')
 if with_voice:
  subprocess.run(['ffmpeg','-v','error','-y','-i','visual.mp4','-i','mixed.wav','-vf','ass=sinhala.ass','-map','0:v','-map','1:a','-c:v','libx264','-pix_fmt','yuv420p','-c:a','aac','-movflags','+faststart',final.name],cwd=OUT,check=True)
 else: (OUT/'visual.mp4').replace(final)
 subprocess.run(['ffmpeg','-v','error','-i',str(final),'-f','null','-'],check=True)
 (OUT/'review.json').write_text(json.dumps({'file':final.name,'frames':math.ceil(duration*FPS),'voice':with_voice,'duration':duration,'review_required':True},indent=2))
if __name__=='__main__':
 ap=argparse.ArgumentParser();ap.add_argument('--voice',action='store_true');ap.add_argument('--selftest',action='store_true');args=ap.parse_args()
 if args.selftest:
  # Check contact lock and bone lengths over all eight strides.
  for k in range(8):
   plant=1-k%2
   anchor=k*STEP+STEP/2
   for j in range(100):
    d=(k+j/100)*STEP
    feet=gait(d)
    assert abs(d+feet[plant][0]-anchor)<1e-7 and feet[plant][1]==0
    hip=-107-2.5*math.sin(math.pi*d/STEP)**2
    for i,(fx,fy) in enumerate(feet):
     hx=-14 if i==0 else 14
     kx,ky=knee(hx,hip,fx,fy-10)
     assert abs(math.hypot(kx-hx,ky-hip)-56)<1e-6
     assert abs(math.hypot(fx-kx,fy-10-ky)-56)<1e-6
  assert gait(0)==gait(448)
  print('800 gait samples: planted foot and constant leg lengths verified')
  # Check both visible white hands in actual raster output across an entire cycle.
  import io
  from PIL import Image
  for j in range(33):
   d=2*STEP*j/32
   x=WALK_START+d
   shoulder=-184-2.5*math.sin(math.pi*d/STEP)**2
   arms=walking_arms(gait(d),shoulder)
   assert arms[0][0]<-40 and arms[1][0]>40
   art=person(x,628,'ruwan',0,'walk',0,1)
   svg=f'<svg xmlns="http://www.w3.org/2000/svg" width="1280" height="720"><defs><radialGradient id="skin"><stop stop-color="#fff6de"/></radialGradient></defs>{art}</svg>'
   im=Image.open(io.BytesIO(cairosvg.svg2png(bytestring=svg.encode()))).convert('RGBA')
   for ax,ay in arms:
    px,py=round(x+ax),round(628+ay+5)
    red,green,blue,alpha=im.getpixel((px,py))
    assert min(red,green,blue)>210 and alpha>245,('Hidden hand',j,px,py,(red,green,blue,alpha))
  print('33 rasterized walk poses: both hands visible')
  for t in [0,1,2,3,4,5,6,9.6,12,15]:
   data=cairosvg.svg2png(bytestring=frame(t,15,[]).encode())
   assert data.startswith(b'\x89PNG')
  print('Six keyframes rasterized')
 else:render(args.voice)
