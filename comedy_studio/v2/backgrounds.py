"""Hand-drawn-style vector backgrounds for Comedy Studio V2 (original geometry)."""
import math


def definitions():
    return """
<defs>
  <linearGradient id="sky" x2="0" y2="1"><stop stop-color="#71aaca"/><stop offset=".6" stop-color="#c2e2dc"/><stop offset="1" stop-color="#f5ddac"/></linearGradient>
  <linearGradient id="road" x2="0" y2="1"><stop stop-color="#5c6363"/><stop offset="1" stop-color="#343c40"/></linearGradient>
  <linearGradient id="plaster" x2="0" y2="1"><stop stop-color="#d4c9af"/><stop offset="1" stop-color="#ad9981"/></linearGradient>
  <linearGradient id="glass" x2=".1" y2="0" x1=".9" y1="1"><stop stop-color="#bad9d5"/><stop offset=".47" stop-color="#719a9d"/><stop offset="1" stop-color="#3f646c"/></linearGradient>
  <linearGradient id="floor" x2="0" y2="1"><stop stop-color="#9b9382"/><stop offset="1" stop-color="#4c5557"/></linearGradient>
  <radialGradient id="sunlight"><stop stop-color="#fff4d4" stop-opacity=".65"/><stop offset="1" stop-color="#fff4d4" stop-opacity="0"/></radialGradient>
  <filter id="soft"><feGaussianBlur stdDeviation="12"/></filter>
</defs>
"""


def palm(x, y, s=1, sway=0):
    leaves = []
    for j in range(8):
        a = -math.pi + j*math.pi/7 + sway
        x2 = 68*math.cos(a); y2 = 25*math.sin(a)-45
        leaves.append(f'<path d="M0 -137 Q{x2*.58:.1f} {-175+y2:.1f} {x2:.1f} {-137+y2:.1f} Q{x2*.5:.1f} {-134+y2*.7:.1f} 0 -137" fill="{["#3a6852","#477b54","#52875c"][j%3]}" stroke="#284f3d" stroke-width="1.8"/>')
    return (f'<g transform="translate({x},{y}) scale({s})"><path d="M0 10 Q-14 -50 0 -140" fill="none" stroke="#6e5c42" stroke-width="16"/>'
            f'<path d="M-4 10 Q-17 -50 -3 -135" fill="none" stroke="#a28a66" stroke-width="4"/>'
            + ''.join(leaves) + '</g>')


def shop(x, y, w, h, name, wall="#c4b6a0"):
    return f"""
<g transform="translate({x},{y})">
  <path d="M0 0 H{w} V{h} H0 Z" fill="{wall}" stroke="#766f62" stroke-width="2"/>
  <path d="M-10 0 L20 -31 H{w+9} L{w} 0Z" fill="#8b5948" stroke="#654e41" stroke-width="3"/>
  <path d="M7 12 H{w-7} V55 H7Z" fill="#708a83" stroke="#ded6b9" stroke-width="7"/>
  <rect x="5" y="57" width="{w-10}" height="15" rx="2" fill="#cdbb8d"/>
  <path d="M3 70 L{w-3} 70 L{w-8} 93 L8 93Z" fill="#a36651"/>
  <path d="M{w*.48:.0f} 98 H{w-12} V{h}" fill="#746b5f" stroke="#574f46" stroke-width="5"/>
  <rect x="7" y="102" width="{w*.42:.0f}" height="{h-110}" fill="#8b9290" stroke="#e9d7b5" stroke-width="5"/>
  <text x="{w/2:.0f}" y="45" fill="#f3ecdb" font-family="DejaVu Sans,sans-serif" font-size="12" font-weight="bold" text-anchor="middle">{name}</text>
</g>"""


