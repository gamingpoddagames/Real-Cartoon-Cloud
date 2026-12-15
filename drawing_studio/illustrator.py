"""Real Cartoon: no-cost, extensible 2D illustration/animation plug-in.

Drawing reference: believable 6.5–7-head adult proportions, restrained
cel-shading and clean expressive line work, matching the character-sheet brief.
Not a 3D engine or AI image generation. Generates editable SVG and PNG.
Every object is 2D scene geometry; no sprites copied from reference images.

Extensible categories: human, bus, tree, house, dog, tuk, bench, plant,
streetlamp, cloud, shop. Objects may be placed by episode JSON or by code.
"""
from __future__ import annotations
import argparse
import json
from html import escape
from math import sin, cos, pi
from pathlib import Path

W,H=1280,720
INK="#322b29"; SHADE="#594438"
ASSETS={}

def register(name):
    def deco(fn):
        if name in ASSETS: raise ValueError(f"Duplicate asset {name}")
        ASSETS[name]=fn
        return fn
    return deco

def f(v): return f"{float(v):.2f}"
def clip(t):return max(0.,min(1.,t))
def eased(t): t=clip(t);return t*t*(3-2*t)
def g(x,y,scale=1,body="",id="",flip=False):
    flipattr="-1 1" if flip else "1 1"
    return f'<g id="{escape(id)}" transform="translate({f(x)} {f(y)}) scale({f(scale)}) scale({flipattr})">{body}</g>'
def path(d,fill="none",stroke=INK,sw=2,extra=""):
    return f'<path d="{d}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}" stroke-linecap="round" stroke-linejoin="round" {extra}/>'
def ell(x,y,rx,ry,fill,stroke="none",sw=1):
    return f'<ellipse cx="{f(x)}" cy="{f(y)}" rx="{f(rx)}" ry="{f(ry)}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}"/>'
def rect(x,y,w,h,fill,stroke="none",sw=1,rx=0):
    return f'<rect x="{f(x)}" y="{f(y)}" width="{f(w)}" height="{f(h)}" rx="{f(rx)}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}"/>'
def line(x1,y1,x2,y2,stroke=INK,sw=2,opacity=1):
    return f'<path d="M{f(x1)} {f(y1)} L{f(x2)} {f(y2)}" fill="none" stroke="{stroke}" stroke-width="{f(sw)}" opacity="{f(opacity)}" stroke-linecap="round"/>'

def defs():
    return """<defs>
    <linearGradient id="sky2d" x2="0" y2="1"><stop stop-color="#8ac5de"/><stop offset=".62" stop-color="#d9e7d5"/><stop offset="1" stop-color="#f8e0bd"/></linearGradient>
    <linearGradient id="street2d" x2="0" y2="1"><stop stop-color="#697477"/><stop offset="1" stop-color="#434e56"/></linearGradient>
    <linearGradient id="glass2d" x2="0.1" y2="0" x1=".8" y1="1"><stop stop-color="#c2e0dc"/><stop offset=".35" stop-color="#6196a7"/><stop offset="1" stop-color="#315469"/></linearGradient>
    <pattern id="inkGrain" width="21" height="23" patternUnits="userSpaceOnUse"><path d="M5 11 l5 -1 M15 19 l3 -1" stroke="#645d57" opacity=".055" stroke-width=".7"/></pattern>
    </defs>"""

