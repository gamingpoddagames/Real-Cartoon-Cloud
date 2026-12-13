"""Story-specific 2D stage direction for Andare's shadow tax. Preserve approved cast."""
import math,random
import daily_comedy as daily
import andare_direction as ad
import cue_direction as direction
import village_vector
from stage import reach
from motion import ease
from animate import shape,ell,line
HUMAN={
 0:{'andare':((330,625),[(0,(530,625)),(8,(130,625))]),'wife':((1040,625),[(0,(850,625))])},
 1:{'andare':((110,625),[(0,(300,625))])},
 2:{'andare':((170,625),[(0,(350,625)),(8,(770,625))]),'farmer':((570,625),[(8,(970,625))]),'villager':((890,625),[(8,(1170,625))])},
 3:{'andare':((470,690),[(0,(470,555)),(7,(470,430))]),'farmer':((780,690),[(0,(780,555)),(7,(780,430))])},
 4:{'andare':((110,625),[(0,(460,625))]),'villager':((110,565),[(0,(230,625))])},
 5:{'andare':((500,625),[]),'villager':((250,625),[])},
 6:{'andare':((120,625),[(0,(350,625)),(8,(130,625))])},
 7:{'andare':((140,625),[(0,(530,625))]),'wife':((850,625),[(9,(1130,625))])}
}
BEATS={
 'shadow-0-2':('belly','මගේ බඩ',.97),
 'shadow-1-4':('sky','හිරු එව්වේත්',.98),
 'shadow-1-6':('sky','හිරුටත්',.65),
 'shadow-2-3':('stop','සෙවණ අරගෙන',.83),
 'shadow-3-6':('belly','මගේ බඩට බත්',.98),
 'shadow-4-7':('stop','සල්ලි ගෙවන්න',.98),
 'shadow-5-4':('stop','අරගෙන දෙන්න බැරි',.98),
 'shadow-5-7':('belly','මගේ බඩේ',.98),
 'shadow-6-3':('stop','අනිත් පැත්තට',.98),
 'shadow-7-4':('head','අයියෝ හාමිනේ',.68),
 'shadow-7-8':('belly','මගේ බත් පිඟාන',.98)
}
current_scene=-1
def tree(c,t,afternoon):
 # Full rooted tree, continuous branches and a cast shadow on the public road.
 x=685;y=595
 c.save();c.translate(x+(155 if afternoon else -155),622);c.scale(275,39)
 c.set_source_rgba(.10,.18,.09,.26);c.arc(0,0,1,0,math.tau);c.fill();c.restore()
 shape(c,[('M',x-72,y),('C',x-30,y-44,x-45,420,x-29,320),('C',x-45,250,x-93,222,x-124,200),('L',x-102,178),('C',x-46,211,x-17,228,x+1,276),('C',x+25,222,x+65,175,x+104,154),('L',x+120,175),('C',x+76,215,x+50,266,x+35,327),('C',x+37,430,x+24,y-42,x+83,y),('Q',x+5,y+9,x-72,y),('Z',)],'#755238','#503b2b',2)
 for j in range(7):
  xx=x-18+j*7
  shape(c,[('M',xx,y-7),('C',xx+12,520,xx-9,399,xx+4,322)],None,'#a07a4d',1.8)
 rng=random.Random(891)
 for j in range(64):
  a=rng.random()*math.tau;d=rng.random();xx=x+math.cos(a)*d*245;yy=185+math.sin(a)*d*104
  rx=rng.uniform(36,70);ry=rng.uniform(22,39)
  ell(c,xx,yy,rx,ry,rng.choice(['#386b3c','#477c40','#538847','#6c9b49']))
  ell(c,xx-rx*.14,yy-ry*.24,rx*.64,ry*.53,rng.choice(['#64984c','#75a653','#88ad59']))
def install(story):
 global current_scene
 direction.HUMAN=HUMAN
 ad.BEATS=BEATS
 for sc in story['scenes']:sc['_shadow_story']=True
 old_land=village_vector.render
 def land(c,kind,variant,period,t,weather):
  old_land(c,kind,variant,period,t,weather)
  if current_scene in (1,2,6) and kind=='road_side':tree(c,t,current_scene==6)
 village_vector.render=land
 old_people=daily.people
 def people(sc,t,cues):
  ps=old_people(sc,t,cues)
  if sc.get('_feature_scene')!=7 or 'andare' not in ps:return ps
  q=next((q for q in cues if q.get('text')=='shadow-7-9' and q['start']<=t<q['end']),None)
  if not q:return ps
  p=ps['andare'];u=t-q['start'];w=ease(u,0,.5);sx,sy=p['shoulder']
  swing=math.sin(u*math.tau*.8)
  reach(p,1,(sx+18+swing*12,sy+46),w);reach(p,0,(sx+5+swing*8,sy+28),w)
  p['hand_poses']={0:'grip',1:'grip'};p['sweep_prop']=swing;p['mouth']=0
  return ps
 daily.people=people
 old_actor=daily.heritage.draw
 def draw(c,p,role):
  old_actor(c,p,role)
  if 'sweep_prop' not in p:return
  x,y=p['hands'][1];swing=p['sweep_prop'];fx=x+35+swing*26;fy=p['y']-2
  line(c,[(x-8,y-17),(fx,fy-9)],'#7c5633',3)
  shape(c,[('M',fx,fy-13),('L',fx-17,fy+2),('Q',fx+1,fy+8,fx+20,fy+2),('Z',)],'#bd9b52','#806131',.8)
  for j in range(6):line(c,[(fx-2,fy-12),(fx-14+j*6,fy+2)],'#806131',.7)
 daily.heritage.draw=draw
def frame(sc,t,cues,genre):
 global current_scene
 current_scene=sc['_feature_scene']
 return ad.frame(sc,t,cues,genre)
