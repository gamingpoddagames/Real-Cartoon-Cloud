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
BANANA_X=742;BANANA_Y=624
SLIDE_DISTANCE=58
MALA_X=168;MALA_Y=604
UPPER_LEG=62;LOWER_LEG=58
UPPER_ARM=42;LOWER_ARM=38
HIP_X=(-8,8)
SHOE_SCALE=.85;SOLE_OFFSET=16.5;TOE_X=35
FAR_DEPTH=4
def gait(d):
 # One anatomical leg remains planted; the trailing leg lifts and
 # passes it before landing ahead. Both shoes lock during double support.
 d=max(0,min(STEP*STEPS,d));k=min(STEPS-1,int(d/STEP));f=d/STEP-k
 feet=[None,None];plant=1-k%2;move=k%2
 feet[plant]=(k*STEP+STEP/2-d,0)
 swing=max(0,min(1,(f-.12)/.76))
 back=k*STEP-STEP/2
 forward=back+2*STEP
 world_x=back+(forward-back)*smooth(swing)
 lift=0 if swing in (0,1) else 24*math.sin(math.pi*swing)**2
 feet[move]=(world_x-d,-lift)
 return feet
def shoe_pitch(feet,i):
 # Heel first before landing, toe trails on lift-off; no planted rotation.
 x,y=feet[i]
 if y>=0:return 0
 return -max(-1,min(1,x/30))*min(16,-y*.65)
def shoulder_anchor(name,neck,i,yaw=0):
 # Match the actual sleeve locations in each torso asset.
 side=(-1,1)[i]
 return (side*(37 if name=='ruwan' else 26)*(1-.67*abs(yaw)),neck+(25 if name=='ruwan' else 24))
def arm_angles(feet,mode):
 # Absolute segment angles measured from vertical down; positive is forward.
 # Shoulder and elbow have authored motion, never an ambiguous wrist IK flip.
 if mode=='point':return [(-13,-5),(55,8)]
 if mode=='slip':return [(-68,-47),(76,124)]
 if mode=='sit':return [(-48,-28),(55,110)]
 if mode=='walk':
  return [(-.85*feet[0][0],8-.85*feet[0][0]),
          (-.85*feet[1][0],8-.85*feet[1][0])]
 return [(-13,-5),(12,20)]
def arm_chain(name,neck,i,angles,yaw=0):
 shoulder=shoulder_anchor(name,neck,i,yaw)
 a,b=map(math.radians,angles)
 elbow=(shoulder[0]+UPPER_ARM*math.sin(a),shoulder[1]+UPPER_ARM*math.cos(a))
 wrist=(elbow[0]+LOWER_ARM*math.sin(b),elbow[1]+LOWER_ARM*math.cos(b))
 return shoulder,elbow,wrist
def set_angles(name,state,angles):
 state['angles']=angles
 state['hands']=[arm_chain(name,state['neck'],i,a,state['yaw'])[2] for i,a in enumerate(angles)]
 return state
def ankle(i,foot):
 x,y=foot
 return x,y-SOLE_OFFSET-(FAR_DEPTH if i==0 else 0)
def supported_neck(feet,wanted):
 # Find the highest pelvis that each foot can actually reach. This
 # prevents the permanently crouched stance and overstretched strides.
 limits=[]
 for i,foot in enumerate(feet):
  ax,ay=ankle(i,foot)
  dx=ax-HIP_X[i]
  reach=UPPER_LEG+LOWER_LEG-.5
  if abs(dx)>=reach:raise ValueError(('stride too wide',foot))
  limits.append(ay-math.sqrt(reach*reach-dx*dx)-88)
 return max(wanted,*limits)
def pose(name,travel=0,mode='stand'):
 walking=mode=='walk';sit=mode=='sit';slip=mode=='slip'
 bob=1.0*math.sin(math.pi*travel/STEP)**2 if walking else 0
 feet=gait(travel) if walking else [(-30,0),(30,0)]
 if sit:feet=[(45,0),(100,0)]
 if slip:feet=[(-45,-48),(38,0)]
 neck=supported_neck(feet,-225-bob if not sit else -108)
 yaw=1 if walking else .78 if mode=='point' or slip else 0
 state=dict(name=name,neck=neck,feet=feet,yaw=yaw,lean=-18 if slip else -9 if sit else 0)
 angles=arm_angles(feet,mode)
 if mode=='point':angles=point_angles(name,state,START+STEP*STEPS)
 return set_angles(name,state,angles)
def point_angles(name,state,x):
 # The forearm and extended index finger point from the elbow to the actual prop.
 shoulder=shoulder_anchor(name,state['neck'],1,state['yaw'])
 raise_angle=55
 a=math.radians(raise_angle)
 elbow=(shoulder[0]+UPPER_ARM*math.sin(a),shoulder[1]+UPPER_ARM*math.cos(a))
 direction=math.degrees(math.atan2(BANANA_X-x-elbow[0],BANANA_Y-624-elbow[1]))
 return [(-13,-5),(raise_angle,direction)]
def blend_pose(a,b,f):
 state=dict(name=a['name'],neck=mix(a['neck'],b['neck'],f),yaw=mix(a['yaw'],b['yaw'],f),lean=mix(a['lean'],b['lean'],f),
             feet=[tuple(mix(x,y,f) for x,y in zip(p,q)) for p,q in zip(a['feet'],b['feet'])])
 state['neck']=supported_neck(state['feet'],state['neck'])
 angles=[tuple(mix(x,y,f) for x,y in zip(p,q)) for p,q in zip(a['angles'],b['angles'])]
 return set_angles(a['name'],state,angles)
