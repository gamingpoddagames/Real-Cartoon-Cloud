"""Original V8 2D acting details for Real Cartoon's human rigs.

Strictly hand-authored shapes, no AI models, no photo tracing.
The layers model anatomical features rather than adding flat color.
"""
from math import sin, cos
from speech_sync import voice_level as spoken_volume
def F(v): return f"{v:.2f}"
def clamp(v): return max(0.,min(1.,v))
def smooth(x):
    x=clamp(x); return x*x*(3-2*x)

def defs():
    return """<defs>
    <linearGradient id="v8faceShade" x1=".1" y1=".1" x2="1" y2="1">
      <stop offset="0" stop-color="#fff5da" stop-opacity=".31"/>
      <stop offset=".45" stop-color="#e7ba92" stop-opacity=".02"/>
      <stop offset="1" stop-color="#593a30" stop-opacity=".32"/></linearGradient>
    <linearGradient id="v8fabric" x1=".09" y1=".08" x2=".88" y2="1">
      <stop offset="0" stop-color="#f8f0db" stop-opacity=".25"/>
      <stop offset=".45" stop-color="#3f4d4c" stop-opacity=".02"/>
      <stop offset="1" stop-color="#131f29" stop-opacity=".26"/></linearGradient>
    <radialGradient id="v8cheek">
      <stop stop-color="#e8ad91" stop-opacity=".38"/>
      <stop offset="1" stop-color="#e4a18f" stop-opacity="0"/></radialGradient>
    <linearGradient id="v8sheen" x1=".0" y1=".0" x2="1" y2="1">
      <stop stop-color="#f4e1c6" stop-opacity=".60"/>
      <stop offset="1" stop-color="#776452" stop-opacity=".02"/></linearGradient>
    </defs>"""

