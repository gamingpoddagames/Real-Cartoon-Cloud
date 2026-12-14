"""Genuine right-facing 2D HUMAN SIDE PROFILE.

Independent silhouette, unlike the previous front-view body with one eye
hidden. Draws face profile with projecting nose, near eye, ear, chin, hair,
neck, natural adult shoulder/hips, bent arms, separate legs and 2D folds.
No 3D model, AI image or unlicensed sprite.
"""
from math import sin
from html import escape

def f(n):return f"{float(n):.2f}"

def figure(x,y,scale=1,kind="male",pose="stand",expression="neutral",
           t=0,shirt=None,skin=None,**kw):
    female=str(kind).lower() in ("female","woman","lady")
    shirt=shirt or ("#913f59" if female else "#527eac")
    shirtshade="#672e46" if female else "#365a80"
    skin=skin or ("#c89273" if female else "#bc8967")
    shade="#a77259" if female else "#925e49"
    pant="#e5d6b7" if female else "#c5a57c"
    ink="#42332d";hair="#302525"
    walk=sin(t*6.8)*12 if pose=="walk" else 0
    nod=sin(t*1.35)*1.6 if pose=="talk" else 0
    talking=expression in ("surprised","talk") or (pose=="talk" and sin(t*9)>0)
    q=[f'<g id="human-{escape(str(kind))}-{escape(str(pose))}" transform="translate({f(x)} {f(y)}) scale({f(scale)})"><g id="side-profile-human-{escape(str(kind))}">',
       '<ellipse cx="1" cy="2" rx="35" ry="7" fill="#34443d" opacity=".14"/>',
       # Rear leg/foot behind pelvis, one knee with bend
       f'<path d="M-9 -136 Q-9 -90 {f(-11-walk*.45)} -63 L{f(-6-walk)} -8" fill="none" stroke="{ink}" stroke-width="21" stroke-linecap="round"/>',
       f'<path d="M-9 -136 Q-9 -90 {f(-11-walk*.45)} -63 L{f(-6-walk)} -8" fill="none" stroke="{pant}" stroke-width="16" stroke-linecap="round"/>',
       f'<path d="M{f(-6-walk-6)} -8 Q{f(1-walk)} -13 {f(29-walk)} -4 L{f(29-walk)} 3 H{f(-12-walk)}Z" fill="{("#96644b" if female else "#ebe5db")}" stroke="{ink}" stroke-width="1.7"/>',
       # Far-side upper arm
       f'<path d="M-10 -224 Q-16 -188 -8 -155" fill="none" stroke="{ink}" stroke-width="16" stroke-linecap="round"/>',
       f'<path d="M-10 -224 Q-16 -188 -8 -155" fill="none" stroke="{skin}" stroke-width="12" stroke-linecap="round"/>',
       # Tall tapered torso/profile view, believable back/abdomen shape
       f'<path d="M-24 -249 Q-6 -260 14 -248 Q26 -234 27 -209 L21 -172 L12 -140 Q-11 -131 -25 -143 Q-30 -170 -28 -203Z" fill="{shirt}" stroke="{ink}" stroke-width="2.6"/>',
       f'<path d="M10 -240 Q22 -209 14 -179 L11 -145 L19 -147 Q31 -191 25 -221Z" fill="{shirtshade}" opacity=".6"/>',
       f'<path d="M-19 -163 Q-2 -156 15 -164" stroke="{shirtshade}" stroke-width="2" fill="none"/>',
       f'<path d="M-12 -210 Q-16 -191 -10 -176" stroke="#e2c5ac" stroke-width="1.5" opacity=".5" fill="none"/>',
       # The front leg slightly in advance, separate knee and foot.
       f'<path d="M9 -135 Q14 -92 {f(13+walk*.5)} -60 L{f(15+walk)} -7" fill="none" stroke="{ink}" stroke-width="22" stroke-linecap="round"/>',
       f'<path d="M9 -135 Q14 -92 {f(13+walk*.5)} -60 L{f(15+walk)} -7" fill="none" stroke="{pant}" stroke-width="17" stroke-linecap="round"/>',
       f'<path d="M{f(15+walk-8)} -8 Q{f(27+walk)} -14 {f(50+walk)} -4 L{f(49+walk)} 3 H{f(8+walk)}Z" fill="{("#96644b" if female else "#ebe5db")}" stroke="{ink}" stroke-width="1.7"/>',
       f'<path d="M-4 -139 Q-4 -110 0 -92 M17 -136 Q22 -111 18 -91" fill="none" stroke="#ad9277" stroke-width="1.3" opacity=".5"/>',
       # Near shoulder, bent elbow, hand and cuff
       ]
    if pose=="wave":
        q += [
          f'<path d="M17 -224 Q30 -267 25 -298" stroke="{ink}" stroke-width="17" fill="none" stroke-linecap="round"/>',
          f'<path d="M17 -224 Q30 -267 25 -298" stroke="{skin}" stroke-width="13" fill="none" stroke-linecap="round"/>',
          f'<path d="M17 -224 L25 -249" stroke="{shirt}" stroke-width="20" fill="none" stroke-linecap="round"/>',
          f'<path d="M25 -303 L21 -325 M28 -305 L29 -329 M31 -304 L37 -324" stroke="{skin}" stroke-width="5.5" stroke-linecap="round"/>']
    elif pose=="talk":
        q += [
          f'<path d="M17 -224 Q28 -185 43 -190 L70 -203" stroke="{ink}" stroke-width="17" fill="none" stroke-linecap="round"/>',
          f'<path d="M17 -224 Q28 -185 43 -190 L70 -203" stroke="{skin}" stroke-width="12" fill="none" stroke-linecap="round"/>',
          f'<path d="M17 -224 L29 -198" stroke="{shirt}" stroke-width="20" fill="none" stroke-linecap="round"/>',
          f'<ellipse cx="73" cy="-204" rx="8" ry="11" fill="{skin}" stroke="{ink}" stroke-width="1.4"/>']
    else:
        q += [
          f'<path d="M15 -222 Q31 -187 22 -154" stroke="{ink}" stroke-width="17" fill="none" stroke-linecap="round"/>',
          f'<path d="M15 -222 Q31 -187 22 -154" stroke="{skin}" stroke-width="12" fill="none" stroke-linecap="round"/>',
          f'<path d="M15 -222 L28 -189" stroke="{shirt}" stroke-width="20" fill="none" stroke-linecap="round"/>',
          f'<ellipse cx="22" cy="-153" rx="8" ry="11" fill="{skin}" stroke="{ink}" stroke-width="1.5"/>']
    # Head with nose pointing RIGHT. Head and neck overlap anatomically.
    q.append(f'<path d="M-10 -252 L-6 -278 L7 -282 L13 -253" fill="{skin}" stroke="{ink}" stroke-width="2"/>')
    head=[
       # Back skull - forehead - nose tip - lip - chin - ear - jaw
       f'<path d="M-30 -311 Q-36 -346 -8 -357 Q20 -361 31 -338 Q34 -326 32 -320 L38 -312 L44 -306 L37 -302 L35 -295 Q31 -282 15 -278 L-11 -287 Q-29 -299 -30 -311Z" fill="{skin}" stroke="{ink}" stroke-width="2.6"/>',
       f'<path d="M17 -339 Q31 -330 31 -322 L37 -310 L31 -304 L29 -291 Q19 -283 11 -281" fill="none" stroke="{shade}" opacity=".78" stroke-width="2"/>',
       f'<path d="M-27 -323 Q-35 -330 -36 -316 Q-34 -306 -25 -308" fill="{skin}" stroke="{ink}" stroke-width="1.5"/>',
       # Hair follows skull from rear and brow; back bun/short hairstyle
       f'<path d="M-31 -321 Q-37 -344 -21 -354 Q-11 -365 4 -363 Q28 -367 34 -341 Q24 -344 21 -354 Q10 -337 0 -343 Q-12 -336 -24 -315Z" fill="{hair}" stroke="{ink}" stroke-width="2"/>',
       '<path d="M-24 -345 Q-16 -359 -3 -354 M5 -359 Q20 -357 24 -348" fill="none" stroke="#796053" stroke-width="1.7"/>',
       f'<path d="M17 -329 Q23 -332 30 -328" fill="none" stroke="{ink}" stroke-width="2.3"/>',
       f'<path d="M24 -321 Q30 -325 34 -322 Q31 -317 24 -318Z" fill="#f5eae0" stroke="{ink}" stroke-width="1.2"/>',
       '<circle cx="29" cy="-321" r="2.6" fill="#302724"/>',
       f'<path d="M35 -312 Q37 -309 39 -308" fill="none" stroke="{shade}" stroke-width="1.8"/>']
    if female:
        head += [
          f'<ellipse cx="-39" cy="-341" rx="19" ry="17" fill="{hair}" stroke="{ink}" stroke-width="1.8"/>',
          f'<path d="M-30 -340 Q-50 -355 -53 -342" stroke="#765a4d" stroke-width="1.6" fill="none"/>',
          '<circle cx="-28" cy="-310" r="3" fill="#d8ae71" stroke="#7d644e" stroke-width="1"/>']
    if talking:
        head += [f'<ellipse cx="34" cy="-294" rx="3.6" ry="5.4" fill="#693e3c" stroke="{ink}" stroke-width="1.2"/>']
    elif expression=="smile":
        head += [f'<path d="M28 -291 Q33 -284 37 -293" fill="none" stroke="#6e4240" stroke-width="1.7"/>']
    else:
        head += [f'<path d="M29 -291 L37 -292" stroke="#784e45" stroke-width="1.6"/>']
    q.append(f'<g transform="rotate({f(nod)} 0 -282)">{"".join(head)}</g>')
    # Side-view strap follows near-side shoulder. Drawn last, not hiding face.
    if female:
        q.append('<path d="M-3 -241 Q12 -206 12 -169" fill="none" stroke="#916449" stroke-width="7"/>')
        q.append(f'<path d="M-9 -170 Q18 -177 27 -162 L25 -115 L-6 -115Z" fill="#9a755b" stroke="{ink}" stroke-width="2"/>')
    else:
        q.append('<path d="M-16 -237 Q6 -213 12 -163" fill="none" stroke="#50505b" stroke-width="7"/>')
    q.append('</g></g>')
    return "".join(q)