def rig(name,pose):
 neck=pose['neck'];hip=neck+88
 legs=[];arms=[]
 for i,(fx,fy) in enumerate(pose['feet']):
  h=(HIP_X[i],hip);a=ankle(i,(fx,fy))
  # Right-facing knees bend toward positive X, never backward.
  k=joint(h,a,UPPER_LEG,LOWER_LEG,-1)
  legs.append((h,k,a))
 for i,angles in enumerate(pose['angles']):
  arms.append(arm_chain(name,neck,i,angles,pose['yaw']))
 return legs,arms
def hand_art(i,point=False):
 # Local origin is the wrist. Fingers extend along the forearm, thumb
 # faces inward. Left/right gloves are mirrored, not identical stamps.
 if point:
  return path('M-6 -2 L-7 10 Q-8 15 -3 16 L2 15 L2 30 Q2 36 7 35 L10 15 Q16 14 14 7 L7 -2Z','#fffdf3',INK,2.5)+path('M-4 10 Q1 7 5 12','none','#b8a99a',1.7)
 art=path('M-6 -2 Q0 -5 6 -2 L8 6 Q14 8 14 13 Q14 17 10 17 L10 23 Q9 28 4 27 Q1 29 -2 27 Q-6 28 -8 24 Q-12 25 -13 19 L-12 12 Q-12 7 -7 6Z','#fffdf3',INK,2.6)
 art+=path('M-7 17 L-7 23 M-2 19 L-2 26 M4 19 L4 26 M8 8 Q3 10 4 15','none','#b8a99a',1.6)
 return art if i==0 else g(art,'scale(-1 1)')
def arm_layers(name,arms,mode):
 upper=[];fore=[]
 for i,(a,b,c) in enumerate(arms):
  angle=math.degrees(math.atan2(-(c[0]-b[0]),c[1]-b[1]))
  upper.append(segment('upper_arm',a,b))
  fore.append(segment('lower_arm',b,c)+g(hand_art(i,mode=='point' and i==1 and b[0]-a[0]>20 and c[1]>b[1]),f'translate({c[0]} {c[1]}) rotate({angle}) scale(.78)'))
 return upper,fore
def torso(name,neck,yaw):
 # Turn the actual torso silhouette and sleeve anchors together.
 # Narrow shoulder span in profile; no front-facing torso sliding sideways.
 p=abs(yaw);w=(33 if name=='ruwan' else 27)*(1-.40*p)
 sx=5*yaw;left=-w+sx;right=w+sx
 if name=='ruwan':
  art=path(f'M-14 -8 Q0 1 14 -8 L{right:.2f} 10 L{right+11*(1-p):.2f} 28 L{right-4:.2f} 37 L{right-3:.2f} 84 Q0 93 {left+2:.2f} 86 L{left+4:.2f} 36 L{left-10*(1-p):.2f} 28 L{left:.2f} 9Z','url(#blue)',INK,4)
  art+=path('M-14 -6 Q0 8 14 -6','none','#124b9f',3)
  art+=path(f'M{left+4:.2f} 76 Q{sx:.2f} 82 {right-5:.2f} 52','none','#104eaf',2)
 else:
  art=path(f'M-13 -7 Q0 2 13 -7 L{right:.2f} 8 L{right+7*(1-p):.2f} 28 L{right-5:.2f} 34 L{right-9:.2f} 49 L{right+16:.2f} 86 Q0 101 {left-16:.2f} 86 L{left+9:.2f} 49 L{left+5:.2f} 34 L{left-7*(1-p):.2f} 28 L{left:.2f} 8Z','url(#violet)',INK,4)
  art+=path('M-13 -6 Q0 9 13 -6','none','#7830a6',3)
 # Sleeve shape follows the actual near shoulder pivot.
 ax,ay=shoulder_anchor(name,0,1,yaw);col='url(#blue)' if name=='ruwan' else 'url(#violet)'
 if p>.001:
  art+=f'<g opacity="{p:.3f}">'+path(f'M{ax-11} {ay-12} Q{ax} {ay-17} {ax+12} {ay-8} L{ax+10} {ay+8} Q{ax} {ay+12} {ax-10} {ay+8}Z',col,INK,2.5)+'</g>'
 return g(art,f'translate(0 {neck})')