def face_overpaint(gender,t,voice,seed,look=0,react=0):
    """Drawn ON TOP of the original head within its neck-centered group.

    Gaze moves only within sockets. Soft planes reveal brow bone, cheeks,
    jaw and ear. Subtle independent hair motion avoids immobile helmet.
    """
    gl=clamp(look)*2-1
    tilt=sin(t*1.5+seed)*.4
    jaw=voice*2.0
    q=['<g id="v8-human-face-detail">',
       '<path d="M-26 -275 Q-23 -294 -1 -298 Q24 -297 32 -277 Q39 -258 24 -236 Q10 -224 1 -225 Q-15 -233 -26 -249Z" fill="url(#v8faceShade)" opacity=".23"/>',
       '<ellipse cx="-18" cy="-241" rx="11" ry="9" fill="url(#v8cheek)"/>',
       '<ellipse cx="18" cy="-241" rx="10" ry="9" fill="url(#v8cheek)"/>',
       '<path d="M-16 -291 Q-25 -283 -27 -269" fill="none" stroke="#f3c9a7" stroke-width="2" opacity=".46"/>',
       '<path d="M26 -271 Q32 -252 22 -239" fill="none" stroke="#654336" stroke-width="2" opacity=".27"/>',
       '<path d="M-11 -234 Q1 -229 10 -231" fill="none" stroke="#9c604e" stroke-width="1.4" opacity=".40"/>',
       '<path d="M-1 -243 Q4 -240 7 -244" fill="none" stroke="#d29d7c" stroke-width="2.2" opacity=".7"/>',
       '<path d="M-27 -257 Q-22 -257 -19 -254" stroke="#714a39" stroke-width="1.1" fill="none" opacity=".43"/>',
       '<path d="M-27 -250 Q-22 -249 -19 -252" stroke="#d5ac8d" stroke-width="1.1" fill="none" opacity=".8"/>']
    # Gaze is small and physically plausible; no cartoon googly eyes.
    blink=sin(t*1.17+seed*2.11)>.991
    if not blink:
        for ex,ey in ((-12,-251),(15,-253)):
            q.append(f'<circle cx="{F(ex+gl*1.3)}" cy="{F(ey-1)}" r="1.45" fill="#222f31" opacity=".87"/>')
    # A few fine hairstreaks; avoid noisy or synthetic fur detail.
    for k in range(17):
        x=-25+(k%9)*5.8
        y=-281+(k//9)*7
        sway=sin(t*1.1+k*.7+seed)*.7
        q.append(f'<path d="M{F(x)} {F(y)} q{F(sway-2)} -5 3 -8" stroke="{("#927c67" if k%5==0 else "#53483e")}" stroke-width="{.65 if k%3 else 1.1}" opacity="{.32 if k%3 else .55}" fill="none"/>')
    if gender=="woman":
        q.extend([
          '<path d="M24 -280 Q31 -272 32 -254 M26 -274 Q33 -262 30 -241" stroke="#796b5b" stroke-width="1.2" opacity=".56" fill="none"/>',
          '<path d="M-19 -248 Q-13 -251 -7 -249 M8 -249 Q16 -254 23 -252" stroke="#402d29" stroke-width=".75" opacity=".63" fill="none"/>'
        ])
    else:
        # Adult male jaw and beard-shadow overpaint rather than a 5-year-old face.
        q.extend([
          '<path d="M-17 -234 Q-6 -221 7 -225 Q18 -230 22 -241" fill="none" stroke="#614739" stroke-width="3.8" opacity=".18"/>',
          '<path d="M-11 -235 Q1 -230 13 -235" fill="none" stroke="#47392e" stroke-width="1.2" opacity=".36"/>',
          '<path d="M-26 -271 Q-21 -283 -14 -286" stroke="#bb8c6e" stroke-width="1" opacity=".32" fill="none"/>'
        ])
    if react>.10:
        # Exasperated but humane reaction: brows contract, cheek pulls, lips
        # tighten. This isn't the same permanently smiling face in every shot.
        shift=2.5*react
        q.append(f'<path d="M-22 {F(-265+shift)} Q-15 {F(-269-shift)} -6 {F(-263-shift)} M7 {F(-264-shift)} Q16 {F(-271-shift)} 23 {F(-262+shift)}" stroke="#51372d" stroke-width="{F(1.3+react)}" fill="none" opacity=".9"/>')
        q.append(f'<path d="M-5 {F(-234+react*2)} Q4 {F(-232-react)} 14 {F(-235+react)}" stroke="#6f433c" stroke-width="1.5" fill="none" opacity=".75"/>')
        q.append(f'<path d="M17 -243 Q23 {F(-241-react*3)} 25 -245" stroke="#b37d66" stroke-width="1.1" fill="none" opacity=".55"/>')
    q.append('</g>')
    return ''.join(q)

def cloth_overpaint(kind,t,seed,react=0):
    """Folds follow shoulder, waist and elbow; texture is stable, not random."""
    wind=sin(t*.7+seed)*.65
    q=['<g id="v8-human-clothing-detail">',
       '<path d="M-48 -206 Q-8 -217 37 -208 L45 -134 Q-6 -123 -45 -135Z" fill="url(#v8fabric)" opacity=".62"/>',
       '<path d="M-48 -165 Q-32 -156 -26 -144 M36 -165 Q21 -155 24 -143" fill="none" stroke="#182a31" stroke-width="2" opacity=".34"/>',
       '<path d="M-41 -136 Q-23 -126 -11 -131 M7 -133 Q28 -129 43 -138" fill="none" stroke="#d2c3a8" stroke-width="1.7" opacity=".49"/>',
       '<path d="M-33 -199 Q-23 -184 -26 -171 M28 -197 Q26 -185 27 -174" fill="none" stroke="#ffe8c7" stroke-width="1.3" opacity=".28"/>',
       '<path d="M-35 -161 Q-29 -154 -23 -155 M23 -160 Q28 -153 35 -154" fill="none" stroke="#283b40" stroke-width="1.5" opacity=".36"/>']
    if kind=="woman":
        q.extend([
           '<path d="M-17 -218 Q1 -202 17 -219" fill="none" stroke="#e8d9bf" stroke-width="3" opacity=".46"/>',
           f'<path d="M-45 -130 Q-33 -118 -22 -124 Q2 -114 24 -125 Q36 -119 44 -129" fill="none" stroke="#263f4a" stroke-width="3" opacity=".42"/>',
           '<path d="M-6 -190 Q-1 -165 1 -145" fill="none" stroke="#d9e1cf" stroke-width="1.4" opacity=".42"/>'
        ])
    else:
        q.extend([
           '<path d="M0 -213 V-131" stroke="#fff2d8" stroke-width="1.7" opacity=".30"/>',
           '<path d="M-42 -187 Q-33 -177 -24 -177 M31 -182 L41 -173" fill="none" stroke="#725a49" stroke-width="2" opacity=".46"/>',
           '<path d="M-34 -146 Q-2 -140 32 -145" fill="none" stroke="#eddbbb" stroke-width="1.2" opacity=".35"/>'
        ])
    q.append('</g>')
    return ''.join(q)

def performance(t,kind):
    """Nonrepeating deterministic acting controls, timed to the actual story.

    This is not phoneme recognition or human voice capture. Mouth animation
    is beat-timed until the user attaches a recorded Sinhala performance.
    """
    if kind=="woman":
        speaking=(6.0 <= t < 7.2) or (8.45 <= t < 9.9)
        respond=smooth((t-5.8)/.3)*(1-smooth((t-7.25)/.3))
        retrieve=smooth((t-8.50)/.72)
        emph=smooth((t-8.6)/.25)*(1-smooth((t-9.6)/.35))
        jaw=(.12+.88*max(0,sin(t*12.1))**1.7) if speaking else 0
        amplitude=spoken_volume("woman")
        if amplitude is not None:
            jaw=amplitude
        nod=1.7*sin(t*.88+11)+4.0*respond+3.0*emph
        look=(.48+.17*respond-.38*retrieve)
        gesture=.30*respond+.18*emph
        return dict(voice=jaw,gesture=gesture,nod=nod,look=look,react=emph)
    speaking=(4.6 <= t < 5.9) or (7.25 <= t < 8.4)
    point=smooth((t-7.3)/.27)*(1-smooth((t-8.12)/.21))
    jaw=(.14+.86*max(0,sin(t*11.3+.3))**1.7) if speaking else 0
    amplitude=spoken_volume("man")
    if amplitude is not None:
        jaw=amplitude
    nod=1.1*sin(t*1.1+15)+3.1*point
    look=.25-.17*point
    gesture=.25*(1 if speaking else 0)+.69*point
    return dict(voice=jaw,gesture=gesture,nod=nod,look=look,reach=point,react=.25*point)
