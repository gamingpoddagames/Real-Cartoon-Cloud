"""Procedural living-world details for an original, non-AI, 2D Sri Lankan comedy.
Every frame is deterministic. All movement is in world coordinates (not still-photo rotation).
"""
import math
from characters import person

def _f(n): return f"{n:.1f}"

def _leaf(x,y,rx,ry,angle,color):
    return f'<ellipse cx="{_f(x)}" cy="{_f(y)}" rx="{rx}" ry="{ry}" transform="rotate({_f(angle)} {_f(x)} {_f(y)})" fill="{color}"/>'

def _tree(x,y,s,t):
    sway=math.sin(t*.8+x*.03)*4
    q=[f'<g transform="translate({x} {y}) scale({s})">',
       '<path d="M0 8 C-15 -35 13 -94 -9 -153 M-1 -88 L36 -139 M-3 -124 L-40 -157" fill="none" stroke="#766146" stroke-width="15" stroke-linecap="round"/>',
       '<path d="M3 4 C-8 -42 17 -99 -6 -148" fill="none" stroke="#bc9c6e" stroke-width="4" opacity=".7"/>']
    centers=[(-48,-153,58,32),(-12,-186,63,36),(47,-152,57,32),(5,-134,64,34)]
    for j,(cx,cy,rx,ry) in enumerate(centers):
        for k in range(7):
            a=k*2.4
            px=cx+math.sin(a+j)*rx*.57+sway*(.5+k/13)
            py=cy+math.cos(a-j)*ry*.6
            colors=("#32634b","#477956","#629666","#7fab78","#3c7558")
            q.append(_leaf(px,py,rx*.46,ry*.61,math.sin(a)*17,colors[(j+k)%5]))
    q.append('</g>')
    return ''.join(q)

def _walk(x,y,scale,t,kind,phase=0):
    # Position translation, alternating knees and grounded shoe positions are handled
    # by the common character rig, with a gentler moving world-space stride here.
    stride=math.sin(t*5+phase)
    bob=abs(stride)*2.4
    return person(x,y-bob,scale,kind,wave=t*3+phase,seed=phase)

def exterior_back(t):
    """Additional depth, distant traffic, storefront details, birds and walking locals."""
    q=['<g id="living-street-back">',
       '<path d="M0 234 Q260 209 430 225 T880 222 T1280 219" stroke="#59655d" stroke-width="2" fill="none" opacity=".55"/>',
       '<path d="M260 220 V286 M735 224 V271 M1210 223 V292" stroke="#59655d" stroke-width="2" opacity=".45"/>']
    for x,y,s in ((80,417,.84),(610,425,.69),(1250,443,.79)):
        q.append(_tree(x,y,s,t))
    # Sunlit shopfronts, subtle color from signboards rather than implausible house walls.
    for x,c in ((27,"#c78e4f"),(186,"#6f9b94"),(368,"#9a6881"),(837,"#b79a5c"),(991,"#608a94"),(1166,"#7d9462")):
        q.append(f'<path d="M{x} 378 h115 v9 h-115z" fill="{c}" opacity=".9"/>')
        q.append(f'<path d="M{x+6} 390 l8 0 0 58 -8 0z" fill="#ddcda8" opacity=".6"/>')
        for j in range(3):
            q.append(f'<rect x="{x+8+j*19}" y="459" width="13" height="{18-j*3}" rx="2" fill="{("#a76b3c","#567963","#d19b66")[j]}"/>')
    # Fruit baskets are static but colorful and spatially grounded to fruit shop.
    q.append('<ellipse cx="892" cy="483" rx="53" ry="13" fill="#333d2d" opacity=".22"/>')
    for k in range(7):
        xx=855+k*11
        q.append(f'<circle cx="{xx}" cy="{469-4*math.sin(k)}" r="9" fill="{("#c57b35","#c2a549","#9ba84c")[k%3]}" stroke="#6b6746" stroke-width="1"/>')
    q.append('<path d="M842 468 Q893 512 939 468Z" fill="#8c6945" stroke="#584733" stroke-width="4"/>')
    # Street life at a distance; people will walk behind the bus in correct depth order.
    q.append(_walk(501+16*math.sin(.8*t),496,.38,t,"man",2))
    q.append(_walk(745-13*math.cos(.7*t),503,.37,t,"woman",4))
    q.append(_walk(1005+8*math.sin(.9*t),494,.29,t,"man",1))
    # Birds moving through the sky and flapping wings.
    for j in range(4):
        bx=(210+215*j+14*t*(1+j*.2))%1420-60
        by=145+22*math.sin(j*2.3+t*.25)
        wing=6*math.sin(t*5+j)
        q.append(f'<path d="M{_f(bx-20)} {_f(by-wing)} Q{_f(bx-9)} {_f(by-14-wing)} {_f(bx)} {_f(by)} Q{_f(bx+9)} {_f(by-14-wing)} {_f(bx+20)} {_f(by-wing)}" fill="none" stroke="#394d51" stroke-width="{2 if j%2 else 3}" stroke-linecap="round"/>')
    return ''.join(q)+'</g>'

