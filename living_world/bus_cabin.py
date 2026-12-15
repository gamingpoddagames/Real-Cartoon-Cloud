"""Bus cabin: physical seat anchors, dedicated seated rig, attached steering wheel.
A seat is furniture, not a ground-sitting animation.
"""
import math
import film as F
import cattle_episode as C
from art import path,ell,box,g
INK='#2d3435'
SEATS=(112,310,508,706)
SEAT_Y=482
FLOOR_Y=585
DRIVER_X=1066
DRIVER_Y=475
WHEEL_X=1141
WHEEL_Y=401
def seat(x,y=SEAT_Y,driver=False):
 # Separate backrest, padded cushion, support and floor anchor.
 s=path(f'M{x-47} {y-154} Q{x-63} {y-154} {x-61} {y-132} L{x-48} {y-5} L{x-22} {y-5} L{x-30} {y-136} Q{x-31} {y-154} {x-47} {y-154}Z','#477a7b',INK,3)
 s+=box(x-47,y,120,22,'#528a86',8,INK,3)
 s+=path(f'M{x-32} {y+22} V{y+100} M{x+54} {y+22} V{y+100}','none','#485b5d',7)
 s+=path(f'M{x-41} {y+101} H{x-23} M{x+45} {y+101} H{x+63}','none',INK,4)
 s+=path(f'M{x-40} {y+6} H{x+63}','none','#91b6a7',2)
 return s
def interior(t):
 # Side cutaway: all rear-side seats face the front, leaving the near aisle
 # open. Window scenery is clipped to the actual glass, not the cabin walls.
 s=box(0,0,1280,720,'#d5c9ad')
 s+=path('M0 0 H1280 V120 Q640 62 0 120Z','#f1e6cc',INK,3)
 s+=path('M0 355 H1280 V515 H0Z','#d6c9ad','none')
 s+=path('M0 515 H1280 V720 H0Z','#8d8270','none')
 s+=path('M0 585 H1280 V720 H0Z','#a29a88','none')
 s+=path('M0 585 H1280 M0 700 H1280','none','#6e716d',3)
 for i in range(5):
  x=18+i*200;cid=f'buswin{i}'
  s+=box(x,118,183,229,'#455c61',9,INK,3)
  s+=f'<clipPath id="{cid}"><rect x="{x+7}" y="125" width="169" height="215" rx="5"/></clipPath>'
  outside=box(x+7,125,169,215,'#a5d8e5')
  for j in range(3):
   xx=x-80+j*110-(t*36%110)
   outside+=path(f'M{xx-10} 340 Q{xx+45} 241 {xx+110} 340Z','#90ae86','none')
   outside+=path(f'M{xx+27} 340 V268','none','#87664a',6)+ell(xx+27,258,27,38,'#56834d')
  s+=f'<g clip-path="url(#{cid})">{outside}</g>'
  s+=path(f'M{x+91} 126 V340 M{x+15} 136 L{x+55} 195','none','#e0ece6',3)
  s+=box(x-4,349,192,7,'#766e5e',2)
 s+=path('M0 92 H1015','none','#707a75',7)
 for x in (75,270,465,660,855):
  s+=path(f'M{x} 95 V118','none','#677774',3)+box(x-9,116,18,21,'none',6,'#677774',3)
 s+=box(1030,124,230,217,'#92c4d5',12,INK,4)+path('M1042 319 Q1132 277 1250 311 V337 H1042Z','#7da476','none')
 s+=path('M1030 349 H1280 V467 H1195 L1175 422 H1110 L1094 386 H1030Z','#827b68',INK,4)
 s+=box(1198,365,66,31,'#424d4b',4,INK,2)+ell(1215,380,7,7,'#d0c9a8')+ell(1242,380,7,7,'#d0c9a8')
 s+=path('M1002 100 V584','none','#7b827a',9)+path('M1000 100 V584','none','#d9dfd5',3)
 for x in SEATS:s+=seat(x)
 s+=seat(DRIVER_X,DRIVER_Y,True)
 return s
def geometry():
 # Local pelvis origin. Thighs project towards front, shins hang down.
 # Anatomical left/right stay separate; both soles reach the same floor.
 return [((-10,0),(41,14),(44,83)),((12,0),(62,20),(64,83))]
