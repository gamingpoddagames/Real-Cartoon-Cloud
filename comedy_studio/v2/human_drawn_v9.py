"""V9 original HAND-DRAWN 2D ADULT HUMAN ART for Real Cartoon.

Art direction: traditional cel-animation — clean ink contours, flat pigment,
small separately drawn cast-shadow patches, expressive key poses, not
extruded polygons, 3D modelling, glossy gradients or generated images.

All geometry is original, authored in SVG vector paths for free offline
raster rendering. Coordinates: feet at (0,0), crown near y=-302,
shoulders near -202, seated hips near -116.
"""
from math import sin, cos, pi

def F(x): return f"{x:.2f}"
def clamp(x): return max(0., min(1., float(x)))
def ease(x):
    x=clamp(x)
    return x*x*(3-2*x)

def defs():
    # Intentionally no gradients, lighting filters, radial glows or 3D shaders.
    return """<defs>
      <pattern id="v9linehatch" width="21" height="20" patternUnits="userSpaceOnUse">
        <path d="M3 16 l9 -2 M15 6 l4 -1" fill="none" stroke="#383f39" stroke-width=".55" opacity=".13"/>
      </pattern>
    </defs>"""

def _hand(hx,hy,skin,ink,gesture=0,marker=None,grip=False):
    """Draw separately articulated palm, finger pads and thumb."""
    s=[f'<g transform="translate({F(hx)} {F(hy)})">']
    if marker:s.append(f'<g id="{marker}">')
    # Fingers curl around a rail/handle in gripping pose; not a 3D blob.
    s.append(f'<path d="M-6 -9 Q1 -13 7 -7 Q10 -3 9 4 Q8 12 1 14 L-7 9 Q-11 1 -6 -9Z" fill="{skin}" stroke="{ink}" stroke-width="1.6"/>')
    if grip:
        s += [f'<path d="M-4 2 Q-8 9 -3 13 M0 2 Q-2 10 3 12 M4 0 Q6 8 7 10" fill="none" stroke="{ink}" stroke-width="1.3" stroke-linecap="round"/>',
              f'<path d="M-4 -5 Q-13 -8 -13 0 Q-12 4 -8 5" fill="none" stroke="{skin}" stroke-width="4" stroke-linecap="round"/>']
    else:
        s += [f'<path d="M-7 4 Q-8 12 -4 14 M-2 6 L-1 14 M4 5 L6 12" fill="none" stroke="{ink}" stroke-width="1.2" stroke-linecap="round"/>',
              f'<path d="M-6 -5 Q-12 -9 -13 -3" fill="none" stroke="{skin}" stroke-width="4" stroke-linecap="round"/>']
    if marker:s.append('</g>')
    s.append('</g>')
    return ''.join(s)

def _arm(sx,sy,ex,ey,hx,hy,skin,shirt,shadow,ink,marker=None,grip=False):
    """Connected shoulder/elbow/wrist geometry. No disconnected line-stick arms."""
    # Sleeve ends before the elbow; arm has distinct forearm, contour shadow.
    s=[f'<path d="M{F(sx)} {F(sy)} Q{F(ex)} {F(ey-5)} {F(ex)} {F(ey)} L{F(hx)} {F(hy)}" fill="none" stroke="{ink}" stroke-width="18" stroke-linecap="round" stroke-linejoin="round"/>',
       f'<path d="M{F(sx)} {F(sy)} Q{F(ex)} {F(ey-5)} {F(ex)} {F(ey)} L{F(hx)} {F(hy)}" fill="none" stroke="{skin}" stroke-width="14" stroke-linecap="round" stroke-linejoin="round"/>',
       f'<path d="M{F(sx)} {F(sy)} Q{F(sx+(ex-sx)*.38)} {F(sy+(ey-sy)*.25)} {F(sx+(ex-sx)*.50)} {F(sy+(ey-sy)*.47)}" fill="none" stroke="{ink}" stroke-width="24" stroke-linecap="round"/>',
       f'<path d="M{F(sx)} {F(sy)} Q{F(sx+(ex-sx)*.38)} {F(sy+(ey-sy)*.25)} {F(sx+(ex-sx)*.50)} {F(sy+(ey-sy)*.47)}" fill="none" stroke="{shirt}" stroke-width="21" stroke-linecap="round"/>',
       f'<path d="M{F(ex+2)} {F(ey+2)} L{F(hx+2)} {F(hy-2)}" stroke="{shadow}" opacity=".44" stroke-width="2" fill="none"/>']
    s.append(_hand(hx,hy,skin,ink,marker=marker,grip=grip))
    return ''.join(s)

