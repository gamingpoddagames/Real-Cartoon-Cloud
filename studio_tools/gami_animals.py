"""Scene-aware placement of the unchanged original animal vector rigs."""
import math

# positions are ground contacts, not sprite centres. Conservative half-width
# and height of the existing artwork, in unscaled stage coordinates.
BOUNDS={'cow':(122,168),'goat':(72,110),'dog':(75,65),'cat':(60,55),'chicken':(38,48),'rooster':(43,57)}
def box(x,y,z,w,h):
    return (x-w*z-8,y-h*z-8,x+w*z+8,y+8)
def overlaps(a,b):
    return a[0]<b[2] and b[0]<a[2] and a[1]<b[3] and b[1]<a[3]
def reserve(sc):
    # Reserve the full route envelope so animals never pop out when a person walks past.
    xs=sc.get('positions',[])
    slots=[box(x,625,1.,65,250) for x in xs]
    for r in sc.get('gami_routes',[]):
        a,b=r['from'],r['to']
        slots.append((min(a[0],b[0])-80,min(a[1],b[1])-260,max(a[0],b[0])+80,max(a[1],b[1])+12))
    for _,(start,events) in sc.get('motion',{}).items():
        points=[start]+[pt for _,pt in events]
        if points and all(isinstance(p,(list,tuple)) and len(p)==2 for p in points):
            xx,yy=zip(*points)
            slots.append((min(xx)-80,min(yy)-260,max(xx)+80,max(yy)+12))
    return slots

# A pond, doorway or dense paddy is not an animal standing area.
# Keep livestock on the verge/yard, away from the central acting lane.
ZONES={
 'mud_house':[('cow',1055,595,.86,-1),('goat',330,585,.84,1),('chicken',105,635,.74,1),('rooster',205,642,.74,-1),('dog',1160,660,.68,-1),('cat',320,660,.65,1)],
 'poor':[('cow',1055,625,.86,-1),('goat',900,574,.84,1),('chicken',100,575,.74,1),('rooster',192,585,.74,-1),('dog',1185,654,.68,-1),('cat',315,575,.65,1)],
 'road_side':[('cow',1090,595,.86,-1),('goat',895,570,.84,1),('chicken',105,635,.74,1),('rooster',205,642,.74,-1),('dog',1160,660,.68,-1),('cat',320,660,.65,1)],
 'road_front':[('cow',1070,620,.86,-1),('goat',230,605,.84,1),('chicken',120,650,.74,1),('dog',1160,675,.68,-1)],
 'field':[('cow',1010,561,.69,-1),('goat',1170,561,.65,1)],
 'market':[('chicken',120,575,.72,1),('dog',1180,610,.68,-1),('cat',1020,575,.65,1)],
 'well':[('goat',240,595,.82,1),('chicken',120,620,.72,1),('dog',1165,650,.68,-1)]}
def layout(sc,occupied):
    out=[]
    for kind,x,y,z,face in ZONES.get(sc['env'],[]):
        b=box(x,y,z,*BOUNDS[kind])
        if kind in ('dog','cat'):
            b=(b[0]-24 if face>0 else b[0],b[1],b[2]+24 if face<0 else b[2],b[3])
        if any(overlaps(b,o) for o in occupied):continue
        occupied.append(b);out.append((kind,x,y,z,face))
    return out
def paint(c,a,t):
    import village_animals as original
    kind,x,y,z,face=a
    kwargs=dict(face=face,scale=z)
    if kind in ('dog','cat'):
        # Short, one-way walk in reserved space; never repeat a drifting loop.
        start=.35;end=1.15;u=max(0,min(1,(t-start)/(end-start)))
        x-=face*24*(1-u)
        kwargs['moving']=start<t<end
    if kind=='cow':return organic_cow(c,x,y,t,face,z)
    elif kind=='goat':kwargs['graze']=.30+.24*math.sin(t*.8)**2
    elif kind=='dog':kwargs['sniff']=.15+.18*math.sin(t*.9)**2
    if kind in ('chicken','rooster'):return feeding_bird(c,x,y,t,face,z,kind=='rooster')
    else:getattr(original,kind)(c,x,y,t,**kwargs)

