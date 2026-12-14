"""Cinema V3: fully original procedural 2D street, bus interior and acting rigs.

No AI pictures / no downloaded assets / no 3D. All geometry is regenerated per frame.
Coordinates are authored on a stable 1280 x 720 16:9 SVG stage.
"""
from math import sin, cos, pi
from html import escape

def fmt(x): return f"{x:.2f}"

def clamp(x): return max(0.0,min(1.0,x))

def smooth(x):
    x=clamp(x)
    return x*x*(3-2*x)

def defs():
    return """<defs>
    <linearGradient id="v3sky" x2="0" y2="1"><stop stop-color="#4485ac"/><stop offset=".58" stop-color="#b8dcd1"/><stop offset="1" stop-color="#f4d5a1"/></linearGradient>
    <linearGradient id="v3road" x2="0" y2="1"><stop stop-color="#686f68"/><stop offset=".52" stop-color="#515958"/><stop offset="1" stop-color="#303b41"/></linearGradient>
    <linearGradient id="v3bus" x2="0" y2="1"><stop stop-color="#dc635a"/><stop offset=".22" stop-color="#b9413c"/><stop offset=".72" stop-color="#9f3031"/><stop offset="1" stop-color="#642b31"/></linearGradient>
    <linearGradient id="v3glass" x2="0" y2="1"><stop stop-color="#bedfe0"/><stop offset=".4" stop-color="#699ca8"/><stop offset="1" stop-color="#3e6974"/></linearGradient>
    <linearGradient id="v3inner" x2="0" y2="1"><stop stop-color="#e8dbc5"/><stop offset=".68" stop-color="#aaa58d"/><stop offset="1" stop-color="#5c655f"/></linearGradient>
    <linearGradient id="v3seat" x2="0" y2="1"><stop stop-color="#698b7d"/><stop offset=".55" stop-color="#466d66"/><stop offset="1" stop-color="#294d4d"/></linearGradient>
    <linearGradient id="v3floor" x2="0" y2="1"><stop stop-color="#99998b"/><stop offset="1" stop-color="#444d4b"/></linearGradient>
    <linearGradient id="v3shirt" x2="0" y2="1"><stop stop-color="#dfac76"/><stop offset="1" stop-color="#986645"/></linearGradient>
    <linearGradient id="v3cloth" x2="0" y2="1"><stop stop-color="#6f9d9d"/><stop offset="1" stop-color="#2f5d65"/></linearGradient>
    <radialGradient id="v3sun"><stop stop-color="#fff6d8" stop-opacity=".73"/><stop offset="1" stop-color="#fff0d4" stop-opacity="0"/></radialGradient>
    <radialGradient id="v3vign" cx=".5" cy=".5" r=".75"><stop offset=".38" stop-color="#233c46" stop-opacity="0"/><stop offset="1" stop-color="#172631" stop-opacity=".18"/></radialGradient>
    <pattern id="v3weave" width="17" height="17" patternUnits="userSpaceOnUse"><path d="M0 0 H17 M0 8 H17" stroke="#f9f1dc" stroke-width=".5" opacity=".13"/></pattern>
    <pattern id="v3roadgrain" width="37" height="37" patternUnits="userSpaceOnUse"><path d="M3 7 l4 0 M18 29 l7 0 M31 13 l2 0" stroke="#d1c9ac" stroke-width="1.1" opacity=".13"/></pattern>
    <clipPath id="v3wind"><path d="M478 187 H810 V338 H478Z"/></clipPath>
    <clipPath id="v3sideleft"><rect x="16" y="222" width="276" height="239" rx="8"/></clipPath>
    <clipPath id="v3sideright"><rect x="992" y="222" width="274" height="239" rx="8"/></clipPath>
    </defs>"""

def shading():
    return '<rect x="0" y="0" width="1280" height="720" fill="url(#v3vign)" pointer-events="none"/>'

def leaf(x,y,a,length,c,w=5):
    endx=x+length*cos(a); endy=y+length*sin(a)
    mx=(x+endx)/2 - sin(a)*length*.23
    my=(y+endy)/2 + cos(a)*length*.23
    return f'<path d="M{fmt(x)} {fmt(y)} Q{fmt(mx)} {fmt(my)} {fmt(endx)} {fmt(endy)} Q{fmt(mx+length*.07)} {fmt(my+length*.05)} {fmt(x)} {fmt(y)}Z" fill="{c}" stroke="#244b3f" stroke-width="{w*.14}"/>'

def coconut(x,y,s,t):
    q=[f'<g transform="translate({x} {y}) scale({s})">',
       '<path d="M0 0 Q-22 -76 -4 -166" stroke="#6c5841" stroke-width="18" fill="none" stroke-linecap="round"/>',
       '<path d="M4 -2 Q-12 -79 0 -163" stroke="#baa27c" stroke-width="5" fill="none" opacity=".8"/>']
    colors=("#2f684f","#467c59","#639362","#83a873","#346c58")
    sway=sin(t*.75+x*.05)*.06
    for k in range(12):
        a=pi+(k/11)*pi+sway
        tx=107*cos(a); ty=66*sin(a)-12
        q.append(f'<path d="M-5 -169 Q{fmt(tx*.55)} {fmt(-201+ty*.5)} {fmt(tx)} {fmt(-169+ty)} Q{fmt(tx*.54)} {fmt(-182+ty*.29)} -5 -169Z" fill="{colors[k%len(colors)]}" stroke="#275b47" stroke-width="1.8"/>')
        for n in range(2):
            lx=tx*(.43+n*.19); ly=-189+ty*(.27+n*.24)
            q.append(leaf(lx,ly,.73 if k<6 else 2.3,25,colors[(k+n+2)%5],2))
    q+=['<circle cx="-9" cy="-156" r="9" fill="#8c8154"/>','<circle cx="8" cy="-151" r="7" fill="#726947"/>','</g>']
    return ''.join(q)