@register("human")
def human(x=0,y=0,scale=1,kind="male",pose="stand",view="threequarter",
          expression="neutral",t=0,shirt=None,skin=None,**kw):
    """Articulated original adult 2D figures. Local ground is (0,0)."""
    female=kind.lower() in ("female","woman","lady")
    skin=skin or ("#c89273" if female else "#bc8967")
    skinlight="#e2b392" if female else "#d5a47b"
    skinshadow="#a46e59" if female else "#966d54"
    shirt=shirt or ("#913f59" if female else "#527eac")
    darker="#642d43" if female else "#365a80"
    light="#ba7185" if female else "#7a9fbe"
    pants="#f0dfb9" if female else "#c5a57c"
    pantshade="#c1ae8f" if female else "#977d5b"
    hair="#292524" if female else "#302521"
    # V19 human joint rig replaces stiff walk / seated / rail sketches.
    # Keep original reference-sheet stand drawings independently editable.
    if pose in ("walk", "sit", "hold_rail"):
        from motion_v19 import actor as natural_actor
        return natural_actor(x,y,scale,kind,pose,view,t,expression,shirt,skin)
    side=(view=="side")
    front=(view=="front")
    if side:
        from side_profile import figure as proper_side_figure
        return proper_side_figure(x,y,scale,kind,pose,expression,t,shirt,skin)
    stroke="#43312b"
    swing=sin(t*6)*5 if pose=="walk" else 0
    talking=pose=="talk" or expression in ("talk","surprised")
    head_turn=sin(t*1.9)*1.8 if talking else 0
    glance=1.9*sin(t*1.15) if pose in ("talk","wave") else 0
    torso=sin(t*1.6)*1.2
    q=[ell(2,3,44,8,"#1f2927",stroke="none"),
       # full legs from hips through properly hinged knees to shoes
       path(f"M-18 -139 Q-29 -83 {-27+swing:.2f} -49 L{-27+swing:.2f} -11",pants,stroke,24),
       path(f"M18 -139 Q24 -81 {26-swing:.2f} -48 L{28-swing:.2f} -10",pants,stroke,24),
       path("M-17 -130 Q-29 -96 -30 -77",stroke=pantshade,sw=2.3),
       path("M22 -127 Q25 -97 26 -79",stroke=pantshade,sw=2.2),
       path(f"M{-27+swing-11:.2f} -8 Q{-27+swing+9:.2f} -12 {-27+swing+22:.2f} -2 L{-27+swing+19:.2f} 4 L{-27+swing-10:.2f} 4 Z",
            "#e9e6dc" if not female else "#9b694e",stroke,1.7),
       path(f"M{28-swing-11:.2f} -8 Q{28-swing+8:.2f} -12 {28-swing+23:.2f} -2 L{28-swing+21:.2f} 4 L{28-swing-10:.2f} 4 Z",
            "#e9e6dc" if not female else "#9b694e",stroke,1.7),
       # torso: real shoulders taper to rib cage and hips, not a cylinder
       path("M-16 -252 Q-45 -256 -56 -228 L-52 -181 Q-48 -153 -38 -139 Q0 -131 40 -141 Q52 -178 54 -226 Q42 -254 16 -253 Z",shirt,stroke,2.3),
       path("M20 -243 Q45 -233 43 -188 L36 -146 L16 -143 Q23 -191 20 -243Z",darker,stroke="none"),
       path("M-39 -226 Q-32 -205 -35 -188 M37 -223 Q30 -205 34 -190",stroke=light,sw=2.1,extra='opacity=".67"'),
       path("M-38 -157 Q-3 -153 38 -158",stroke=darker,sw=2),
       path("M-15 -252 L-12 -239 Q-1 -229 13 -240 L16 -252",skin,stroke,1.7)]
    if female:
        q.extend([path("M-22 -243 Q-7 -229 9 -241",stroke="#e6c8b3",sw=3.4),
                  path("M-1 -239 L-3 -146",stroke="#d3a4a5",sw=1.8),
                  path("M-42 -163 Q-7 -155 38 -165",stroke="#5d293c",sw=2)])
    else:
        q.extend([path("M-10 -240 V-148",stroke="#c0d7e6",sw=2.2),
                  path("M-10 -241 L-1 -231 L10 -242",stroke="#254e70",sw=2.5),
                  rect(20,-221,18,17,shirt,darker,1.2,1)])
        for cy in (-214,-194,-175,-157): q.append(ell(-10,cy,1.7,1.7,"#d9d9c6"))
    # sleeves and forearms are connected chains, not free-floating hand circles
    def arm(sign,up=False,point=False):
        sx=sign*45;sy=-226
        if up:
            ex=sign*66;ey=-287;hx=sign*57;hy=-343
        elif point:
            ex=sign*65;ey=-180;hx=sign*104;hy=-182
        elif pose=="walk":
            ex=sign*52;ey=-187;hx=sign*(49+swing*sign*.75);hy=-158
        else:
            ex=sign*61;ey=-188;hx=sign*53;hy=-153
        elems=[
            path(f"M{f(sx)} {f(sy)} Q{f(ex)} {f(ey)} {f(hx)} {f(hy)}",stroke=stroke,sw=16),
            path(f"M{f(sx)} {f(sy)} Q{f(ex)} {f(ey)} {f(hx)} {f(hy)}",stroke=skin,sw=12),
            path(f"M{f(sx)} {f(sy)} L{f((sx+ex)/2)} {f((sy+ey)/2)}",stroke=stroke,sw=22),
            path(f"M{f(sx)} {f(sy)} L{f((sx+ex)/2)} {f((sy+ey)/2)}",stroke=shirt,sw=18),
            ell(hx,hy,8,10,skin,stroke,1.3),
            path(f"M{f(hx-4)} {f(hy+6)} L{f(hx-3)} {f(hy+12)} M{f(hx+1)} {f(hy+6)} L{f(hx+2)} {f(hy+11)}",stroke=skinshadow,sw=1)]
        if up: elems.append(path(f"M{f(hx-7)} {f(hy-3)} L{f(hx-10)} {f(hy-23)} M{f(hx+1)} {f(hy-7)} L{f(hx+3)} {f(hy-25)} M{f(hx+6)} {f(hy-3)} L{f(hx+11)} {f(hy-21)}",stroke=skin,sw=5))
        return "".join(elems)
    q.append(arm(-1,up=(pose=="rail")))
    q.append(arm(1,up=(pose=="wave"),point=(pose=="talk")))
    # little belt detail, watch, bag/crossbody strap
    if female:
        q.append(path("M-42 -136 Q0 -128 41 -136",stroke="#b38b6d",sw=4))
        q.append(path("M-23 -239 Q7 -189 25 -141",stroke="#81503d",sw=9))
        q.append(path("M-22 -240 Q7 -189 26 -140",stroke="#d0a17e",sw=4))
        q.append(path("M24 -149 Q55 -149 62 -138 L64 -105 Q38 -98 22 -114Z","#94694f",stroke,2))
        q.append(path("M28 -139 Q43 -134 56 -141",stroke="#b48a6f",sw=2))
    else:
        q.append(path("M-23 -247 Q5 -203 23 -163",stroke="#34323a",sw=9))
        q.append(path("M-23 -247 Q5 -203 23 -163",stroke="#636975",sw=3))
    # human head in same coordinate frame as shoulders: no shifted floating skulls
    head=[]
    head.append(path("M-32 -310 Q-38 -335 -19 -346 Q0 -357 22 -343 Q35 -330 31 -307 L23 -292 Q9 -279 -6 -282 Q-29 -290 -32 -310Z",skin,stroke,2.6))
    head.append(path("M23 -326 Q32 -312 24 -295 Q17 -286 9 -285",skinshadow,stroke="none"))
    head.append(path("M-31 -317 Q-38 -321 -40 -309 Q-38 -301 -31 -304",skin,stroke,1.6))
    # hair composition changes for man/woman, side/front drawing modes
    if female:
        head.append(ell(34,-338,19,18,hair,stroke,2))
        head.append(path("M-34 -327 Q-38 -348 -22 -354 Q2 -366 22 -350 Q33 -340 31 -321 Q16 -330 12 -346 Q-2 -335 -17 -337 L-33 -319Z",hair,stroke,1.6))
        head.append(path("M-28 -339 Q-13 -350 1 -350 M10 -346 Q22 -340 24 -329",stroke="#765c53",sw=2))
        head.append(path("M-32 -316 Q-38 -302 -31 -289",stroke=hair,sw=4))
    else:
        head.append(path("M-33 -329 Q-39 -349 -25 -355 Q-19 -366 -4 -362 Q14 -368 22 -355 Q36 -352 33 -328 L28 -323 Q21 -336 17 -344 Q8 -333 -1 -339 Q-15 -330 -29 -318Z",hair,stroke,1.5))
        head.append(path("M-29 -345 Q-24 -359 -11 -355 M-9 -357 Q-1 -361 6 -355 M13 -356 Q25 -351 25 -340",stroke="#7f6152",sw=2.1))
        head.append(path("M-20 -290 Q-5 -279 12 -286",stroke="#7a574b",sw=1.4,extra='opacity=".55"'))
    browy=-326 + (2.6 if expression=="surprised" else 0)
    if side:
        head.append(path(f"M2 {f(browy)} Q12 {f(browy-4)} 24 {f(browy)}",stroke=stroke,sw=2.5))
        head.append(ell(17,-315,4.4,3.6,"#f5ece1",stroke,1.2))
        head.append(ell(18+glance*.3,-315,2,2.4,"#312d2b"))
        head.append(path("M23 -317 Q29 -308 23 -305",stroke="#8e594e",sw=1.8))
    else:
        for eye_x in (-13,14):
            head.append(path(f"M{f(eye_x-7)} {f(browy)} Q{f(eye_x)} {f(browy-3)} {f(eye_x+7)} {f(browy)}",stroke=stroke,sw=2.4))
            blink=sin(t*.93+(2 if female else 1))>.996
            if blink:
                head.append(line(eye_x-5,-315,eye_x+5,-315,stroke,2))
            else:
                head.append(ell(eye_x,-314,6.1,4.2,"#fff9ec",stroke,1.4))
                head.append(ell(eye_x+glance*.2,-314,2.7,3.3,"#36302b"))
                head.append(ell(eye_x+glance*.2-1,-316,1.1,1.2,"#faf4e4"))
        head.append(path("M0 -314 Q-3 -303 4 -301 L9 -301",stroke="#966452",sw=1.8))
    if expression in ("talk","surprised") or (pose=="talk" and sin(t*10)>0):
        head.append(ell(4,-293,6,7 if expression=="surprised" else 4,"#673d3c",stroke,1.4))
        head.append(path("M-1 -293 L9 -293",stroke="#fff0e3",sw=1.4))
    elif expression=="smile":
        head.append(path("M-7 -295 Q2 -287 13 -295",stroke="#793e3f",sw=2.6))
    elif expression=="angry":
        head.append(path("M-8 -293 Q1 -298 13 -293",stroke="#7e4f40",sw=2))
    else:
        head.append(path("M-5 -294 Q3 -291 12 -294",stroke="#8f554a",sw=1.8))
    if view=="threequarter":
        # Project the near cheek and silhouette to reveal a true off-axis
        # 3/4 facing pose (not identical to frontal drawing).
        head.append(path("M19 -329 Q33 -320 29 -307 Q27 -294 16 -288",
                         stroke=skinshadow,sw=2.1,extra='opacity=".8"'))
        head.append(path("M3 -314 Q9 -306 11 -301",
                         stroke="#936954",sw=1.6))
    # Neck->head pivot at y=-284. Optional head movement affects head only.
    q.append(f'<g transform="translate(0 26) rotate({f(head_turn)} 0 -310)">{"".join(head)}</g>')
    return g(x,y,scale,"".join(q),id="human-"+escape(kind)+"-"+escape(pose))

