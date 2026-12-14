"""Real Bus V5 — reference-grounded 2D Sri Lankan ordinary-service bus.

This is a hand-coded original vector scene, NOT a traced photo.
Design invariants:
* Exterior front faces right; front passenger door is next to front axle.
* Inside establishing view looks FORWARD from rear passenger rows.
* Driver sits FRONT RIGHT, FACES THE WINDSCREEN, and is NOT in the seats.
* A clear center aisle extends between two rows of forward-facing seats.
* Dialogue uses a reverse-aisle camera, NOT a fake driver's-eye view.
* Bags rest on cushions; any hand interaction uses world-space endpoints.
"""
from math import sin,cos,pi
from html import escape
from cinematic_v3 import defs as base_defs, street as old_street, actor as v3_actor, bag as v3_bag
from cabin_detail_v6 import interior_fittings, dialogue_fittings

def F(v): return f"{v:.2f}"

def clamp(x): return max(0.,min(1.,x))
def ease(v):
    v=clamp(v);return v*v*(3-2*v)

def defs():
    return base_defs() + """<defs>
    <linearGradient id="v5shell" x2="0" y2="1"><stop stop-color="#df6759"/><stop offset=".25" stop-color="#be4840"/><stop offset=".72" stop-color="#9d3636"/><stop offset="1" stop-color="#632c30"/></linearGradient>
    <linearGradient id="v5glass" x2=".15" y2="0" x1=".75" y1="1"><stop stop-color="#cae2de"/><stop offset=".5" stop-color="#6fa0a6"/><stop offset="1" stop-color="#3a6873"/></linearGradient>
    <linearGradient id="v5floor" x2="0" y2="1"><stop stop-color="#a9a99e"/><stop offset=".6" stop-color="#767c77"/><stop offset="1" stop-color="#3f4a49"/></linearGradient>
    <linearGradient id="v5seat" x2="0" y2="1"><stop stop-color="#6b8479"/><stop offset=".6" stop-color="#45675f"/><stop offset="1" stop-color="#2a4d4b"/></linearGradient>
    <radialGradient id="v5sun"><stop stop-color="#fff5d0" stop-opacity=".34"/><stop offset="1" stop-color="#fff5d0" stop-opacity="0"/></radialGradient>
    <clipPath id="v5frontglass"><path d="M483 180 L799 180 L774 349 L502 349Z"/></clipPath>
    <clipPath id="v5leftglass"><path d="M38 242 L343 197 L375 391 L24 479Z"/></clipPath>
    <clipPath id="v5rightglass"><path d="M935 197 L1242 242 L1256 479 L905 391Z"/></clipPath>
    </defs>"""

def tyre(cx,cy,phase):
    q=[f'<circle cx="{cx}" cy="{cy}" r="64" fill="#262c2f" stroke="#171d20" stroke-width="8"/>',
       f'<circle cx="{cx}" cy="{cy}" r="40" fill="#abb2b1" stroke="#58656a" stroke-width="6"/>',
       f'<g transform="rotate({F(phase)} {cx} {cy})">']
    for k in range(10):
        a=k*pi/5
        x1=cx+16*cos(a);y1=cy+16*sin(a);x2=cx+34*cos(a);y2=cy+34*sin(a)
        q.append(f'<path d="M{F(x1)} {F(y1)} L{F(x2)} {F(y2)}" stroke="#657c81" stroke-width="6"/>')
    q+=['</g>',f'<circle cx="{cx}" cy="{cy}" r="11" fill="#46565c" stroke="#d1d3cb" stroke-width="3"/>']
    return ''.join(q)