def directed_head(name,yaw,face,mouth,embarrassed=False):
 # Construct front, three-quarter and profile faces from the same turn
 # parameter. At full profile only the visible half of the mouth exists.
 z=max(-1,min(1,yaw));p=abs(z)
 def lerp(a,b):return a+(b-a)*p
 art=''
 if name=='mala':
  # Ponytail remains attached behind the skull throughout the turn.
  art+=g(path('M-10 -99 Q-51 -115 -56 -76 Q-65 -43 -41 -19 Q-26 -30 -27 -55 Q-9 -65 -10 -99Z','#322137',INK,3.5)+path('M-43 -90 Q-52 -74 -46 -57','none','#77566e',3),f'translate({-32*p} 0)')
 # The nose is part of the profile silhouette, not a front-view nose stamp.
 art+=path(f'M-53 -68 Q-60 -119 -24 -136 Q0 -148 {lerp(24,38)} -136 Q{lerp(60,59)} -119 53 -78 Q{53+18*p} -67 {53+15*p} -62 Q{53+3*p} -57 {53+2*p} -53 Q{53+2*p} -48 {53+4*p} -44 Q{53+5*p} -36 {53-2*p} -31 Q{45+3*p} -15 {lerp(0,14)} -8 Q-34 -11 -48 -35 Q-55 -48 -53 -68Z','url(#skin)',INK,4)
 # Visible ears become a single rear ear in profile. No floating ear.
 for side in (-1,1):
  opacity=1 if side==-1 else 1-p
  if opacity>.02:
   ex=side*lerp(51,40)
   art+=f'<g opacity="{opacity:.3f}">'+ell(ex,-62,9,14,'#efbf98',INK,2.5)+path(f'M{ex-3} -68 Q{ex+5} -68 {ex+3} -56','none','#bc805e',2)+'</g>'
 if name=='ruwan':
  art+=path(f'M-53 -88 Q-61 -122 -35 -133 Q0 -150 35 -133 L52 -110 L{lerp(32,43)} -104 L{lerp(19,28)} -119 L0 -104 L-19 -119 L-36 -101 L-43 -70Z','#242438',INK,3)
  # Keep cap and rear bill attached as the head turns.
  bill=path('M-23 -117 Q-47 -108 -53 -92 Q-54 -84 -42 -87 Q-24 -94 -12 -112Z','url(#red)',INK,3.5)
  art+=g(bill,f'translate({-29*p} 0)')
  art+=path('M-57 -110 Q-64 -151 -15 -155 Q0 -159 15 -155 Q64 -151 57 -110 Q29 -126 0 -116 Q-29 -126 -57 -110Z','url(#red)',INK,4)
  art+=path('M-35 -143 Q0 -158 35 -143','none','#ffb19b',4)
 else:
  art+=path(f'M-50 -70 Q-73 -114 -24 -139 Q12 -156 45 -130 Q67 -115 60 -85 Q38 -87 {lerp(9,24)} -117 Q-3 -94 -22 -84 Q-34 -66 -50 -70Z','#302338',INK,4)
  art+=path('M-43 -118 Q-18 -137 15 -132','none','#77566e',4)
  art+=ell(-48,-47,3.5,3.5,'#ffc95e',INK,1)
 # Far eye vanishes behind the bridge as the face turns. The remaining
 # eye narrows and moves towards the silhouette of the nose.
 for i in (0,1):
  if i==0:
   ex=lerp(-21,30);rx=16*max(0,1-p/.78)
  else:
   ex=lerp(21,36);rx=lerp(16,10)
  if rx<1.5:continue
  if face=='eyes_blink':
   art+=path(f'M{ex-rx} -78 Q{ex} -67 {ex+rx} -78','none',INK,3)
  else:
   ry=23 if face=='eyes_shocked' else 20
   art+=ell(ex,-77,rx,ry,'#fffdf8',INK,2.7)
   pr=min(rx*.64,7);px=ex+rx*.23*p
   art+=ell(px,-76,pr,10,INK)+ell(px+1,-81,min(2.7,pr*.6),3,'#fff')
  art+=path(f'M{ex-rx*.8} -105 Q{ex} {-115 if face=="eyes_shocked" else -112} {ex+rx*.8} -105','none',INK,3)
 if p<.8:
  # Interior nose curve fades into the outer nose contour.
  art+=f'<g opacity="{1-p/.8:.3f}">'+path(f'M{lerp(0,35)} -72 q7 8 3 12 q-4 3 -8 0','none','#b57c65',2.2)+'</g>'
 # A front mouth spans both cheeks. In profile its far half is occluded,
 # the lips terminate at the facial edge, and the visible opening is narrow.
 left=lerp(-22,39);right=lerp(22,55);mid=(left+right)/2
 top=lerp(-43,-44);bottom=lerp(-21,-33)
 if embarrassed:
  art+=path(f'M{left} -36 Q{mid} {lerp(-46,-39)} {right} -36','none','#632a39',3)
 elif mouth=='mouth_o':
  art+=ell(mid,-38,lerp(11,5),lerp(12,7),'#602639',INK,2.5)
 elif mouth=='mouth_open':
  art+=path(f'M{left} {top} Q{mid} {top+4} {right} {top} Q{right+1} {bottom-1} {mid} {bottom} Q{left+3} {bottom} {left} {top}Z','#602639',INK,2.7)
  art+=ell(mid,bottom-3,lerp(9,3),lerp(4,2),'#f4818d')
 else:
  art+=path(f'M{left} {top} Q{mid} {top+8*(1-p)} {right} {top} Q{mid} {bottom} {left} {top}Z','#632a39',INK,2.5)
  art+=path(f'M{left+3} {top+2} Q{mid} {top+7*(1-p)} {right-2} {top+2} Q{mid} {top+10*(1-p)+2} {left+3} {top+2}Z','#fff8e8','none')
 return g(art,'scale(-1 1)') if z<0 else art
def eye_expression(name,t,mode,mouth=0):
 if mode in ('slip','shock'):return 'eyes_shocked'
 # Brief natural blinks during neutral poses.
 phase=(t+(0 if name=='ruwan' else 1.3))%3.8
 if phase<.12:return 'eyes_blink'
 return 'eyes_open'
def actor(name,x,y,travel=0,mode='stand',mouth=0,t=0,custom=None,gaze=None,pitch=0):
 q=custom if custom is not None else pose(name,travel,mode)
 neck=q['neck'];hip=neck+88
 legs,arms=rig(name,q)
 leg=[]
 for i,(h,k,a) in enumerate(legs):
  foot_pitch=shoe_pitch(q['feet'],i) if mode=='walk' else 0
  limb=segment('upper_leg',h,k)+segment('lower_leg',k,a)+sprite('shoe',*a,angle=foot_pitch,scale=SHOE_SCALE)
  # Separate far and near silhouettes without changing the skeleton.
  if i==0:limb=limb.replace('#323042','#575365').replace('#fbfcf4','#d4dce2').replace('#9aa4b4','#858e9c')
  leg.append(limb)
 upper_arm,forearm=arm_layers(name,arms,mode)
 face=eye_expression(name,t,mode,mouth)
 lip='mouth_o' if mode=='shock' or (mode in ('slip','sit') and mouth>.12) else 'mouth_open' if mouth>.25 else 'mouth_smile'
 # All face parts use the same head transform. A glance is a local pose,
 # not a mirrored body or disconnected face.
 head_angle= (-8 if mode=='slip' else 0)+pitch
 head_scale=.88 if name=='ruwan' else .9
 head=directed_head(name,q['yaw'] if gaze is None else gaze,face,lip,mode=='sit' and mouth<.16)
 head=g(head,f'translate(0 {neck}) rotate({head_angle}) scale({head_scale})')
 # Both upper arms emerge from under their sleeves. Only the near
 # forearm may cross the shirt, never the shoulder cap.
 upper=upper_arm[0]+forearm[0]+upper_arm[1]+torso(name,neck,q['yaw'])+forearm[1]+head
 if mode=='shock':
  # The palms overlap the temples; the upper arms still emerge from their sleeves.
  upper=upper_arm[0]+upper_arm[1]+torso(name,neck,q['yaw'])+head+forearm[0]+forearm[1]
 # Lean only upper body, never rotate planted shoes around the hip.
 upper=g(upper,f"rotate({q['lean']} 0 {hip})")
 local=leg[0]+leg[1]+upper
 shadows=''
 for i,(fx,fy) in enumerate(q['feet']):
  opacity=max(.15,1+fy/30)
  shadows+=f'<g opacity="{opacity:.3f}">'+ell(x+fx+5,y-(FAR_DEPTH if i==0 else 0)+2,25,5,'#65543855')+'</g>'
 return shadows+g(local,f'translate({x} {y})')