def _face(kind,t,voice=0,look=.5,emotion=0,seed=0):
    """Human three-quarter portrait: skull, chin, brow, nose and mouth all inked.

    Facial points use head's *own* coordinates: crown -298, jaw -229.
    NO extra translate(-223) applied; neck stays joined to the body.
    """
    woman=kind=="woman"
    ink="#574539"
    skin="#ca9878" if woman else "#b88664"
    shadow="#a87559" if woman else "#936549"
    light="#e1b193" if woman else "#d5a07b"
    hair="#2b2b2a" if woman else "#332d28"
    gaze=(clamp(look)-.5)*3.5
    blinking=sin(t*1.1+seed*2.7)>.991
    mouth=clamp(voice)
    expressive=clamp(emotion)
    s=['<g id="v9-ink-face">',
       # Side hair behind face, ear: separate layers with restrained flat shading.
       f'<path d="M-28 -279 Q-40 -280 -39 -258 L-32 -236 Q-36 -225 -29 -215 L-17 -222 L30 -245 L34 -277Z" fill="{hair}" stroke="{ink}" stroke-width="1.8"/>',
       f'<path d="M-34 -260 Q-42 -265 -42 -252 Q-40 -243 -34 -245Z" fill="{skin}" stroke="{ink}" stroke-width="1.5"/>',
       # Adult cranium cheek to jaw: not oversized emoji-round head.
       f'<path d="M-29 -274 Q-24 -297 -4 -302 Q20 -304 32 -285 Q41 -269 33 -251 Q27 -235 16 -230 Q4 -221 -7 -228 Q-25 -235 -30 -252Z" fill="{skin}" stroke="{ink}" stroke-width="2.4"/>',
       f'<path d="M20 -285 Q36 -265 28 -247 Q23 -235 13 -232 L10 -239 Q25 -256 20 -285Z" fill="{shadow}" opacity=".72"/>',
       f'<path d="M-27 -259 Q-23 -271 -20 -275 L-18 -265 L-24 -252Z" fill="{light}" opacity=".64"/>',
       # short side planes of nose and chin; no glossy smooth gradient.
       f'<path d="M-1 -255 Q-4 -246 0 -244 L6 -242" fill="none" stroke="{ink}" stroke-width="1.7"/>',
       f'<path d="M4 -243 L10 -244" fill="none" stroke="{light}" stroke-width="1.3"/>',
       f'<path d="M-11 -232 Q0 -226 13 -233" fill="none" stroke="{shadow}" stroke-width="1.1" opacity=".6"/>',
       f'<path d="M-23 -247 L-16 -244 M21 -246 L26 -252" fill="none" stroke="{shadow}" stroke-width="1.8" opacity=".7"/>',
       # Real rooted hair hairline and ink strands (hair does not float).
       f'<path d="M-31 -273 Q-35 -295 -13 -302 Q5 -310 23 -296 Q36 -288 35 -269 Q24 -279 21 -289 Q12 -273 -2 -281 Q-16 -274 -27 -266Z" fill="{hair}" stroke="#242521" stroke-width="1.9"/>',
       '<path d="M-24 -286 Q-12 -299 1 -297 M0 -302 Q17 -304 26 -291 M-15 -280 Q-9 -287 -4 -287" fill="none" stroke="#756558" stroke-width="1.2" opacity=".56"/>']
    if woman:
        s += [f'<path d="M27 -284 Q43 -268 37 -241 Q34 -226 28 -214 L21 -218 Q31 -247 27 -284Z" fill="{hair}" stroke="#242421" stroke-width="1.8"/>',
              '<path d="M28 -276 Q35 -255 27 -231" fill="none" stroke="#796756" stroke-width="1.4" opacity=".62"/>',
              '<circle cx="-34" cy="-250" r="2.6" fill="#bc9d6b" stroke="#715844" stroke-width=".9"/>']
    else:
        s += [f'<path d="M-26 -273 Q1 -289 28 -275" fill="none" stroke="#201f1e" stroke-width="4"/>',
              f'<path d="M-16 -234 Q-1 -225 16 -232" fill="none" stroke="{ink}" stroke-width="1.4" opacity=".48"/>']
    # Facial performance: gaze and brows, not head/spine deformation.
    uplift=2.7*expressive
    s += [f'<path d="M-22 {F(-263+uplift)} Q-14 {F(-267-uplift)} -8 {F(-262+uplift)} M8 {F(-263+uplift)} Q17 {F(-268-uplift)} 24 {F(-263+uplift)}" fill="none" stroke="{ink}" stroke-width="2.5"/>']
    for ex,ey in ((-15,-253),(15,-255)):
        if blinking:
            s.append(f'<path d="M{ex-5} {ey} Q{ex} {ey+2} {ex+5} {ey}" fill="none" stroke="{ink}" stroke-width="1.8"/>')
        else:
            s += [f'<path d="M{ex-6} {ey} Q{ex} {ey-5} {ex+7} {ey-1} Q{ex} {ey+4} {ex-6} {ey}Z" fill="#f2eadd" stroke="{ink}" stroke-width="1.1"/>',
                  f'<circle cx="{F(ex+gaze)}" cy="{ey-1}" r="2.25" fill="#2f3734"/>',
                  f'<circle cx="{F(ex+gaze-.7)}" cy="{ey-1.7}" r=".7" fill="#fff7df"/>']
    if mouth<.10:
        s.append(f'<path d="M-8 -237 Q-1 {F(-235+expressive*1.6)} 8 -237" fill="none" stroke="#774b43" stroke-width="1.8"/>')
    elif mouth<.55:
        s.append(f'<path d="M-7 -237 Q1 -239 9 -237 Q3 {F(-230+mouth*2)} -2 -232Z" fill="#6f3e3c" stroke="#70473f" stroke-width="1.4"/>')
        s.append('<path d="M-5 -235 H7" stroke="#f2d4bb" stroke-width="1.4"/>')
    else:
        h=4+mouth*4
        s.append(f'<path d="M-7 -236 Q0 -238 8 -236 Q7 {F(-232+h)} 1 {F(-232+h)} Q-7 {F(-232+h*.7)} -7 -236Z" fill="#773c3c" stroke="#6a4940" stroke-width="1.4"/>')
        s.append('<path d="M-5 -233 H6" stroke="#e8c8b1" stroke-width="1.5"/>')
    s.append('</g>')
    return ''.join(s)

