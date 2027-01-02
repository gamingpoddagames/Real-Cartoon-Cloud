"""Gami-only adapter for the existing layered village scenery."""
import os
from pathlib import Path
from functools import lru_cache

@lru_cache(maxsize=12)
def artwork(env):
    import cairo
    root=os.environ.get('GAMI_ARTWORK_DIR')
    if not root:return None
    name={'poor':'mud_house','road_front':'road_side'}.get(env,env)
    p=Path(root)/(env+'.png')
    if not p.is_file():p=Path(root)/(name+'.png')
    if not p.is_file():return None
    return cairo.ImageSurface.create_from_png(str(p))

def paint(daily,c,sc,t,period,weather):
    env=sc['env'];place=sc.get('gami_location',env);variant=sc.get('_variant',0)
    image=artwork(place)
    if image is not None:
        c.save();c.scale(1280/image.get_width(),720/image.get_height());c.set_source_surface(image,0,0);c.paint();c.restore()
    elif place=='field':
        paddy(c,t)
    elif place in ('mud_house','poor','road_side','road_front','well','market'):
        village(c,place,t)
    elif place in daily.nature.OUTDOOR or place in ('hut_inside','tea_shop','school','forest'):
        import village_vector
        fallback={'tea_shop':'hut_inside','school':'road_side','forest':'road_front'}.get(place,place)
        village_vector.render(c,fallback,variant,period,t,weather)
    else:
        c.set_source_surface(daily.background(env,variant,period));c.paint()
    if env=='field':
        import math
        c.save()
        for j in range(105):
            x=(j*197)%1280
            y=(466,495,516,604,640,657)[j%6]+6*math.sin(j*13)
            phase=t*2.5+j*7
            c.set_source_rgba(.98,1,.86,.23+.22*math.sin(phase))
            c.set_line_width(1.4)
            c.move_to(x+4*math.sin(phase),y);c.rel_line_to(9+6*math.cos(phase),0);c.stroke()
        c.restore()
    if sc.get('gami_location')=='forest':
        import math
        c.save()
        for j in range(52):
            u=(j*.618+t*.145)%1
            y=450+u*245
            x=190+315*(1-u)**3+68*math.sin(j*34)
            if y<500:x=497-(y-450)*2+34*math.sin(j*34)
            c.set_source_rgba(.84,1,.95,.65*math.sin(math.pi*u))
            c.set_line_width(1.5);c.move_to(x,y);c.rel_line_to(13+6*math.sin(j),-2);c.stroke()
        c.restore()
    daily.nature.motion(c,env,t,period,weather)

def bund_y(x):
    return 550+12*__import__('math').sin((x-640)/260)