@register("cloud")
def cloud(x=0,y=0,scale=1,t=0,**kw):
    q=ell(0,0,57,18,"#f8f4ea")+ell(-21,-11,28,19,"#fff9f0")+ell(20,-14,32,24,"#fff9ef")
    q+=path("M-43 13 Q0 22 47 12",stroke="#b0cbd0",sw=1.5)
    return g(x+sin(t*.11)*8,y,scale,q,id="cloud")

@register("tree")
def tree(x=0,y=0,scale=1,t=0,**kw):
    q=ell(5,6,70,12,"#53614b")
    q+=path("M-16 0 Q-18 -83 -11 -168 L2 -173 Q6 -96 16 0 Z","#79513b","#49372f",3)
    q+=path("M-7 -101 Q-46 -151 -58 -151 M0 -136 Q40 -176 49 -197",stroke="#694530",sw=8)
    for dx,dy,s,c in [(-55,-179,.88,"#437f62"),(5,-221,1.08,"#4f9270"),(54,-178,.95,"#619c76"),(-17,-173,.88,"#78ad7f")]:
        k=sin(t*1.1+dx*.04)*3
        q+=ell(dx+k,dy,53*s,42*s,c,"#35644c",2.4)
        q+=path(f"M{f(dx-37)} {f(dy-7)} Q{f(dx)} {f(dy-27)} {f(dx+29)} {f(dy-6)}",stroke="#a2cb8a",sw=2,extra='opacity=".65"')
        for i in range(8):
            q+=ell(dx+k-29+(i*17)%68,dy-18+(i*23)%36,3.3,2.3,"#a9cd8d")
    return g(x,y,scale,q,id="tree")