CONTACT_TIME=9.45
FALL_TIME=9.85
LAND_TIME=10.60
def kick_peel(u):
 # Cock the front leg, swing toward the peel, then step down onto it.
 # Rear shoe is locked to the ground during the attempted kick.
 f=max(0,min(1,(u-9)/(CONTACT_TIME-9)))
 x=mix(START+STEP*STEPS,695,f)
 back=START+STEP*STEPS-30
 front=START+STEP*STEPS+30
 if f<.36:
  foot_x=mix(front,front-17,f/.36)
 else:foot_x=mix(front-17,BANANA_X,(f-.36)/.64)
 lift=0 if f in (0,1) else -25*math.sin(math.pi*f)**2
 q=pose('ruwan',mode='point')
 q['feet']=[(back-x,0),(foot_x-x,lift)]
 q['neck']=supported_neck(q['feet'],q['neck']+5*math.sin(math.pi*f)**2)
 q['lean']=mix(0,7,f)
 return x,set_angles('ruwan',q,blend_pose(pose('ruwan',mode='point'),pose('ruwan'),f)['angles'])
def slip_on_peel(u):
 f=max(0,min(1,(u-CONTACT_TIME)/(FALL_TIME-CONTACT_TIME)))
 x=mix(695,715,f)
 q=blend_pose(kick_peel(CONTACT_TIME)[1],pose('ruwan',mode='slip'),f)
 # The forward shoe carries the peel as it slides; body lags behind.
 rear=mix(START+STEP*STEPS-30,702,f)
 front=mix(BANANA_X,BANANA_X+SLIDE_DISTANCE,f)
 q['feet']=[(rear-x,-18*smooth(f)),(front-x,0)]
 q['neck']=supported_neck(q['feet'],mix(kick_peel(CONTACT_TIME)[1]['neck'],-185,f))
 q['lean']=mix(7,-36,f)
 q['yaw']=mix(.78,1,f)
 return x,set_angles('ruwan',q,q['angles'])
def fall_to_ground(u):
 f=max(0,min(1,(u-FALL_TIME)/(LAND_TIME-FALL_TIME)))
 x=mix(715,700,f)
 q=blend_pose(slip_on_peel(FALL_TIME)[1],pose('ruwan',mode='sit'),f)
 q['feet']=[(mix(702,754,f)-x,-18*(1-smooth(f))),(800-x,0)]
 q['neck']=supported_neck(q['feet'],mix(slip_on_peel(FALL_TIME)[1]['neck'],-108,f))
 q['lean']=mix(-36,-9,f)
 return x,set_angles('ruwan',q,q['angles'])
def peel_position(u):
 if u<CONTACT_TIME:return BANANA_X,BANANA_Y,0
 f=smooth((u-CONTACT_TIME)/(FALL_TIME-CONTACT_TIME))
 return BANANA_X+SLIDE_DISTANCE*f,BANANA_Y,-15*f
def choreography(u):
 # Walk, pause to listen, then face the route before resuming.
 d=180*smooth((u-.6)/2.2)+180*smooth((u-4)/2);x=START+d
 if u<6:
  q=pose('ruwan',d,'walk')
  if u<.6:
   f=smooth(u/.6)
   q['yaw']=mix(0,1,f)
   angles=[tuple(mix(a,b,f) for a,b in zip(w,z)) for w,z in zip(arm_angles(q['feet'],'stand'),q['angles'])]
   return x,'stand',set_angles('ruwan',q,angles)
  if 2.8<=u<4:
   f=smooth((u-2.8)/.30)*(1-smooth((u-3.6)/.4))
   q['yaw']=mix(1,0,f)
   angles=[tuple(mix(a,b,f) for a,b in zip(w,z)) for w,z in zip(q['angles'],arm_angles(q['feet'],'stand'))]
   return x,'stand',set_angles('ruwan',q,angles)
  return x,'walk',q
 if u<6.5:return x,'point',blend_pose(pose('ruwan',STEP*STEPS,'walk'),pose('ruwan',mode='point'),(u-6)/.5)
 if u<9:
  q=pose('ruwan',mode='point')
  # Hold the boast, then crouch slightly and pull the hand back before the step.
  f=smooth((u-8.2)/.35)*(1-smooth((u-8.65)/.35))
  q['neck']+=7*f
  set_angles('ruwan',q,point_angles('ruwan',q,x))
  q['lean']=4*f
  return x,'point',q
 if u<CONTACT_TIME:
  x,q=kick_peel(u)
  return x,'point',q
 if u<FALL_TIME:
  x,q=slip_on_peel(u)
  return x,'slip',q
 if u<LAND_TIME:
  x,q=fall_to_ground(u)
  return x,'slip',q
 x,q=fall_to_ground(LAND_TIME)
 return x,'sit',q