def exterior(t=0):
    chunks = ['<rect width="1280" height="720" fill="url(#sky)"/>']
    chunks += ['<circle cx="985" cy="135" r="215" fill="url(#sunlight)"/>',
               '<path d="M0 322 Q140 240 300 294 T620 275 T955 300 T1280 258 V500 H0Z" fill="#789f8e" opacity=".58"/>',
               '<path d="M0 351 Q240 312 390 341 T780 337 T1280 343 V500 H0Z" fill="#587e72" opacity=".72"/>']
    for x,y,s in [(160,98,.6),(630,72,.8),(1010,115,.68)]:
        chunks.append(f'<g fill="#f4f4e7" opacity=".72"><ellipse cx="{x}" cy="{y}" rx="{75*s}" ry="{28*s}"/><ellipse cx="{x+30}" cy="{y-12}" rx="{40*s}" ry="{30*s}"/></g>')
    for x,y,w,h,name,wall in [
        (20,309,152,185,"GROCERY","#b0a794"),(175,279,172,215,"TEA SHOP","#c1b7a0"),
        (356,301,148,195,"BAKERY","#c6ad8e"),(824,297,140,195,"FRUITS","#aca28f"),
        (981,284,170,207,"MARKET","#c0b3a3"),(1158,317,140,178,"SHOP","#b7ab99")
    ]: chunks.append(shop(x,y,w,h,name,wall))
    chunks.extend([palm(770,412,.95),palm(1169,403,.9),palm(566,389,.8)])
    chunks += ['<path d="M0 488 L1280 474 V720 H0Z" fill="url(#road)"/>',
               '<path d="M0 500 Q460 495 1280 500" fill="none" stroke="#beb9a6" stroke-width="18"/>',
               '<path d="M0 527 H1280" stroke="#e6ddbc" stroke-width="5" opacity=".8"/>',
               '<path d="M0 665 H1280" stroke="#e9dfb8" stroke-width="7" stroke-dasharray="60 43" opacity=".8"/>',
               '<path d="M0 500 H1280 V509 H0Z" fill="#a09d83"/>',
               '<path d="M1076 455 H1086 V522 H1076Z" fill="#4a4f4c"/>',
               '<rect x="1014" y="422" width="135" height="44" rx="7" fill="#375d66" stroke="#f0e6cd" stroke-width="4"/>',
               '<text x="1081" y="448" text-anchor="middle" fill="#fff1d4" font-family="DejaVu Sans" font-weight="bold" font-size="18">BUS STOP</text>']
    for x in range(12,1280,185):
        chunks.append(f'<path d="M{x} 510 q28 -10 50 0" stroke="#5a6c54" fill="none" stroke-width="4"/>')
    chunks += ['<rect x="0" y="0" width="1280" height="720" fill="#f6d9a1" opacity=".06"/>']
    return '\n'.join(chunks)


def interior(t=0):
    p=['<rect width="1280" height="720" fill="#bdb8a8"/>',
       '<path d="M0 0 H1280 V180 H0Z" fill="#e6dfcc"/>',
       '<path d="M0 160 H1280 V219 H0Z" fill="#7f877f"/>',
       '<path d="M0 218 H1280 V720 H0Z" fill="#8f948e"/>',
       '<path d="M340 720 L530 360 H755 L950 720Z" fill="url(#floor)"/>',
       '<path d="M0 255 L360 295 V720 H0Z" fill="#9b8b77"/>',
       '<path d="M920 295 L1280 255 V720 H920Z" fill="#958875"/>',
       '<path d="M440 225 H840 V367 H440Z" fill="url(#glass)" stroke="#eee4d0" stroke-width="11"/>',
       '<path d="M635 230 V362" stroke="#e9dfc6" stroke-width="8"/>',
       '<path d="M0 268 Q640 240 1280 268" fill="none" stroke="#d8ccac" stroke-width="9"/>',
       '<rect x="0" y="90" width="1280" height="34" fill="#777e77"/>',
       '<path d="M0 131 H1280" fill="none" stroke="#d3ceb7" stroke-width="10"/>',
       '<path d="M0 142 H1280" fill="none" stroke="#6a6f68" stroke-width="3"/>',
       '<path d="M620 400 V720" stroke="#dad3bf" stroke-width="5" opacity=".25"/>',
       '<path d="M655 400 V720" stroke="#dad3bf" stroke-width="5" opacity=".25"/>']
    for x in (28,207,1032,1195):
        p.append(f'<rect x="{x}" y="250" width="150" height="215" rx="12" fill="url(#glass)" stroke="#d5ccaf" stroke-width="10"/>')
        p.append(f'<path d="M{x+12} 423 L{x+102} 270" stroke="#e2e8df" stroke-width="15" opacity=".25"/>')
    for x in range(105,1280,143):
        p.append(f'<path d="M{x} 126 V176" stroke="#5b6768" stroke-width="8"/>')
        p.append(f'<path d="M{x-18} 173 Q{x} 210 {x+18} 173 L{x+12} 156 H{x-12}Z" fill="#d2b870" stroke="#77766b" stroke-width="3"/>')
    for x in (80,960):
        p.append(f'<path d="M{x} 420 L{x+18} 720 M{x+200} 430 L{x+150} 720" stroke="#e0d4b8" stroke-width="9"/>')
    for x in (0,950):
        p.append(f'<rect x="{x}" y="449" width="310" height="142" rx="31" fill="#607b73" stroke="#374f4e" stroke-width="8"/>')
        p.append(f'<path d="M{x+10} 506 H{x+300}" stroke="#96a79a" stroke-width="4" opacity=".7"/>')
        p.append(f'<path d="M{x+35} 586 L{x+45} 705 M{x+275} 586 L{x+268} 705" stroke="#5b5b55" stroke-width="19"/>')
    p.append('<path d="M350 720 L535 425 H745 L930 720" fill="none" stroke="#dcc7a8" stroke-width="8" opacity=".5"/>')
    p.append('<rect x="0" y="0" width="1280" height="720" fill="#e3bc83" opacity=".055"/>')
    return '\n'.join(p)


def background(scene,t):
    return definitions() + (exterior(t) if scene=="exterior" else interior(t))
