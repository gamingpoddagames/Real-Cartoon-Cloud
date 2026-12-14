"""V21 SIDE PROFILE — real-human proportions, original SVG 2D walk cycles.

Fixes V20 screenshot defects: straight weighted legs, individual knees,
attached neck, distinct woman/man faces and hair, jointed hands, natural
hand swing opposite to legs, and grounded shoes. The filmed / 3D engines
are not used; each frame is drawn from geometry.
"""
from __future__ import annotations
from math import sin,cos,pi,hypot,sqrt
from html import escape

INK="#41352e"

def f(v):return f"{float(v):.2f}"
def clamp(v,a=0,b=1):return max(a,min(b,v))
def p(d,fill="none",stroke=INK,sw=2,ex=""):
    return f'<path d="{d}" fill="{fill}" stroke="{stroke}" stroke-width="{f(sw)}" stroke-linecap="round" stroke-linejoin="round" {ex}/>'
def oval(x,y,rx,ry,fill,stroke="none",sw=1):
    return f'<ellipse cx="{f(x)}" cy="{f(y)}" rx="{f(rx)}" ry="{f(ry)}" fill="{fill}" stroke="{stroke}" stroke-width="{f(sw)}"/>'

def leg_ik(hip,heel,upper=63.,lower=65.):
    """Real joints with near-straight stance: bones ~132px, hip ~130px high."""
    dx=heel[0]-hip[0];dy=heel[1]-hip[1]
    dist=hypot(dx,dy)
    if dist<.001:raise ValueError("Collapsed leg")
    dist2=clamp(dist,abs(upper-lower)+.1,upper+lower-.02)
    along=(upper*upper-lower*lower+dist2*dist2)/(2*dist2)
    lift=sqrt(max(0,upper*upper-along*along))
    return (
        hip[0]+dx/dist*along -dy/dist*lift,
        hip[1]+dy/dist*along +dx/dist*lift
    )

def sample_foot(t,rate,phase=0.,stride=26.):
    c=(t*rate+phase)%1.
    if c<.60:
        return (stride*.5 -stride*c/.60,0.,True)
    u=(c-.60)/.40
    ease=u*u*(3-2*u)
    return (-stride*.5+stride*ease,-12*sin(pi*u),False)

