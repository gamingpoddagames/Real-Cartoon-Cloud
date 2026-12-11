"""Adult-proportion production cast, V2 shaded contour design adapted to authored IK.
No frame sprites; all body parts are drawn on the live scene joints.
"""
import math,cairo
from motion import ik
from copy import deepcopy
from andare_adult import path,sh,el,ln,limb,hand,mix,rgb
from cast_vector_v3 import CAST
VERSION='live_human_v3_pose_adapter'
INK='#604334'
def tone(col,f):
 return '#'+''.join(f'{max(0,min(255,round(v*255*f))):02x}' for v in rgb(col))
def shaded(c,cmd,col,x0,y0,x1,y1,edge=INK,w=.85):
 path(c,cmd);g=cairo.LinearGradient(x0,y0,x1,y1)
 for u,f in ((0,1.18),(.42,1.03),(1,.70)):g.add_color_stop_rgb(u,*rgb(tone(col,f)))
 c.set_source(g);c.fill_preserve()
 if edge:c.set_source_rgb(*rgb(edge));c.set_line_width(w);c.stroke()
 else:c.new_path()
def face(c,p,role,S,H,age,female,royal):
 v=p.get('head_view',p['view']);side=v in ('left','right');back=v=='back'
 c.save();c.translate(*p['head']);c.rotate(max(-.24,min(.24,p.get('tilt',0)+p.get('head_angle',0))))
 # V2 adult angular jaw, narrow eyes, shaded skin; smaller head than legacy cast.
 f=.54 if age!='child' else .78
 c.scale((-1 if v=='left' else 1)*f,f)
 D=tone(S,.72); app=p.get('appearance',{})
 if female:
  el(c,-23 if side else 0 if back else -24,17,12,13,H,INK)
  if age!='elder':
   for i in range(4):el(c,-24+i*.5,22+i*8,8-i*.6,9,H,INK,.6)
 if back:
  for x in (-24,24):el(c,x,1,5,8,S,INK)
  shaded(c,[('M',-24,-19),('C',-30,-44,30,-44,24,-19),('L',23,17),('Q',0,35,-23,17),('Z',)],H,-25,-35,24,26)
  sh(c,[('M',-11,24),('Q',0,30,11,24),('L',9,37),('L',-9,37),('Z',)],S,INK)
 else:
  for x in ([-23] if side else [-25,25]):
   el(c,x,2,6,9,S,INK);ln(c,[(x-2,-2),(x+2,3),(x,6)],D,.9)
  outline=[('M',-23,-23),('C',-18,-40,20,-39,24,-18),('Q',24,-7,33,3),('Q',37,7,26,10),('Q',31,15,26,18),('Q',26,32,9,37),('Q',-12,35,-20,22),('Q',-25,8,-23,-23),('Z',)] if side else [('M',-25,-22),('C',-22,-40,22,-40,25,-22),('Q',29,5,23,21),('Q',15,37,0,40),('Q',-15,37,-23,21),('Q',-29,5,-25,-22),('Z',)]
  shaded(c,outline,S,-22,-29,27,35)
  sh(c,[('M',-24,0),('Q',-22,19,-11,31),('Q',-4,37,2,38),('Q',-18,36,-24,23),('Z',)],D,None)
  exs=[15] if side else [-12,12];m=max(0,min(1,p.get('mouth',0)));happy=p.get('happy',0);blink=p.get('blink',0)
  for x in exs:
   brow=-3 if p.get('surprise',0)>.3 else 0
   sh(c,[('M',x-8,-12+brow),('Q',x,-17+brow,x+8,-12+brow)],None,H,2.4)
   if blink>.65:ln(c,[(x-7,-5),(x,-4),(x+7,-5)],INK,1.2)
   else:
    sh(c,[('M',x-8,-5),('Q',x,-11,x+8,-5),('Q',x,0,x-8,-5),('Z',)],'#F6E6D8',INK,.8)
    gx=x+max(-2,min(2,p.get('gaze',0)*2));el(c,gx,-5,3.2,3.4,'#514032');el(c,gx,-5,1.8,2.1,'#211B19');el(c,gx-1,-6, .8,.8,'#FFFFFF')
   if age=='elder':sh(c,[('M',x-7,1),('Q',x,4,x+7,1)],None,D,.65)
  if not side:
   sh(c,[('M',-2,-4),('Q',-7,8,-5,10),('Q',0,13,6,9)],None,D,1.4)
   ln(c,[(-2,0),(-4,7)],tone(S,1.16),1.3)
  mx=21 if side else 0;my=20
  if m>.05:
   sh(c,[('M',mx-9,my),('Q',mx,my-2,mx+9,my),('Q',mx,my+3+10*m,mx-9,my),('Z',)],'#61312C',INK,.7)
   if m>.2:sh(c,[('M',mx-7,my),('L',mx+7,my),('Q',mx,my+3,mx-7,my),('Z',)],'#F8E7D4',None)
  else:sh(c,[('M',mx-9,my),('Q',mx,my+2+5*happy,mx+9,my)],None,'#75463B',1.4)
  if not female and role in ('king','farmer','andare'):
   sh(c,[('M',mx-11,15),('Q',mx-5,11,mx,14),('Q',mx+5,11,mx+11,15),('Q',mx+6,18,mx,16),('Q',mx-6,18,mx-11,15),('Z',)],H,None)
  if age=='elder':
   for z in (-1,1):ln(c,[(mx+z*10,12),(mx+z*13,19),(mx+z*12,25)],D,.8)
   for j in range(2):sh(c,[('M',-10,-23+j*4),('Q',0,-25+j*4,10,-23+j*4)],None,D,.65)
 # V2 swept hair and distinct age/sex silhouettes.
 if not back:
  shaded(c,[('M',-25,2),('C',-34,-12,-31,-36,-12,-39),('C',3,-47,29,-37,28,-17),('Q',15,-25,5,-25),('Q',-8,-14,-19,-19),('L',-23,3),('Z',)],H,-28,-37,28,-7)
 for i in range(5):
  x=-19+i*8;sh(c,[('M',x,-22),('Q',x-4,-34,x+8,-35)],None,tone(H,1.38),.8)
 if royal:
  shaded(c,[('M',-26,-25),('L',-31,-48),('L',-16,-39),('L',0,-62),('L',16,-39),('L',31,-48),('L',26,-25),('Q',0,-20,-26,-25),('Z',)],'#D7A13D',-28,-50,28,-25)
  for x in (-17,0,17):el(c,x,-35 if x else -43,3,4,'#A62F48','#F7D777')
 elif role=='andare':
  shaded(c,[('M',-26,-25),('Q',-30,-47,0,-49),('Q',30,-47,26,-25),('Q',0,-20,-26,-25),('Z',)],'#B9874A',-25,-45,25,-23)
  sh(c,[('M',-26,-28),('Q',0,-22,26,-28),('L',26,-24),('Q',0,-18,-26,-24),('Z',)],'#E5BB79',None)
 if female and not back:el(c,-23,10,2.3,3.4,'#E5BF66',INK,.5)
 c.restore()