def organic_cow(c,x,y,t,face,scale):
    """Hand-drawn zebu-inspired silhouette; four independent leg roots.
    Original animal module is not mutated. Gami-only artwork."""
    import cairo
    from village_animals import shadow,stride
    from gami_cast import grad,curve,shade
    from andare_adult import sh,el
    E='#684938';C='#c18b55';D='#8a5b3b';L='#e5b982'
    shadow(c,x,y,83*scale,8*scale)
    c.save();c.translate(x,y);c.scale(face*scale,scale);c.set_line_cap(cairo.LINE_CAP_ROUND);c.set_line_join(cairo.LINE_JOIN_ROUND)
    breath=1.4*math.sin(t*2.0)
    def leg(xx,top,rear,far):
        dx,lift=stride(t,False,.5 if far else 0,9,1.6)
        hoofx=xx+dx+(-7 if rear else 4);hy=-lift
        knee=xx+(-11 if rear else 5);ky=-45 if rear else -49
        q=9 if rear else 7
        cmd=[('M',xx-q,top),('C',xx-q-3,top+15,knee-q,ky-9,knee-q*.7,ky),
             ('Q',knee-3,-27,hoofx-5,hy-8),('Q',hoofx-8,hy-5,hoofx-7,hy-1),
             ('Q',hoofx,hy+2,hoofx+6,hy-1),('Q',hoofx+6,hy-6,hoofx+3,hy-10),
             ('Q',knee+6,-31,knee+6,ky),('C',knee+11,ky-9,xx+q+3,top+20,xx+q,top),('Z',)]
        grad(c,cmd,D if far else C,shade(D,.78),xx-q,top,xx+q,0,E,1)
        sh(c,[('M',hoofx-6,hy-6),('Q',hoofx-9,hy-2,hoofx-7,hy+1),('Q',hoofx,hy+2,hoofx+7,hy+1),('Q',hoofx+8,hy-3,hoofx+3,hy-7),('Z',)],'#50483c',E,.8)
        curve(c,[('M',hoofx,hy-4),('Q',hoofx+1,hy-2,hoofx+1,hy)],'#a38c73',.8)
    # Offset far limbs so four legs are visible even while standing.
    leg(-44,-73,True,True);leg(42,-75,False,True)
    tail=-80+7*math.sin(t*3)
    curve(c,[('M',-68,-111),('C',-95,-113,-82,-61,tail,-40)],D,4)
    grad(c,[('M',tail,-43),('Q',tail-8,-34,tail-3,-26),('Q',tail+7,-30,tail+4,-42),('Z',)],'#7c5036','#473a2c',tail,-43,tail,-26,E,.8)
    body=[('M',-78,-94),('C',-88,-116,-67,-139,-44,-135),('C',-15,-132,5,-133,20,-140),
          ('Q',41,-159,53,-133),('C',67,-111,64,-86,44,-71),('C',20,-56+breath,-3,-56+breath,-31,-64),
          ('C',-51,-69,-76,-66,-78,-94),('Z',)]
    grad(c,body,L,D,-55,-144,15,-55,E,1.5)
    # Soft asymmetrical coat marking following the rib cage, not a flat highlight stripe.
    sh(c,[('M',-66,-108),('C',-55,-128,-28,-120,-12,-122),('Q',11,-132,22,-119),('C',24,-101,-4,-101,-22,-95),('Q',-48,-94,-66,-108),('Z',)],'#d4a16b',None)
    curve(c,[('M',-68,-91),('Q',-51,-100,-46,-117)],'#9c6a47',1.5)
    curve(c,[('M',28,-125),('Q',4,-100,21,-79)],'#a27048',1.6)
    # Small udder below belly, behind front legs.
    grad(c,[('M',-35,-63),('Q',-26,-68,-12,-60),('Q',-9,-47,-21,-45),('Q',-35,-46,-35,-63),('Z',)],'#d8a68a','#a66e59',-33,-64,-12,-45,E,.8)
    for xx in (-28,-18):curve(c,[('M',xx,-47),('Q',xx-1,-39,xx+1,-40)],'#a66e59',2.8)
    leg(-58,-73,True,False);leg(26,-75,False,False)
    graze=.26+.23*math.sin(t*.72)**2
    hx=70+18*graze;hy=-120+65*graze
    neck=[('M',38,-132),('C',51,-138,hx-8,hy-22,hx+13,hy-12),('Q',hx+20,hy+10,hx+3,hy+25),
          ('C',hx-8,hy+35,48,-76,36,-72),('C',20,-82,30,-107,38,-132),('Z',)]
    grad(c,neck,L,D,38,-135,62,-66,E,1.4)
    curve(c,[('M',44,-120),('Q',43,-91,39,-79)],'#a06c45',1.2)
    c.save();c.translate(hx,hy);c.rotate(.42*graze)
    # Horns curve outward then up, ears are separately hinged.
    grad(c,[('M',-9,-19),('Q',-20,-32,-14,-46),('Q',-8,-34,0,-22),('Z',)],'#efe3c5','#baa486',-14,-46,-4,-20,E,.9)
    grad(c,[('M',8,-19),('Q',18,-35,14,-47),('Q',25,-34,19,-17),('Z',)],'#f5e7cb','#baa486',16,-47,17,-19,E,.9)
    facecmd=[('M',-16,-9),('C',-12,-28,9,-29,19,-12),('Q',21,-3,25,7),
      ('C',34,13,34,28,18,30),('Q',2,33,-5,19),('Q',-17,9,-16,-9),('Z',)]
    grad(c,facecmd,L,C,-14,-25,25,28,E,1.5)
    ear=4*math.sin(t*2.5)
    grad(c,[('M',-10,-9),('C',-29,-22+ear,-39,-17+ear,-35,-6+ear),('Q',-24,7+ear,-10,-3),('Z',)],C,D,-34,-16,-8,0,E,.9)
    sh(c,[('M',-15,-8),('Q',-30,-16+ear,-30,-7+ear),('Q',-23,-2+ear,-15,-8),('Z',)],'#a56c59',None)
    if t%4.2<.10:curve(c,[('M',4,-7),('Q',10,-3,15,-7)],E,1.5)
    else:el(c,10,-7,4,3,'#f0d4a1',E,.8);el(c,11,-7,2.3,2.6,'#392d24')
    grad(c,[('M',9,16),('Q',17,5,28,13),('Q',36,23,27,29),('Q',15,32,9,23),('Z',)],'#d7b5a1','#a88472',10,12,30,31,E,.9)
    el(c,26,18,3,2.4,'#705044')
    curve(c,[('M',14,25),('Q',21,29+1.5*math.sin(t*3.4),28,26)],E,1.2)
    c.restore();c.restore()