@register("house")
def house(x=0,y=0,scale=1,t=0,color="#c6b5a0",**kw):
    q=rect(-98,-150,196,151,color,"#6b6159",3)
    q+=path("M-118 -154 L0 -226 L118 -154Z","#836e5f","#584c42",4)
    q+=path("M-103 -156 L0 -218 L103 -156",stroke="#c6a793",sw=2)
    q+=rect(-93,-144,185,138,"url(#inkGrain)")
    q+=rect(-28,-94,57,94,"#7f6755","#584a40",3)
    q+=ell(18,-46,3,3,"#e8d69c")
    for xx in (-75,54):
        q+=rect(xx,-115,30,40,"#47677a","#f1e2c4",5)
        q+=line(xx+15,-115,xx+15,-75,"#d1d8d2",2)
        q+=line(xx,-96,xx+30,-96,"#d1d8d2",2)
    q+=path("M-105 0 H105",stroke="#80756a",sw=5)
    return g(x,y,scale,q,id="house")

@register("shop")
def shop(x=0,y=0,scale=1,t=0,name="KADÉ",**kw):
    q=house(0,0,1,color="#b2aaa0")
    q+=rect(-101,-172,202,29,"#4f756d","#485a56",3,4)
    q+=rect(-83,-157,166,28,"#dfc3a2")
    q+=path("M-90 -135 L97 -135 L83 -107 L-77 -107Z","#b87c64","#764d46",2)
    q+=rect(-84,-98,43,71,"#53818c","#d8d6bd",4)
    return g(x,y,scale,q,id="shop")