def body(kind="male",x=0,y=0,scale=1.,t=0.,rate=.82,phase=.1):
    """Returns single original editable 2D side-view human actor.

    Root travels on the road in +X, screen right. With matching world root
    speed, the supporting foot remains stationary while planted.
    """
    if kind not in ("male","female"):raise ValueError("Unsupported character")
    woman=kind=="female"
    shirt="#a34a66" if woman else "#4579a5"
    shirtdark="#70354f" if woman else "#315978"
    pant="#efe4c8" if woman else "#ae9878"
    pantshade="#b8a489" if woman else "#81705d"
    skin="#c88e6e" if woman else "#bc8665"
    skinshadow="#955e4b"
    hair="#292024" if woman else "#2f2422"
    # Independent gait cycles. A slight hip counter-sway is plausible but
    # the torso never rotates into the 30-degree lean visible in V20.
    left=sample_foot(t,rate,phase)
    right=sample_foot(t,rate,phase+.5)
    rise=1.2*cos(4*pi*(t*rate+phase)) if t>=0 else 0
    hipy=-132+rise
    q=[f'<g id="v21-human-{escape(kind)}-walk" data-walk-forward="right" transform="translate({f(x)} {f(y)}) scale({f(scale)})">',
       oval(0,2,43,5,"#283533")]

    def leg(which,step,far=False):
        # Each thigh and shin forms one articulated chain, with knees
        # pointing forward only gently, not x=60px under the torso.
        h=(-8 if far else 10,hipy)
        footx,footy,planted=step
        ankle=(((-7 if far else 9)+footx),-7+footy)
        knee=leg_ik(h,ankle)
        kx,ky=knee;ax,ay=ankle
        width=18 if far else 21
        light="#e6c9b2" if woman else "#c8aa81"
        graphics=[
            p(f"M{f(h[0])} {f(h[1])} L{f(kx)} {f(ky)} L{f(ax)} {f(ay-4)}",
              stroke=INK,sw=width+3),
            p(f"M{f(h[0])} {f(h[1])} L{f(kx)} {f(ky)} L{f(ax)} {f(ay-4)}",
              stroke=pantshade if far else pant,sw=width),
            p(f"M{f(kx-4)} {f(ky+8)} q4 2 9 0",
              stroke=pantshade,sw=1.5),
            p(f"M{f(ax-10)} {f(ay-1)} Q{f(ax+4)} {f(ay-8)} "
              f"{f(ax+26)} {f(ay-1)} L{f(ax+27)} {f(ay+5)} "
              f"L{f(ax-11)} {f(ay+5)}Z",
              "#a86f51" if woman else "#e8e6df",INK,1.7),
            p(f"M{f(ax-6)} {f(ay+2)} H{f(ax+23)}",stroke="#6d6659",sw=1.4)
        ]
        return "".join(graphics)
    q.append(leg("far",left,True))

    def arm(near=True):
        # Proper elbows and flat 2D palms, not a detached round mitten.
        shx=22 if near else -21
        shy=-235+rise
        swing=right[0] if near else left[0]
        elbowx=shx+(12 if near else -8)+swing*.28
        elbowy=-191+rise
        handx=elbowx-3+swing*.27
        handy=-149+rise
        col=skin if near else "#af7557"
        out=[
          p(f"M{f(shx)} {f(shy)} L{f(elbowx)} {f(elbowy)} "
            f"L{f(handx)} {f(handy)}",
            stroke=INK,sw=14),
          p(f"M{f(shx)} {f(shy)} L{f(elbowx)} {f(elbowy)} "
            f"L{f(handx)} {f(handy)}",
            stroke=col,sw=11),
          p(f"M{f(shx)} {f(shy)} L{f(elbowx)} {f(elbowy-9)}",
            stroke=INK,sw=21),
          p(f"M{f(shx)} {f(shy)} L{f(elbowx)} {f(elbowy-9)}",
            stroke=shirtdark if not near else shirt,sw=17),
          p(f"M{f(handx-5)} {f(handy-5)} Q{f(handx+4)} {f(handy-8)} "
            f"{f(handx+7)} {f(handy+2)} L{f(handx+1)} {f(handy+13)} "
            f"L{f(handx-6)} {f(handy+5)}Z",
            col,INK,1.3),
          p(f"M{f(handx-2)} {f(handy+4)} l0 7 M{f(handx+1)} "
            f"{f(handy+4)} l1 7",stroke=skinshadow,sw=1)
        ]
        return "".join(out)

    q.append(arm(False))
    # Natural upright side-view torso and shoulders; hips centered over feet.
    q += [
      p(f"M-22 {f(-248+rise)} Q-28 {f(-246+rise)} -31 {f(-224+rise)} "
        f"L-29 {f(-170+rise)} L-20 {f(hipy)} "
        f"Q-1 {f(hipy+9)} 19 {f(hipy+2)} "
        f"Q30 {f(-179+rise)} 27 {f(-222+rise)} "
        f"Q18 {f(-249+rise)} -2 {f(-251+rise)}Z",shirt,INK,2.4),
      p(f"M9 {f(-240+rise)} Q27 {f(-213+rise)} "
        f"21 {f(-165+rise)} L16 {f(hipy+2)} "
        f"Q29 {f(-174+rise)} 27 {f(-218+rise)}Z",
        shirtdark,"none"),
      p(f"M-24 {f(-179+rise)} Q0 {f(-173+rise)} "
        f"23 {f(-177+rise)}",stroke=shirtdark,sw=2),
      p(f"M-21 {f(hipy-6)} Q2 {f(hipy)} 19 {f(hipy-6)}",
        stroke="#7f6655",sw=3),
    ]
    if woman:
        q += [
          p(f"M-23 {f(-215+rise)} Q-12 {f(-194+rise)} "
            f"-23 {f(-175+rise)}",stroke="#d58998",sw=2),
          p(f"M-18 {f(-240+rise)} Q-12 {f(-220+rise)} "
            f"-12 {f(-161+rise)}",stroke="#c47888",sw=1.5),
          # Short shoulder handbag strapped naturally across near-side torso.
          p(f"M-16 {f(-244+rise)} Q10 {f(-201+rise)} "
            f"19 {f(-151+rise)}",stroke="#79513c",sw=4),
          p(f"M10 {f(-160+rise)} Q30 {f(-169+rise)} "
            f"37 {f(-153+rise)} L38 {f(-118+rise)} "
            f"Q19 {f(-111+rise)} 9 {f(-128+rise)}Z",
            "#a77e60","#5e4d3e",1.7),
        ]
    else:
        q += [
          p(f"M-11 {f(-240+rise)} L-12 {f(hipy-9)}",
            stroke="#a2bbcf",sw=2.2),
          p(f"M-13 {f(-244+rise)} L-2 {f(-234+rise)} "
            f"L10 {f(-244+rise)}",
            stroke="#2e5b82",sw=2)
        ]

    # Neck and collar must physically meet lower jaw.
    q += [
      p(f"M-9 {f(-250+rise)} L-8 {f(-269+rise)} "
        f"Q1 {f(-273+rise)} 12 {f(-267+rise)} "
        f"L12 {f(-245+rise)}Z",skin,INK,1.6),
      p(f"M-12 {f(-249+rise)} Q2 {f(-242+rise)} "
        f"14 {f(-249+rise)}",stroke="#e3b08c",sw=2),
    ]

    # Distinct high-quality SIDE profile from rear skull (left) to nose RIGHT.
    # Jawline near -271, neck starts -269; they overlap instead of floating.
    heady=rise+.6*sin(t*rate*2*pi)
    q += [
      p(f"M-31 {f(-311+heady)} Q-37 {f(-344+heady)} "
        f"-14 {f(-354+heady)} Q13 {f(-363+heady)} "
        f"28 {f(-341+heady)} Q33 {f(-329+heady)} "
        f"31 {f(-318+heady)} L39 {f(-306+heady)} "
        f"L43 {f(-302+heady)} Q44 {f(-298+heady)} "
        f"37 {f(-294+heady)} Q36 {f(-277+heady)} "
        f"16 {f(-269+heady)} Q-7 {f(-265+heady)} "
        f"-25 {f(-284+heady)} Q-33 {f(-295+heady)} "
        f"-31 {f(-311+heady)}Z",skin,INK,2.2),
      # Airy under-chin shade gives 2D volume without pseudo-photorealism.
      p(f"M17 {f(-291+heady)} Q30 {f(-296+heady)} "
        f"37 {f(-295+heady)} Q34 {f(-279+heady)} "
        f"16 {f(-271+heady)}Z","#a36b55","none"),
      # Ear has visible lobe and inner helix, profile correctly pointing right.
      oval(-25,-306+heady,8.0,12,skin,INK,1.4),
      p(f"M-26 {f(-311+heady)} Q-17 {f(-316+heady)} "
        f"-21 {f(-304+heady)} Q-26 {f(-296+heady)} "
        f"-23 {f(-300+heady)}",
        stroke=skinshadow,sw=1.4),
      # True eyebrow, one eye and forward-facing iris.
      p(f"M15 {f(-326+heady)} Q23 {f(-329+heady)} "
        f"29 {f(-325+heady)}",stroke=hair,sw=2.4),
      p(f"M20 {f(-319+heady)} Q26 {f(-323+heady)} "
        f"32 {f(-319+heady)} Q27 {f(-315+heady)} "
        f"20 {f(-319+heady)}Z","#fff4e6",INK,1.2),
      oval(27,-319+heady,2.6,3.0,"#2a2623"),
      oval(26,-320+heady,.9,1.0,"#fff8ee"),
      p(f"M34 {f(-309+heady)} L40 {f(-303+heady)} "
        f"L35 {f(-301+heady)}",
        stroke=skinshadow,sw=1.5),
      p(f"M30 {f(-289+heady)} Q36 {f(-286+heady)} "
        f"40 {f(-291+heady)}",
        stroke="#824b48",sw=1.9),
    ]
    if woman:
        # Wavy side locks and a bun behind skull, plus real earring.
        q += [
          oval(-37,-332+heady,18,19,hair,INK,1.7),
          p(f"M-32 {f(-326+heady)} Q-39 {f(-347+heady)} "
            f"-21 {f(-357+heady)} Q4 {f(-369+heady)} "
            f"26 {f(-350+heady)} Q31 {f(-337+heady)} "
            f"26 {f(-331+heady)} Q11 {f(-338+heady)} "
            f"1 {f(-345+heady)} Q-16 {f(-327+heady)} "
            f"-29 {f(-318+heady)}Z",hair,INK,1.6),
          p(f"M-27 {f(-337+heady)} Q-13 {f(-357+heady)} "
            f"4 {f(-355+heady)}",stroke="#78605b",sw=2),
          oval(-25,-294+heady,2.5,3.4,"#d8b674",INK,1),
          p(f"M36 {f(-288+heady)} q3 3 6 -2",stroke="#b15c62",sw=1.2),
        ]
    else:
        # Cropped textured hair, no back bun. Character easily distinguished.
        q += [
          p(f"M-32 {f(-315+heady)} Q-41 {f(-345+heady)} "
            f"-23 {f(-351+heady)} Q-17 {f(-365+heady)} "
            f"-5 {f(-361+heady)} Q5 {f(-369+heady)} "
            f"14 {f(-360+heady)} Q28 {f(-359+heady)} "
            f"31 {f(-342+heady)} L28 {f(-336+heady)} "
            f"Q19 {f(-350+heady)} 12 {f(-348+heady)} "
            f"Q-6 {f(-333+heady)} -26 {f(-322+heady)}Z",
            hair,INK,1.7),
          p(f"M-25 {f(-347+heady)} Q-12 {f(-360+heady)} "
            f"0 {f(-356+heady)} M4 {f(-357+heady)} "
            f"Q17 {f(-357+heady)} 23 {f(-345+heady)}",
            stroke="#796056",sw=1.7),
        ]

    q.append(arm(True))
    q.append(leg("near",right,False))
    q.append('</g>')
    return ''.join(q)

def preview(t=0.24):
    return body("female",300,650,t=t)
