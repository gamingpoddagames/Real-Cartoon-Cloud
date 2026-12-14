"""Real Look V7 — hand-drawn 2D articulated adult human figures.

Human reference constraints:
- Adult proportions: smaller ~45-unit cranium, 285–313-unit full height.
- Neck attaches behind face; shoulders attach to torso; elbow is actually bent.
- Seated hip, knees and shins make a closed believable chair pose.
- No image generation, traced portraits, paid models, 3D or fixed-frame sprites.
- Angles/poses are modest, grounded by world-space foot and seat coordinates.

The figures are still designed/stylised 2D drawings, not photographs.
"""
from math import sin, cos, atan2, degrees, hypot
from human_life_v8 import face_overpaint, cloth_overpaint, defs as life_defs

def F(x): return f"{x:.2f}"
def clamp(x): return max(0.,min(1.,x))
def smooth(x):
    x=clamp(x); return x*x*(3-2*x)

def defs():
    return life_defs() + """<defs>
    <linearGradient id="h7maleSkin" x1=".06" y1=".12" x2=".9" y2=".8">
      <stop stop-color="#d5a580"/><stop offset=".33" stop-color="#ba825f"/>
      <stop offset=".78" stop-color="#a27053"/><stop offset="1" stop-color="#80543c"/></linearGradient>
    <linearGradient id="h7femaleSkin" x1=".08" y1=".11" x2=".92" y2=".8">
      <stop stop-color="#dbac87"/><stop offset=".35" stop-color="#c69170"/>
      <stop offset=".74" stop-color="#ab7457"/><stop offset="1" stop-color="#8c6148"/></linearGradient>
    <linearGradient id="h7maleShirt" x1=".02" y1=".2" x2="1" y2=".91">
      <stop stop-color="#e3c18d"/><stop offset=".42" stop-color="#c69e6b"/>
      <stop offset=".84" stop-color="#99754f"/><stop offset="1" stop-color="#77593f"/></linearGradient>
    <linearGradient id="h7femaleDress" x1=".05" y1=".15" x2=".94" y2=".86">
      <stop stop-color="#93b6ab"/><stop offset=".32" stop-color="#477f80"/>
      <stop offset=".73" stop-color="#315e6c"/><stop offset="1" stop-color="#254453"/></linearGradient>
    <linearGradient id="h7pants" x1=".2" y1="0" x2="1" y2="1">
      <stop stop-color="#68727a"/><stop offset=".5" stop-color="#444d5b"/>
      <stop offset="1" stop-color="#2a343f"/></linearGradient>
    <linearGradient id="h7hair" x1="0" y1="0" x2="1" y2=".9">
      <stop stop-color="#585044"/><stop offset=".3" stop-color="#292927"/>
      <stop offset=".8" stop-color="#1c2020"/><stop offset="1" stop-color="#151b1b"/></linearGradient>
    <linearGradient id="h7shoe" x1="0" y1="0" x2=".8" y2="1">
      <stop stop-color="#585b58"/><stop offset=".8" stop-color="#282e31"/></linearGradient>
    <pattern id="h7weave" width="9" height="10" patternUnits="userSpaceOnUse">
      <path d="M0 0 l7 2 M2 7 l6 -2" stroke="#fff7d9" stroke-width=".5" opacity=".14"/></pattern>
    </defs>"""