@register("streetlamp")
def streetlamp(x=0,y=0,scale=1,t=0,**kw):
    q=path("M0 0 L1 -267 Q3 -287 26 -286 L70 -286",stroke="#566b69",sw=9)
    q+=path("M57 -285 Q76 -280 75 -264 L57 -264Z","#e3dabb","#667b71",2)
    q+=ell(66,-267,9,4,"#fff0b7")
    return g(x,y,scale,q,id="streetlamp")

@register("plant")
def plant(x=0,y=0,scale=1,t=0,**kw):
    q=path("M-24 -23 L24 -23 L19 0 L-19 0Z","#a17057","#734e3c",2)
    for sign in (-1,1):
        q+=path(f"M0 -26 Q{sign*51} -96 {sign*45} -135 Q{sign*13} -109 0 -26Z",
                "#4e996c","#346c50",2)
        q+=path(f"M0 -26 L{sign*45} -128",stroke="#a4cf8f",sw=1.5)
    q+=path("M0 -26 Q-20 -143 -4 -160 Q17 -136 0 -26Z","#6cad73","#346c50",2)
    return g(x,y,scale,q,id="plant")

@register("bench")
def bench(x=0,y=0,scale=1,t=0,**kw):
    q=rect(-92,-70,185,17,"#936b53","#4d4038",3,5)
    q+=rect(-92,-126,185,44,"#ab8466","#4d4038",3,8)
    q+=path("M-70 -48 L-70 0 M69 -48 L69 0",stroke="#444744",sw=11)
    q+=path("M-96 -77 H98",stroke="#b89a7c",sw=4)
    return g(x,y,scale,q,id="bench")

@register("dog")
def dog(x=0,y=0,scale=1,t=0,**kw):
    wag=sin(t*8)*12
    walking=bool(kw.get("walking",False))
    def legs(far):
        out=""
        for i,leg in enumerate((-28,24)):
            phase=t*8+(i+int(far))*pi
            swing=sin(phase)*12 if walking else 0
            lift=max(0,cos(phase))*7 if walking else 0
            x=leg+(-5 if far else 4)
            color="#75573d" if far else "#a77c51"
            out+=path(f"M{x} -42 Q{f(x+swing*.45)} -21 {f(x+swing)} {f(-5-lift)}",stroke=color,sw=12)
            out+=ell(x+swing+3,-4-lift,9,5,color)
        return out
    q=legs(True)
    q+=ell(-4,-45,52,29,"#b98b5c","#694d37",2)
    q+=path(f"M-44 -55 Q-89 {f(-78+wag)} -78 {f(-101+wag)}",stroke="#a97d50",sw=11)
    q+=legs(False)
    q+=ell(45,-71,24,26,"#a7774f","#694d37",2)
    q+=path("M37 -90 Q17 -122 17 -79Z","#674735","#694d37",2)
    q+=ell(57,-72,4.4,4.5,"#251f1d")
    q+=ell(68,-60,7,6,"#352a25")
    q+=path("M61 -50 Q56 -44 48 -48",stroke="#6c4439",sw=2)
    return g(x,y,scale,q,id="dog")

