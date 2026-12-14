"""Real Look V7: physically placed bus paint, metal, glass, wear and fittings.

All geometry is original vector illustration, with material layers informed by
real Sri Lankan public-bus references. No photo has been copied or traced.
"""
from math import sin

def F(x):return f"{x:.2f}"

def defs():
    return """<defs>
    <linearGradient id="m7redSide" x2="0" y2="1"><stop stop-color="#ec8a76"/>
       <stop offset=".12" stop-color="#c34742"/><stop offset=".68" stop-color="#9e383d"/>
       <stop offset="1" stop-color="#682c36"/></linearGradient>
    <linearGradient id="m7nightGlass" x2=".1" y2=".1" x1=".95" y1="1">
       <stop stop-color="#a7cbd0"/><stop offset=".23" stop-color="#427780"/>
       <stop offset=".6" stop-color="#324f60"/><stop offset="1" stop-color="#263d4a"/></linearGradient>
    <linearGradient id="m7seatFabric" x2="0" y2="1">
       <stop stop-color="#6c9699"/><stop offset=".18" stop-color="#426e79"/>
       <stop offset=".65" stop-color="#2e5362"/><stop offset="1" stop-color="#1d3b49"/></linearGradient>
    <linearGradient id="m7metal" x2="0" y2="1">
       <stop stop-color="#f1e9d7"/><stop offset=".35" stop-color="#aab1a9"/>
       <stop offset=".65" stop-color="#707f7c"/><stop offset="1" stop-color="#46595c"/></linearGradient>
    <pattern id="m7seatGrain" width="12" height="12" patternUnits="userSpaceOnUse">
       <path d="M1 2 l4 1 M8 7 l4 -1 M4 11 l3 -1" stroke="#d6edf2" stroke-width=".7" opacity=".23"/></pattern>
    <pattern id="m7slate" width="13" height="12" patternUnits="userSpaceOnUse">
       <path d="M1 4 h3 M8 9 h2" stroke="#c1b4a5" opacity=".15"/></pattern>
    </defs>"""

def seatback(cx,y,s,side,row):
    """Two chair profiles share one frame; an intact seat occupies this footprint."""
    w=95*s;h=127*s
    q=[f'<g id="v5-row-{row}-{side}" transform="translate({F(cx)} {F(y)})">',
       f'<ellipse cx="0" cy="0" rx="{F(w*.65)}" ry="{F(15*s)}" fill="#1b2d32" opacity=".24"/>',
       # Curved painted steel support left and right.
       f'<path d="M{F(-w*.42)} {F(-h*.14)} V{F(34*s)} M{F(w*.42)} {F(-h*.14)} V{F(34*s)}" stroke="#41565b" stroke-width="{F(9*s)}"/>',
       f'<path d="M{F(-w*.43)} {F(-h*.14)} V{F(34*s)} M{F(w*.43)} {F(-h*.14)} V{F(34*s)}" stroke="url(#m7metal)" stroke-width="{F(3*s)}"/>',
       # Curved tubular frame and padded continuous back, never floating.
       f'<path d="M{F(-w*.50)} {F(-h*.12)} L{F(-w*.48)} {F(-h*.92)} Q{F(-w*.45)} {F(-h*1.13)} 0 {F(-h*1.13)} Q{F(w*.48)} {F(-h*1.13)} {F(w*.49)} {F(-h*.91)} L{F(w*.49)} {F(-h*.12)}Z" fill="#3c5257" stroke="#c2b8a3" stroke-width="{F(5*s)}"/>',
       f'<path d="M{F(-w*.39)} {F(-h*.20)} L{F(-w*.37)} {F(-h*.91)} Q0 {F(-h*1.07)} {F(w*.36)} {F(-h*.91)} L{F(w*.39)} {F(-h*.20)} Z" fill="url(#m7seatFabric)" stroke="#264350" stroke-width="{F(2*s)}"/>',
       f'<path d="M{F(-w*.36)} {F(-h*.22)} L{F(-w*.34)} {F(-h*.90)} Q0 {F(-h*1.035)} {F(w*.33)} {F(-h*.90)} L{F(w*.36)} {F(-h*.22)}Z" fill="url(#m7seatGrain)" opacity=".7"/>',
       # Upholstery seams curve around body support; a few natural wear marks.
       f'<path d="M{F(-w*.34)} {F(-h*.39)} Q0 {F(-h*.29)} {F(w*.34)} {F(-h*.39)}" fill="none" stroke="#b4d3d0" stroke-width="{F(2*s)}" opacity=".56"/>',
       f'<path d="M{F(-w*.33)} {F(-h*.73)} Q0 {F(-h*.69)} {F(w*.33)} {F(-h*.75)}" fill="none" stroke="#244351" stroke-width="{F(2*s)}" opacity=".6"/>',
       f'<path d="M{F(-w*.33)} {F(-h*.22)} Q0 {F(-h*.30)} {F(w*.34)} {F(-h*.22)}" fill="none" stroke="#ddc9ae" stroke-width="{F(2*s)}" opacity=".24"/>',
       # Lower frame, bracket welds and armrests on the aisle and window side.
       f'<path d="M{F(-w*.49)} {F(-h*.10)} Q0 {F(-h*.15)} {F(w*.49)} {F(-h*.10)}" fill="none" stroke="url(#m7metal)" stroke-width="{F(8*s)}"/>',
       f'<path d="M{F(-w*.52)} {F(-h*.58)} V{F(-h*.05)} M{F(w*.51)} {F(-h*.59)} V{F(-h*.05)}" fill="none" stroke="url(#m7metal)" stroke-width="{F(9*s)}"/>']
    for sign in (-1,1):
        q.append(f'<circle cx="{F(sign*w*.48)}" cy="{F(-h*.12)}" r="{F(3*s)}" fill="#7d8d86" stroke="#384c50" stroke-width="{F(s)}"/>')
    q.append('</g>')
    return ''.join(q)

