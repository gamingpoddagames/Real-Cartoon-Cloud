"""Distance-driven animation in model units. Positive y points down.

Pass cumulative forward travel divided by drawing scale, not frame number.
Render limbs in ground coordinates before applying the torso transform.
"""
from dataclasses import dataclass
from math import sin, cos, pi, tau, hypot, sqrt

@dataclass(frozen=True)
class Build:
    waist: float
    shoulder: float
    hip: float
    paw: float
    stride: float
    stance: float
    lift: float
    bounce: float
    hop: bool = False
    leg_extension: float = 0

BUILDS = {
    'human': Build(32,39,17,17,96,.64,17,5,leg_extension=40),
    'rabbit': Build(53,38,20,31,106,.32,15,39,True,9),
    'fox': Build(44,41,17,23,139,.46,32,11,leg_extension=24),
    'squirrel': Build(45,34,17,21,94,.49,23,8,leg_extension=10),
    'turtle': Build(58,44,26,22,63,.71,11,4,leg_extension=7),
    'bird': Build(48,39,13,13,55,.56,12,5),
    'default': Build(48,37,19,22,102,.58,20,6),
}

def footfall(distance, stride, contact, height, offset=0):
    """Local dx, upward lift, and support. World x stays fixed during stance."""
    phase=(distance/stride+offset)%1
    dx=stride*(contact*.5-phase)
    if phase <= contact:
        return dx,0.,True
    u=(phase-contact)/(1-contact)
    return dx+stride*u*u*(3-2*u),height*sin(pi*u)**2,False

def walk(t,speed,offset=0,rate=1.5,depth=False,height=15,span=66,contact=.64,
         distance=None):
    """Adapter for rigs reporting forward speed in local units per second."""
    speed=abs(speed)
    if speed<1e-6:
        return 0.,0.
    stride=min(span,speed/rate)
    x,lift,_=footfall(t*speed if distance is None else distance,stride,contact,
                      height*min(1,speed/60),offset)
    return (0. if depth else x),-lift

def joint(start,end,length,bend=1):
    """Find the middle joint of two equal segments with a fixed endpoint."""
    x,y=start
    dx,dy=end[0]-x,end[1]-y
    r=hypot(dx,dy)
    h=sqrt(max(0,length**2-r*r*.25))*bend/max(.001,r)
    return x+dx*.5+dy*h,y+dy*.5-dx*h

@dataclass(frozen=True)
class Pose:
    build: Build
    feet: tuple
    rise: float
    tilt: float
    arm: float
    sway: float

def pose(species,travel=0,effort=0):
    b=BUILDS.get(species,BUILDS['default'])
    e=max(0.,min(1.,effort))
    phase=travel/b.stride
    feet=[]
    for sign in (-1,1):
        dx,h,planted=footfall(travel,b.stride,b.stance,b.lift,
                              0 if b.hop or sign<0 else .5)
        feet.append((sign*b.hip+dx*e,h*e,planted or e==0))
    if b.hop:
        u=max(0,(phase%1-b.stance)/(1-b.stance))
        rise=e*(4*u*(1-u)*b.bounce-6*sin(pi*min(1,phase%1/b.stance))**2)
        feet=[(x,h+max(0,rise),support) for x,h,support in feet]
    else:
        rise=-e*b.bounce*cos(2*tau*(phase-.21))*.63
    wave=sin(tau*phase)*e
    return Pose(b,tuple(feet),rise+b.leg_extension,.085*e+.025*wave,wave,3*wave)