@register("tuk")
def tuk(x=0,y=0,scale=1,t=0,color="#e5bc62",**kw):
    q=ell(7,5,126,11,"#283332")
    q+=path("M-107 -53 Q-90 -139 -25 -147 L57 -147 Q101 -133 111 -83 L125 -20 L-119 -20Z",color,"#343d3a",3.5)
    q+=path("M-75 -123 H38 Q70 -109 80 -73 H-93Z","url(#glass2d)","#e2d5ab",4)
    q+=path("M-66 -119 L-5 -75",stroke="#d9f2e4",sw=8,extra='opacity=".35"')
    q+=rect(-116,-43,238,11,"#4f6651")
    for xx in (-75,82):
        q+=ell(xx,-5,25,25,"#232b2b","#111a1c",3)+ell(xx,-5,11,11,"#e3dfc8","#677471",2)
    return g(x,y,scale,q,id="tuk")

@register("bus")
def bus(x=0,y=0,scale=1,t=0,color="#bd4c46",**kw):
    # Front faces RIGHT; credible right-hand-drive cab and near-front door.
    q=ell(2,5,372,17,"#27363a")
    q+=path("M-373 -248 Q-355 -312 -274 -317 L218 -315 Q327 -314 357 -243 L381 -61 Q376 -34 336 -31 L-370 -31Z",color,"#523f3b",5)
    q+=path("M-359 -236 H351 L369 -123 L-366 -123Z","#f2d8b4","#594d46",4)
    q+=path("M-360 -107 H370",stroke="#253f54",sw=14)
    q+=path("M-362 -94 H373",stroke="#e1c28f",sw=4)
    q+=path("M-365 -65 H373",stroke="#793b40",sw=3)
    q+=path("M-357 -299 H217 Q327 -299 344 -244 H-359Z","#d8e2d4","#505b58",4)
    # windows far left->right: route partition + real driver window
    starts=[(-349,-238),(-232,-116),(-111,3),(8,123),(129,229),(239,335)]
    for i,(xx,yy) in enumerate(starts):
        w=yy-xx-8
        q+=rect(xx+4,-285,w,130,"url(#glass2d)","#e4d5ba",5,8)
        q+=path(f"M{f(xx+13)} -275 L{f(xx+min(w,50))} -165",stroke="#dcecdf",sw=8,extra='opacity=".30"')
        if i<5:
            q+=line(xx+5,-220,xx+w,-220,"#cdd8cf",2)
        else:
            q+=ell(xx+35,-195,20,22,"#4c4b46")
            q+=path(f"M{f(xx+14)} -192 Q{f(xx+34)} -230 {f(xx+61)} -192",stroke="#3b4547",sw=3)
    # door ahead of the front axle: glass upper, step below
    q+=path("M174 -234 L251 -234 L263 -41 L167 -41Z","#b1a58c","#3d4e4f",4)
    q+=path("M180 -226 L245 -226 L251 -131 L177 -131Z","url(#glass2d)","#e8d3b2",4)
    q+=line(214,-229,214,-42,"#e9d5b8",4)
    q+=path("M171 -69 H253 M174 -50 H256",stroke="#726c5e",sw=4)
    # front windshield + indicator
    q+=path("M340 -238 L358 -223 L370 -146 L339 -147Z","url(#glass2d)","#4a6061",4)
    q+=rect(349,-112,26,21,"#f6e6b1","#765c54",3,6)
    q+=rect(-369,-111,20,23,"#f1c39c","#734f43",3,6)
    q+=path("M342 -255 L374 -259 L378 -248 L343 -245Z","#545d5e","#343938",2)
    q+=line(345,-254,345,-222,"#505e62",3)
    # rear and front wheels with enclosed wheel arches, axle spacing
    for xx in (-258,257):
        q+=ell(xx,-35,63,65,"#3c3c3b",stroke="#542f2d",sw=4)
        q+=ell(xx,-35,43,45,"#1e2528","#101617",5)
        q+=ell(xx,-35,21,21,"#babfbb","#454e51",3)
        for j in range(7):
            a=2*pi*j/7
            q+=ell(xx+12*cos(a),-35+12*sin(a),3,3,"#697678")
    q+=path("M-370 -28 H381",stroke="#394c51",sw=8)
    q+=rect(-71,-305,134,20,"#324d53","#e7d6a7",3,3)
    q+=rect(-56,-301,104,12,"#efd3aa")
    # roof rack / destination board / real exhaust
    q+=path("M-321 -317 H238",stroke="#ead3b1",sw=4)
    q+=path("M-332 -319 L-342 -339 M-286 -319 L-287 -338",stroke="#4f4a43",sw=3)
    q+=path("M-370 -102 V-43",stroke="#d7ac84",sw=3)
    return g(x,y+sin(t*5)*1.2,scale,q,id="bus")