def face(gender,t,voice,seed):
    """Three-quarter visage with anatomical eye lines and small hinged jaw."""
    skin="url(#h7femaleSkin)" if gender=="woman" else "url(#h7maleSkin)"
    mouth=1.5+5.7*voice
    blink=sin(t*1.17+seed*2.11)>.991
    brow=voice*1.3
    q=[
       # rounded cranium with cheek/jaw contour and separate ear
       f'<path d="M-28 -265 Q-31 -282 -12 -294 Q9 -301 29 -281 Q38 -266 30 -244 Q22 -232 7 -226 Q-5 -221 -17 -232 Q-32 -242 -28 -265Z" fill="{skin}" stroke="#715342" stroke-width="1.4"/>',
       f'<path d="M-29 -257 Q-39 -263 -39 -250 Q-38 -240 -29 -244Z" fill="{skin}" stroke="#79583f" stroke-width="1.5"/>',
       '<path d="M-23 -261 Q-17 -279 -3 -283" stroke="#f1c09a" stroke-width="3" opacity=".40" fill="none"/>',
       '<path d="M21 -259 Q23 -244 11 -236" stroke="#784f40" opacity=".36" stroke-width="2" fill="none"/>',
       # hairline and broken hair groups to avoid a flat black helmet
       '<path d="M-29 -262 Q-33 -288 -12 -296 Q3 -308 20 -293 Q33 -288 34 -265 L29 -268 Q16 -277 14 -285 Q2 -271 -14 -276 L-28 -263Z" fill="url(#h7hair)" stroke="#27251f" stroke-width="1.8"/>',
       '<path d="M-23 -284 Q-5 -299 13 -286 M-12 -292 Q2 -299 19 -287" stroke="#837568" stroke-width="2.2" fill="none" opacity=".34"/>']
    if gender=="woman":
        q.extend([
            '<path d="M27 -281 Q45 -266 39 -245 Q42 -229 29 -216 Q22 -219 25 -226 Q31 -253 27 -281Z" fill="url(#h7hair)"/>',
            '<path d="M32 -249 Q30 -232 25 -219" stroke="#766250" stroke-width="1.8" fill="none" opacity=".65"/>',
            '<circle cx="-30" cy="-250" r="2.5" fill="#ccaa6d"/>'])
    # face angled to camera-right slightly, correct gaze relative to eyes
    q.extend([
      f'<path d="M-20 {F(-259-brow)} Q-14 {F(-262-brow)} -7 {F(-260-brow)} M7 {F(-263-brow)} Q16 {F(-267-brow)} 23 {F(-263-brow)}" stroke="#453326" stroke-width="2.3" fill="none"/>'
    ])
    for eye_x,ry in ((-12,-251),(15,-253)):
        if blink:
            q.append(f'<path d="M{eye_x-5} {ry} Q{eye_x} {ry+2} {eye_x+6} {ry-1}" stroke="#5f4838" stroke-width="2.2" fill="none"/>')
        else:
            q.extend([
                f'<path d="M{eye_x-6} {ry} Q{eye_x} {ry-5} {eye_x+6} {ry}" fill="#eee5d8" stroke="#735747" stroke-width="1.4"/>',
                f'<ellipse cx="{eye_x+1}" cy="{ry-1}" rx="2.7" ry="3.4" fill="#363e3c"/>',
                f'<circle cx="{eye_x+.4}" cy="{ry-2}" r="1.1" fill="#fff5dc"/>'])
    q+=['<path d="M1 -255 Q-3 -244 1 -243 L6 -242" stroke="#875c45" stroke-width="1.7" fill="none"/>',
        '<path d="M4 -238 Q12 -237 16 -241" stroke="#8c594c" stroke-width="1.2" fill="none" opacity=".7"/>',
        f'<path d="M-6 -236 Q1 {F(-235-mouth*.4)} 8 -235 Q5 {F(-234+mouth)} 0 {F(-234+mouth)} Q-5 {F(-234+mouth)} -6 -236Z" fill="#743f3e" stroke="#895445" stroke-width="1"/>',
        '<path d="M-21 -242 L-15 -240 M17 -240 L23 -244" stroke="#bf8a72" stroke-width="1.3" fill="none" opacity=".42"/>']
    return ''.join(q)

def _jointed_arm(sx,sy,elbowx,elbowy,handx,handy,skin,sleeve,color,hand_marker=None):
    q=[]
    q.append(f'<path d="M{F(sx)} {F(sy)} Q{F((sx+elbowx)/2)} {F((sy+elbowy)/2)} {F(elbowx)} {F(elbowy)} L{F(handx)} {F(handy)}" fill="none" stroke="#534b43" stroke-width="17" stroke-linejoin="round" stroke-linecap="round"/>')
    q.append(f'<path d="M{F(sx)} {F(sy)} Q{F((sx+elbowx)/2)} {F((sy+elbowy)/2)} {F(elbowx)} {F(elbowy)} L{F(handx)} {F(handy)}" fill="none" stroke="{skin}" stroke-width="13" stroke-linejoin="round" stroke-linecap="round"/>')
    q.append(f'<path d="M{F(sx)} {F(sy)} L{F(sx+(elbowx-sx)*.4)} {F(sy+(elbowy-sy)*.4)}" fill="none" stroke="{sleeve}" stroke-width="22" stroke-linecap="round"/>')
    q.append(f'<path d="M{F(sx)} {F(sy)} L{F(sx+(elbowx-sx)*.4)} {F(sy+(elbowy-sy)*.4)}" fill="none" stroke="#e5d3ba" opacity=".24" stroke-width="3"/>')
    if hand_marker:
        q.append(f'<g id="{hand_marker}">')
    q.append(f'<ellipse cx="{F(handx)}" cy="{F(handy)}" rx="9" ry="12" fill="{skin}" stroke="#8b6350" stroke-width="1.2"/>')
    # subtle individual fingers; hand has visible wrist, thumb and joined knuckles
    q.append(f'<path d="M{F(handx-7)} {F(handy+4)} Q{F(handx-10)} {F(handy+10)} {F(handx-3)} {F(handy+14)} M{F(handx+2)} {F(handy+7)} L{F(handx+3)} {F(handy+13)} M{F(handx+6)} {F(handy+6)} L{F(handx+7)} {F(handy+12)}" fill="none" stroke="#91684d" stroke-width="1.6" stroke-linecap="round"/>')
    if hand_marker:q.append('</g>')
    return ''.join(q)