def exterior_finish(t):
    """Local 0..930 coordinate overlay. Call within moving vehicle <g>."""
    q=['<g id="v7-exterior-physical-detail">',
       '<defs><clipPath id="m7bodyClip"><path d="M16 166 H895 V262 H18Z"/></clipPath></defs>',
       # Public bus dark-blue band and thin pale pinstripe remain on metal below glass.
       '<path d="M18 209 H776 M842 209 H903" stroke="#243f59" stroke-width="20" opacity=".81"/>',
       '<path d="M20 208 H777 M843 208 H905" stroke="#eee4c2" stroke-width="3" opacity=".75"/>',
       '<path d="M23 232 H910" stroke="#702d30" stroke-width="8" opacity=".68"/>',
       '<path d="M21 239 H903" stroke="#ecc7a1" stroke-width="3" opacity=".46"/>',
       # Side panels and joints correctly line up with the windows and wheel arches.
       '<path d="M75 168 V239 M236 168 V238 M402 168 V241 M569 168 V241 M753 168 V237" stroke="#6e3435" stroke-width="2.3" opacity=".45"/>',
       '<path d="M32 60 H823" stroke="#eef5e5" stroke-width="2" opacity=".65"/>',
       '<path d="M34 148 H818" stroke="#e7e6d5" stroke-width="3" opacity=".55"/>',
       # Sliding latches and slim metal stops at a plausible window waist.
       '<path d="M40 107 H820" stroke="#d0d5ce" stroke-width="2" opacity=".72"/>',
       # Front screen wiper and fittings on the right-hand-facing corner.
       '<path d="M842 149 L897 130 M845 151 L855 136" stroke="#26383b" stroke-width="3.5"/>',
       '<path d="M880 86 L912 80" stroke="#c4d8d1" stroke-width="4" opacity=".4"/>',
       # Front grille and turn-signal cluster on angled nose.
       '<path d="M888 174 L925 185 V222 L885 214Z" fill="#323e44" stroke="#d2bba0" stroke-width="3"/>']
    for y in range(187,216,5):
        q.append(f'<path d="M891 {y} L923 {y+2}" stroke="#8e9790" stroke-width="2"/>')
    q += [
       '<circle cx="914" cy="233" r="7" fill="#ead29c" stroke="#7e6856" stroke-width="2"/>',
       '<path d="M909 236 H923" stroke="#fff3ce" stroke-width="2" opacity=".56"/>',
       '<path d="M30 29 Q140 17 374 17 H808" stroke="#fff0cf" stroke-width="3" opacity=".40" fill="none"/>',
       '<path d="M816 164 V242" stroke="#f3ddbe" stroke-width="3" opacity=".72"/>',
       '<path d="M798 226 H835 M798 236 H835" stroke="#c4b7a1" stroke-width="3"/>',
       '<path d="M794 187 h11" stroke="#f2dbc0" stroke-width="2"/>',
       # Registration plate and small scuffs, not comic random scratches.
       '<rect x="438" y="249" width="98" height="14" rx="2" fill="#e6dfc8" stroke="#776358" stroke-width="2"/>',
       '<text x="487" y="260" text-anchor="middle" font-family="DejaVu Sans" font-size="10" fill="#333d42">WP - 2034</text>',
    ]
    for i in range(19):
        x=67+i*41+(i%3)*9
        y=218+(i%5)*5
        q.append(f'<path d="M{x} {y} l{2+i%4} {-1 if i%2 else 1}" stroke="#e6bbaa" stroke-width="{1 if i%3 else 1.5}" opacity=".23"/>')
    q.append('</g>')
    return ''.join(q)