def exterior_bus(t):
    # Full-size 2D three-quarter/slanted front face. Driver window is at the nose.
    a=ease(t/3.5); x=-1050+1200*a; y=310+1.1*sin(t*2)*(1-a)
    phase=min(t,3.5)*290
    q=[f'<g id="v5-exterior-bus" transform="translate({F(x)} {F(y)})">',
       '<ellipse cx="459" cy="294" rx="505" ry="27" fill="#182426" opacity=".32"/>',
       # Bus chassis / coach shell, correct rear/front difference.
       '<path d="M23 29 Q26 5 60 5 H831 Q862 6 880 37 L925 79 L927 244 Q924 270 903 273 H21 Q2 267 2 245 V77 Q2 39 23 29Z" fill="url(#v5shell)" stroke="#542a2d" stroke-width="6"/>',
       '<path d="M24 38 H875 L888 67 H23Z" fill="#e7ddc9" opacity=".91"/>',
       '<path d="M14 161 H906 V208 H14Z" fill="#e7d3af" stroke="#aa8169" stroke-width="3"/>',
       '<path d="M20 182 H902" stroke="#993e38" stroke-width="7"/>',
       # Side windows, distinct black frames, passenger seats visible behind glass.
       '<path d="M30 55 H829 V157 H28Z" fill="url(#v5glass)" stroke="#e8e4d3" stroke-width="8"/>']
    for i in range(7):
        xx=39+i*108
        q.append(f'<path d="M{xx} 55 V158" stroke="#e7e4d4" stroke-width="7"/>')
        if i<7:
            q.append(f'<ellipse cx="{xx+55}" cy="116" rx="18" ry="22" fill="#3e6766" opacity=".48"/>')
            q.append(f'<path d="M{xx+25} 154 Q{xx+25} 125 {xx+53} 125 Q{xx+84} 123 {xx+84} 155Z" fill="#466a65" opacity=".58"/>')
    q += [
       '<path d="M56 148 L188 63 M319 151 L442 63 M595 151 L730 63" stroke="#e9f1e7" stroke-width="14" opacity=".19"/>',
       # Real frontal windscreen wraps around the nose; not just a random rear panel.
       '<path d="M834 56 L882 73 L901 162 L835 159Z" fill="#56868e" stroke="#e9dfca" stroke-width="8"/>',
       '<path d="M842 70 L887 94" stroke="#dbede5" stroke-width="9" opacity=".34"/>',
       '<path d="M848 150 L890 134" stroke="#3c5252" stroke-width="3"/>',
       # Front-entrance door alongside front axle, not a row of passenger seats.
       '<path d="M779 160 H839 L845 245 H779Z" fill="#6f5550" stroke="#eed5b9" stroke-width="4"/>',
       '<path d="M785 165 H835 V207 H785Z" fill="#70a8a9" stroke="#d6dacb" stroke-width="5"/>',
       '<path d="M810 162 V244 M781 218 H841" stroke="#e3d8bc" stroke-width="4"/>',
       '<path d="M783 249 H845 M787 259 H841" stroke="#c6ab8c" stroke-width="5"/>',
       # Side mirror and wiper are on the front face.
       '<path d="M881 75 L916 65" stroke="#3d4a4b" stroke-width="6"/>',
       '<path d="M916 60 Q935 62 938 81 L921 90 L910 80Z" fill="#394548" stroke="#d1c3a7" stroke-width="4"/>',
       '<path d="M841 153 L877 135" stroke="#2a4447" stroke-width="3"/>',
       # Route board, conductor sign, bumper and lights.
       '<rect x="331" y="13" width="210" height="39" rx="6" fill="#344c50" stroke="#e9c792" stroke-width="4"/>',
       '<text x="436" y="40" font-family="DejaVu Sans" font-weight="bold" font-size="20" fill="#f6e6b9" text-anchor="middle">NEGOMBO</text>',
       '<text x="433" y="198" font-family="DejaVu Sans" font-weight="bold" font-size="25" fill="#7e3a34" text-anchor="middle">CITY BUS</text>',
       '<path d="M30 229 H909" stroke="#e8c39e" stroke-width="4" opacity=".72"/>',
       '<path d="M13 265 H916" stroke="#a0aaa4" stroke-width="12"/>',
       '<path d="M13 269 H916" stroke="#303c43" stroke-width="4"/>',
       '<rect x="908" y="177" width="21" height="31" rx="4" fill="#f8dc9a" stroke="#5f4941" stroke-width="3"/>',
       '<rect x="911" y="214" width="18" height="16" rx="3" fill="#de8968" stroke="#5f4941" stroke-width="2"/>',
       '<rect x="418" y="244" width="117" height="17" rx="3" fill="#ded3ad" stroke="#54443c" stroke-width="3"/>',
       '<text x="477" y="257" font-family="DejaVu Sans" font-size="12" text-anchor="middle" fill="#384548">WP BUS 2026</text>',
       '<path d="M25 30 H859" stroke="#f8b6a4" stroke-width="4" opacity=".56"/>']
    q += [tyre(173,265,phase),tyre(722,265,phase)]
    # Wheel arch lips and suspension shadow are drawn after tyres, as in real bodywork.
    for cx in (173,722):
        q.append(f'<path d="M{cx-73} 264 A73 73 0 0 1 {cx+73} 264" stroke="#7f3533" stroke-width="10" fill="none"/>')
    q.append('</g>')
    return ''.join(q)