def feeding_bird(c,x,y,t,face,z,rooster=False):
    from andare_adult import sh,el
    from gami_cast import grad,curve
    phase=(t+x*.013)%4.4
    step=phase<1.2
    x+=face*12*math.sin(phase*math.pi/1.2) if step else 0
    dip=0 if step else math.sin((phase-1.2)*math.pi*1.6)**6
    c.save();c.translate(x,y);c.scale(face*z,z)
    el(c,0,1,24,4,'#766347')
    for i in (-1,1):
        dx=i*5+(3*math.sin(t*12+i) if step else 0)
        curve(c,[('M',i*7,-17),('L',dx,-3),('L',dx+7,0)],'#a77a38',2)
    body='#a85c32' if rooster else '#d5b18a'
    sh(c,[('M',-14,-24),('Q',-32,-48,-38,-43),('Q',-33,-20,-16,-14),('Z',)],'#70462e',None)
    el(c,0,-23,23,16,body,'#67432e',1)
    el(c,-5,-24,14,9,'#93623e','#67432e',.7)
    hx=20+13*dip;hy=-43+37*dip
    curve(c,[('M',12,-27),('Q',22,-30,hx,hy)],body,13)
    el(c,hx,hy,8,8,body,'#67432e',.8)
    el(c,hx+3,hy-2,1.5,1.5,'#241d16')
    sh(c,[('M',hx+6,hy-1),('L',hx+14-4*dip,hy+2+5*dip),('L',hx+5,hy+4),('Z',)],'#dba342',None)
    if rooster:
        for j in range(3):el(c,hx-4+j*3,hy-8,2.5,4,'#b8372d')
    c.restore()