def seated(role,x,y,t,scale=.99,mouth=0,gaze=0,driver=False,expression='neutral'):
 # Body scale is identical to a standing adult, only joint angles change.
 main=role in ('ruwan','mala')
 skin='#bf8e64'
 trousers='#414450' if main else '#59564c'
 s=''
 for i,(h,k,a) in enumerate(geometry()):
  c='#64616a' if i==0 else trousers
  s+=path(f'M{h[0]} {h[1]} Q{(h[0]+k[0])/2} {h[1]+4} {k[0]} {k[1]} L{a[0]} {a[1]}','none',INK,25)
  s+=path(f'M{h[0]} {h[1]} Q{(h[0]+k[0])/2} {h[1]+4} {k[0]} {k[1]} L{a[0]} {a[1]}','none',c,18)
  s+=F.sprite('shoe',a[0],a[1],0,.70)
 neck=-88
 if main:
  s+=F.torso(role,neck,.35)
  face=F.eye_expression(role,t,'stand',mouth)
  lip='mouth_open' if mouth>.25 else 'mouth_smile'
  s+=g(F.directed_head(role,gaze,face,lip),f'translate(0 {neck}) scale(.88)')
 else:
  col=C.CLOTH.get(role,'#c0b5a0')
  s+=g(path('M-20 -7 L24 -5 L43 15 L46 34 L28 38 L24 31 L29 84 Q0 91 -28 85 L-24 31 L-36 39 L-44 26 L-34 8Z',col,INK,3)+path('M-12 -5 L0 12 L13 -5 M0 12 V84','none','#7d715b',2),f'translate(0 {neck})')
  if driver:
   # True profile: a single eye, forward nose contour, rear ear.
   hd=path('M-39 -62 Q-45 -116 -13 -129 Q25 -142 39 -105 L42 -81 L56 -68 L43 -62 L45 -46 Q31 -16 0 -16 Q-31 -21 -39 -62Z',skin,INK,3)
   hd+=path('M-39 -78 Q-49 -129 -12 -136 Q25 -145 39 -105 L25 -112 L12 -102 L-10 -116 L-29 -80Z','#282d2b',INK,3)
   hd+=ell(-26,-64,9,12,skin,INK,2)+ell(29,-79,9,13,'#fff',INK,2)+ell(32,-79,3.5,6,INK)+path('M22 -96 Q30 -101 39 -96 M33 -48 L44 -47','none',INK,2.5)
   s+=g(hd,f'translate(0 {neck}) scale(.92)')
  else:s+=g(C.head(role,gaze,mouth,t,expression),f'translate(0 {neck}) scale(.92)')
 # Passenger hands rest on thighs; driver's two hands meet steering rim.
 for i,side in enumerate((-1,1)):
  a=(side*27,-64)
  if driver:
   target=((WHEEL_X-x)/scale,(WHEEL_Y-y)/scale)
   wrist=(target[0]+(-11 if i==0 else 12)/scale,target[1]+(-13 if i==0 else 12)/scale)
   elbow=((a[0]+wrist[0])*.5,(a[1]+wrist[1])*.5+17)
  else:
   elbow=(side*30,-27)
   wrist=(35+i*22,1)
  arm='#414450' if main else skin
  s+=path(f'M{a[0]} {a[1]} L{elbow[0]} {elbow[1]} L{wrist[0]} {wrist[1]}','none',INK,17)
  s+=path(f'M{a[0]} {a[1]} L{elbow[0]} {elbow[1]} L{wrist[0]} {wrist[1]}','none',arm,12)
  s+=ell(wrist[0],wrist[1],8,7,'#fff9ed' if main else skin,INK,2)
 return g(s,f'translate({x} {y}) scale({scale})')
def steering():
 return path(f'M{WHEEL_X} {WHEEL_Y} L1184 449','none','#343b3b',7)+ell(WHEEL_X,WHEEL_Y,24,22,'none','#343b3b',6)+path(f'M{WHEEL_X-20} {WHEEL_Y} H{WHEEL_X+20}','none','#343b3b',3)
def driver(t):
 # Wheel behind fingers, column connected to dashboard, feet on pedals.
 return steering()+seated('driver',DRIVER_X,DRIVER_Y,t,.99,driver=True)
def validate():
 for h,k,a in geometry():
  assert abs(a[1]+16-99)<.001 and k[1]>h[1] and a[1]>k[1]
 assert abs(SEAT_Y+99*.99-FLOOR_Y)<6
 assert all(b-a>=190 for a,b in zip(SEATS,SEATS[1:]))
 assert abs(DRIVER_Y+99*.99-FLOOR_Y)<14
