"""Real Look V7: original painted Sri Lankan roadside bus stop.

Foreground/middle/distance are geometric depth planes. Buildings have
realistic muted plaster, awnings, glass storefronts and weathering; the vivid
color comes from moving bus, people, fruit, plant life and sunlight.
"""
from math import sin,cos,pi
from cinematic_v3 import coconut,broad_tree
from html import escape

def F(x): return f"{x:.2f}"

def defs():
    return """<defs>
    <linearGradient id="s7sky" x2="0" y2="1">
      <stop stop-color="#568aa7"/><stop offset=".37" stop-color="#88b6c2"/>
      <stop offset=".75" stop-color="#dfd6b6"/><stop offset="1" stop-color="#f2cf9d"/></linearGradient>
    <linearGradient id="s7plaster" x2="0" y2="1">
      <stop stop-color="#d9cebb"/><stop offset=".36" stop-color="#b8ab98"/>
      <stop offset="1" stop-color="#918678"/></linearGradient>
    <linearGradient id="s7asphalt" x2="0" y2="1">
      <stop stop-color="#626767"/><stop offset=".32" stop-color="#4c5557"/>
      <stop offset="1" stop-color="#343d42"/></linearGradient>
    <radialGradient id="s7sun"><stop stop-color="#fff5d7" stop-opacity=".76"/>
      <stop offset="1" stop-color="#f9d69d" stop-opacity="0"/></radialGradient>
    <pattern id="s7wallGrain" width="27" height="32" patternUnits="userSpaceOnUse">
      <path d="M2 8 h5 M18 25 l6 -1 M11 4 l2 -2" stroke="#715f54" stroke-width=".8" opacity=".13"/></pattern>
    <pattern id="s7roadDust" width="41" height="39" patternUnits="userSpaceOnUse">
      <path d="M3 12 h5 M26 18 h3 M33 35 h6 M13 27 l3 0" stroke="#acaca1" stroke-width=".8" opacity=".2"/></pattern>
    </defs>"""

def shop(x,y,w,h,index,sign):
    plaster=("#b2a58f","#c4b9a4","#a7aba2","#baa790","#b8b3a4","#c0b29c")[index%6]
    accent=("#6b7973","#855f51","#5b8285","#86705b","#7f635b","#536f75")[index%6]
    awning=("#a86956","#708b79","#a47c66","#65868d","#a27a58","#8b8a6b")[index%6]
    xx=float(x);yy=float(y)
    q=[f'<g transform="translate({x} {y})">',
       f'<rect width="{w}" height="{h}" fill="{plaster}" stroke="#6f6b61" stroke-width="2"/>',
       f'<rect width="{w}" height="{h}" fill="url(#s7wallGrain)" opacity=".6"/>',
       f'<path d="M-9 0 L22 -30 H{w+6} L{w+11} 2Z" fill="#74594d" stroke="#64534a" stroke-width="3"/>',
       f'<path d="M-5 -4 L28 -26 H{w+5}" stroke="#d8b19a" stroke-width="4" opacity=".5" fill="none"/>',
       f'<rect x="7" y="12" width="{w-14}" height="40" fill="{accent}" stroke="#d2be9e" stroke-width="5"/>',
       f'<text x="{w/2}" y="38" text-anchor="middle" fill="#f4ebd4" font-family="DejaVu Sans" font-weight="bold" font-size="15">{escape(sign)}</text>',
       f'<path d="M6 62 H{w-6} L{w-22} 102 H20Z" fill="{awning}" stroke="#6d5247" stroke-width="4"/>',
       f'<path d="M12 61 H{w-12}" stroke="#edcba7" stroke-width="3"/>',
       # Glass sliding panel on left; shutter on right.
       f'<rect x="12" y="109" width="{w*.44}" height="{h-114}" fill="#576b68" stroke="#bcb9a8" stroke-width="7"/>',
       f'<path d="M17 118 L{F(w*.36)} {h-15}" stroke="#bbd4c5" stroke-width="12" opacity=".18"/>',
       f'<rect x="{F(w*.54)}" y="108" width="{F(w*.36)}" height="{h-112}" fill="#818779" stroke="#c3b7a4" stroke-width="7"/>']
    for k in range(8):
        y2=120+k*(h-125)/9
        q.append(f'<path d="M{F(w*.55)} {F(y2)} H{F(w*.89)}" stroke="#adad9f" stroke-width="2" opacity=".67"/>')
    for k in range(7):
        px=15+k*(w-30)/6
        q.append(f'<path d="M{F(px)} 68 L{F(px-5)} 89" stroke="{("#f0c8ab" if k%2 else "#81564b")}" stroke-width="6" opacity=".68"/>')
    # Real patchiness, downpipes, steps at curb and sign wires.
    q.extend([
      f'<path d="M{w-6} 52 V{h}" stroke="#a29a83" stroke-width="4"/>',
      f'<path d="M-5 {h} H{w+4} L{w+12} {h+7} H-9Z" fill="#9e9380"/>',
      f'<path d="M18 112 L42 105 M{w-35} 119 L{w-15} 114" stroke="#ded2bd" opacity=".34" stroke-width="3"/>'])
    for k in range(12):
        sx=6+(k*29)%(w-20); sy=110+(k*23)%(h-118)
        q.append(f'<path d="M{sx} {sy} l{2+k%3} {1+(k%2)}" stroke="#655a4b" stroke-width="1" opacity=".12"/>')
    q.append('</g>')
    return ''.join(q)