def draw_body(stage,pose,coat,seed,time,flying=False):
    """Draw jointed legs, feet and torso, leaving the torso matrix for attachments."""
    c=stage.c
    p,o,g=stage.path,stage.oval,stage.grad
    light,mid,dark=coat
    b=pose.build
    if not flying:
        for side,(fx,lift,contact) in zip((-1,1),pose.feet):
            ankle=(fx,-11-lift)
            hip=(side*b.hip+pose.sway,-64-pose.rise)
            knee=joint(hip,ankle,34+b.leg_extension*.5,1)
            if contact:
                stage.haze(fx+5,0,b.paw*1.45,5,'38252a',.62)
            col=dark if side<0 else mid
            for width,tone in [(29,dark),(26,col)]:
                p(tone,[hip,knee,ankle],1,width)
            o(*knee,14,14,col)
            c.save()
            c.translate(*ankle)
            c.rotate(.22*min(1,lift/18))
            w=b.paw
            p(g(-15,26,light,col),[(-13,6),(-19,-21,6,-18,w,-8),
                                    (w+12,-2,w+9,11,w-3,11),(-8,11),(-13,6)])
            for dx in (0,5):
                p(dark,[(w-dx,9),(w-dx+2,4)],.55,1.15)
            c.restore()
    c.translate(pose.sway,-pose.rise)
    c.rotate(.13+.09*cos(5*time) if flying else pose.tilt)
    breath=1+.017*sin(3.6*time+seed)
    w=b.waist
    s=b.shoulder
    c.save()
    c.translate(0,-38)
    c.scale(1/breath,breath)
    c.translate(0,38)
    contour=[(-s,-127),(-s-1,-105,-w-16,-77,-w,-47),
             (-w+5,-16,w-9,-16,w,-48),(w+8,-80,s,-101,s,-127),
             (s*.7,-145,-s*.8,-145,-s,-127)]
    p(stage.volume(0,-85,w*1.28,light,mid,dark),contour)
    p(dark,contour,.76,1.35)
    stage.fur(0,-84,w*.86,42,seed+7)
    p(g(-120,95,'fff9df','e6b480'),[(4,-121),(-19,-112,-w*.67,-60,-15,-41),
                                      (7,-18,w,-36,w-9,-73),(w-13,-105,27,-123,4,-121)])
    c.restore()


def arm_chain(motion, distance, run, reach, far, time):
    """Side view. The near arm opposes the leg with phase zero."""
    from math import atan2, acos
    phase=tau*distance/motion.build.stride
    effort=min(1,max(0,run))
    sign=1 if far else -1
    shoulder=(sign*(motion.build.shoulder-10),-103)
    swing=sign*cos(phase-.23)*effort
    # Positive angles point forwards from the downward vertical.
    upper=sign*.18-.13-.52*effort+.97*swing+.045*sin(3*time)
    bend=.35+.92*effort+.13*swing
    if far and reach:
        dx,dy=87-shoulder[0],-92-shoulder[1]
        target_bend=2*acos(min(1,hypot(dx,dy)/68))
        upper+=reach*(atan2(dx,dy)-target_bend/2-upper)
        bend+=reach*(target_bend-bend)
    def link(origin,angle):
        return origin[0]+34*sin(angle),origin[1]+34*cos(angle)
    elbow=link(shoulder,upper)
    return shoulder,elbow,link(elbow,upper+bend)


def draw_arm(stage,chain,coat,far):
    """Round the inner elbow and orient the curled paw along the forearm."""
    from math import atan2
    c=stage.c
    light,mid,dark=coat
    a,b,w=chain
    c.save()
    # A smooth centre line joins the upper and lower arm under one outline.
    def towards(end):
        return tuple(.75*x+.25*y for x,y in zip(b,end))
    curve=[a,towards(a),(*b,*b,*towards(w)),w]
    stage.path(dark,curve,.95,27)
    stage.path(stage.grad(-124,98,mid if far else light,mid,dark if far else mid),
               curve,1,24)
    c.translate(*w)
    c.rotate(atan2(w[1]-b[1],w[0]-b[0]))
    paw=[(-9,-10),(0,-13,13,-15,17,-6),(22,3,14,13,4,14),
         (-5,15,-11,10,-11,6)]
    stage.path(stage.grad(-13,27,light,mid,dark),paw)
    stage.path(dark,paw,.66,1.3)
    for y in (-4,3):
        stage.path(dark,[(17,y),(15,y-1,12,y-1,10,y)],.56,1.2)
    stage.path(light,[(-1,8),(2,3,8,3,9,7),(10,12,3,14,-1,12)],.56)
    c.restore()