def moving_landscape(t, clip):
    q=[f'<g clip-path="url(#{clip})"><rect x="0" y="174" width="1280" height="340" fill="#a5cbd0"/>',
       '<path d="M0 316 Q235 275 480 313 Q740 270 940 306 Q1140 263 1280 300 V511 H0Z" fill="#759d88"/>']
    for i in range(15):
        x=(i*138-(t-4.4)*28)%1530-120
        q += [f'<path d="M{F(x)} 452 Q{F(x-4)} 368 {F(x+6)} 290" fill="none" stroke="#5a7462" stroke-width="9"/>',
              f'<ellipse cx="{F(x+6)}" cy="304" rx="52" ry="49" fill="{("#578864","#6a9a72","#467c5e")[i%3]}" opacity=".9"/>']
    return ''.join(q)+'</g>'

def seatback(cx,y,s,side,row):
    # Each seat faces forwards; viewer from the rear sees the *backs* of seats.
    w=95*s;h=127*s;top=y-h
    return (
        f'<g id="v5-row-{row}-{side}" transform="translate({F(cx)} {F(y)})">'
        f'<ellipse cx="0" cy="0" rx="{F(w*.61)}" ry="{F(13*s)}" fill="#263c3a" opacity=".22"/>'
        f'<path d="M{F(-w*.44)} {F(-h*.12)} L{F(-w*.39)} {F(-h*.9)} Q{F(-w*.33)} {F(-h*1.10)} 0 {F(-h*1.1)} Q{F(w*.36)} {F(-h*1.1)} {F(w*.40)} {F(-h*.91)} L{F(w*.44)} {F(-h*.12)}Z" fill="#354e4b" stroke="#304847" stroke-width="{F(5*s)}"/>'
        f'<path d="M{F(-w*.32)} {F(-h*.19)} L{F(-w*.31)} {F(-h*.90)} Q0 {F(-h*1.05)} {F(w*.30)} {F(-h*.90)} L{F(w*.33)} {F(-h*.19)}Z" fill="url(#v5seat)" stroke="#a5bcaa" stroke-width="{F(3*s)}"/>'
        f'<path d="M{F(-w*.32)} {F(-h*.34)} Q0 {F(-h*.18)} {F(w*.32)} {F(-h*.34)}" fill="none" stroke="#c1cbb4" opacity=".36" stroke-width="{F(3*s)}"/>'
        f'<path d="M{F(-w*.34)} {F(-h*.05)} V{F(38*s)} M{F(w*.35)} {F(-h*.05)} V{F(38*s)}" stroke="#69736b" stroke-width="{F(8*s)}"/>'
        f'<path d="M{F(-w*.48)} {F(-h*.56)} V{F(-h*.08)} M{F(w*.47)} {F(-h*.56)} V{F(-h*.08)}" stroke="#cfbd9d" stroke-width="{F(8*s)}" fill="none"/>'
        '</g>'
    )

def rider_back(x,y,s,style,t):
    # Occupant seated forward facing: back of the head, spine, arms hidden by chair.
    shade=("#bd8b6e","#997051","#b98b6c")[style%3]
    cloth=("#507a73","#a37c61","#596f8a")[style%3]
    bob=.9*sin(t*1.6+style)
    return (
       f'<g id="v5-seated-rider-{style}" transform="translate({F(x)} {F(y+bob)}) scale({s})">'
       f'<path d="M-41 -135 Q-36 -155 -13 -165 H15 Q43 -155 47 -131 L44 -79 H-45Z" fill="{cloth}" stroke="#3d4e49" stroke-width="3"/>'
       f'<path d="M-18 -175 V-150 Q-2 -140 16 -150 V-177Z" fill="{shade}"/>'
       f'<ellipse cx="0" cy="-201" rx="31" ry="40" fill="{shade}" stroke="#684e40" stroke-width="2"/>'
       '<path d="M-28 -209 Q-32 -239 -10 -246 Q21 -250 31 -219 Q17 -230 3 -222 Q-13 -226 -27 -212Z" fill="#37312b"/>'
       '</g>'
    )