def draw(c,p,role,design=None):
 if design is not None:
  kind,T,L,S,H,A,build,_=design;female=kind in ('woman','elderwoman','girl');age='elder' if kind.startswith('elder') else 'child' if kind in ('child','girl') else 'adult';D=tone(S,.72);royal=False
 else:
  if role=='andare':S,D,H,T,L,A,age,gender,build=('#D29A70','#946044','#392A22','#D6C099','#A88A64','#8B4939','adult','male',1)
  else:S,D,H,T,L,A,age,gender,build=CAST[role]
  female=gender=='female';royal=role=='king'
  if role=='king' and not royal:T,L,A='#EAD4AA','#E8D9BF','#823D39'
  # Principal character identity and costume remain fixed across every shot.
  if role=='villager':T,A,L=p.get('appearance',{}).get('cloth',(T,A,L))
 x,y=p['x'],p['y'];v=p['view'];side=v in ('left','right');back=v=='back';sign=-1 if v=='left' else 1
 far=0 if sign>0 else 1;near=1-far
 # Guard the final render pose, after dialogue/gesture overrides. Work on a
 # local copy so the renderer cannot corrupt planted feet or scene state.
 p=deepcopy(p)
 sx,sy=p['shoulder'];hx,hy=p['head']
 for i,a in enumerate(p['arms']):
  # A shoulder socket must belong to the torso, even when a turn changed view.
  rx,ry=a['root'];dx=rx-sx;dy=ry-sy
  limit=19*build if side else 25*build
  if abs(dx)>limit or abs(dy)>8:
   rx=sx+max(-limit,min(limit,dx));ry=sy+max(-5,min(5,dy))
  ex,ey=a['end']
  # No ordinary gesture may cross the face or enter the crown/head region.
  # Keep explicit object-to-mouth actions possible, but below the eye line.
  head_bottom=hy+(30 if age=='child' else 23)
  action=p.get('hand_poses',{}).get(i,'relaxed')
  if action not in ('eat','grip','hold'):
   ey=max(ey,sy+10,head_bottom+14)
  else:
   ey=max(ey,hy+12)
  # Separate the two visible profile arms rather than overlaying both sockets.
  if side:
   rx=sx+(-sign*9 if i==far else sign*10)*build
   ry=sy+(2 if i==far else 4)
  # Re-solve fixed-length two-bone IK from the corrected socket.
  k,e,_=ik((rx,ry),(ex,ey),38,38,(-sign if side else (-1 if i==0 else 1),.55))
  # The elbow must also stay below the neck for normal dialogue gestures.
  if k[1]<sy-3 and action not in ('eat','grip','hold'):
   k,e,_=ik((rx,ry),(ex,max(ey,sy+35)),38,38,(sign if side else (-1 if i==0 else 1),1))
  a.update(root=(rx,ry),joint=k,end=e)
 # Persist identity in the rendered costume: the king is never a generic villager.

 c.save();c.set_line_join(cairo.LINE_JOIN_ROUND);c.set_line_cap(cairo.LINE_CAP_ROUND)
 c.save();c.translate(x,y+1);c.scale(28,5);c.arc(0,0,1,0,math.tau);c.set_source_rgba(.16,.12,.08,.18);c.fill();c.restore()
 for i in (far,near):
  a=p['legs'][i];col=D if side and i==far else S
  limb(c,a['root'],a['joint'],a['end'],(10*build,7.5*build,5.5*build),col)
  c.save();c.translate(*a['foot']);c.scale(sign if side else 1,1)
  sh(c,[('M',-8,-10),('Q',-12,-4,-8,1),('Q',5,4,15 if side else 9,0),('Q',18 if side else 11,-5,6,-7),('L',3,-12),('Z',)],col,INK)
  sh(c,[('M',-9,0),('Q',3,5,15 if side else 9,1)],None,'#74533C',2);c.restore()
 def arm(i,only=False):
  a=p['arms'][i];r,k,e=a['root'],a['joint'],a['end'];col=D if side and i==far else S
  if not only:
   limb(c,r,k,e,(10*build,7.6*build,5.5*build),col)
   limb(c,r,mix(r,k,.30),mix(r,k,.58),(11*build,11*build,10*build),T)
  hand(c,e,k,1 if i==0 else -1,p.get('hand_poses',{}).get(i,'relaxed'),col,profile=side,scale=.78 if age=='child' else .93 if female else 1)
 if side:arm(far)
 a=p['shoulder'];b=p['neck'];h=p['hip'];sh(c,[('M',a[0]-8,a[1]+5),('L',b[0]-7,b[1]-10),('L',b[0]+7,b[1]-10),('L',a[0]+8,a[1]+5),('Z',)],S,INK)
 c.save();c.translate(*a);c.rotate(p.get('lean',0));c.scale(sign if side else 1,1)
 w=(22 if side else 30)*build;waist=(h[1]-a[1]);hem=waist+(51 if female else 40 if age!='child' else 27)
 skirt=[('M',-w*.78,waist-5),('Q',-w-2,waist+17,-w-3,hem),('Q',0,hem+5,w+3,hem),('Q',w+2,waist+17,w*.78,waist-5),('Z',)]
 shaded(c,skirt,L,-w,waist,w,hem)
 for j in (-2,-1,1,2):sh(c,[('M',j*w*.16,waist+4),('Q',j*w*.28,waist+20,j*w*.37,hem-4)],None,tone(L,.72),.85)
 sh(c,[('M',-w-2,hem-5),('Q',0,hem,w+2,hem-5)],None,A,2.5)
 torso=[('M',-w,-5),('Q',0,-16,w,-5),('Q',w+4,15,w*.84,waist*.55),('Q',w*.72,waist*.83,w*.8,waist+4),('Q',0,waist+10,-w*.8,waist+4),('Q',-w*.7,waist*.75,-w*.9,waist*.42),('Q',-w-4,8,-w,-5),('Z',)]
 shaded(c,torso,T,-w,-10,w,waist)
 if not back:
  if female or royal or role=='andare':
   sh(c,[('M',-w+5,-6),('L',-w+13,-8),('Q',0,waist*.42,w*.72,waist-3),('L',w*.6,waist+4),('Q',-2,waist*.55,-w+5,-6),('Z',)],A,INK,.7)
  else:
   sh(c,[('M',-11,-8),('L',0,10),('L',11,-8)],None,A,1.8);ln(c,[(0,11),(0,waist-3)],tone(T,.68),.8)
 sh(c,[('M',-w*.78,waist-3),('Q',0,waist+2,w*.78,waist-3)],None,A,3)
 c.restore();arm(near)
 # Front and back need both complete limbs in front of their shoulder seams.
 if not side:arm(far)
 face(c,p,role,S,H,age,female,royal);c.restore()