def base_street(t=0):
    q=[rect(0,0,W,H,"url(#sky2d)"),
       ell(1135,122,64,64,"#fff0bc"),
       path("M0 360 Q220 260 480 342 Q720 274 1280 321 V530 H0Z","#7eae9d",stroke="none"),
       path("M0 408 Q200 365 510 415 Q960 348 1280 405 V540 H0Z","#688b7b",stroke="none")]
    # muted residential/market architectural layer, proper roof proportions
    for x,y,sc,c in ((72,478,.78,"#c5ac95"),(230,476,.7,"#bba997"),
                     (920,488,.72,"#b7b2a3"),(1088,494,.76,"#c3ae99")):
        q+=house(x,y,sc,color=c)
    q+=tree(19,510,.75,t=t)+tree(730,510,.77,t=t)+tree(1220,524,.76,t=t)
    q+=rect(0,496,1280,72,"#c3b8a4")
    q+=path("M0 505 Q420 490 1280 509",stroke="#ede1c7",sw=6)
    q+=rect(0,555,1280,165,"url(#street2d)")
    q+=path("M0 555 Q660 543 1280 558",stroke="#dbc9a7",sw=10)
    q+=path("M0 648 H1280",stroke="#e4d7a9",sw=4,extra='stroke-dasharray="70 49"')
    q+=path("M0 699 H1280",stroke="#343f47",sw=3)
    q+=streetlamp(1090,545,.83,t=t)
    q+=rect(1044,408,120,34,"#3b7771","#315d5d",3,5)
    q+='<text x="1104" y="430" text-anchor="middle" fill="#fff2d2" font-family="DejaVu Sans" font-size="16" font-weight="bold">BUS STOP</text>'
    return "".join(q)

def scene(t=0.0,mode="street",**kw):
    if mode=="street":
        svg=base_street(t)
        svg+=bus(805,552,.81,t=t)
        svg+=human(190,652,.99,"male","walk",expression="neutral",t=t)
        svg+=human(315,656,.99,"female","wave",expression="smile",t=t)
        svg+=plant(66,532,.64,t=t)+plant(1195,541,.62,t=t)
        svg+=dog(410,560,.36,t=t)
    elif mode=="character_sheet":
        svg=rect(0,0,W,H,"#fff9f0")
        for x,view in zip((188,377,566),("front","threequarter","side")):
            svg+=human(x,390,.93,"male","stand",view=view,t=t)
            svg+=human(x,715,.87,"female","stand",view=view,t=t)
        names=("Neutral","Smile","Surprised","Talking","Thinking")
        for i,expr in enumerate(("neutral","smile","surprised","talk","angry")):
            # Head crop uses UNSCALED human coordinates, so the full
            # forehead, eyes, nose and mouth appear (not a torso crop).
            x=717+i*108
            svg+=f'<svg x="{x}" y="77" width="97" height="103" viewBox="-53 -345 106 112">{human(0,0,1,"male",expression=expr,t=t)}</svg>'
            svg+=f'<svg x="{x}" y="443" width="97" height="103" viewBox="-53 -345 106 112">{human(0,0,1,"female",expression=expr,t=t)}</svg>'
            svg+=f'<text x="{x+49}" y="195" font-family="DejaVu Sans" font-size="12" text-anchor="middle" fill="#584d48">{names[i]}</text>'
            svg+=f'<text x="{x+49}" y="552" font-family="DejaVu Sans" font-size="12" text-anchor="middle" fill="#584d48">{names[i]}</text>'
        for i,pose in enumerate(("wave","talk","rail","walk")):
            x=751+i*120
            svg+=f'<svg x="{x}" y="223" width="102" height="177" viewBox="-100 -375 200 380">{human(0,0,1,"male",pose=pose,t=t)}</svg>'
            svg+=f'<svg x="{x}" y="565" width="102" height="146" viewBox="-100 -375 200 380">{human(0,0,1,"female",pose=pose,t=t)}</svg>'
        svg+='<text x="715" y="213" font-family="DejaVu Sans" font-size="17" fill="#525f70" font-weight="bold">Male gestures / animation-ready poses</text>'
        svg+='<text x="715" y="564" font-family="DejaVu Sans" font-size="17" fill="#884e61" font-weight="bold">Female gestures / animation-ready poses</text>'
        svg+='<text x="45" y="50" font-family="DejaVu Sans" font-size="29" fill="#2c3d48" font-weight="bold">REAL CARTOON — 2D CHARACTER DESIGN</text>'
        svg+=line(35,415,1240,415,"#d8ccba",3)
        svg+='<text x="700" y="63" font-family="DejaVu Sans" font-size="16" fill="#695e55">editable SVG · front / 3⁄4 / side / expressions</text>'
    elif mode=="village":
        svg=rect(0,0,W,H,"#d9e8d0")
        svg+=path("M0 390 Q500 270 1280 390 V720 H0Z","#96ba84",stroke="none")
        svg+=house(350,548,1.23,color="#c6b39c")
        svg+=house(880,539,1.09,color="#afac9d")
        svg+=tree(140,568,1.13,t=t)+tree(1092,576,1.04,t=t)
        svg+=path("M510 720 Q530 602 540 553 Q688 530 760 550 L829 720Z","#c9b497","#9e9074",2)
        svg+=human(550,665,.93,"female","walk",t=t)
        svg+=human(733,674,.95,"male","talk",t=t)
        svg+=dog(970,630,.75,t=t)+plant(90,660,.64,t=t)
    else:
        raise ValueError(f"Unknown scene mode: {mode}")
    return '<svg xmlns="http://www.w3.org/2000/svg" width="1280" height="720" viewBox="0 0 1280 720">'+defs()+svg+'</svg>'