def actor(x,foot,scale,kind="woman",seated=False,t=0,voice=0,gesture=0,
          seed=0,look=.5,emotion=0,nod_override=None,reach=0,
          target_hand=None,reach_progress=1.,grip_target=None,lift=0,**unused):
    """Draw a 2D adult who actually occupies a seat or stands on a ground plane.

    All hand contacts are world-space. The face is pinned to the neck at y=-219.
    Separate poses and timing are original interpolated drawings, no 3D rig.
    """
    woman=(kind=="woman")
    ink="#55493f"
    skin="#ca9878" if woman else "#b88664"
    shadow="#a87559" if woman else "#936549"
    top="#3e7780" if woman else "#c49966"
    top_shadow="#2e5964" if woman else "#94704e"
    pants="#505b68" if not woman else "#46565a"
    sway=sin(t*.95+seed)*.65+sin(t*1.7+seed*.71)*.3
    breath=sin(t*1.05+seed)*.65
    nod=(sin(t*.85+seed)*1.2+gesture*1.4) if nod_override is None else nod_override
    x,Ft=float(x),float(foot)
    q=[f'<g id="v9-ink-human-{kind}" transform="translate({F(x)} {F(Ft+sway)}) scale({F(scale)})">',
       '<ellipse cx="0" cy="5" rx="55" ry="8" fill="#232b2c" opacity=".15"/>']
    # Lower-body: pelvis/hip to properly hinged knee and grounded shoes.
    if seated:
        for sign in (-1,1):
            hip=sign*22; knee=sign*43; ankle=sign*49
            q += [
                f'<path d="M{hip} -117 Q{sign*38} -97 {knee} -75 L{ankle} -10" fill="none" stroke="{ink}" stroke-width="20" stroke-linecap="round"/>',
                f'<path d="M{hip} -117 Q{sign*38} -97 {knee} -75 L{ankle} -10" fill="none" stroke="{pants}" stroke-width="16" stroke-linecap="round"/>',
                f'<path d="M{sign*45} -73 Q{sign*54} -60 {sign*54} -51" fill="none" stroke="#8c99a1" stroke-width="2.1" opacity=".48"/>',
                f'<path d="M{ankle-10} -5 Q{ankle+10} -9 {ankle+24} -1 L{ankle+20} 3 L{ankle-9} 3Z" fill="#353b3e" stroke="{ink}" stroke-width="1.6"/>']
    else:
        for sign in (-1,1):
            bend=2.5*sin(t*2.25+seed+sign*1.9)
            hip=sign*24;knee=sign*27+bend;ankle=sign*31
            q += [
                f'<path d="M{hip} -119 Q{F(knee)} -91 {F(knee)} -68 L{ankle} -10" fill="none" stroke="{ink}" stroke-width="21" stroke-linecap="round"/>',
                f'<path d="M{hip} -119 Q{F(knee)} -91 {F(knee)} -68 L{ankle} -10" fill="none" stroke="{pants}" stroke-width="17" stroke-linecap="round"/>',
                f'<path d="M{ankle-10} -5 Q{ankle+11} -12 {ankle+23} -1 L{ankle+20} 4 L{ankle-10} 4Z" fill="#363c3e" stroke="{ink}" stroke-width="1.6"/>']
    q.append(f'<g transform="translate({F(sway*.2)} {F(breath)})">')
    # Chest, waist and pelvis shape; two-tone shadow patch follows fabric folds.
    q += [
        f'<path d="M-13 -221 Q-39 -222 -51 -201 Q-57 -168 -45 -131 L-44 -116 Q0 -110 43 -117 L45 -134 Q56 -170 51 -202 Q34 -222 13 -222Z" fill="{top}" stroke="{ink}" stroke-width="2.6"/>',
        f'<path d="M23 -211 Q45 -193 43 -156 L40 -119 L17 -118 Q28 -161 23 -211Z" fill="{top_shadow}" opacity=".76"/>',
        f'<path d="M-42 -198 Q-34 -173 -39 -144 M37 -196 Q31 -175 38 -140" fill="none" stroke="#f1dcc0" stroke-width="2" opacity=".47"/>',
        f'<path d="M-43 -137 Q-6 -127 41 -138" fill="none" stroke="#2d484b" stroke-width="2.2" opacity=".67"/>',
        f'<path d="M-28 -182 Q-15 -170 -16 -158 M17 -178 Q29 -166 25 -153" fill="none" stroke="{top_shadow}" stroke-width="1.4" opacity=".68"/>',
        f'<path d="M-14 -222 L-13 -213 Q0 -203 12 -213 L13 -222Z" fill="{skin}" stroke="{ink}" stroke-width="1.5"/>']
    if woman:
        q += ['<path d="M-18 -217 Q-5 -204 12 -215" fill="none" stroke="#d3b99b" stroke-width="3.3"/>',
              '<path d="M-7 -207 Q5 -184 1 -150" fill="none" stroke="#d1c5a4" stroke-width="2" opacity=".65"/>']
    else:
        q += ['<path d="M-9 -217 V-126" stroke="#ead2b1" stroke-width="2.1" opacity=".60"/>',
              '<path d="M-13 -217 L-1 -208 L11 -217" fill="none" stroke="#71553f" stroke-width="1.4"/>']
        for yy in (-172,-150,-131):q.append(f'<circle cx="-8" cy="{yy}" r="1.7" fill="#6d5643"/>')
    # Two shoulder -> elbow -> hand chains. Contact interpolation is smooth.
    for sign in (-1,1):
        sx=sign*45;sy=-200
        ex=sign*61;ey=-158
        hx=sign*(55+5*sin(t*.75+seed))+ (sign*7*gesture)
        hy=-111-(40*gesture if sign==1 else 0)
        marker=None;grip=False
        if sign==1 and target_hand is not None:
            tx,ty=target_hand
            alpha=ease(reach_progress)
            goalx=(tx-x)/scale
            goaly=(ty-Ft-sway-breath)/scale
            hx=hx*(1-alpha)+goalx*alpha
            hy=hy*(1-alpha)+goaly*alpha
            ex=sx+(hx-sx)*.53+8
            ey=sy+(hy-sy)*.53-11
            marker="v5-grasp-bag"
            grip=True
        elif sign==-1 and grip_target is not None:
            tx,ty=grip_target
            hx=(tx-x)/scale
            hy=(ty-Ft-sway-breath)/scale
            ex=sx+(hx-sx)*.57-7
            ey=sy+(hy-sy)*.50-12
            marker="v8-grip-rail"
            grip=True
        q.append(_arm(sx,sy,ex,ey,hx,hy,skin,top,shadow,ink,marker=marker,grip=grip))
    # Neck-pinned head; all face paths already in full-body coordinates.
    q.append(f'<g transform="rotate({F(nod)} 0 -224)">')
    q.append(_face(kind,t,voice,look,emotion,seed))
    q += ['</g>','</g>','</g>']
    return ''.join(q)