def driver_rear(t):
    """RHD cab in front-right of the windscreen, back-facing to passengers.

    Draw wheel behind driver (forward in the bus), seat and hands correctly,
    never a steering wheel over the passenger's chest.
    """
    sway=1.3*sin(t*1.8)
    return (
      '<g id="v5-driver-front-right">'
      '<path d="M716 354 Q761 333 857 351 L869 418 Q798 438 713 419Z" fill="#586662" stroke="#364e4b" stroke-width="4"/>'
      '<circle cx="767" cy="344" r="25" fill="none" stroke="#283738" stroke-width="8"/>'
      '<path d="M767 344 L766 323 M767 344 L747 357 M767 344 L788 356" stroke="#293a3c" stroke-width="4"/>'
      '<path d="M739 366 Q729 377 738 409 L750 447 H841 L852 410 Q863 374 847 368Z" fill="#435953" stroke="#6f8578" stroke-width="4"/>'
      '<path d="M752 402 L749 457 M838 402 L842 457" stroke="#485c55" stroke-width="12"/>'
      '<path d="M759 446 L779 461 M835 445 L815 460" stroke="#384f4d" stroke-width="10"/>'
      '<rect x="738" y="373" width="119" height="30" rx="7" fill="#3c5451" stroke="#91a699" stroke-width="4"/>'
      f'<g transform="translate({F(sway)} 0)">'
      '<path d="M743 384 Q746 347 769 344 L813 344 Q833 353 835 385 V422 H734Z" fill="#789083" stroke="#445c51" stroke-width="4"/>'
      '<path d="M774 349 V397 M808 352 V397" stroke="#a2b9a9" stroke-width="3" opacity=".58"/>'
      '<path d="M772 334 L771 355 Q790 362 808 348 L807 333Z" fill="#ae825f"/>'
      '<ellipse cx="790" cy="311" rx="23" ry="32" fill="#a47757" stroke="#72523e" stroke-width="3"/>'
      '<path d="M768 307 Q768 278 789 276 Q807 279 813 310 Q790 294 768 309Z" fill="#292923"/>'
      '<path d="M751 367 Q731 357 742 346 M827 368 Q815 353 795 345" stroke="#b38664" stroke-width="12" fill="none" stroke-linecap="round"/>'
      '</g>'
      '<path d="M711 204 V465 M861 202 V468" fill="none" stroke="#d2c4a3" stroke-width="7" opacity=".87"/>'
      '<path d="M711 211 V466 M861 209 V470" fill="none" stroke="#f4e6c7" stroke-width="2" opacity=".55"/>'
      '</g>'
    )