def render_png(svg,output):
    import cairosvg
    output=Path(output);output.parent.mkdir(parents=True,exist_ok=True)
    cairosvg.svg2png(bytestring=svg.encode("utf-8"),write_to=str(output))
    return output

def render_video(output,mode="street",seconds=5,fps=12):
    import subprocess
    import cairosvg
    from io import BytesIO
    from PIL import Image
    output=Path(output)
    output.parent.mkdir(parents=True,exist_ok=True)
    cmd=["ffmpeg","-hide_banner","-loglevel","error","-y",
         "-f","rawvideo","-pixel_format","rgb24","-video_size",f"{W}x{H}",
         "-framerate",str(fps),"-i","pipe:0","-c:v","libx264",
         "-pix_fmt","yuv420p","-crf","21","-movflags","+faststart",str(output)]
    proc=subprocess.Popen(cmd,stdin=subprocess.PIPE,stderr=subprocess.PIPE)
    try:
        for n in range(round(seconds*fps)):
            svg=scene(n/fps,mode=mode)
            raw=cairosvg.svg2png(bytestring=svg.encode("utf-8"))
            im=Image.open(BytesIO(raw)).convert("RGB")
            proc.stdin.write(im.tobytes())
        proc.stdin.close()
        proc.wait(timeout=180)
        if proc.returncode:
            raise RuntimeError(proc.stderr.read().decode()[-3000:])
    finally:
        if proc.poll() is None:
            proc.kill();proc.wait()
    if output.stat().st_size<20000:raise RuntimeError("Video empty")
    return output

if __name__=="__main__":
    p=argparse.ArgumentParser(description="Free editable SVG 2D drawing studio")
    p.add_argument("--mode",choices=["street","village","character_sheet"],default="street")
    p.add_argument("--output",default="drawing_studio/output/preview.png")
    p.add_argument("--svg",default="")
    p.add_argument("--video",action="store_true")
    p.add_argument("--seconds",type=float,default=5)
    p.add_argument("--fps",type=int,default=12)
    a=p.parse_args()
    if a.video:
        render_video(a.output,a.mode,a.seconds,a.fps)
    else:
        text=scene(mode=a.mode)
        if a.svg:
            dest=Path(a.svg);dest.parent.mkdir(parents=True,exist_ok=True);dest.write_text(text)
        render_png(text,a.output)
    print("Created:",a.output)