def house(x,y,scale,col):
 s=box(0,0,175,106,col,2,'#9d856b',2)+path('M-14 0 L70 -65 L190 0Z','#d27850','#915033',3)
 for i in range(7):s+=path(f'M{6+i*24} -4 L{70+i*9} {-60+i*8}','none','#b05e40',2)
 s+=box(70,47,34,59,'#79563e',3)+box(19,28,32,32,'#a5dded',3,'#79563e',3)+box(125,28,32,32,'#a5dded',3,'#79563e',3)
 s+=path('M35 30 V58 M20 44 H50 M141 30 V58 M127 44 H155','none','#fff2d5',2)
 return g(s,f'translate({x} {y}) scale({scale})')
def palm(x,y,h,phase,t):
 # Trunk, crown and leaf bases stay anchored. Only flexible frond tips
 # bend slowly; asymmetry, layered leaflets and sag avoid a rotating fan.
 top=y-h;cx=x+20
 s=path(f'M{x-9} {y} Q{x-10} {y-h*.6} {x+14} {top} L{x+25} {top} Q{x+3} {y-h*.6} {x+9} {y}Z','url(#wood)','#725941',2)
 for j in range(1,13):
  yy=y-j*h/15;xx=x+20*(j/15)**2
  s+=path(f'M{xx-5} {yy} q7 3 14 0','none','#97734b',1.3)
 fronds=[(-89,-5,-49,-48),(-73,-34,-34,-66),(-27,-53,-6,-66),(38,-45,15,-63),(91,-8,48,-48),(78,31,51,0),(-62,36,-43,4)]
 leaves=''
 for i,(tx,ty,mx,my) in enumerate(fronds):
  wind=(1.4*math.sin(t*.65+phase+i*.42)+.5*math.sin(t*1.1+phase))*((i%3+1)/3)
  tx+=wind;ty+=wind*.65
  col=('#397c46','#508d42','#70a94d','#4b8b44','#689f45','#316f43','#397c46')[i]
  # quadratic rib from a fixed crown to a slightly flexible tip
  for j in range(1,12):
   f=j/12;z=1-f
   px=2*z*f*mx+f*f*tx;py=2*z*f*my+f*f*ty
   dx=2*z*mx+2*f*(tx-mx);dy=2*z*my+2*f*(ty-my)
   norm=max(.01,math.hypot(dx,dy));nx=-dy/norm;ny=dx/norm
   length=(9+17*math.sin(math.pi*f))*(1-.25*f)
   for side in (-1,1):
    ex=px+side*nx*length+dx/norm*12;ey=py+side*ny*length+dy/norm*12+4
    leaves+=path(f'M{px:.2f} {py:.2f} Q{px+side*nx*length*.8:.2f} {py+side*ny*length*.8:.2f} {ex:.2f} {ey:.2f} Q{px+dx/norm*8:.2f} {py+dy/norm*8:.2f} {px:.2f} {py:.2f}Z',col,'none')
  leaves+=path(f'M0 0 Q{mx} {my} {tx} {ty}','none','#657b39',1.8)
 leaves+=ell(0,1,10,7,'#698a41')
 return s+g(leaves,f'translate({cx} {top}) scale({h/200})')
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
def broadleaf(x,y,h,seed,t):
 rng=random.Random(seed)
 s=path(f'M{x-15} {y} Q{x-8} {y-h*.45} {x-10} {y-h*.78} L{x+12} {y-h*.78} Q{x+9} {y-h*.4} {x+18} {y}Z','url(#wood)','#624b36',3)
 for direction in (-1,1):
  s+=path(f'M{x} {y-h*.52} Q{x+direction*20} {y-h*.68} {x+direction*55} {y-h*.79}','none','#765439',7)
 for i in range(27):
  a=rng.uniform(0,math.tau);rad=rng.uniform(0,.8)
  xx=x+math.cos(a)*h*.47*rad;yy=y-h*.87+math.sin(a)*h*.26*rad
  scale=rng.uniform(.42,.85)*h/190
  s+=sprite('leaf_cluster',xx,yy,0,scale)
 return s
def world(t):
 s=box(0,0,W,H,'url(#sky)')+ell(1085,88,49,49,'#fff2ac')
 for x,y in [(110,95),(475,72),(875,126)]:
  x=(x+t*4)%1500-75
  s+=ell(x,y,61,20,'#ffffffcc')+ell(x-32,y-11,39,25,'#fff')+ell(x+10,y-17,47,32,'#fff')+ell(x+49,y,39,18,'#fff')
 s+=path('M0 346 Q145 202 344 319 Q540 163 741 306 Q1030 179 1280 315 V720 H0Z','#8dbda0','none')+path('M0 393 Q210 273 466 370 Q712 248 1280 356 V720 H0Z','url(#ground)','none')
 for i,(x,y,h) in enumerate([(35,438,222),(210,420,188),(427,420,212),(806,429,228),(1265,467,264)]):s+=palm(x,y,h,i,t)
 s+=broadleaf(690,435,195,82,t)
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
  s+=g(ASSETS['bird'],f'translate({x} {y}) scale(.42 {0.22+.12*math.sin(t*7+i)})')
 return s
def foreground(t):
 s=''
 for i,x in enumerate([12,48,94,122,1188,1230,1270]):
  y=711-6*(i%2)
  s+=sprite('leaf_cluster',x,y,0,.75)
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
DIALOGUE=[('ruwan','මම තමයි මේ ගමේ වැඩකාරයා!','comedy'),('mala','හරි හරි, පාර බලාගෙන යන්න.','neutral'),('ruwan','මේ ලෙල්ලට පයින් ගහලා විසි කරන්නම්!','happy'),('ruwan','අම්මෝ!','fear')]
def mouth_levels(t,cues):
 talk={'ruwan':0,'mala':0}
 for cue in cues:
  if cue['start']<=t<cue['end']:
   samples=cue['mouth']
   i=min(len(samples)-1,int((t-cue['start'])/(cue['end']-cue['start'])*len(samples)))
   talk[cue['speaker']]=samples[i]
 return talk