def human_extra(x,y,k,t,s=.58):
    shirt=("#7a9b86","#cc9b71","#6c91a5","#aa8676","#778f87")[k%5]
    skin=("#b9815e","#cc9976","#9e6f52")[k%3]
    stride=sin(t*(2.7+k*.13)+k)*5
    q=[f'<g transform="translate({F(x)} {F(y)}) scale({s})">',
       '<ellipse cx="0" cy="4" rx="30" ry="5" fill="#27332e" opacity=".15"/>']
    for side in (-1,1):
        q.append(f'<path d="M{side*16} -82 Q{side*16+stride} -49 {side*21+stride} -4" stroke="#53605c" stroke-width="14" stroke-linecap="round" fill="none"/>')
        q.append(f'<path d="M{side*20+stride-7} -4 H{side*20+stride+12}" stroke="#333a3e" stroke-width="8" stroke-linecap="round"/>')
    q.extend([f'<path d="M-25 -154 Q0 -166 28 -152 L32 -88 H-31Z" fill="{shirt}" stroke="#55655c" stroke-width="2"/>',
              f'<path d="M-24 -146 Q-44 -124 -35 -88 M27 -145 Q36 -119 31 -95" stroke="{skin}" stroke-width="12" stroke-linecap="round" fill="none"/>',
              f'<path d="M-12 -166 V-153 H12 V-166" fill="{skin}"/>',
              f'<path d="M-23 -190 Q-21 -213 0 -215 Q23 -213 24 -192 L18 -174 Q0 -162 -17 -178Z" fill="{skin}" stroke="#7a5c49" stroke-width="2"/>',
              '<path d="M-23 -190 Q-29 -216 -6 -222 Q21 -225 25 -197 Q13 -211 0 -207 Q-13 -211 -23 -190Z" fill="#37302a"/>',
              '</g>'])
    return ''.join(q)

def tuk(x,y,s=1.):
    q=[f'<g transform="translate({F(x)} {F(y)}) scale({s})">',
       '<ellipse cx="103" cy="112" rx="127" ry="13" fill="#242b29" opacity=".18"/>',
       '<path d="M5 46 Q10 15 49 7 H141 Q179 20 195 65 L210 104 H9Z" fill="#d3ad54" stroke="#554634" stroke-width="5"/>',
       '<path d="M45 22 H132 Q150 35 160 70 H33Z" fill="#648c8c" stroke="#eee0bb" stroke-width="6"/>',
       '<path d="M53 29 L85 64" stroke="#dcebe1" stroke-width="10" opacity=".24"/>',
       '<path d="M165 66 H190 V102 H149Z" fill="#425c51"/>',
       '<path d="M9 86 H202" stroke="#e9d08b" stroke-width="5"/>',
       '<path d="M7 108 H205" stroke="#424c49" stroke-width="6"/>']
    for wx in (45,173):
        q.append(f'<circle cx="{wx}" cy="110" r="24" fill="#293034" stroke="#1d2426" stroke-width="3"/>')
        q.append(f'<circle cx="{wx}" cy="110" r="12" fill="#b3b7ad" stroke="#5d6563" stroke-width="2"/>')
    q.append('</g>')
    return ''.join(q)

