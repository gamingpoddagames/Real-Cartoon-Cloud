"""Rural ambient animal artwork using shared Cairo drawing primitives."""
import math
from andare_adult import sh,el,ln,INK
def draw(c,kind,x,y,z,t,face=1,speed=0):
    c.save();c.translate(x,y);c.scale(z*face,z)
    el(c,0,1,42,5,'#82704d')
    if kind in ('chicken','rooster'):
        a=math.sin(t*2.4);dip=12*max(0,a)**5
        for i,xx in enumerate((-8,8)):
            q=t*math.tau*2+i*math.pi;step= min(1,speed/20)*8*math.cos(q);lift=min(1,speed/20)*5*max(0,math.sin(q))
            ln(c,[(xx,-19),(xx+step*.5,-9),(xx+step,-lift),(xx+step+8,-lift)],'#a87532',2)
        sh(c,[('M',-15,-35),('Q',-43,-68,-40,-28),('Q',-30,-12,-12,-20),('Z',)],'#79503a',INK,1)
        el(c,0,-28,24,19,'#315b60' if kind=='rooster' else '#bc8650',INK,1)
        sh(c,[('M',-19,-34),('Q',-5,-43,12,-31),('Q',1,-15,-17,-22),('Z',)],'#ad6333' if kind=='rooster' else '#d5a36c',INK,.8)
        for k in range(3):sh(c,[('M',-15,-30+k*4),('Q',-4,-24+k*4,5,-30+k*4)],None,'#805b3d',.7)
        if kind=='rooster':
            for k in range(3):sh(c,[('M',-16,-34),('C',-50,-85-k*6,-69,-53-k*6,-48,-28),('Q',-49,-59,-17,-25),('Z',)],['#244b53','#386b6c','#517e77'][k],INK,.8)
        sh(c,[('M',9,-37),('Q',13,-58+dip,24,-53+dip),('L',30,-39+dip),('L',16,-23),('Z',)],'#d7ad68',INK,1)
        el(c,25,-49+dip,10,10,'#d7ad68',INK,1)
        sh(c,[('M',33,-50+dip),('L',46,-45+dip),('L',33,-42+dip),('Z',)],'#dca83e',INK,1)
        el(c,24,-59+dip,7,4,'#b84032');el(c,29,-51+dip,2,2,INK)
    else:
        coat={'cow':'#f4e9d5','goat':'#d9b88e','dog':'#aa7948','cat':'#d69a58'}[kind]
        large=kind in ('cow','goat');h=48 if large else 27
        for i,xx in enumerate((-28,25,-18,35)):
            q=t*math.tau*1.5+(i%2)*math.pi+(i//2)*math.pi
            strength=min(1,speed/30);step=12*strength*math.cos(q);lift=8*strength*max(0,math.sin(q))
            sh(c,[('M',xx-5,-h),('Q',xx+step*.4-8,-h*.4,xx+step-4,-lift),('L',xx+step+5,-lift),('Q',xx+step*.4+7,-h*.4,xx+7,-h),('Z',)],coat,INK,1)
        sh(c,[('M',-42,-h-9),('Q',-50,-h-34,-14,-h-32),('Q',18,-h-38,40,-h-20),('Q',49,-h,22,-h+5),('Q',-24,-h+12,-42,-h-9),('Z',)],coat,INK,1.2)
        sway=8*math.sin(t*2)
        sh(c,[('M',-40,-h-20),('C',-62,-h-30,-57+sway,-h+2,-65+sway,-h+8)],None,coat,5)
        dip=8*max(0,math.sin(t*1.1)) if large else 0
        sh(c,[('M',24,-h-20),('Q',28,-h-47+dip,46,-h-43+dip),('Q',61,-h-38+dip,63,-h-20+dip),('Q',48,-h-10+dip,36,-h-8),('Z',)],coat,INK,1.2)
        if kind=='cow':
            el(c,51,-h-20+dip,15,9,'#b08e79',INK,1)
            for xx in (-25,8):
                sh(c,[('M',xx-13,-h-27),('Q',xx+3,-h-35,xx+13,-h-22),('Q',xx+5,-h-13,xx+12,-h-5),('Q',xx-8,-h+1,xx-13,-h-27),('Z',)],'#51463c',None)
            el(c,-15,-h+5,13,7,'#d89e8e',INK,1)
            for xx in (-23,-8):el(c,xx,-h+11,3,6,'#d89e8e',INK,.7)
            el(c,47,-h-34+dip,8,10,'#51463c')
            el(c,46,-h-33+dip,4.5,5.5,'#fff8e9')
            el(c,48,-h-33+dip,2.5,3.5,INK)
            for xx in (45,57):el(c,xx,-h-20+dip,2,2,'#80574d')
        if kind=='goat':
            sh(c,[('M',42,-h-12+dip),('Q',43,-h+5,35,-h+10),('Q',51,-h+5,53,-h-12+dip),('Z',)],'#f1dfbd',INK,.8)
        if large:
            for xx in (36,48):sh(c,[('M',xx,-h-40+dip),('Q',xx-10,-h-58+dip,xx-4,-h-64+dip),('L',xx+5,-h-43+dip),('Z',)],'#8a7863',INK,1)
        elif kind=='dog':
            sh(c,[('M',34,-h-40),('C',18,-h-51,20,-h-14,32,-h-13),('Q',43,-h-21,40,-h-40),('Z',)],'#91613a',INK,1)
            el(c,57,-h-23,12,8,'#e5bd83',INK,.8)
            sh(c,[('M',49,-h-17),('Q',57,-h-10,64,-h-18)],None,'#593d2d',1)
        else:
            for xx in (34,49):
                sh(c,[('M',xx-7,-h-36),('L',xx-5,-h-55),('L',xx+8,-h-40),('Z',)],coat,INK,1)
            for xx in (-24,-5,14):sh(c,[('M',xx,-h-29),('Q',xx+7,-h-18,xx+3,-h-10)],None,'#ad6b39',3)
            for k in range(3):ln(c,[(56,-h-23+k*3),(76,-h-28+k*6)],'#65503c',.7)
        el(c,49,-h-34+dip,2.6,2.8,INK)
        el(c,62,-h-23+dip,3,2,INK)
    c.restore()
def ambient(c,env,t):
    if env not in ('mud_house','poor','road_side','road_front','market','well'):return
    animals=[('chicken',90,580,.55),('rooster',155,590,.62),('dog',1110,590,.65),('cat',1030,560,.48)]
    if env in ('mud_house','road_side','road_front','poor','well'):animals.extend([('cow',950,575,1.35),('goat',790,580,1.02)])
    for i,(kind,x,y,z) in enumerate(sorted(animals,key=lambda a:a[2])):
        # Each animal alternates a short walk and idle, inside its own yard lane.
        u=(t+i*2.1)%16
        travel=min(1,max(0,(u-3)/4))-min(1,max(0,(u-11)/4))
        face=1 if u<11 else -1
        speed=10 if 3<u<7 or 11<u<15 else 0
        draw(c,kind,x+40*travel,y,z,t,face,speed)

