"""Articulated arms for standing, gesturing and tasting. Coordinates are in torso space."""
from math import atan2, cos, sin, acos, hypot, pi
from dataclasses import dataclass

@dataclass(frozen=True)
class Arm:
    shoulder: tuple
    elbow: tuple
    wrist: tuple
    hand_angle: float

def arm_pose(side,royal,time,swing,gesture,shock,pick,eat,release,mouth):
    shoulder=(side*(59 if royal else 54),-246)
    # Angles measured from the downward vertical. Interpolate rotations
    # instead of wrist positions to keep segment lengths through every pose.
    upper=side*.24+.036*sin(3*time+side)+side*.32*swing
    lower=-side*.13+.046*cos(3*time)+side*.29*swing
    angle=pi/2-lower
    def target(x,y,theta,weight,bend=1):
        nonlocal upper,lower,angle
        dx,dy=x-shoulder[0],y-shoulder[1]
        half=acos(min(1,hypot(dx,dy)/128))
        base=atan2(dx,dy)
        upper+=weight*(base-bend*half-upper)
        lower+=weight*(base+bend*half-lower)
        angle+=weight*(theta-angle)
    if side<0:
        if royal:
            target(-34,-155,.69,1-shock)
            target(-132,-190,1.99,shock,-1)
        else:
            target(-49,-137,.9,.67*gesture)
    else:
        target(150,-213-57*shock,-.24-.22*shock,gesture)
        if not royal and time<8.33:
            target(130,-204,.25,pick)
            if eat:
                # Guide the fingertips, solving the wrist backwards so a rotating
                # palm cannot swing the sugar up through the moustache.
                theta=.25-3.17*eat
                x=159+(mouth[0]-159)*eat+18*sin(pi*eat)
                y=-200+(mouth[1]+200)*eat-8*sin(pi*eat)
                target(x-29*cos(theta)-3*sin(theta),
                       y-29*sin(theta)+3*cos(theta),theta,1)
            # Return via a bent elbow without snapping through the chest.
            upper+=release*(.24+.036*sin(3*time+1)-upper)
            lower+=release*(-.13+.046*cos(3*time)-lower)
            angle+=release*(pi/2-lower-angle)
    def end(a,b):
        return (a[0]+64*sin(b),a[1]+64*cos(b))
    elbow=end(shoulder,upper)
    return Arm(shoulder,elbow,end(elbow,lower),angle)

def draw_arm(s,arm,royal,point=0,food=0,pinch=0):
    c,p,o,g=s.c,s.path,s.oval,s.grad
    light,mid,dark=('e84e54','a3193c','60152b') if royal else ('24c1ad','00837f','0c4d56')
    edge='8c422c'
    a,b,w=arm.shoulder,arm.elbow,arm.wrist
    def align(x,y):
        c.save()
        c.translate(*x)
        c.rotate(atan2(y[1]-x[1],y[0]-x[0]))
    align(a,b)
    sleeve=[(-8,-18),(8,-25,28,-19,55,-16),(60,-9,60,11,55,16),
            (33,17,4,25,-9,16),(-21,9,-20,-11,-8,-18)]
    p(g(-21,42,light,mid,dark),sleeve)
    p(dark,sleeve,.74,1.5)
    for x in (43,49):
        p('ffd47b',[(x,-16),(x+4,-6,x+4,6,x,16)],1,3 if x==49 else 1.4)
    p(dark,[(31,-16),(40,-12,41,-9,41,-4)],.46,1.7)
    c.restore()
    # Continuous skin silhouette: elbow and wrist share the same contour.
    def unit(x,y):
        d=max(1e-6,hypot(y[0]-x[0],y[1]-x[1]))
        return ((y[0]-x[0])/d,(y[1]-x[1])/d)
    u=unit(a,b); v=unit(b,w)
    n=(-v[1],v[0])
    root=(b[0]-u[0]*14,b[1]-u[1]*14)
    def edgepoint(q,r,sign):
        return (q[0]+sign*n[0]*r,q[1]+sign*n[1]*r)
    l0=edgepoint(root,13,1); l1=edgepoint(b,16,1); l2=edgepoint(w,8,1)
    r0=edgepoint(root,13,-1); r1=edgepoint(b,16,-1); r2=edgepoint(w,8,-1)
    shape=[l0,(*l1,*l1,*l2),r2,(*r1,*r1,*r0)]
    p(g(min(root[1],w[1])-16,abs(w[1]-root[1])+32,'f6b475','dc8044','ae512b'),shape)
    if royal:
        align(b,w)
        for x in (48,55):
            p('91521f',[(x,-10),(x,10)],1,8)
            p('ffd47b',[(x,-10),(x,10)],1,5)
        c.restore()
    c.save()
    c.translate(*w)
    c.rotate(arm.hand_angle)
    if a[0]<0:c.scale(1,-1)
    skin='e99457'
    # Palm and four articulated digits, with the thumb rooted on the palm.
    palm=[(-7,-8),(2,-9,8,-12,16,-11),(23,-10,24,0,21,8),(15,13,5,10,-7,8)]
    p(g(-13,26,'f7b476',skin,'bc602f'),palm)
    for i in (3,2,1,0):
        y=-7+i*5
        length=(14,15,13,10)[i]
        extension=point if i==0 else 0
        curl=min(1,.30+.65*pinch+.65*point*(i!=0))
        q=(16,y)
        angle=.10+curl*.72-extension*.65
        m=(q[0]+length*.48*cos(angle),q[1]+length*.48*sin(angle))
        tip=(m[0]+length*.52*cos(angle+curl*1.4),m[1]+length*.52*sin(angle+curl*1.4))
        if extension:tip=(34,y-2)
        path=[q,m,tip]
        p(edge,path,.8,6.3)
        p(skin,path,1,4.7)
    thumb=[(5,-7),(9,-14),(15+8*pinch,-14+9*pinch),(20+7*pinch,-10+7*pinch)]
    p(edge,thumb,.85,8)
    p('f1a667',thumb,1,6)
    if food>0:
        o(29,-3,8*food,5*food,'fff9de')
        for j in range(12):
            o(29+food*((j*5)%15-7),-3-food*(j%6),1.65*food,1.6*food,'ffffff')
    c.restore()


