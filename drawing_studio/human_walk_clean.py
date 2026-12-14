"""V22 original 2D human rig: one shared, right-facing body for all states.

The root, hips, torso, neck, face and feet cannot face opposite directions.
Walk = true planted/swing phases. Bus states = seated, stationary, rail grip.
No stock footage, 3D, network, or AI images.
"""
from __future__ import annotations
from math import sin, pi, hypot, sqrt
from html import escape

INK="#3d332d"
def f(v): return f"{float(v):.2f}"
def clamp(x,a,b): return max(a,min(b,x))
def p(d,color="none",outline=INK,w=2):
    return f'<path d="{d}" fill="{color}" stroke="{outline}" stroke-width="{f(w)}" stroke-linecap="round" stroke-linejoin="round"/>'
def oval(x,y,rx,ry,color,outline="none",w=1):
    return f'<ellipse cx="{f(x)}" cy="{f(y)}" rx="{f(rx)}" ry="{f(ry)}" fill="{color}" stroke="{outline}" stroke-width="{f(w)}"/>'

def foot_phase(t,rate,phase,stride):
    """Full rightward step; support foot moves backward *relative to pelvis*."""
    pos=(t*rate+phase)%1.
    contact=.60
    if pos<contact:
        return (stride/2-stride*pos/contact,0.,True)
    u=(pos-contact)/(1-contact)
    ease=u*u*(3-2*u)
    return (-stride/2+stride*ease,-11*sin(pi*u),False)

def knee(hip,ankle,upper=61.,lower=63.):
    """Constrained 2-bone IK: mildly bending forward knees, no crossing legs."""
    dx=ankle[0]-hip[0];dy=ankle[1]-hip[1]
    actual=hypot(dx,dy)
    if actual<1e-6: raise ValueError("Degenerate leg")
    used=clamp(actual,abs(upper-lower)+.001,upper+lower-.001)
    a=(upper**2-lower**2+used**2)/(2*used)
    height=sqrt(max(0,upper**2-a**2))
    ux,uy=dx/actual,dy/actual
    return (hip[0]+ux*a+uy*height,hip[1]+uy*a-ux*height)

def pose_metrics(state,t,rate=1.,phase=0.,stride=30.):
    """Pose metrics used by both drawing and regression tests."""
    if state not in {"walk","stand","sit","hold_rail","talk"}:
        raise ValueError("Unrecognized body state: "+str(state))
    walking=state=="walk"
    a=foot_phase(t,rate,phase,stride) if walking else (-10.,0.,True)
    b=foot_phase(t,rate,phase+.5,stride) if walking else (10.,0.,True)
    return {
        "state":state,"facing":"right",
        "pelvis_y":-129+(1.0*cosine(t,rate,phase) if walking else 0),
        "feet":(a,b),
        "head_y":-292,
        "body_rotation":0.0,
        "root_travel_allowed":walking,
        "arm_motion_allowed":walking,
    }

def cosine(t,rate,phase):
    from math import cos
    return cos(4*pi*(t*rate+phase))