def street(t):
    q=['<g id="v7-real-sri-lankan-street">',defs(),
       '<rect width="1280" height="720" fill="url(#s7sky)"/>',
       '<circle cx="1060" cy="132" r="262" fill="url(#s7sun)"/>',
       '<path d="M0 311 Q170 248 348 288 Q493 257 615 278 Q805 230 949 285 Q1151 252 1280 282 V518 H0Z" fill="#749a8b" opacity=".54"/>',
       '<path d="M0 341 Q245 310 415 331 Q641 296 811 318 Q1030 297 1280 321 V502 H0Z" fill="#5f8a77" opacity=".65"/>']
    for i in range(7):
        xx=i*217-67+sin(i+t*.17)*7
        yy=98+i%3*33
        q.append(f'<ellipse cx="{F(xx)}" cy="{yy}" rx="{86+i%2*21}" ry="{20+i%3*4}" fill="#fff3d7" opacity=".2"/>')
    for i,(x,y,w,h,sign) in enumerate([
        (0,314,173,187,"GROCERY"),(180,288,188,212,"TEA SHOP"),
        (375,309,156,191,"BAKERY"),(807,290,159,209,"FRUITS"),
        (974,280,153,219,"MARKET"),(1136,309,155,189,"PHARMACY")
    ]):
        q.append(shop(x,y,w,h,i,sign))
    # Roof water tanks, drainpipes, exposed electrical cables, roadside trees.
    for xx,yy in ((300,263),(1094,252)):
        q.append(f'<rect x="{xx}" y="{yy}" width="50" height="31" rx="5" fill="#4d5250" stroke="#a7a58d" stroke-width="3"/>')
        for s in range(3):
            q.append(f'<path d="M{xx+10+s*13} {yy+4} V{yy+28}" stroke="#666d63" stroke-width="1"/>')
    for xx in (325,1120):
        q += [f'<path d="M{xx} 226 V505 M{xx-22} 258 H{xx+22}" stroke="#6f7065" stroke-width="6"/>',
              f'<rect x="{xx-16}" y="248" width="12" height="7" rx="1" fill="#dad8c3"/>']
    q.extend(['<path d="M0 258 Q300 287 650 262 Q957 279 1280 253" fill="none" stroke="#475554" stroke-width="2.5" opacity=".62"/>',
              '<path d="M0 266 Q300 294 650 270 Q957 287 1280 261" fill="none" stroke="#566362" stroke-width="1.3" opacity=".6"/>'])
    q.extend([broad_tree(745,499,.85,t),coconut(576,496,.84,t),coconut(1252,501,.8,t)])
    q += ['<path d="M0 489 Q540 478 1280 490 V539 H0Z" fill="#beb4a1"/>',
          '<path d="M0 508 Q540 500 1280 508" fill="none" stroke="#e6d5b9" stroke-width="6" opacity=".68"/>',
          '<path d="M0 537 Q540 525 1280 538 V720 H0Z" fill="url(#s7asphalt)"/>',
          '<rect x="0" y="535" width="1280" height="185" fill="url(#s7roadDust)"/>',
          '<path d="M0 537 Q550 525 1280 539" stroke="#c6b491" stroke-width="12" fill="none"/>',
          '<path d="M0 548 Q550 537 1280 550" stroke="#e9d8b2" stroke-width="3" opacity=".6" fill="none"/>',
          '<path d="M0 653 H1280" stroke="#d7c59a" opacity=".82" stroke-width="6" stroke-dasharray="77 68"/>',
          '<path d="M0 696 H1280" stroke="#26353c" opacity=".36" stroke-width="3"/>']
    # Drainage grid and tactile bus platform, consistent perspective.
    for j in range(16):
        x=j*88
        q.append(f'<path d="M{x} 530 l35 1" stroke="#847d6f" stroke-width="2.2"/>')
        q.append(f'<path d="M{x+20} 545 l8 -1" stroke="#686d69" stroke-width="2" opacity=".42"/>')
    # Bus-stop board, metal canopy, waiting customers, fruit baskets.
    q += ['<path d="M1184 389 V537" stroke="#526762" stroke-width="8"/>',
          '<rect x="1111" y="386" width="150" height="55" rx="6" fill="#385d62" stroke="#e0d0a9" stroke-width="4"/>',
          '<text x="1186" y="412" font-family="DejaVu Sans" font-weight="bold" font-size="16" fill="#fff6d6" text-anchor="middle">BUS HALT</text>',
          '<text x="1186" y="430" font-family="DejaVu Sans" font-size="11" fill="#fae3b4" text-anchor="middle">NEGOMBO ROUTE</text>',
          '<path d="M1134 443 H1241 L1251 459 H1125Z" fill="#827c65" stroke="#5c5e51" stroke-width="3"/>',
          '<path d="M1139 458 V510 M1233 458 V510" stroke="#667268" stroke-width="6"/>']
    for k in range(5):
        xx=818+k*18
        q.append(f'<circle cx="{xx}" cy="{478-7*sin(k)}" r="12" fill="{("#d19a43","#9ca960","#e1ae63")[k%3]}" stroke="#6d6846" stroke-width="2"/>')
    q += ['<path d="M807 478 Q851 520 918 478Z" fill="#987653" stroke="#675640" stroke-width="5"/>']
    for k in range(4):
        x=55+k*300+16*sin(t*(.6+k*.12))
        q.append(human_extra(x,518,k,t,.63))
    # A three-wheeler drives behind the main red bus, not in the foreground.
    if t<2.9:
        q.append(tuk(1270-165*t,502,.39))
    for k in range(6):
        bx=(55+k*237+t*14)%1360
        by=148+25*sin(k*.7+t*.2)
        q.append(f'<path d="M{F(bx-13)} {F(by)} q7 -8 13 0 q8 -9 15 0" fill="none" stroke="#3d5552" stroke-width="2"/>')
    q.append('</g>')
    return ''.join(q)