def profile_arm(near,phase,weight,side,time):
    """Counter-swing while walking, then open shoulders into the dialogue pose."""
    sign=-1 if near else 1
    rest=arm_pose(sign,False,time,0,0,0,0,0,0,(0,0))
    shoulder=(sign*(54-45*side),-246)
    wave=sign*cos(2*pi*phase-.12)*weight
    upper=-.14+.58*wave
    lower=.34+.63*wave
    def mix(angle,p,q):
        return angle*side+(1-side)*atan2(q[0]-p[0],q[1]-p[1])
    upper=mix(upper,rest.shoulder,rest.elbow)
    lower=mix(lower,rest.elbow,rest.wrist)
    def end(p,a):
        return p[0]+64*sin(a),p[1]+64*cos(a)
    elbow=end(shoulder,upper)
    return Arm(shoulder,elbow,end(elbow,lower),pi/2-lower)

def approach(t):
    """Four alternating steps with a smooth start and braking before the turn."""
    t=max(0,min(2.4,t))
    ramp=.32
    def ramp_distance(v):
        return v*v/(2*ramp)
    distance=(ramp_distance(t) if t<ramp else
              2.4-ramp-ramp_distance(2.4-t) if t>2.4-ramp else t-ramp*.5)
    return 320*distance/(2.4-ramp),min(1,t/ramp,(2.4-t)/ramp)

def profile_foot(distance,near):
    from locomotion import footfall
    q=.05 if near else .55
    dx,lift,support=footfall(distance,160,.60,23,q)
    u=max(0,((distance/160+q)%1-.60)/.40)
    pitch=.23*sin(2*pi*u)*sin(pi*u)
    return dx,lift,pitch,support

@dataclass(frozen=True)
class Leg:
    hip: tuple
    knee: tuple
    ankle: tuple
    pitch: float
    lift: float
    support: bool

def court_leg(distance, near, side, offset, bob, royal=False):
    """Solve in floor space, projecting the knee towards camera during turns."""
    sign=1 if near else -1
    dx,lift,pitch,on=profile_foot(distance,near)
    if royal:
        dx,lift,pitch,on=sign*38,0,0,True
    hip=(offset+sign*(31-26*side),bob-139)
    ankle=(dx,-17-lift-(0 if near else 6*side))
    vx,vy=ankle[0]-hip[0],ankle[1]-hip[1]
    d=hypot(vx,vy)
    bend=max(0,72**2-(d/2)**2)**.5
    projection=sign*(.70*side+.17*(1-side))
    knee=(hip[0]+vx/2+projection*bend*vy/max(d,1e-6),
          hip[1]+vy/2-projection*bend*vx/max(d,1e-6))
    return Leg(hip,knee,ankle,pitch,lift,on)

def breeches(stage,leg,royal,near):
    """Gather fabric into a fitted cuff just above the sandal."""
    p,g=stage.path,stage.grad
    x,y=leg.hip
    k,m=leg.knee
    a,b=leg.ankle
    light,mid,dark=('bc5571','792445','3d1231') if royal else ('ffdf9a','dfa15b','884023')
    shape=[(x-19,y),(x+20,y),(x+21,y+18,k+22,m-18,k+21,m),
           (k+20,m+18,a+24,b-23,a+13,b+2),(a-13,b+2),
           (a-19,b-25,k-17,m+23,k-18,m),(k-19,m-23,x-20,y+14,x-19,y)]
    p(g(m-30,b-m+32,light if near else mid,mid,dark),shape)
    p(dark,shape,.65,1.3)
    for i in (-1,0,1):
        p(light,[(k+12*i,m),(k+12*i,m+16,a+i*10,b-22,a+8*i,b-8)],.4,2)
    for dy,col,w in [(-6,dark,10),(-7,'f6bc52',3)]:
        p(col,[(a-13,b+dy),(a,b+dy+2,a+6,b+dy+1,a+13,b+dy)],1,w)