def paddy(c,t):
    import cairo,math,random
    rng=random.Random(1907)
    def poly(pts,col):
        c.set_source_rgb(*col);c.move_to(*pts[0])
        for q in pts[1:]:c.line_to(*q)
        c.close_path();c.fill()
    def line(pts,col,w):
        c.set_source_rgb(*col);c.set_line_width(w);c.move_to(*pts[0])
        for q in pts[1:]:c.line_to(*q)
        c.stroke()
    def oval(x,y,w,h,col):
        c.save();c.translate(x,y);c.scale(w,h);c.set_source_rgb(*col);c.arc(0,0,1,0,math.tau);c.fill();c.restore()
    g=cairo.LinearGradient(0,0,0,350)
    g.add_color_stop_rgb(0,.40,.68,.83);g.add_color_stop_rgb(1,.91,.92,.76);c.set_source(g);c.paint()
    for j in range(3):
        poly([(0,340)]+[(x,185+j*35+35*math.sin(x/185+j)+15*math.sin(x/83+j)) for x in range(0,1281,16)]+[(1280,340)],(.34+j*.035,.49+j*.045,.40-j*.025))
    for x in range(-20,1320,19):
        h=rng.uniform(15,55);y=rng.uniform(303,330)
        oval(x,y-h*.45,h*.55,h*.65,(.20+rng.random()*.10,.36+rng.random()*.10,.20))
    for x,y,h in [(65,340,128),(190,330,100),(360,326,90),(925,332,115),(1170,345,150)]:
        line([(x,y),(x+7,y-h*.55),(x+20,y-h)],(.43,.33,.22),max(3,h*.045))
        for j in range(10):
            a=j*math.tau/10;dx=math.cos(a)*h*.48;dy=math.sin(a)*h*.17
            poly([(x+20,y-h),(x+20+dx*.55,y-h+dy-12),(x+20+dx,y-h+dy+10),(x+20+dx*.45,y-h+dy+2)],(.20,.39+(j%3)*.035,.18))
    tropical_woodland(c,t)
    for x,y,z in [(270,333,.6),(1030,339,.75)]:
        poly([(x,y),(x+70*z,y),(x+70*z,y-36*z),(x,y-36*z)],(.72,.55,.36))
        poly([(x-9*z,y-35*z),(x+30*z,y-65*z),(x+82*z,y-35*z)],(.47,.29,.19))
        poly([(x+28*z,y),(x+43*z,y),(x+43*z,y-24*z),(x+28*z,y-24*z)],(.24,.19,.13))
    g=cairo.LinearGradient(0,330,0,720);g.add_color_stop_rgb(0,.43,.57,.38);g.add_color_stop_rgb(1,.30,.46,.35);c.set_source(g);c.rectangle(0,330,1280,390);c.fill()
    def ridge(fn,width):
        xs=list(range(0,1281,16))
        poly([(x,fn(x)-width*.5) for x in xs]+[(x,fn(x)+width*.7) for x in reversed(xs)],(.36,.31,.19))
        poly([(x,fn(x)-width*.5) for x in xs]+[(x,fn(x)+width*.22) for x in reversed(xs)],(.64,.54,.32))
        line([(x,fn(x)-width*.46) for x in xs],(.45,.57,.23),max(2,width*.15))
    rows=[(lambda x:355+4*math.sin(x/130),7),(lambda x:390+7*math.sin(x/200),10),(lambda x:440+9*math.sin(x/230),15),(bund_y,32),(lambda x:680+17*math.sin(x/210),40)]
    for i in range(1800):
        x=rng.uniform(0,1280);y=rng.uniform(335,720)
        if any(abs(y-f(x))<w*.72 for f,w in rows):continue
        h=3+(y-330)*.057;dx=math.sin(t*2+x*.07)*h*.16
        if i%4==0:
            line([(x-h*.7,y+2),(x+h*.7,y+2)],(.55,.65,.49),.7)
        for j in (-2,-1,0,1,2):
            col=(.22+rng.random()*.15,.43+rng.random()*.22,.13+rng.random()*.09)
            line([(x,y),(x+j*h*.16+dx*.4,y-h*.55),(x+j*h*.36+dx,y-h*(.75+rng.random()*.25))],col,max(.65,h*.075))
    for f,w in rows:ridge(f,w)
    for x0 in (180,970):
        pts=[(640+(x0-640)*(0.25+(y-330)/390)+15*math.sin(y/70),y) for y in range(335,721,8)]
        line(pts,(.37,.32,.19),12);line(pts,(.60,.52,.31),7)
    for i in range(320):
        x=rng.uniform(0,1280);y=bund_y(x)+rng.uniform(-9,7)
        oval(x,y,rng.uniform(.5,2.4),.65,(.48,.41,.25))