def interior_establish(t):
    # Camera installed near rear seats, looking towards windscreen.
    # Reference-based spatial map: vanishing point (640,342), right-hand drive x789.
    q=['<g id="v5-interior-real-layout">',
       '<rect width="1280" height="720" fill="#d5d4c4"/>',
       '<rect y="150" width="1280" height="530" fill="#b5b5a7"/>',
       '<path d="M0 0 H1280 L876 154 H406Z" fill="#e7dfcb" stroke="#a69f8a" stroke-width="6"/>',
       '<path d="M0 141 L445 168 L514 399 L0 661Z" fill="#afa99a" stroke="#7e887f" stroke-width="6"/>',
       '<path d="M1280 141 L834 168 L768 399 L1280 661Z" fill="#aaa99b" stroke="#81877b" stroke-width="6"/>',
       # Cabin floor with central tapered aisle and perspective lines.
       '<path id="v5-aisle" d="M590 355 H698 L854 720 H421Z" fill="url(#v5floor)"/>',
       '<path d="M589 356 L420 720 M699 356 L854 720" stroke="#d3c5a9" stroke-width="8" opacity=".7"/>',
       '<path d="M640 355 V720" stroke="#e2d4b7" stroke-width="3" opacity=".22"/>',
       # Forward-facing window, not a wall covered in passenger seats.
       moving_landscape(t,"v5frontglass"),
       '<path d="M483 180 L799 180 L774 349 L502 349Z" fill="none" stroke="#eee4ca" stroke-width="13"/>',
       '<path d="M641 185 L639 342" stroke="#e2dccb" stroke-width="8"/>',
       # Left/right windows are openings clipped in the wall.
       moving_landscape(t,"v5leftglass"),
       moving_landscape(t,"v5rightglass"),
       '<path d="M38 242 L343 197 L375 391 L24 479Z" fill="none" stroke="#ebdfc6" stroke-width="13"/>',
       '<path d="M935 197 L1242 242 L1256 479 L905 391Z" fill="none" stroke="#ebdfc6" stroke-width="13"/>',
       '<path d="M176 221 L208 431 M1080 219 L1067 433" stroke="#e9dfc9" stroke-width="9"/>',
       '<path d="M42 257 L309 216 M967 211 L1233 257" stroke="#f1f8e9" stroke-width="10" opacity=".25"/>',
       # Front-left passenger entrance: two glazed leaves, rail and visible steps.
       '<path id="v5-front-left-entry" d="M390 212 L475 203 L500 430 L401 479Z" fill="#a2bbc1" stroke="#eee2c4" stroke-width="10"/>',
       '<path d="M404 231 L469 224 L481 354 L405 387Z" fill="#6e9b9d" stroke="#d9d7c3" stroke-width="6"/>',
       '<path d="M439 227 L447 421" stroke="#e0d8c2" stroke-width="6"/>',
       '<path d="M400 433 L503 419 M400 451 L505 437 M400 472 L508 452" stroke="#777c75" stroke-width="10"/>',
       '<path d="M492 226 V487" stroke="#e7d6ae" stroke-width="8"/>',
       # Driver console, front-right compartment, and partition rail.
       '<path d="M694 358 Q756 343 845 360 L866 409 Q783 425 697 407Z" fill="#555f5b" stroke="#3a4d4d" stroke-width="5"/>',
       '<path d="M869 185 L874 478" stroke="#d0bca0" stroke-width="9"/>',
       driver_rear(t),
       '<path d="M879 397 L885 519" stroke="#e3cfa8" stroke-width="7"/>',
       # Ceiling lighting and luggage racks.
       '<path d="M17 140 L396 174 M1264 139 L889 174" stroke="#d9c4a4" stroke-width="9"/>',
       '<rect x="543" y="31" width="195" height="26" rx="9" fill="#f9f3dc" stroke="#a69e88" stroke-width="5"/>',
       '<path d="M516 158 H763" stroke="#a7a18c" stroke-width="10"/>',
       ]
    for x in (530,590,649,708,766):
        ang=2*sin(t*2.1+x*.014)
        q.append(f'<g transform="rotate({F(ang)} {x} 159)"><path d="M{x} 160 V201" stroke="#767868" stroke-width="5"/><path d="M{x-12} 196 Q{x} 218 {x+12} 196 L{x+7} 185 H{x-7}Z" fill="#d7b97d" stroke="#8e836a" stroke-width="3"/></g>')
    q.append(interior_fittings(t))
    # Genuine 2+2 ordinary-bus bench layout: two cushions on each side
    # at each depth. Passage between inner seat edges stays clear.
    for row,(y,s,lx,rx,split) in enumerate([
        (447,.46,382,890,50),
        (539,.66,290,982,75),
        (652,.91,203,1075,93),
    ]):
        for side,center,sign in (("left",lx,1),("right",rx,-1)):
            for seat_number,xx in enumerate((center-sign*split*.5,center+sign*split*.5)):
                q.append(rider_back(xx,y-6,s*.76,row*4+seat_number+(0 if side=="left" else 10),t))
                q.append(seatback(xx,y,s*.85,side,row))
    # A fixed vertical stanchion next to the standing rider gives his raised
    # hand a physical point of contact, rather than touching empty air.
    q.append('<path d="M649 165 V689" stroke="#b5a88d" stroke-width="9" fill="none"/>')
    q.append('<path d="M651 166 V690" stroke="#f5e8c8" stroke-width="2" fill="none" opacity=".66"/>')
    # Perspective-sized standing rider is in the *mid* aisle and does
    # not occlude the front-right driving compartment.
    q += ['<g id="v5-standing-aisle-passenger" transform="translate(154 171) scale(.70)">',
          '<path d="M633 482 L619 650 M659 484 L675 648" stroke="#53616c" stroke-width="20" fill="none" stroke-linecap="round"/>',
          '<path d="M612 650 L622 658 M664 649 L683 657" stroke="#303b40" stroke-width="14" stroke-linecap="round"/>',
          '<path d="M606 361 Q640 342 673 364 L665 487 H611Z" fill="#c18f66" stroke="#645447" stroke-width="4"/>',
          '<path d="M612 376 Q583 399 589 424 L584 443" fill="none" stroke="#af795a" stroke-width="15" stroke-linecap="round"/>',
          '<path d="M668 372 Q695 330 706 215" fill="none" stroke="#b98b6c" stroke-width="14" stroke-linecap="round"/>',
          '<circle cx="707" cy="214" r="8" fill="#a77856"/>',
          '<path d="M624 357 V340 H654 V359" fill="#a87858"/>',
          '<ellipse cx="640" cy="318" rx="26" ry="35" fill="#ae7d5c" stroke="#705540" stroke-width="3"/>',
          '<path d="M614 308 Q617 282 639 282 Q667 283 666 310 Q643 297 614 311Z" fill="#352d28"/>',
          '</g>']
    q += ['<rect width="1280" height="720" fill="url(#v5sun)" opacity=".16"/>','</g>']
    return ''.join(q)