def draw(kind="male",x=0,y=0,scale=1.,state="walk",t=0.,rate=1.0,
         phase=0.,stride=30.,rail=None,expression="neutral"):
    """x,y are world shoe-baseline; face is always to the screen RIGHT.

    rail is an optional LOCAL (x,y) hand-target on same bus coordinate system.
    Stationary bus riders do not sample the walk cycle.
    """
    woman=kind in ("female","woman")
    if kind not in ("male","female","woman"):
        raise ValueError("Actor type unavailable")
    met=pose_metrics(state,t,rate,phase,stride)
    walking=state=="walk"
    seated=state=="sit"
    held=state=="hold_rail"
    skin="#c48e6d" if woman else "#b98362"
    skinlight="#e1b291" if woman else "#cf9c76"
    skinshade="#a0694d"
    shirt="#ad516d" if woman else "#447bad"
    darkshirt="#7a3c53" if woman else "#315a80"
    trouser="#eadbbd" if woman else "#bea480"
    pantshade="#baa58a" if woman else "#887156"
    shoe="#8a634a" if woman else "#e7e9e4"
    hair="#2b2225" if woman else "#2c2725"
    # World root never rotates; small breathing stays in chest/face only.
    bob=0.5*sin(4*pi*(t*rate+phase)) if walking else 0.
    hip_y=-129+bob
    shoulder_y=-239+bob
    q=[f'<g id="clean-{escape(str(kind))}-{state}" data-state="{state}" data-facing="right" data-root-x="{f(x)}" transform="translate({f(x)} {f(y)}) scale({f(scale)})">',
       oval(0,3,38,5,"#29332f")]
    def leg(far,track):
        step_x,step_y,_=track
        hip=(-8 if far else 9,hip_y)
        if walking:
            ankle=(hip[0]+step_x,-6+step_y)
            kp=knee(hip,ankle)
        elif seated:
            # 2D side seated legs: thighs extend right, then shins lower.
            hip=(hip[0],-98)
            kp=(hip[0]+51, -90 if far else -87)
            ankle=(kp[0]+3,-6)
        else:
            # Stationary bus rider: STRAIGHT weight-bearing knees and fixed
            # world feet. No cyclic lift and no pretend walking.
            ankle=(-10 if far else 12,-6)
            kp=(hip[0]+2,-67)
        kx,ky=kp;ax,ay=ankle
        sz=17 if far else 19
        tone=pantshade if far else trouser
        return "".join([
            p(f"M{f(hip[0])} {f(hip[1])} L{f(kx)} {f(ky)} L{f(ax)} {f(ay-4)}","none",INK,sz+3),
            p(f"M{f(hip[0])} {f(hip[1])} L{f(kx)} {f(ky)} L{f(ax)} {f(ay-4)}","none",tone,sz),
            p(f"M{f(kx-3)} {f(ky+5)} q4 2 8 -1","none",pantshade,1.3),
            p(f"M{f(ax-8)} {f(ay)} Q{f(ax+7)} {f(ay-7)} {f(ax+26)} {f(ay)} L{f(ax+26)} {f(ay+5)} H{f(ax-9)}Z",shoe,INK,1.6)
        ])
    # Rear leg then rear arm. Root shared by whole actor.
    q.append(leg(True,met["feet"][0]))
    def arm(far):
        side=-1 if far else 1
        sx=side*22;sy=shoulder_y+16
        if walking:
            # Opposite arm/leg phase. Far arm follows near leg, near arm far leg.
            step=met["feet"][1] if far else met["feet"][0]
            swing=-step[0]*.55
            elbow=(sx+side*9+swing*.35,-185)
            wrist=(elbow[0]-side*2+swing*.5,-142)
        elif held and not far:
            wrist=rail if rail is not None else (54,-317)
            elbow=((sx+wrist[0])*.5+16,(sy+wrist[1])*.5+1)
        elif seated:
            elbow=(sx+side*6,-179)
            wrist=(sx+side*14,-115)
        else:
            elbow=(sx+side*8,-186)
            wrist=(sx+side*3,-149)
        ex,ey=elbow;wx,wy=wrist
        # Two linked strokes, elbow remains anchored.
        qarm=[
            p(f"M{f(sx)} {f(sy)} L{f(ex)} {f(ey)} L{f(wx)} {f(wy)}","none",INK,14),
            p(f"M{f(sx)} {f(sy)} L{f(ex)} {f(ey)} L{f(wx)} {f(wy)}","none",skin,11),
            p(f"M{f(sx)} {f(sy)} L{f(ex)} {f(ey)}","none",INK,22),
            p(f"M{f(sx)} {f(sy)} L{f(ex)} {f(ey)}","none",darkshirt if far else shirt,18),
            p(f"M{f(wx-5)} {f(wy-5)} Q{f(wx+5)} {f(wy-7)} {f(wx+6)} {f(wy+2)} "
              f"L{f(wx+2)} {f(wy+10)} L{f(wx-5)} {f(wy+5)}Z",skin,INK,1.3),
        ]
        if held and not far:
            # Palm curls toward real handrail, no detached ball.
            qarm.append(p(f"M{f(wx+4)} {f(wy)} q5 6 0 12","none",skinshade,2))
        else:
            qarm.append(p(f"M{f(wx-1)} {f(wy+4)} l1 6 M{f(wx+2)} {f(wy+3)} l1 6","none",skinshade,1))
        return "".join(qarm)
    q.append(arm(True))
    # Pelvis and torso are strictly upright, same side as leg and nose.
    top=shoulder_y
    waist=-129 if not seated else -98
    q.extend([
        p(f"M-16 {f(top)} Q-28 {f(top+1)} -31 {f(top+27)} "
          f"L-27 {f(waist-17)} L-16 {f(waist)} "
          f"Q0 {f(waist+9)} 19 {f(waist)} "
          f"Q30 {f(waist-32)} 28 {f(top+26)} "
          f"Q20 {f(top-5)} 0 {f(top-5)} Z",shirt,INK,2.4),
        p(f"M13 {f(top+12)} Q26 {f(top+41)} 21 {f(waist-26)} "
          f"L18 {f(waist)} Q33 {f(waist-36)} 27 {f(top+29)}Z",darkshirt,"none"),
        p(f"M-25 {f(waist-17)} Q0 {f(waist-12)} 23 {f(waist-17)}","none",darkshirt,1.7),
    ])
    if woman:
        q.append(p(f"M-17 {f(top+7)} Q-6 {f(top+29)} -18 {f(top+54)}","none","#d38a9b",1.7))
        q.append(p(f"M-13 {f(top+8)} Q9 {f(top+50)} 16 {f(waist-8)}","none","#835744",3))
    else:
        q.append(p(f"M-9 {f(top+10)} L-10 {f(waist-6)}","none","#adc2d1",2))
    # Neck to jaw: geometric overlap by 4px, no floating head.
    q.append(p(f"M-9 {f(top-7)} L-7 {f(top-30)} Q1 {f(top-33)} 13 {f(top-28)} L14 {f(top+1)}Z",skin,INK,1.6))
    # Side profile: rear cranium left; brow, nose and mouth to the right.
    # Chin y=-270, top y=-361. Neck top y around -269.
    hy=-291+(.45*sin(t*.8+phase) if not walking else 0)
    head=[
       p(f"M-27 {f(hy-22)} Q-34 {f(hy-55)} -10 {f(hy-68)} Q16 {f(hy-75)} "
         f"30 {f(hy-53)} Q36 {f(hy-42)} 31 {f(hy-27)} L40 {f(hy-13)} "
         f"L44 {f(hy-10)} L37 {f(hy-6)} Q36 {f(hy+9)} 16 {f(hy+19)} "
         f"Q-12 {f(hy+24)} -26 {f(hy+2)} Q-30 {f(hy-7)} -27 {f(hy-22)}Z",skin,INK,2),
       p(f"M17 {f(hy-3)} Q33 {f(hy-3)} 37 {f(hy-6)} Q32 {f(hy+13)} 15 {f(hy+20)}Z",skinshade,"none"),
       oval(-26,hy-20,7.8,11,skin,INK,1.3),
       p(f"M-26 {f(hy-24)} Q-18 {f(hy-28)} -22 {f(hy-17)}","none",skinshade,1.1),
       p(f"M15 {f(hy-40)} Q24 {f(hy-43)} 30 {f(hy-39)}","none",hair,2.1),
       p(f"M20 {f(hy-32)} Q26 {f(hy-36)} 32 {f(hy-31)} Q26 {f(hy-27)} 20 {f(hy-32)}Z","#fff5e5",INK,1.1),
       oval(27,hy-32,2.5,2.8,"#2f2926"),
       p(f"M33 {f(hy-21)} L40 {f(hy-12)} L35 {f(hy-10)}","none",skinshade,1.4),
       p(f"M29 {f(hy+1)} Q35 {f(hy+4)} 39 {f(hy+1)}","none","#8b5150",1.7),
    ]
    if woman:
        head.extend([
            oval(-38,hy-49,17,18,hair,INK,1.4),
            p(f"M-30 {f(hy-32)} Q-38 {f(hy-59)} -18 {f(hy-71)} "
              f"Q4 {f(hy-82)} 25 {f(hy-64)} Q32 {f(hy-54)} 28 {f(hy-44)} "
              f"Q10 {f(hy-53)} 1 {f(hy-61)} Q-14 {f(hy-42)} -28 {f(hy-30)}Z",hair,INK,1.5),
            oval(-26,hy-8,2.6,3.2,"#d8b77f")
        ])
    else:
        head.append(p(f"M-28 {f(hy-28)} Q-38 {f(hy-56)} -21 {f(hy-66)} "
                      f"Q-14 {f(hy-77)} 1 {f(hy-74)} Q12 {f(hy-81)} "
                      f"23 {f(hy-69)} Q32 {f(hy-66)} 31 {f(hy-47)} "
                      f"Q13 {f(hy-62)} 4 {f(hy-56)} Q-12 {f(hy-43)} -27 {f(hy-28)}Z",hair,INK,1.6))
    q.extend(head)
    q.append(arm(False))
    q.append(leg(False,met["feet"][1]))
    q.append("</g>")
    return "".join(q)