def village(c,env,t):
    """Gami-specific rural courtyard and road, with distant homes and palms."""
    import cairo,math,random
    def poly(pts,col):
        c.set_source_rgb(*col);c.move_to(*pts[0])
        for q in pts[1:]:c.line_to(*q)
        c.close_path();c.fill()
    def oval(x,y,w,h,col):
        c.save();c.translate(x,y);c.scale(w,h);c.set_source_rgb(*col);c.arc(0,0,1,0,math.tau);c.fill();c.restore()
    g=cairo.LinearGradient(0,0,0,720);g.add_color_stop_rgb(0,.48,.73,.85);g.add_color_stop_rgb(.5,.89,.91,.73);g.add_color_stop_rgb(.51,.47,.60,.29);g.add_color_stop_rgb(1,.53,.59,.30);c.set_source(g);c.paint()
    rng=random.Random(15)
    tropical_woodland(c,t)
    def line(pts,col,w=1):
        c.set_source_rgb(*col);c.set_line_width(w);c.move_to(*pts[0])
        for q in pts[1:]:c.line_to(*q)
        c.stroke()
    for x in range(-30,1350,35):
        oval(x,340,rng.randrange(25,70),rng.randrange(45,105),(.25,.43,.24))
    for x,y,h in [(80,450,260),(350,380,190),(780,420,240),(1170,470,300)]:
        poly([(x-7,y),(x+9,y),(x+24,y-h),(x+15,y-h)],(.44,.32,.19))
        for j in range(9):
            a=j*math.tau/9;dx=math.cos(a)*95;dy=math.sin(a)*36
            poly([(x+20,y-h),(x+20+dx*.55,y-h+dy-20),(x+20+dx,y-h+dy+14),(x+20+dx*.55,y-h+dy+4)],(.20,.40,.19))
    def house(x,y,z):
        def p(q):return (x+q[0]*z,y+q[1]*z)
        def shape(pts,col):poly([p(q) for q in pts],col)
        shape([(0,0),(220,0),(220,-112),(0,-112)],(.73,.49,.28))
        shape([(220,0),(275,-30),(275,-135),(220,-112)],(.53,.35,.20))
        shape([(-25,-105),(95,-185),(246,-108)],(.42,.28,.15))
        shape([(95,-185),(167,-203),(300,-135),(246,-108)],(.55,.37,.19))
        for j in range(12):
            a=p((-10+j*21,-109));b=p((95+(j-6)*4,-181))
            c.set_source_rgb(.66,.46,.24);c.set_line_width(z*1.8);c.move_to(*a);c.line_to(*b);c.stroke()
        shape([(82,0),(126,0),(126,-77),(82,-77)],(.24,.18,.12))
        shape([(20,-45),(60,-45),(60,-80),(20,-80)],(.31,.23,.15))
    if env in ('road_side','road_front'):
        house(850,415,.65);house(40,440,.75);house(420,350,.32)
    elif env=='market':
        house(70,420,.7);house(1030,430,.7)
    elif env=='well':
        house(70,415,.65);house(1000,400,.48)
    else:
        house(840,420,.65);house(80,490,1.15 if env=='mud_house' else .88)
    # Irregular garden borders, shade and footpaths.
    for x in range(0,1280,9):
        y=475+25*math.sin(x/130)
        if 350<x<900:continue
        h=rng.uniform(5,20)
        for d in (-1,0,1):
            line([(x,y),(x+d*h*.4,y-h)],(.28,.43,.16),1.5)

    poly([(900,420),(940,420),(1050,520),(1280,580),(1280,720),(0,720),(0,590),(760,520)],(.68,.51,.32))
    for j in range(250):
        x=rng.randrange(1280);y=rng.randrange(480,720)
        oval(x,y,rng.uniform(1,4),1,(.58,.45,.29))
    # Side gardens remain outside the central acting lane.
    for side in (0,1):
        for k in range(110):
            x=rng.uniform(0,105) if side==0 else rng.uniform(1170,1280)
            y=rng.uniform(490,720);h=rng.uniform(5,22)
            for d in (-1,0,1):
                line([(x,y),(x+d*h*.45,y-h)],(.26,.40,.15),1.4)
            if k%9==0:oval(x,y-h,2.5,2,(.86,.70,.28))
    if env in ('mud_house','poor'):
        # Raised veranda, timber posts, clay pots and woven fence.
        poly([(75,485),(340,485),(365,504),(60,504)],(.55,.40,.25))
        for x in (85,330):
            line([(x,490),(x,365)],(.32,.23,.14),7)
        for x,y in [(110,510),(310,511),(350,518)]:
            oval(x,y,15,5,(.42,.30,.19));oval(x,y-12,13,17,(.63,.32,.18));oval(x,y-27,8,3,(.31,.20,.13))
        for x in range(950,1260,22):
            line([(x,480),(x+3,435)],(.43,.32,.18),4)
        for y in (448,463):line([(950,y),(1250,y+4)],(.51,.39,.23),3)
    if env=='well':
        oval(850,520,64,20,(.32,.31,.26));poly([(786,520),(914,520),(914,565),(786,565)],(.48,.46,.39));oval(850,520,64,18,(.23,.28,.25))
        for y in (535,549,561):
            line([(790,y),(910,y)],(.32,.31,.26),1.5)
        for x in (800,830,860,890):
            line([(x,535),(x,548)],(.32,.31,.26),1)
        line([(795,520),(795,405),(905,405),(905,520)],(.37,.27,.17),7)
        oval(850,405,11,11,(.44,.35,.22))
        line([(850,405),(850,526)],(.57,.45,.28),2)
    if env=='market':
        for x in (380,700):
            poly([(x,460),(x+8,460),(x+8,565),(x,565)],(.35,.24,.14))
            poly([(x-45,460),(x+180,460),(x+145,410),(x-15,410)],(.59,.36,.18))
            poly([(x,525),(x+145,525),(x+145,540),(x,540)],(.44,.29,.16))
            line([(x+140,460),(x+140,565)],(.35,.24,.14),6)
            for k in range(4):
                xx=x+15+k*34;oval(xx,523,15,5,(.53,.37,.19))
                for n in range(7):oval(xx+rng.uniform(-10,10),518-rng.uniform(0,8),4,4,[(.55,.65,.20),(.78,.36,.15),(.86,.70,.24)][k%3])