def seat_profile(cx,y,scale,side):
    # Alternate camera from aisle: a side-facing chair, allowing seated actors to
    # be shown in profile/three-quarter rather than floating frontal stick figures.
    s=scale
    return f'''<g transform="translate({cx} {y}) scale({s})">
      <ellipse cx="0" cy="0" rx="87" ry="10" fill="#253335" opacity=".2"/>
      <path d="M-72 -159 Q-70 -179 -47 -179 L47 -179 Q70 -170 69 -150 L64 -52 H-68Z" fill="url(#v5seat)" stroke="#334c4d" stroke-width="7"/>
      <path d="M-59 -162 Q0 -148 58 -160" fill="none" stroke="#a3bfad" stroke-width="6"/>
      <path d="M-77 -69 L78 -64 L87 -34 Q4 -16 -84 -32Z" fill="#385e57" stroke="#324b48" stroke-width="5"/>
      <path d="M-58 -27 L-60 86 M63 -25 L62 86" stroke="#646b62" stroke-width="12"/>
      <path d="M-87 -121 V-34 Q-77 -22 -65 -33 M88 -120 V-30 Q76 -20 66 -33" stroke="#dfcda9" stroke-width="11" fill="none"/>
    </g>'''

def dialogue_bus(t):
    # Shot / shot reverse shot in SAME physical bus, camera turned across aisle.
    # Driver is not in this frame; front-right position is preserved in establish.
    q=['<g id="v5-bus-side-dialogue">',
       '<rect width="1280" height="720" fill="#c7c4b4"/>',
       '<path d="M0 0 H1280 V153 H0Z" fill="#e6ddca"/>',
       '<path d="M0 153 H1280 V537 H0Z" fill="#b0afa1"/>',
       '<path d="M0 525 H1280 V720 H0Z" fill="url(#v5floor)"/>',
       '<rect x="35" y="178" width="1188" height="288" rx="10" fill="#d5d0b7" stroke="#eee3cd" stroke-width="11"/>',
       '<path d="M46 189 H1212 V455 H46Z" fill="#92c3c5"/>']
    # Window scene clipped to glazing: no trees painted over the bus floor/roof.
    q.append('<defs><clipPath id="v5dialogueglass"><rect x="46" y="189" width="1166" height="265"/></clipPath></defs>')
    q.append('<g clip-path="url(#v5dialogueglass)">')
    # Glimpses of actual outside world in bus windows, moving left to right
    q.append('<path d="M46 367 Q300 322 612 361 T1210 349 V455 H46Z" fill="#759c81" opacity=".65"/>')
    # In the moving view, realistic foliage has layered crowns, branches and
    # varying depths, not a row of identical green circular discs.
    for k in range(16):
        x=(k*155-(t-4.4)*44)%1690-110
        ty=340+11*sin(k*1.43)
        q.append(f'<path d="M{F(x)} 455 Q{F(x-12)} {F(ty+38)} {F(x+2)} {F(ty-82)} M{F(x-3)} {F(ty-6)} L{F(x-43)} {F(ty-49)} M{F(x+1)} {F(ty-29)} L{F(x+45)} {F(ty-64)}" fill="none" stroke="#5f7966" stroke-width="9" opacity=".82"/>')
        for j in range(9):
            dx=53*sin(j*2.399+k*.8)
            dy=38*cos(j*1.7+k*.33)
            q.append(f'<ellipse cx="{F(x+dx)}" cy="{F(ty-77+dy)}" rx="{21+j%4*4}" ry="{15+j%3*5}" transform="rotate({j*13-49} {F(x+dx)} {F(ty-77+dy)})" fill="{("#467b5e","#548f68","#86ad77","#619e75","#396f59")[(j+k)%5]}" opacity=".80"/>')
    q.append('</g>')  # end the window-glazing clipping group
    q += ['<path d="M341 187 V459 M658 187 V459 M975 187 V459" stroke="#e7ddc7" stroke-width="17"/>',
          '<path d="M40 344 H1221" stroke="#a9aea0" stroke-width="6"/>',
          '<path d="M81 189 L209 291 M733 194 L829 275" stroke="#f6f4df" stroke-width="23" opacity=".27"/>',
          '<path d="M0 133 H1280" stroke="#a3a08f" stroke-width="8"/>',
          '<path d="M0 149 H1280" stroke="#f0e1c7" stroke-width="5"/>',
          # visible adjacent two seats and the centre aisle
          seat_profile(275,657,1.15,"left"), seat_profile(496,655,.96,"left"),
          '<path id="v5-dialogue-aisle" d="M610 488 H1260 V720 H615Z" fill="#6b756f" opacity=".38"/>',
          '<path d="M623 506 V720" stroke="#cbbda1" stroke-width="6" opacity=".55"/>']
    q.append(dialogue_fittings(t))
    lady_speaks=(6.0<=t<7.2) or (8.45<=t<9.9)
    man_speaks=(4.6<=t<5.9) or (7.25<=t<8.4)
    reach=ease((t-7.24)/.34)*(1-ease((t-8.1)/.2))
    pickup=ease((t-8.6)/.65)
    # Seated woman is attached to the actual seat height, feet touch floor.
    q += [v3_actor(274,677,1.12,"woman",True,t,.72*max(0,sin(t*11)) if lady_speaks else 0,.45 if lady_speaks else 0,seed=11,lift=.65*pickup)]
    # A single physical bag trajectory. Note that the shared V3 bag drawing
    # ALSO shifts itself -104px and -17px after 8.55s. Account for that here:
    # otherwise the bag crosses the woman's face and the hand misses the handle.
    bag_x=495-10*pickup
    bag_y=542+55*pickup
    q += [v3_bag(bag_x,bag_y,t)]
    # Hand endpoint follows the bag's ACTUAL transform, including V3 offsets.
    if pickup>0:
        start_x,start_y=325,481
        actual_shift=7*ease((t-7.3)/.7)-104*ease((t-8.55)/.7)
        hx=bag_x+actual_shift
        hy=bag_y-17*ease((t-8.55)/.7)-65
        # A short bent elbow, instead of a giant rubber-stretched straight arm.
        elbow_x=start_x+15+pickup*12;elbow_y=start_y-18
        q.append(f'<path id="v5-grasp-bag" d="M{start_x} {start_y} Q{F(elbow_x)} {F(elbow_y)} {F(hx)} {F(hy)}" stroke="#bd8967" stroke-width="15" stroke-linecap="round" fill="none"/>')
        q.append(f'<circle cx="{F(hx)}" cy="{F(hy)}" r="10" fill="#bd8967" stroke="#7e5b47" stroke-width="2"/>')
    # Standing male keeps feet in aisle, away from both seats and driver cabin.
    q += [v3_actor(855,697,1.05,"man",False,t,.7*max(0,sin(t*10)) if man_speaks else 0,.55 if man_speaks else 0,seed=15,reach=reach)]
    q += ['<path d="M740 153 V686" stroke="#d9c09b" stroke-width="12"/>',
          '<path d="M741 155 L739 686" stroke="#fff0c8" stroke-width="3" opacity=".6"/>',
          '<rect width="1280" height="720" fill="url(#v5sun)" opacity=".12"/>',
          '</g>']
    return ''.join(q)

def world(t):
    if t<4.4:
        return '<g id="v5-exterior">' + old_street(t) + exterior_bus(t) + '</g>'
    if t<5.12:
        return interior_establish(t)
    return dialogue_bus(t)