def acting_gaze(u):
 # Talk to the audience when stationary, face travel while walking,
 # look at the prop during the physical gag.
 if u<.6:return mix(0,1,u/.6),0
 if 2.8<=u<4:return mix(1,0,smooth((u-2.8)/.3)*(1-smooth((u-3.6)/.4))),0
 if 6<=u<CONTACT_TIME:return 1,22*smooth((u-6)/.5)
 if u>=LAND_TIME:return mix(1,0,(u-LAND_TIME)/.5),0
 return 1,0
def audience_weight(t,cues,speaker):
 # Use actual spoken cue intervals, not audio amplitude (pauses within a
 # line must not cause the head to flip). Ease turns outside speech.
 fade=.22
 return max([0]+[smooth((t-c['start']+fade)/fade)*smooth((c['end']+fade-t)/fade)
                 for c in cues if c['speaker']==speaker])
def audience_gaze(t,cues,speaker,yaw,pitch):
 w=audience_weight(t,cues,speaker)
 return yaw*(1-w),pitch*(1-w)
def shock_state(u):
 # Anticipation begins at impact, then both hands reach the temples.
 weight=smooth((u-LAND_TIME)/.48)
 q=pose('mala')
 q['yaw']=.60*(1-weight)
 neutral=arm_angles(q['feet'],'stand')
 angles=[]
 for i,side in enumerate((-1,1)):
  start=shoulder_anchor('mala',q['neck'],i,q['yaw'])
  wrist=(side*46,q['neck']-43)
  elbow=joint(start,wrist,UPPER_ARM,LOWER_ARM,side)
  a=math.degrees(math.atan2(elbow[0]-start[0],elbow[1]-start[1]))
  b=math.degrees(math.atan2(wrist[0]-elbow[0],wrist[1]-elbow[1]))
  # Shortest path through the raised-arm arcs; avoid a full rotation.
  def turn(old,new):
   return old+((new-old+180)%360-180)*weight
  angles.append((turn(neutral[i][0],a),turn(neutral[i][1],b)))
 set_angles('mala',q,angles)
 return q,weight
def star_shape(cx,cy,r,angle,fill):
 points=[]
 for j in range(10):
  a=angle+j*math.pi/5
  rr=r if j%2==0 else r*.43
  points.append(f'{cx+rr*math.cos(a):.2f},{cy+rr*math.sin(a):.2f}')
 return f'<polygon points="{" ".join(points)}" fill="{fill}" stroke="#b87b20" stroke-width="1.7" stroke-linejoin="round"/>'
def impact_stars(x,q,u):
 # Begin at the same story timestamp as the impact exclamation.
 elapsed=u-LAND_TIME
 if elapsed<0 or elapsed>3.3:return ''
 # Anchor above the actual head, including the sitting upper-body lean.
 hip=q['neck']+88
 a=math.radians(q['lean'])
 head_x=x+88*math.sin(a)
 head_y=624+hip-88*math.cos(a)-138
 opacity=smooth(elapsed/.10)*smooth((3.3-elapsed)/.55)
 burst=smooth(elapsed/.48)
 result=''
 for i in range(5):
  a0=-math.pi/2+i*math.tau/5
  a1=a0+elapsed*2.8
  cx=head_x+math.cos(a1)*(14+52*burst)
  cy=head_y-13-17*burst+math.sin(a1)*(7+14*burst)
  result+=star_shape(cx,cy,8+4*math.sin(i+elapsed*4)**2,a1,('#ffdf45','#fff3a1','#ffbc36','#fff3a1','#ffdf45')[i])
 return f'<g opacity="{opacity:.3f}">{result}</g>'
def frame(t,u,cues):
 x,m,ruwan_pose=choreography(u)
 talk=mouth_levels(t,cues)
 s=world(t)
 peel_x,peel_y,peel_angle=peel_position(u)
 s+=sprite('banana',peel_x,peel_y,peel_angle,.48)
 mq,shock=shock_state(u)
 gaze,pitch=acting_gaze(u)
 gaze,pitch=audience_gaze(t,cues,'ruwan',gaze,pitch)
 mala_gaze,mala_pitch=audience_gaze(t,cues,'mala',.65*(1-shock),0)
 mq['yaw']*=1-audience_weight(t,cues,'mala')
 set_angles('mala',mq,mq['angles'])
 s+=actor('mala',MALA_X,MALA_Y,mode='shock' if shock>.05 else 'stand',mouth=talk['mala'],t=t,custom=mq,gaze=mala_gaze,pitch=mala_pitch)
 s+=actor('ruwan',x,624,mode=m,mouth=talk['ruwan'],t=t,custom=ruwan_pose,gaze=gaze,pitch=pitch)
 s+=impact_stars(x,ruwan_pose,u)
 dog_distance=DOG_DISTANCE*smooth(u/6)
 s+=puppy(DOG_START+dog_distance,674,t,dog_distance)
 # Dry dust and small speed strokes sell the sudden slip and impact.
 if CONTACT_TIME<u<FALL_TIME:
  f=math.sin(math.pi*(u-CONTACT_TIME)/(FALL_TIME-CONTACT_TIME))
  for i in range(3):
   yy=615-7*i
   s+=path(f'M{peel_x-43-8*i} {yy} l{-24*f} 0','none','#b38d5b',2)
 if LAND_TIME-.04<u<LAND_TIME+.45:
  f=max(0,min(1,(u-LAND_TIME+.04)/.49))
  for i in range(5):
   s+=f'<g opacity="{(1-f)*.55:.3f}">'+ell(x-34+i*12+(-1 if i<2 else 1)*f*20,621-f*(8+i*2),4+6*f,2+3*f,'#dbc095')+'</g>'
 s+=foreground(t)
 # Modest camera movement with no crop of characters.
 zoom=1+.025*smooth(u/15)
 s=g(s,f'translate({640*(1-zoom)} {360*(1-zoom)}) scale({zoom})')
 return f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}"><defs>{DEFS}</defs>{s}</svg>'
