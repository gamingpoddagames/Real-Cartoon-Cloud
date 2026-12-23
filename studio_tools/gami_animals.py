"""Rural ambient animal artwork using shared Cairo drawing primitives."""
import math
from andare_adult import sh,el,ln,INK
def draw(c,kind,x,y,z,t):
    c.save();c.translate(x,y);c.scale(z,z)
    el(c,0,1,42,5,'#82704d')
    if kind=='chicken':
        a=math.sin(t*2.4);dip=12*max(0,a)**5
        for xx in (-8,8):ln(c,[(xx,-19),(xx,0),(xx+8,0)],'#a87532',2)
        sh(c,[('M',-15,-35),('Q',-43,-68,-40,-28),('Q',-30,-12,-12,-20),('Z',)],'#79503a',INK,1)
        el(c,0,-28,24,19,'#bc8650',INK,1)
        sh(c,[('M',9,-37),('Q',13,-58+dip,24,-53+dip),('L',30,-39+dip),('L',16,-23),('Z',)],'#d7ad68',INK,1)
        el(c,25,-49+dip,10,10,'#d7ad68',INK,1)
        sh(c,[('M',33,-50+dip),('L',46,-45+dip),('L',33,-42+dip),('Z',)],'#dca83e',INK,1)
        el(c,24,-59+dip,7,4,'#b84032');el(c,29,-51+dip,2,2,INK)
    else:
        coat={'cow':'#d6c4a5','goat':'#b3a28b','dog':'#aa7948','cat':'#938376'}[kind]
        large=kind in ('cow','goat');h=48 if large else 27
        for xx in (-28,25,-18,35):
            sh(c,[('M',xx-5,-h),('Q',xx-8,-h*.4,xx-4,0),('L',xx+5,0),('L',xx+7,-h),('Z',)],coat,INK,1)
        sh(c,[('M',-42,-h-9),('Q',-50,-h-34,-14,-h-32),('Q',18,-h-38,40,-h-20),('Q',49,-h,22,-h+5),('Q',-24,-h+12,-42,-h-9),('Z',)],coat,INK,1.2)
        sway=8*math.sin(t*2)
        sh(c,[('M',-40,-h-20),('C',-62,-h-30,-57+sway,-h+2,-65+sway,-h+8)],None,coat,5)
        dip=8*max(0,math.sin(t*1.1)) if large else 0
        sh(c,[('M',24,-h-20),('Q',28,-h-47+dip,46,-h-43+dip),('Q',61,-h-38+dip,63,-h-20+dip),('Q',48,-h-10+dip,36,-h-8),('Z',)],coat,INK,1.2)
        if kind=='cow':
            el(c,51,-h-20+dip,15,9,'#b08e79',INK,1)
            for xx in (-20,12):el(c,xx,-h-14,12,10,'#796657')
        if large:
            for xx in (36,48):sh(c,[('M',xx,-h-40+dip),('Q',xx-10,-h-58+dip,xx-4,-h-64+dip),('L',xx+5,-h-43+dip),('Z',)],'#8a7863',INK,1)
        else:
            sh(c,[('M',34,-h-36),('L',32,-h-55),('L',45,-h-42),('Z',)],coat,INK,1)
        el(c,49,-h-34+dip,2.6,2.8,INK)
        el(c,62,-h-23+dip,3,2,INK)
    c.restore()
def ambient(c,env,t):
    if env not in ('mud_house','poor','road_side','road_front','market','well'):return
    animals=[('chicken',90,580,.55),('chicken',125,590,.48),('dog',1110,590,.65),('cat',1030,560,.48)]
    if env in ('road_side','poor','well'):animals.extend([('cow',950,525,.72),('goat',850,540,.62)])
    for kind,x,y,z in sorted(animals,key=lambda a:a[2]):draw(c,kind,x,y,z,t)