def tropical_woodland(c,t):
    """Layered procedural wet-zone vegetation; every leaf is vector geometry."""
    import math,random,cairo
    rng=random.Random(817)
    def color(rgb):c.set_source_rgb(*rgb)
    def shape(pts,col):
        color(col);c.move_to(*pts[0])
        for p in pts[1:]:c.line_to(*p)
        c.close_path();c.fill()
    def stroke(pts,col,w):
        color(col);c.set_line_width(w);c.move_to(*pts[0])
        for p in pts[1:]:c.line_to(*p)
        c.stroke()
    def ellipse(x,y,rx,ry,col):
        c.save();c.translate(x,y);c.scale(rx,ry);color(col);c.arc(0,0,1,0,math.tau);c.fill();c.restore()
    # Forest texture follows the actual hill silhouettes rather than a flat horizon.
    for layer in range(3):
        for i in range(240):
            x=rng.uniform(0,1280)
            top=185+layer*35+35*math.sin(x/185+layer)+15*math.sin(x/83+layer)
            y=rng.uniform(top+5,max(top+5,min(329,top+55)))
            h=rng.uniform(3,10)*(1+layer*.25)
            col=(.25+layer*.025+rng.random()*.045,.40+layer*.025+rng.random()*.07,.29-layer*.035)
            ellipse(x,y,h*.85,h,col)
    def broadleaf(x,y,h):
        stroke([(x,y),(x-3,y-h*.4),(x+2,y-h*.8)],(.36,.28,.18),h*.065)
        for j in range(6):
            a=(j-2.5)*.48;bx=x+math.sin(a)*h*.43;by=y-h*.70-abs(math.cos(a))*h*.17
            stroke([(x,y-h*.42),(bx,by)],(.35,.29,.19),h*.027)
            for k in range(7):
                xx=bx+rng.uniform(-h*.19,h*.19);yy=by+rng.uniform(-h*.15,h*.10)
                ellipse(xx,yy,h*.19,h*.13,(.15+rng.random()*.09,.33+rng.random()*.13,.13+rng.random()*.05))
                ellipse(xx-h*.04,yy-h*.04,h*.12,h*.075,(.25+rng.random()*.08,.43+rng.random()*.10,.17))
    def palm(x,y,h):
        bend=h*.12;cx=x+bend;cy=y-h
        shape([(x-h*.035,y),(x+h*.04,y),(cx+h*.018,cy),(cx-h*.02,cy)],(.43,.34,.23))
        for j in range(1,15):
            u=j/15;xx=x+bend*u;yy=y-h*u
            stroke([(xx-h*.025,yy),(xx+h*.025,yy-1)],(.32,.27,.18),max(.5,h*.009))
        for j in range(9):
            a=j*math.tau/9;dx=math.cos(a)*h*.46;dy=math.sin(a)*h*.15
            sway=math.sin(t*1.3+x*.02+j)*h*.018
            pts=[(cx+dx*u,cy+dy*u-h*.12*math.sin(math.pi*u)+sway*u) for u in [k/16 for k in range(17)]]
            stroke(pts,(.35,.46,.18),max(.6,h*.012))
            for k in range(2,16):
                u=k/16;px,py=pts[k];length=h*.13*math.sin(math.pi*u)**.6
                for sign in (-1,1):
                    tip=(px+dx*.10+sign*length*.35,py+length*(.75 if sign>0 else -.32))
                    shape([(px,py),(px+dx*.045,py+sign*length*.15),tip],(.17+.045*(j%3),.36+.045*(k%3),.12))
        for j in range(4):ellipse(cx-4+j*3,cy+5+j%2*3,h*.024,h*.032,(.42,.38,.18))
    def banana(x,y,h):
        stroke([(x,y),(x+2,y-h*.72)],(.43,.54,.23),h*.07)
        for j in range(7):
            a=(j-3)*.53;dx=math.sin(a)*h*.70;dy=-math.cos(a)*h*.64
            root=(x+2,y-h*.68);tip=(root[0]+dx,root[1]+dy+h*.13)
            mid=(root[0]+dx*.52,root[1]+dy*.65-h*.06)
            w=h*.11
            color((.22+.025*(j%3),.46+.035*(j%3),.13))
            c.move_to(*root);c.curve_to(mid[0]-w,mid[1]-w,tip[0]-w*.4,tip[1]-w,*tip)
            c.curve_to(tip[0]+w*.4,tip[1]+w,mid[0]+w,mid[1]+w,*root);c.fill()
            stroke([root,mid,tip],(.49,.62,.24),max(.5,h*.012))
            for k in range(2,7):
                u=k/7;px=root[0]+(tip[0]-root[0])*u;py=root[1]+(tip[1]-root[1])*u
                stroke([(px,py),(px+w*.55,py+w*.35)],(.30,.49,.17),.6)
    # Small distant crowns, then taller mixed trees and banana clumps.
    for x in range(12,1280,34):
        broadleaf(x+rng.uniform(-8,8),330+rng.uniform(-6,5),rng.uniform(22,47))
    for x,y,h in [(45,344,116),(155,337,91),(420,332,77),(805,334,90),(1110,342,124),(1240,345,110)]:
        palm(x,y,h)
    for x,y,h in [(95,345,65),(330,338,54),(500,337,49),(735,339,56),(980,343,64),(1190,346,71)]:
        broadleaf(x,y,h)
    for x in (20,220,390,680,880,1060,1260):
        for j in range(3):banana(x+j*12,346+j*2,rng.uniform(27,47))