def verify():
 # Test anatomical identity, arm motion and actual direction of pointing.
 for name in ('ruwan','mala'):
  state=pose(name)
  legs,arms=rig(name,state)
  for h,k,a in legs:
   assert h[1]<k[1]<a[1]
  for i,(a,b,c) in enumerate(arms):
   assert a[1]<b[1]<c[1] and (-1 if i==0 else 1)*c[0]>35
  for j in range(241):
   d=STEP*STEPS*j/240
   state=pose(name,d,'walk')
   legs,arms=rig(name,state)
   for i,(a,b,c) in enumerate(arms):
    assert abs(math.dist(a,b)-UPPER_ARM)<1e-6
    assert abs(math.dist(b,c)-LOWER_ARM)<1e-6
    assert abs(state['angles'][i][0]+.85*state['feet'][i][0])<1e-6
    assert a[1]<b[1]<c[1]
   for i,(h,k,a) in enumerate(legs):
    assert h[0]==HIP_X[i]
    assert abs(a[1]-(state['feet'][i][1]-SOLE_OFFSET-(FAR_DEPTH if i==0 else 0)))<1e-6
  for j in range(101):
   state=blend_pose(pose(name),pose(name,mode='point'),j/100)
   a,b,c=rig(name,state)[1][1]
   assert abs(math.dist(a,b)-UPPER_ARM)<1e-6
   assert abs(math.dist(b,c)-LOWER_ARM)<1e-6
  a,b,c=rig(name,pose(name,mode='point'))[1][1]
  assert a[0]<b[0] and c[1]>b[1]
  # Cross product verifies the extended finger axis intersects the prop.
  dx,dy=c[0]-b[0],c[1]-b[1]
  tx,ty=BANANA_X-(START+STEP*STEPS)-b[0],BANANA_Y-624-b[1]
  assert abs(dx*ty-dy*tx)<1e-6
 # Explicitly verify that the trailing foot actually passes the support
 # foot in every step, and that both shoes lock during double support.
 for k in range(STEPS):
  move=k%2;plant=1-move
  a=gait(k*STEP);b=gait((k+.5)*STEP);c=gait((k+1)*STEP)
  assert a[move][0]<a[plant][0] and c[move][0]>c[plant][0]
  assert abs(b[move][0]-b[plant][0])<1e-6 and b[move][1]<-23
  for f in (.02,.06,.10,.90,.94,.98):
   d=(k+f)*STEP
   p=gait(d);p2=gait(d+.001)
   for i in range(2):
    assert p[i][1]==p2[i][1]==0
    assert abs(p[i][0]+d-p2[i][0]-d-.001)<1e-6
    assert shoe_pitch(p,i)==0
 # At each step boundary, each anatomical foot must remain continuous.
 for k in range(1,STEPS):
  for left,right in zip(gait(k*STEP-1e-5),gait(k*STEP+1e-5)):
   assert math.dist(left,right)<.001
 OUT.mkdir(exist_ok=True)
 # Render isolated arm samples against transparent background and check
 # both hands' cream pixels, not merely their numeric coordinates.
 for name in ('ruwan','mala'):
  for j in range(17):
   mode='stand' if j==0 else 'walk'
   d=(j-1)*2*STEP/15 if j else 0
   state=pose(name,d,mode)
   art=actor(name,640,620,mode=mode,t=1,custom=state)
   svg=f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}"><defs>{DEFS}</defs>{art}</svg>'
   data=cairosvg.svg2png(bytestring=svg.encode())
   im=Image.open(io.BytesIO(data)).convert('RGBA')
   for a,b,c in rig(name,state)[1]:
    dx,dy=c[0]-b[0],c[1]-b[1]
    cx,cy=round(640+c[0]+10*dx/LOWER_ARM),round(620+c[1]+10*dy/LOWER_ARM)
    patch=im.crop((cx-9,cy-9,cx+10,cy+10))
    cream=sum(1 for r,g,b,a in patch.getdata() if r>235 and g>230 and b>210 and a>245)
    if mode=='stand' or (a,b,c)==rig(name,state)[1][1]:assert cream>=12,('occluded near hand',name,j,c,cream)
   if j in (0,1,5,9,13,16):
    (OUT/f'arm_review_{name}_{j:02}.png').write_bytes(data)
 print('482 walk-arm poses plus standing geometry and 34 raster hand checks')
 # Dedicated side-view sequence for inspecting both complete strides.
 for j in range(25):
  d=j*2*STEP/24
  art=actor('ruwan',640,620,mode='walk',t=1,custom=pose('ruwan',d,'walk'),gaze=1)
  svg=f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}"><defs>{DEFS}</defs>{art}</svg>'
  (OUT/f'leg_cycle_{j:02}.png').write_bytes(cairosvg.svg2png(bytestring=svg.encode()))
 print('Six trailing-foot passes and 25 rendered leg-cycle poses')
 for k in range(STEPS):
  for j in range(101):
   d=(k+j/100)*STEP;feet=gait(d)
   if j<100:assert abs(d+feet[1-k%2][0]-(k*STEP+STEP/2))<1e-6
   legs,arms=rig('ruwan',pose('ruwan',d,'walk'))
   for a,b,c in legs:
    assert abs(math.dist(a,b)-UPPER_LEG)<1e-6 and abs(math.dist(b,c)-LOWER_LEG)<1e-6
   for a,b,c in arms:
    assert abs(math.dist(a,b)-UPPER_ARM)<1e-6 and abs(math.dist(b,c)-LOWER_ARM)<1e-6
 assert gait(0)==gait(STEP*STEPS)
 assert abs(acting_gaze(0)[0])<1e-6 and abs(acting_gaze(3.3)[0])<1e-6
 assert acting_gaze(1.5)[0]>0 and acting_gaze(7)[1]>15 and abs(acting_gaze(12)[0])<1e-6
 assert choreography(3.1)[0]==choreography(3.5)[0]
 assert choreography(1.5)[2]['yaw']==1
 # Kick anticipation, exact foot/peel contact, and locked sliding prop.
 x,_,q=choreography(8.99)
 assert x+q['feet'][1][0]+TOE_X<=BANANA_X
 x,_,q=choreography(CONTACT_TIME)
 assert q['feet'][1][1]==0 and abs(x+q['feet'][1][0]-BANANA_X)<1e-6
 for j in range(1,100):
  t=9+(CONTACT_TIME-9)*j/100
  x,q=kick_peel(t)
  assert abs(x+q['feet'][0][0]-(START+STEP*STEPS-30))<1e-7
  assert q['feet'][1][1]<0
 for j in range(101):
  t=CONTACT_TIME+(FALL_TIME-CONTACT_TIME)*j/100
  x,q=slip_on_peel(t)
  assert abs(x+q['feet'][1][0]-peel_position(t)[0])<1e-6
  assert q['feet'][1][1]==0
 assert peel_position(FALL_TIME)[0]-BANANA_X==SLIDE_DISTANCE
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
  mq,_=shock_state(u)
  for name,state in [('ruwan',q),('mala',mq)]:
   legs,arms=rig(name,state)
   for group,lengths in [(legs,(UPPER_LEG,LOWER_LEG)),(arms,(UPPER_ARM,LOWER_ARM))]:
    for a,b,c in group:
     assert abs(math.dist(a,b)-lengths[0])<1e-6 and abs(math.dist(b,c)-lengths[1])<1e-6
   assert max(y for _,y in state['feet'])<=1e-6
  if prev:
   px,pq=prev
   assert abs(x-px)<12 and abs(q['neck']-pq['neck'])<15
   assert max(math.dist(a,b) for a,b in zip(q['hands'],pq['hands']))<30
  prev=x,q
 for i,t in enumerate([0,.5,1,1.5,2,3,4,5.5,6,6.25,7.5,8.45,8.7,9.16,9.32,CONTACT_TIME,9.65,FALL_TIME,10.2,LAND_TIME,10.85,11.15,12,13,15]):
  data=cairosvg.svg2png(bytestring=frame(t,t,[]).encode())
  im=Image.open(io.BytesIO(data));assert im.size==(W,H)
  (OUT/f'pose_{i:02}.png').write_bytes(data)
 # Regression: a nonempty cue list used to overwrite the character pose.
 # Synthetic envelopes test the real rendering path, not the speech model.
 test_cues=[dict(speaker=speaker,start=1+i*2.7,end=2+i*2.7,mouth=[0,.4,.85,.1],kind='speech')
            for i,(speaker,_,style) in enumerate(DIALOGUE)]
 assert mouth_levels(0,test_cues)=={'ruwan':0,'mala':0}
 assert len(DIALOGUE)==4 and DIALOGUE[-1]==('ruwan','අම්මෝ!','fear')
 for j in range(361):
  u=j/FPS
  q,w=shock_state(u)
  legs,arms=rig('mala',q)
  assert 0<=w<=1
  if u<LAND_TIME:assert w==0
  if u>=LAND_TIME+.48:
   for i,(_,_,wrist) in enumerate(arms):
    assert math.dist(wrist,((-1,1)[i]*46,q['neck']-43))<1e-6
  x,m,ru=choreography(u)
  if u<LAND_TIME:assert impact_stars(x,ru,u)==''
  if LAND_TIME+.15<u<LAND_TIME+2.5:assert impact_stars(x,ru,u).count('<polygon')==5
 # Face the camera for every actual speaking interval; separate profile
 # samples confirm that the entire face, not just the eye, turns.
 for cue in test_cues:
  assert audience_gaze(cue['start']+.5,test_cues,cue['speaker'],1,22)==(0,0)
 for name in ('ruwan','mala'):
  for j,yaw in enumerate((-1,-.75,-.5,-.25,0,.25,.5,.75,1)):
   for mouth in ('mouth_smile','mouth_open','mouth_o'):
    head=directed_head(name,yaw,'eyes_open',mouth)
    svg=f'<svg xmlns="http://www.w3.org/2000/svg" width="300" height="240"><defs>{DEFS}</defs><g transform="translate(150 190)">{head}</g></svg>'
    data=cairosvg.svg2png(bytestring=svg.encode())
    assert Image.open(io.BytesIO(data)).size==(300,240)
    (OUT/f'face_{name}_{j}_{mouth}.png').write_bytes(data)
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
 print('606 gait samples, 361 geometry checks, 20 poses, 361 cue-bearing frames, 7 raster regressions, banana contact, slide and four-paw stance checks passed')
def render(voiced):
 OUT.mkdir(exist_ok=True)
 if voiced:
  from original_voice import build_voice
  duration,cues=build_voice(DIALOGUE,OUT)
 else:duration,cues=15,[]
 def timing(t):
  if not cues:return t
  points=[(0,0),(cues[0]['end'],2.8),(cues[1]['end'],6),(cues[2]['end'],9),(cues[3]['start'],LAND_TIME),(cues[3]['end'],11.45),(duration,15)]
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