def actor(x,foot,scale,kind="woman",seated=False,t=0,voice=0,gesture=0,seed=0,reach=0,lift=0,target_hand=None,look=.5,nod_override=None,reach_progress=1.0,grip_target=None,emotion=0):
    """World-anchored figure; target_hand=(world_x,world_y) for physical bag contact."""
    woman=kind=="woman"
    skin="url(#h7femaleSkin)" if woman else "url(#h7maleSkin)"
    top="#427b81" if woman else "#c89c6b"
    top_gradient="url(#h7femaleDress)" if woman else "url(#h7maleShirt)"
    sway=.85*sin(t*.8+seed)+.5*sin(t*1.8+seed)
    breathe=1.0*sin(t*1.1+seed)
    blink=sin(t*1.17+seed*2.11)>.991
    nod=(1.4*sin(t*.9+seed)+gesture*1.6) if nod_override is None else nod_override
    # For dialogue the shoulder right faces the adjacent handbag; eyes follow it.
    q=[f'<g id="v7-human-{kind}" transform="translate({F(x)} {F(foot+sway)}) scale({F(scale)})">',
       '<ellipse cx="2" cy="4" rx="51" ry="9" fill="#2b3231" opacity=".19"/>']
    if seated:
        # Correct seated joint chain: hips at (-/+21,-118), knee at (-/+40,-78),
        # ankle under knee at (-/+40,-13), grounded shoes at 0.
        for sign in (-1,1):
            k=sign*42
            q.extend([
             f'<path d="M{sign*21} -119 Q{sign*31} -95 {k} -77 L{sign*48} -22" stroke="#28323a" stroke-width="21" stroke-linecap="round" fill="none"/>',
             f'<path d="M{sign*21} -119 Q{sign*31} -95 {k} -77 L{sign*48} -22" stroke="url(#h7pants)" stroke-width="17" stroke-linecap="round" fill="none"/>',
             f'<path d="M{sign*48} -23 L{sign*50} -3" stroke="#4b5662" stroke-width="16" stroke-linecap="round"/>',
             f'<path d="M{sign*50-10} -4 Q{sign*50+17} -11 {sign*50+30} 1Z" fill="url(#h7shoe)" stroke="#252e31" stroke-width="2"/>',
            ])
    else:
        for sign in (-1,1):
            step=sign*3*sin(t*3.3+seed)
            hipx=sign*23
            kneex=sign*29+step
            q.extend([
             f'<path d="M{hipx} -115 Q{F(kneex)} -78 {F(kneex)} -61 L{sign*34} -9" stroke="#26333c" stroke-width="23" stroke-linecap="round" fill="none"/>',
             f'<path d="M{hipx} -115 Q{F(kneex)} -78 {F(kneex)} -61 L{sign*34} -9" stroke="url(#h7pants)" stroke-width="19" stroke-linecap="round" fill="none"/>',
             f'<path d="M{sign*34-8} -8 Q{sign*34+16} -14 {sign*34+25} 1 L{sign*34-10} 2Z" fill="url(#h7shoe)" stroke="#222e35" stroke-width="2"/>'])
    # Jacket/dress uses actual shoulder, waist and hip contour instead of a box.
    q.append(f'<g transform="translate({F(sway*.35)} {F(breathe)})">')
    q.append(f'<path d="M-12 -222 Q-40 -221 -54 -202 Q-59 -165 -48 -131 L-47 -119 Q1 -104 48 -121 L48 -133 Q56 -169 52 -204 Q35 -225 14 -222Z" fill="{top_gradient}" stroke="#4c514c" stroke-width="2.4"/>')
    q += [
       '<path d="M-35 -208 Q-29 -175 -35 -144 M38 -207 Q29 -173 37 -144" stroke="#f7dfbd" opacity=".27" stroke-width="3" fill="none"/>',
       '<path d="M-47 -138 Q-6 -130 48 -140" stroke="#314746" stroke-width="2" fill="none" opacity=".7"/>',
       '<path d="M-46 -130 L-37 -119 M46 -129 L37 -118" stroke="#26424b" stroke-width="3" opacity=".8"/>',
       '<path d="M-48 -178 Q-38 -151 -45 -132 M42 -171 Q36 -144 42 -136" stroke="#304445" stroke-width="1.7" fill="none" opacity=".5"/>',
       '<path d="M-44 -198 Q-30 -205 -16 -201 M18 -203 Q40 -206 47 -193" stroke="#fff1d0" opacity=".35" stroke-width="2.4" fill="none"/>',
       '<path d="M-47 -187 Q-3 -168 48 -188" fill="none" stroke="#dbcdb6" stroke-width="1.2" opacity=".18"/>',
       '<path d="M-45 -211 H45 V-120 H-45Z" fill="url(#h7weave)" opacity=".24"/>',
       f'<path d="M-13 -230 L-12 -213 Q-3 -203 12 -212 L12 -231Z" fill="{skin}" stroke="#8b6650" stroke-width="1.5"/>',
      ]
    if woman:
        q += [
          '<path d="M-20 -214 Q-5 -204 10 -214" fill="none" stroke="#e4cbaa" stroke-width="4"/>',
          '<path d="M-5 -211 Q4 -181 1 -149" fill="none" stroke="#c4bc9b" stroke-width="3.2" opacity=".6"/>',
          '<path d="M19 -203 Q29 -167 27 -129" stroke="#244856" stroke-width="2" opacity=".7" fill="none"/>',
        ]
    else:
        q += ['<path d="M-8 -220 V-123" stroke="#e9d7b5" opacity=".48" stroke-width="2.4"/>',
              '<path d="M-13 -218 L-1 -207 L12 -218" stroke="#835f4d" stroke-width="2.1" fill="none"/>']
        for y in (-180,-153,-128):
            q.append(f'<circle cx="-7" cy="{y}" r="2.1" fill="#745e4b"/>')
    # Fabric depth follows anatomical seams and remains stable across frames.
    q.append(cloth_overpaint(kind,t,seed,react=gesture))
    # Arms: right hand can physically connect to bag handle at a world coordinate.
    for sign in (-1,1):
        shoulder=sign*45
        sy=-202
        elbow=sign*(59+gesture*5)
        ey=-156
        handx=sign*(50+9*sin(t*.8+seed)) + (14*gesture if sign==1 else -8*reach)
        handy=-117-(45*gesture if sign==1 else 3*reach)-(25*lift if sign==1 else 0)
        marker=None
        if target_hand is not None and sign==1:
            target_world_x,target_world_y=target_hand
            target_local_x=(target_world_x-x)/scale
            target_local_y=(target_world_y-foot-sway-breathe)/scale
            alpha=smooth(reach_progress)
            handx=handx*(1-alpha)+target_local_x*alpha
            handy=handy*(1-alpha)+target_local_y*alpha
            # A bent elbow follows the anatomical arc from shoulder to target.
            elbow=(shoulder+handx)*.52+9
            ey=(sy+handy)*.5-13
            marker="v5-grasp-bag"
        elif grip_target is not None and sign==-1:
            grip_x,grip_y=grip_target
            handx=(grip_x-x)/scale
            handy=(grip_y-foot-sway-breathe)/scale
            elbow=(shoulder+handx)*.53-8
            ey=(sy+handy)*.5-10
            marker="v8-grip-rail"
        q.append(_jointed_arm(shoulder,sy,elbow,ey,handx,handy,skin,top_gradient,top,marker))
    # Face pivots independently around the neck, never floats away.
    q.append(f'<g transform="rotate({F(nod)} 0 -228)">')
    q.append(face(kind,t,voice,seed))
    q.append(face_overpaint(kind,t,voice,seed,look=look,react=emotion))
    q.extend(['</g>', '</g>', '</g>'])
    return ''.join(q)