def _three_wheeler(x,y,t,s=.6):
    q=[f'<g transform="translate({_f(x)} {_f(y)}) scale({s})">',
       '<ellipse cx="109" cy="116" rx="126" ry="15" fill="#283336" opacity=".23"/>',
       '<path d="M0 47 Q4 9 53 6 L144 9 Q187 24 199 76 L214 105 H12Z" fill="#daae42" stroke="#524c39" stroke-width="5"/>',
       '<path d="M49 13 H129 Q151 27 160 66 H44Z" fill="#547985" stroke="#efe5be" stroke-width="6"/>',
       '<path d="M64 17 L107 64" stroke="#d8eee4" stroke-width="10" opacity=".23"/>',
       '<path d="M164 59 L181 82 V101 H140 L144 57Z" fill="#36584f"/>',
       '<path d="M9 87 H211" stroke="#e8cd79" stroke-width="7"/>',
       '<path d="M18 108 H205" stroke="#4a4c47" stroke-width="6"/>']
    for wheel in (51,176):
        q += [f'<circle cx="{wheel}" cy="110" r="24" fill="#232b30" stroke="#171d20" stroke-width="4"/>',
              f'<circle cx="{wheel}" cy="110" r="12" fill="#9da7a6"/>']
    q += ['</g>']
    return ''.join(q)

def exterior_front(t):
    """Foreground shadows and parallax do not obscure the story's cast."""
    q=['<g id="living-street-front">',
       '<path d="M0 516 Q260 521 490 511 T1280 513" fill="none" stroke="#d5c6a4" stroke-width="4" opacity=".45"/>']
    # A tuk-tuk passes in the far traffic lane only during the first 1.3 s.
    if t<1.3:
        q.append(_three_wheeler(1380-t*320,480,t,.43))
    # Breezy floating light dust near curb, not particle overload.
    for i in range(13):
        x=(i*131+12*t*(.7+i*.11))%1280
        y=465+18*math.sin(i*3.1+t*.5)
        q.append(f'<circle cx="{_f(x)}" cy="{_f(y)}" r="{1+i%3}" fill="#efe2bb" opacity=".34"/>')
    q.append('</g>')
    return ''.join(q)

def interior_back(t):
    """Landscape sliding in the windows, warm beams and life inside the bus."""
    speed=max(0,min(1,(t-4.4)/2.5))
    dx=27*t*speed
    q=['<defs><clipPath id="side-windows"><rect x="37" y="262" width="130" height="195" rx="7"/><rect x="217" y="262" width="130" height="195" rx="7"/><rect x="1042" y="262" width="128" height="195" rx="7"/><rect x="1205" y="262" width="70" height="195" rx="7"/><rect x="448" y="234" width="382" height="123" rx="4"/></clipPath>',
       '<linearGradient id="window-haze" x2="0" y2="1"><stop stop-color="#bde1c8"/><stop offset="1" stop-color="#6d9d81"/></linearGradient>',
       '<radialGradient id="interior-light"><stop stop-color="#fff7df" stop-opacity=".2"/><stop offset="1" stop-color="#fff7df" stop-opacity="0"/></radialGradient></defs>',
       '<g clip-path="url(#side-windows)">',
       '<rect x="0" y="230" width="1280" height="240" fill="url(#window-haze)" opacity=".72"/>']
    # Trees moving from right to left, never reversed or teleported at random.
    for i in range(16):
        x=((i*123-dx)%1600)-150
        q.append(f'<path d="M{_f(x)} 459 Q{_f(x+5)} 360 {_f(x-4)} 301" fill="none" stroke="#467766" stroke-width="{7+i%7}" opacity=".57"/>')
        for n in range(4):
            xx=x+18*math.sin(i+n)
            yy=288+n*17
            q.append(_leaf(xx,yy,42,21,18*n,("#386f59","#80ab77","#508e69","#427454")[(i+n)%4]))
    q.append('</g>')
    # Moving sunlit stripes on interior ceiling/floor, clipped by aisle.
    pulse=(1+math.sin(t*2.4))*.5
    q.append(f'<path d="M490 217 L680 720 L830 720 L620 217Z" fill="#ffeac2" opacity="{.042+.045*pulse:.3f}"/>')
    for x in (103,246,390,534,678,820,964,1108):
        angle=3.6*math.sin(t*2.2+x*.02)
        q.append(f'<g transform="rotate({_f(angle)} {x} 126)"><path d="M{x} 127 V179" stroke="#596966" stroke-width="5"/><path d="M{x-16} 178 Q{x} 209 {x+16} 178L{x+10} 165H{x-10}Z" fill="#e0bd71" stroke="#86715a" stroke-width="3"/></g>')
    q.append('<rect width="1280" height="720" fill="url(#interior-light)" opacity=".45"/>')
    return ''.join(q)

def interior_front(t):
    q=['<g id="bus-front-details">']
    # Railings in perspective, with clear cast unobscured in the center.
    q.extend([
      '<path d="M19 222 L21 698 M1258 222 L1259 699" stroke="#d2c4a5" stroke-width="13" opacity=".9"/>',
      '<path d="M23 222 L21 698 M1255 222 L1259 699" stroke="#fff7dc" stroke-width="3" opacity=".6"/>',
      '<path d="M0 228 H1280" stroke="#f4ddb0" stroke-width="4" opacity=".6"/>'
    ])
    # A soft moving vehicle bounce in the hanging straps is in interior_back.
    q.append('</g>')
    return ''.join(q)

def finish_grade(t):
    """Extremely subtle warm/cool cinematic color separation and corner vignette."""
    return """
<defs>
<radialGradient id="vignette" cx=".49" cy=".44" r=".81">
  <stop offset=".35" stop-color="#171f25" stop-opacity="0"/>
  <stop offset="1" stop-color="#171f25" stop-opacity=".17"/>
</radialGradient>
<linearGradient id="warm-air" x2="1" y2="1">
  <stop stop-color="#f3bc72" stop-opacity=".065"/>
  <stop offset=".5" stop-color="#ffe8c9" stop-opacity="0"/>
  <stop offset="1" stop-color="#324d6d" stop-opacity=".04"/>
</linearGradient>
</defs>
<rect width="1280" height="720" fill="url(#warm-air)"/>
<rect width="1280" height="720" fill="url(#vignette)"/>
"""