def broad_tree(x,y,s,t):
    q=[f'<g transform="translate({x} {y}) scale({s})">',
       '<path d="M0 10 Q-13 -72 8 -167 M2 -85 L48 -148 M0 -127 L-46 -172" stroke="#665c45" stroke-width="16" fill="none" stroke-linecap="round"/>',
       '<path d="M3 1 Q-7 -76 13 -167" stroke="#b89e75" stroke-width="4" fill="none"/>']
    colors=("#365f4b","#4b7a55","#669565","#7aa56b","#2e6958")
    for k in range(34):
        a=k*2.399
        rx=67*(k%6+2)/8
        ry=45*(k%5+2)/7
        cx=rx*cos(a)+sin(t*.9+k*.6)*2
        cy=-158+ry*sin(a)
        q.append(f'<ellipse cx="{fmt(cx)}" cy="{fmt(cy)}" rx="{18+k%4*4}" ry="{10+k%3*5}" transform="rotate({fmt((k%7-3)*10)} {fmt(cx)} {fmt(cy)})" fill="{colors[k%5]}"/>')
    q.append('</g>')
    return ''.join(q)

def facade(x,y,w,h,color,sign,t,roof="#885c4e"):
    # Believable muted house paint, expressive awning and dense shop details.
    q=[f'<g transform="translate({x} {y})">',
       f'<rect width="{w}" height="{h}" fill="{color}" stroke="#696b61" stroke-width="3"/>',
       f'<path d="M-14 -2 L18 -37 L{w+6} -37 L{w+14} -2Z" fill="{roof}" stroke="#685348" stroke-width="4"/>',
       f'<path d="M-12 -7 L{w+10} -7" stroke="#d8ba91" stroke-width="3"/>',
       f'<rect x="9" y="15" width="{w-18}" height="43" rx="4" fill="#567f83" stroke="#ded1b3" stroke-width="6"/>',
       f'<text x="{w/2}" y="44" font-family="DejaVu Sans" font-size="16" font-weight="bold" text-anchor="middle" fill="#fff4dc">{escape(sign)}</text>',
       f'<rect x="13" y="71" width="{w-26}" height="13" fill="#c1ad83"/>',
       f'<path d="M13 84 H{w-13} L{w-24} 112 H24Z" fill="#a86d56" stroke="#685245" stroke-width="3"/>']
    for k in range(max(3,int(w//22))):
        xx=19+k*(w-38)/max(2,int(w//22)-1)
        q.append(f'<path d="M{fmt(xx)} 86 L{fmt(xx+5)} 105" stroke="{("#e8c09b" if k%2 else "#cb8c73")}" stroke-width="5"/>')
    q.extend([
        f'<rect x="16" y="119" width="{w*.41}" height="{h-125}" fill="#48605f" stroke="#d4bea1" stroke-width="6"/>',
        f'<rect x="{w*.53}" y="119" width="{w*.37}" height="{h-125}" fill="#6a6d62" stroke="#d0c4a4" stroke-width="6"/>',
        f'<path d="M20 128 L{fmt(w*.39)} {h-16}" stroke="#bfd4c9" opacity=".3" stroke-width="7"/>',
        f'<path d="M{fmt(w*.72)} 126 V{h-4}" stroke="#918879" stroke-width="4"/>',
    ])
    for k in range(4):
        xx=26+(k*21)%(w-49)
        q += [f'<rect x="{xx}" y="{h-44-(k%2)*12}" width="17" height="{26+k%3*5}" rx="2" fill="{("#b88046","#8ca252","#a07845","#996d46")[k]}" stroke="#62583f" stroke-width="1"/>']
    q.append('</g>')
    return ''.join(q)

def street(t):
    q=['<g id="v3-street">','<rect width="1280" height="720" fill="url(#v3sky)"/>',
       '<circle cx="1050" cy="95" r="268" fill="url(#v3sun)"/>',
       '<path d="M0 305 Q170 240 327 285 Q487 233 641 273 Q886 235 1055 294 Q1160 263 1280 269 V459 H0Z" fill="#5d9383" opacity=".49"/>',
       '<path d="M0 333 Q160 295 291 336 Q481 293 610 321 Q795 285 970 332 Q1142 291 1280 324 V480 H0Z" fill="#548371" opacity=".60"/>']
    for i in range(6):
        xx=i*258+sin(t*.22+i)*5-80
        yy=92+i%3*27
        q.append(f'<ellipse cx="{fmt(xx)}" cy="{yy}" rx="106" ry="21" fill="#f9f2df" opacity=".32"/>')
    # Far houses: realistic warm neutrals, not rainbow house colors.
    for x,y,w,h,c,n,r in [
        (0,290,189,207,"#b9ad96","GROCERY","#855e4c"),
        (191,265,168,231,"#c7b69f","TEA HOUSE","#795b50"),
        (362,294,147,202,"#ada997","BAKERY","#9a694b"),
        (806,274,151,220,"#b9a58b","FRUITS","#836453"),
        (960,262,154,231,"#bcae95","MARKET","#825e4c"),
        (1117,292,180,202,"#a9ad9f","PHARMACY","#797567")
    ]: q.append(facade(x,y,w,h,c,n,t,r))
    # Rooftop details: tiles, downpipes, air vents
    for x,w,roof_y in [(8,178,252),(194,159,229),(364,141,256),(810,144,236),(967,146,226),(1121,158,255)]:
        for k in range(12):
            xx=x+k*w/12
            q.append(f'<path d="M{fmt(xx)} {roof_y} l8 -13" stroke="#d2b29a" opacity=".58" stroke-width="2"/>')
        q.append(f'<path d="M{x+w-9} {roof_y+42} V492" stroke="#b9a98b" stroke-width="5"/>')
    # Telephone and electrical wires behind trees
    for x in (350,1086):
        q.append(f'<path d="M{x} 224 V491 M{x-17} 255 H{x+17}" stroke="#6d6b62" stroke-width="6" fill="none"/>')
        q.append(f'<circle cx="{x}" cy="255" r="6" fill="#dad7c5"/>')
    q.append('<path d="M0 264 Q350 284 685 265 T1280 255" fill="none" stroke="#5a6664" stroke-width="2.4" opacity=".67"/>')
    q.append('<path d="M0 277 Q350 300 685 278 T1280 269" fill="none" stroke="#5a6664" stroke-width="1.4" opacity=".57"/>')
    q += [coconut(573,505,.94,t),broad_tree(775,512,.91,t),coconut(1228,506,.88,t)]
    # Fruits on roadside and bus stop infrastructure
    for i in range(8):
        q.append(f'<circle cx="{837+i*12}" cy="{476-6*sin(i*1.6)}" r="10" fill="{("#cf8948","#e1ba60","#8c9f59")[i%3]}" stroke="#73643f" stroke-width="1.5"/>')
    q.append('<path d="M824 475 Q872 515 934 475Z" fill="#936d49" stroke="#68543f" stroke-width="4"/>')
    q.extend(['<path d="M1039 445 V515" stroke="#4c615c" stroke-width="8"/>',
              '<rect x="967" y="399" width="144" height="51" rx="5" fill="#315c65" stroke="#e7deb9" stroke-width="4"/>',
              '<text x="1039" y="430" fill="#fff1d1" font-size="18" font-family="DejaVu Sans" font-weight="bold" text-anchor="middle">BUS HALT</text>',
              '<path d="M0 498 Q600 485 1280 500 L1280 720 H0Z" fill="url(#v3road)"/>',
              '<path d="M0 499 Q650 485 1280 501" fill="none" stroke="#c3ad84" stroke-width="13"/>',
              '<path d="M0 518 Q600 509 1280 519" fill="none" stroke="#e6d3a7" stroke-width="3" opacity=".67"/>',
              '<path d="M0 547 H1280" stroke="#3e4846" stroke-width="4" opacity=".5"/>',
              '<path d="M0 622 H1280" stroke="#e9d2a0" stroke-width="6" stroke-dasharray="65 52" opacity=".7"/>',
              '<path d="M0 498 H1280 V720 H0Z" fill="url(#v3roadgrain)"/>'])
    # Implied drainage channel and roadside kerb details
    for i in range(16):
        x=i*85
        q.append(f'<path d="M{x} 513 H{x+29}" stroke="#979e91" stroke-width="3" opacity=".6"/>')
        q.append(f'<path d="M{x+12} 553 l7 -2" stroke="#747c74" stroke-width="2" opacity=".36"/>')
    # Walking extras are behind the arriving bus; feet sit on pavement.
    for i in range(5):
        x=94+i*223+17*sin(t*(.7+i*.08)+i)
        y=515-(i%2)*4
        colors=["#5d8f82","#d5a86a","#858c73","#aa817e","#6f8b9f"]
        q.append(f'<g transform="translate({fmt(x)} {y}) scale(.58)">'
                 f'<ellipse cy="0" rx="29" ry="6" fill="#252c2b" opacity=".16"/>'
                 f'<path d="M-13 -48 L{-12+8*sin(t*4+i):.2f} 0 M13 -48 L{12-8*sin(t*4+i):.2f} 0" stroke="#4c4e4b" stroke-width="13"/>'
                 f'<path d="M-25 -136 Q0 -149 25 -136 L28 -51 H-28Z" fill="{colors[i]}" stroke="#55554d" stroke-width="2"/>'
                 f'<path d="M-26 -127 L-34 -80 M26 -128 L35 -77" fill="none" stroke="#b48460" stroke-width="13" stroke-linecap="round"/>'
                 f'<ellipse cy="-158" rx="24" ry="31" fill="#bb896a" stroke="#715443" stroke-width="2"/>'
                 '<path d="M-22 -174 Q0 -201 21 -176 L18 -168 Q0 -188 -21 -166Z" fill="#3c322c"/></g>')
    # Traffic and stop-event: the detailed hero bus will cover the right portion.
    for i in range(5):
        bx=(205+i*231+t*(18+i*2))%1500-90
        by=148+15*sin(t*.35+i)
        q.append(f'<path d="M{fmt(bx-14)} {fmt(by)} q8 -8 14 0 q8 -8 16 0" stroke="#3e5555" fill="none" stroke-width="2.3"/>')
    q.append('</g>')
    return ''.join(q)

def hero_bus(t):
    # Bus arrives on screen with true easing to a halt; tyres stop rotating.
    eased=smooth(t/3.5)
    x=-1030+1210*eased
    y=309+1.8*sin(t*2.2)*(1-eased)
    wheel_angle=t*320*(1-eased*.65)
    q=[f'<g id="v3-hero-bus" transform="translate({fmt(x)} {fmt(y)})">',
       '<ellipse cx="458" cy="296" rx="476" ry="24" fill="#171e20" opacity=".38"/>',
       '<path d="M35 13 Q35 4 59 4 H807 Q857 8 885 64 L896 238 Q897 259 867 264 H18 Q2 258 3 237 V75 Q4 23 35 13Z" fill="url(#v3bus)" stroke="#5b282c" stroke-width="5"/>',
       '<path d="M22 36 H854 Q877 47 881 68 H21Z" fill="#e9ded0" opacity=".87"/>',
       '<path d="M10 146 H893 V199 H10Z" fill="#dfc6a1" stroke="#b58e73" stroke-width="3"/>',
       '<path d="M13 173 H888" stroke="#844137" stroke-width="6" opacity=".82"/>',
       '<rect x="19" y="51" width="808" height="105" rx="7" fill="#d2d7cf" stroke="#f3e8cf" stroke-width="8"/>',
       '<rect x="28" y="60" width="791" height="85" fill="url(#v3glass)"/>',
       '<path d="M45 137 L171 65 H192 L91 137 M320 139 L435 64 H454 L351 139 M581 139 L695 64 H716 L609 139" stroke="#e7f2e6" stroke-width="13" opacity=".20"/>',
       '<rect x="343" y="6" width="209" height="48" rx="7" fill="#344648" stroke="#e6cf9d" stroke-width="5"/>',
       '<text x="446" y="37" text-anchor="middle" font-family="DejaVu Sans" font-weight="bold" font-size="21" fill="#ffedba">NEGOMBO</text>',
       '<path d="M22 221 H878" stroke="#f5bf98" stroke-width="4" opacity=".7"/>',
       '<path d="M31 249 H881" stroke="#d6c1a3" stroke-width="7"/>',
       '<path d="M39 259 H886" stroke="#313e43" stroke-width="7"/>',
       '<rect x="803" y="153" width="60" height="84" rx="4" fill="#9e4040" stroke="#e2b388" stroke-width="3"/>',
       '<path d="M830 159 V232 M812 200 H855" stroke="#70443b" stroke-width="3"/>',
       '<path d="M865 44 L900 32 L905 60 L876 69Z" fill="#3e4849" stroke="#d2c9b3" stroke-width="4"/>',
       '<path d="M870 61 L850 89" stroke="#414c4f" stroke-width="5"/>',
       '<path d="M14 178 H40 V213 H14Z" fill="#f5e0aa" stroke="#6e5340" stroke-width="3"/>',
       '<path d="M865 176 H893 V214 H865Z" fill="#f5dca3" stroke="#6e5340" stroke-width="3"/>',
       '<rect x="345" y="241" width="205" height="18" rx="3" fill="#e2d5ad" stroke="#493b35" stroke-width="3"/>',
       '<text x="446" y="255" text-anchor="middle" font-family="DejaVu Sans" font-weight="bold" font-size="12" fill="#38484a">WP  BUS  2026</text>',
       '<text x="450" y="190" font-family="DejaVu Sans" font-size="29" font-weight="bold" text-anchor="middle" fill="#803c34" letter-spacing="2">SRI LANKA TRANSPORT</text>']
    # Dividers, realistic interior silhouettes seen through windows.
    for i in range(1,8):
        xx=28+i*96
        q.append(f'<path d="M{xx} 57 V147" stroke="#e9ddc6" stroke-width="7"/>')
    for i in (112,255,405,574,691,769):
        q.append(f'<path d="M{i-22} 142 Q{i-22} 117 {i} 116 Q{i+21} 119 {i+22} 142" fill="#5a746b" opacity=".69"/>')
        q.append(f'<ellipse cx="{i}" cy="108" rx="17" ry="20" fill="#4b6060" opacity=".74"/>')
    for center in (176,737):
        q.extend([f'<circle cx="{center}" cy="262" r="65" fill="#262b2e" stroke="#191e21" stroke-width="7"/>',
                  f'<circle cx="{center}" cy="262" r="39" fill="#afb2ae" stroke="#596569" stroke-width="6"/>',
                  f'<g transform="rotate({fmt(wheel_angle)} {center} 262)">'])
        for i in range(9):
            a=i*2*pi/9
            x1=center+15*cos(a); y1=262+15*sin(a)
            x2=center+32*cos(a); y2=262+32*sin(a)
            q.append(f'<path d="M{fmt(x1)} {fmt(y1)} L{fmt(x2)} {fmt(y2)}" stroke="#78888a" stroke-width="5"/>')
        q.extend(['</g>',f'<circle cx="{center}" cy="262" r="12" fill="#72838a"/>',
                  f'<path d="M{center-72} 262 A72 72 0 0 1 {center+72} 262" fill="none" stroke="#8a3432" stroke-width="11"/>'])
    # Subtle specular light, reflected edge and road use.
    q.extend(['<path d="M28 27 H845" fill="none" stroke="#f1b8a3" stroke-width="3" opacity=".65"/>',
              '<path d="M31 226 H871" stroke="#562f31" stroke-width="4" opacity=".6"/>',
              '<path d="M31 239 H871" stroke="#e0b99d" stroke-width="2" opacity=".7"/>',
              '</g>'])
    return ''.join(q)

def strap(x,t,phase):
    ang=sin(t*3.3+phase)*3
    return f'<g transform="rotate({fmt(ang)} {x} 130)"><path d="M{x} 129 V180" stroke="#686f64" stroke-width="5"/><path d="M{x-17} 178 Q{x} 214 {x+17} 178 L{x+11} 159 H{x-11}Z" fill="#d4b470" stroke="#7d7860" stroke-width="4"/></g>'

def window_landscape(t,which):
    moving=(t-4.4)*27
    clip="v3sideleft" if which=="left" else "v3sideright"
    q=[f'<g clip-path="url(#{clip})"><rect x="0" y="215" width="1280" height="262" fill="#a1ccca"/>',
       '<path d="M0 357 Q145 294 286 342 T600 338 T980 337 T1280 332 V466 H0Z" fill="#7cb18b"/>']
    for i in range(18):
        x=(i*136-moving)%1728-220
        y=443-(i%3)*12
        q.append(f'<path d="M{fmt(x)} {y} V{y-135}" stroke="#567356" stroke-width="{5+i%5}"/>')
        for k in range(5):
            q.append(f'<ellipse cx="{fmt(x+15*cos(k*1.3))}" cy="{fmt(y-116+14*sin(k*1.3))}" rx="{21+k%5*4}" ry="{15+k%3*4}" fill="{("#4d8a67","#79a977","#3f8063")[k%3]}"/>')
    q.append('</g>')
    return ''.join(q)

def seat(x,base,scale,side,front=False):
    # Each seat is a shaped backrest, padded cushion, leg supports and curved handhold.
    q=[f'<g transform="translate({x} {base}) scale({scale})">',
       '<ellipse cx="0" cy="7" rx="111" ry="20" fill="#263a39" opacity=".16"/>',
       '<path d="M-90 -155 Q-92 -182 -67 -186 H68 Q91 -181 91 -154 L92 -50 H-92Z" fill="#334c4b" stroke="#293f3c" stroke-width="7"/>',
       '<path d="M-83 -160 Q-82 -176 -66 -175 H65 Q81 -173 83 -155 V-45 H-83Z" fill="url(#v3seat)"/>',
       '<path d="M-70 -163 Q-2 -148 70 -161" fill="none" stroke="#c1ceac" stroke-width="7" opacity=".63"/>',
       '<path d="M-78 -75 Q0 -68 80 -77" fill="none" stroke="#9dbbae" stroke-width="3" opacity=".63"/>',
       '<path d="M-82 -43 Q0 -67 84 -43 L93 -11 Q0 1 -92 -11Z" fill="#365851" stroke="#283f3a" stroke-width="6"/>',
       '<path d="M-82 -43 Q0 -59 83 -42" fill="none" stroke="#88afa1" stroke-width="6"/>',
       '<path d="M-69 -9 V91 M70 -9 V92" stroke="#676c66" stroke-width="13"/>',
       '<path d="M-101 -115 V-23 Q-94 -15 -81 -26 M103 -116 V-23 Q95 -15 83 -26" fill="none" stroke="#d4c5a1" stroke-width="13"/>',
       '<rect x="-82" y="-173" width="162" height="134" fill="url(#v3weave)" opacity=".72"/>',
       '</g>']
    return ''.join(q)

def actor(x,foot,scale,kind="woman",seated=False,t=0,voice=0,gesture=0,seed=0,reach=0,lift=0):
    """One fully layered 2D human at a grounded world location.

    Seated knees bend into the front cushion instead of a standing leg clipping
    through a seat. Separate eye blinks, expressive hands and head rotations.
    """
    skin="#b7815f" if kind=="woman" else "#a9795c" if kind=="man" else "#99684b"
    outline="#504136"; shirt="url(#v3cloth)" if kind=="woman" else "url(#v3shirt)"
    pants="#4c5264" if kind!="woman" else "#425d58"
    b=sin(t*2.2+seed)*1.7
    nod=sin(t*.85+seed)*1.8+gesture*2
    eyes_closed=(sin(t*1.3+seed*2.7)>.985)
    mouth=3+voice*8
    arm=20*gesture+8*sin(t*1.25+seed)
    q=[f'<g transform="translate({fmt(x)} {fmt(foot+b)}) scale({scale})">',
       '<ellipse cx="0" cy="0" rx="66" ry="13" fill="#252c2e" opacity=".12"/>']
    if seated:
        # Thigh -> knee -> shin; bent human legs rest in front of chair cushion.
        for sgn in (-1,1):
            kx=sgn*43
            q.append(f'<path d="M{sgn*25} -94 Q{sgn*48} -77 {kx} -42 L{sgn*62} -17" stroke="{pants}" stroke-width="25" fill="none" stroke-linecap="round"/>')
            q.append(f'<path d="M{sgn*62} -17 L{sgn*65} 3" stroke="{pants}" stroke-width="17" stroke-linecap="round"/>')
            q.append(f'<path d="M{sgn*45} 3 H{sgn*84}" stroke="#303a3c" stroke-width="12" stroke-linecap="round"/>')
    else:
        for sgn in (-1,1):
            step=sin(t*4.3+seed)*4
            q.append(f'<path d="M{sgn*23} -93 Q{sgn*24+step} -50 {sgn*29} 0" stroke="{pants}" stroke-width="26" stroke-linecap="round" fill="none"/>')
            q.append(f'<path d="M{sgn*17} 2 H{sgn*51}" stroke="#30363b" stroke-width="12" stroke-linecap="round"/>')
    # Torso shaped to clothing, shoulders not a single unjointed rectangle.
    q.extend([f'<path d="M-48 -191 Q-17 -208 0 -204 Q23 -211 48 -190 L54 -104 Q23 -86 0 -92 Q-29 -87 -54 -106Z" fill="{shirt}" stroke="{outline}" stroke-width="3"/>',
              '<path d="M-43 -176 Q-33 -144 -38 -121 M35 -175 Q41 -144 39 -117" fill="none" stroke="#e8d0aa" stroke-width="5" opacity=".35"/>',
              '<path d="M-51 -106 Q0 -86 52 -105" stroke="#314850" stroke-width="4" opacity=".63" fill="none"/>',
              '<path d="M-14 -200 L-14 -180 Q0 -171 15 -181 L15 -201Z" fill="'+skin+'" stroke="'+outline+'" stroke-width="2"/>'])
    if kind=="woman":
        q += ['<path d="M-17 -191 Q-6 -175 7 -190" fill="none" stroke="#d4c59e" stroke-width="7"/>',
              '<path d="M-7 -182 L8 -132" stroke="#d0bf9b" stroke-width="6" opacity=".8"/>']
    else:
        q.append('<path d="M-10 -189 V-113" stroke="#f1d1ae" stroke-width="3" opacity=".65"/>')
        for y in (158,134,114):
            q.append(f'<circle cx="-10" cy="-{y}" r="2.5" fill="#725846"/>')
    # Left arm close to chair; right arm gestures, articulated at the elbow.
    for sgn in (-1,1):
        wristx=sgn*(44+9*sin(t*.75+seed)) + (sgn*arm if sgn==1 else 0) - (108*reach if sgn==-1 else 0) + (13*lift if sgn==1 else 0)
        wristy=-94-(42*gesture if sgn==1 else 0)-(115*reach if sgn==-1 else 0)-(63*lift if sgn==1 else 0)
        elbowx=sgn*(57+gesture*3)-(39*reach if sgn==-1 else 0)
        q += [f'<path d="M{sgn*46} -184 Q{elbowx} -154 {elbowx} -133 L{fmt(wristx)} {fmt(wristy)}" fill="none" stroke="{outline}" stroke-width="22" stroke-linecap="round" stroke-linejoin="round"/>',
              f'<path d="M{sgn*46} -184 Q{elbowx} -154 {elbowx} -133 L{fmt(wristx)} {fmt(wristy)}" fill="none" stroke="{skin}" stroke-width="16" stroke-linecap="round" stroke-linejoin="round"/>',
              f'<path d="M{sgn*46} -182 L{sgn*52} -157" stroke="{("#43747a" if kind=="woman" else "#c18b5f")}" stroke-width="25" stroke-linecap="round"/>',
              f'<ellipse cx="{fmt(wristx)}" cy="{fmt(wristy)}" rx="9" ry="13" fill="{skin}" stroke="{outline}" stroke-width="2"/>']
        for i in range(3):
            q.append(f'<path d="M{fmt(wristx+sgn*(i-1)*4)} {fmt(wristy+5)} v10" stroke="#986d50" stroke-width="2.4" stroke-linecap="round"/>')
    q.append(f'<g transform="rotate({fmt(nod)} 0 -216)">')
    q.extend([f'<ellipse cx="-34" cy="-218" rx="9" ry="13" fill="{skin}" stroke="{outline}" stroke-width="2"/>',
              f'<ellipse cx="35" cy="-218" rx="9" ry="13" fill="{skin}" stroke="{outline}" stroke-width="2"/>',
              f'<path d="M-34 -244 Q-31 -276 -1 -281 Q30 -278 36 -245 Q42 -211 18 -190 Q2 -175 -12 -187 Q-42 -205 -34 -244Z" fill="{skin}" stroke="{outline}" stroke-width="3"/>',
              '<path d="M-28 -245 Q-19 -255 -12 -256" fill="none" stroke="#e9b795" stroke-width="4" opacity=".6"/>',
              '<path d="M13 -201 Q25 -198 29 -206 M-28 -205 Q-23 -199 -16 -202" fill="none" stroke="#d09c7c" stroke-width="3" opacity=".55"/>'])
    if kind=="woman":
        q.extend(['<path d="M-35 -245 Q-45 -281 -13 -285 Q6 -299 28 -282 Q46 -269 37 -240 Q26 -268 18 -264 Q-6 -261 -12 -270 Q-26 -251 -35 -245Z" fill="#2c2a27" stroke="#39302c" stroke-width="2"/>',
                  '<path d="M32 -265 Q57 -231 35 -182 Q23 -187 22 -195 Q42 -239 32 -265Z" fill="#302d2b"/>',
                  '<circle cx="-35" cy="-212" r="3.9" fill="#e1c583"/><circle cx="34" cy="-211" r="3.9" fill="#e1c583"/>'])
    else:
        q.extend(['<path d="M-34 -244 Q-44 -277 -15 -287 Q13 -292 31 -278 Q41 -269 37 -246 Q31 -264 18 -263 Q-11 -253 -29 -256Z" fill="#302923" stroke="#39302b" stroke-width="2"/>',
                  '<path d="M-31 -266 Q-2 -279 28 -258" stroke="#272522" fill="none" stroke-width="5"/>'])
    q.append('<path d="M-21 -230 Q-15 -234 -8 -230 M9 -230 Q17 -236 24 -230" fill="none" stroke="#342c27" stroke-width="3.5"/>')
    for ex in (-15,16):
        if eyes_closed:
            q.append(f'<path d="M{ex-5} -221 Q{ex} -217 {ex+6} -221" fill="none" stroke="#3c2e29" stroke-width="2.5"/>')
        else:
            q += [f'<ellipse cx="{ex}" cy="-219" rx="5" ry="5.6" fill="#f3e6d2"/>',
                  f'<ellipse cx="{ex+1}" cy="-218" rx="2.8" ry="4" fill="#28342f"/>',
                  f'<circle cx="{ex}" cy="-220" r="1.3" fill="#fff"/>']
    q.extend(['<path d="M-1 -215 Q-6 -197 0 -197" fill="none" stroke="#895c47" stroke-width="2.1"/>',
              f'<ellipse cx="1" cy="-190" rx="{fmt(7+voice)}" ry="{fmt(mouth)}" fill="#703b39" stroke="#774842" stroke-width="2"/>',
              '<path d="M-6 -189 Q0 -185 6 -189" stroke="#eeb8a2" fill="none" stroke-width="1.6"/>',
              '</g></g>'])
    return ''.join(q)

def bag(x,y,t):
    # A clear, story-motivated action: woman retrieves her bag after the man's joke.
    # The bag rests on the vacant cushion, then shifts towards her after the punchline.
    pull=smooth((t-8.55)/.7)
    xx=x-104*pull
    y=y-17*pull
    return f"""<g id="v3-story-bag" transform="translate({fmt(xx)} {y})">
    <ellipse cx="0" cy="52" rx="66" ry="14" fill="#1f292b" opacity=".2"/>
    <path d="M-23 -52 V-69 Q-23 -84 -8 -84 H9 Q24 -84 24 -69 V-52" fill="none" stroke="#4a3b32" stroke-width="9"/>
    <rect x="-61" y="-51" width="123" height="106" rx="16" fill="#9a6c4b" stroke="#514235" stroke-width="5"/>
    <path d="M-53 -42 L-44 42 Q0 59 48 43 L53 -42" fill="none" stroke="#c89d73" stroke-width="6"/>
    <path d="M-28 -47 V55 M28 -47 V55" fill="none" stroke="#694b3d" stroke-width="4"/>
    <rect x="-55" y="-9" width="110" height="15" rx="4" fill="#cfad7f" opacity=".7"/>
    <rect x="-11" y="14" width="22" height="13" rx="3" fill="#776351" stroke="#dfbf87" stroke-width="2"/>
    </g>"""

def interior(t):
    q=['<g id="v3-interior">',
       '<rect width="1280" height="720" fill="#c4c9c1"/>',
       '<rect width="1280" height="465" fill="#aec9c7"/>',
       # Main front windscreen with clear landscape and driver/right-hand steering.
       '<path d="M474 181 H812 V339 H474Z" fill="#bedbd1" stroke="#697672" stroke-width="12"/>',
       '<g clip-path="url(#v3wind)">',
       '<rect x="460" y="186" width="370" height="150" fill="#95c2bc"/>',
       '<path d="M470 303 Q612 261 820 289 V345 H470Z" fill="#60876e"/>',
       '<path d="M620 343 L670 291 H710 L810 344" fill="#777d77" opacity=".7"/>',
       '<path d="M610 343 L674 297" stroke="#d1c6a4" stroke-width="4"/>',
       '</g>',
       # Roof, wall and aisle perspective.
       '<path d="M0 0 H1280 V142 Q640 196 0 142Z" fill="#e9dec7" stroke="#9e9d8b" stroke-width="7"/>',
       '<path d="M0 143 L445 193 L463 429 L0 558Z" fill="#b8afa0" stroke="#7f887e" stroke-width="5"/>',
       '<path d="M1280 143 L829 194 L817 425 L1280 560Z" fill="#b8afa0" stroke="#7f887e" stroke-width="5"/>',
       '<path d="M565 357 H713 L805 720 H475Z" fill="url(#v3floor)"/>',
       '<path d="M565 362 L474 720 M713 362 L805 720" stroke="#c4b49d" stroke-width="8" opacity=".74"/>',
       '<path d="M630 362 L636 720" stroke="#e0d0ad" stroke-width="4" opacity=".25"/>',
       '<path d="M0 146 L440 192 M1280 146 L833 193" stroke="#dad5be" stroke-width="9"/>',
       # The landscape must be drawn AFTER the opaque walls, but BEFORE glass
       # frames; the older stage hid the entire moving scenery behind a wall.
       window_landscape(t,"left"),window_landscape(t,"right"),
       # Distinct left / right side window frames: not fake floating windows.
       '<rect x="17" y="221" width="277" height="244" rx="9" fill="none" stroke="#e9dfc6" stroke-width="15"/>',
       '<rect x="989" y="221" width="277" height="244" rx="9" fill="none" stroke="#e9dfc6" stroke-width="15"/>',
       '<path d="M147 219 V461 M1115 221 V460" stroke="#e4d9c3" stroke-width="11"/>',
       '<path d="M22 239 L124 261 M997 239 L1100 261" stroke="#edf7e4" stroke-width="13" opacity=".34"/>',
       '<path d="M18 465 L0 720 M1264 465 L1280 720" stroke="#818a7a" stroke-width="18"/>',
       # Roof panels, fluorescent lighting fixtures, overhead baggage racks
       '<path d="M0 109 H1280" stroke="#a29d89" stroke-width="5"/>',
       '<rect x="421" y="24" width="440" height="41" rx="11" fill="#c9c8ad" stroke="#7e857a" stroke-width="4"/>',
       '<rect x="445" y="34" width="395" height="18" rx="7" fill="#fff8e5" opacity=".92"/>',
       '<path d="M27 157 H425 M856 157 H1252" stroke="#a28b70" stroke-width="9"/>',
       '<path d="M23 173 H421 M857 173 H1260" stroke="#d4c3a1" stroke-width="5"/>',
       '<path d="M376 147 H903" stroke="#aea78f" stroke-width="10"/>',
       '<path d="M376 152 H903" stroke="#f0dabb" stroke-width="3"/>',
       # Dashboard, driver partition, and right-hand driver.
       '<path d="M465 336 Q635 312 822 338 L815 408 Q640 432 462 408Z" fill="#6a7169" stroke="#3e4d4b" stroke-width="5"/>',
       '<path d="M692 379 Q680 332 699 320 Q710 312 729 322 Q748 338 744 371Z" fill="#3f5550"/>',
       '<circle cx="725" cy="346" r="28" fill="none" stroke="#273738" stroke-width="9"/>',
       '<circle cx="725" cy="346" r="6" fill="#313638"/>',
       '<path d="M725 346 l-19 15 M725 346 l22 13 M725 346 l0 -21" stroke="#253637" stroke-width="5"/>',
       '<path d="M689 370 H800 V408 H689Z" fill="#61706a" stroke="#495954" stroke-width="4"/>',
       '<ellipse cx="746" cy="291" rx="16" ry="23" fill="#8f684b" stroke="#51483c" stroke-width="2"/>',
       '<path d="M727 281 Q729 260 743 260 Q765 260 763 286Z" fill="#3b3630"/>',
       '<path d="M720 315 Q735 302 757 318 L769 376 H711Z" fill="#77917f" stroke="#4e6254" stroke-width="3"/>']
    # Floor seam perspective and tiny non-glossy tread marks beneath the seats.
    for k in range(8):
        fx=568-k*12
        fy=402+k*39
        q.append(f'<path d="M{fmt(fx)} {fy} H{fmt(700+k*11)}" stroke="#a29d8e" stroke-width="2" opacity=".23"/>')
    # Row seats at 3 scaled distances, so the aisle perspective is legible.
    for x,base,s in [(358,443,.47),(921,443,.47),(261,513,.66),(1010,513,.66),
                     (135,625,.97),(1145,625,.97)]:
        q.append(seat(x,base,s,"left" if x<640 else "right"))
    # Small correctly SEATED background riders.
    q += [actor(354,452,.46,"man",True,t,seed=1),
          actor(934,452,.46,"woman",True,t,seed=3),
          actor(250,510,.58,"man",True,t,seed=7),
          actor(1030,512,.58,"woman",True,t,seed=5)]
    # Main seated lady and man standing near (not through) the aisle.
    woman_talk=(6.0<=t<7.2 or 8.45<=t<9.9)
    man_talk=(4.6<=t<5.9 or 7.25<=t<8.4)
    bag_point=smooth((t-7.14)/.32)*(1-smooth((t-8.16)/.33))
    q += [
      # Foreground lady and the reserved seat are next to each other on the left.
      seat(276,666,1.00,"left"),
      actor(272,670,1.08,"woman",True,t,.72*max(0,sin(11*t)) if woman_talk else 0,
            .52 if woman_talk else 0,seed=11,lift=smooth((t-8.5)/.57)),
      seat(474,640,.80,"right"),
      bag(476,556,t),
      # Man points at the bag during the ticket question instead of freezing.
      actor(690,698,1.03,"man",False,t,.7*max(0,sin(10.5*t)) if man_talk else 0,
            .67 if man_talk else .1,seed=15,reach=bag_point),
    ]
    # Glossy window edges, bars, and swaying hanging straps are foremost details.
    for xx in (135,245,353,464,575,688,797,909,1022,1137):
        q.append(strap(xx,t,xx*.017))
    q += ['<path d="M505 184 L501 690 M819 184 L823 691" fill="none" stroke="#d2bea0" stroke-width="8" opacity=".8"/>',
          '<path d="M507 184 L503 691 M821 185 L825 692" fill="none" stroke="#fff0c9" stroke-width="2" opacity=".45"/>',
          '<rect x="0" y="0" width="1280" height="720" fill="#fbe2ae" opacity=".035"/>',
          '</g>']
    return ''.join(q)
