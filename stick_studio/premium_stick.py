"""Premium stick-cartoon vector drawing sample, dependency-free.

Usage: python stick_studio/premium_stick.py
Output: stick_studio/output/preview.html and frame_*.svg.
The preview animates a walk with planted feet and alternating arms.
"""
from pathlib import Path
import math
import html

OUT = Path(__file__).resolve().parent / "output"
W, H = 960, 540

def line(x1,y1,x2,y2,color="#25324d",width=9):
    return f'<path d="M {x1:.1f} {y1:.1f} L {x2:.1f} {y2:.1f}" stroke="{color}" stroke-width="{width}" stroke-linecap="round" fill="none"/>'

def circle(x,y,r,fill,stroke="none",sw=0):
    return f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}"/>'

def path(d, fill="none", stroke="#26324b", sw=6):
    return f'<path d="{d}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}" stroke-linecap="round" stroke-linejoin="round"/>'

def figure(t, x=425, y=405, mood="happy"):
    """Jointed figure: head, torso, separate elbows/knees and grounded ankles."""
    phase = 2*math.pi*t
    bob = 2*(1-math.cos(2*phase))
    hip=(x, y-94-bob)
    shoulder=(x+4, y-193-bob)
    neck=(x+3, y-211-bob)
    # Knee/heel trajectory uses a smooth lift; planted phase is flat.
    stride=29*math.sin(phase)
    feet=[]
    for side in (-1,1):
        p=phase+(math.pi if side==1 else 0)
        fx=x+30*math.sin(p)
        lift=17*max(0, math.cos(p))
        knee=(x+side*12 + 16*math.sin(p), y-49-lift/2)
        ankle=(fx, y-lift)
        feet.append((knee,ankle))
    back,front=feet
    layers=[]
    layers.append(circle(x, y+5, 70, "#40506a", "none")) if False else None
    layers.append(f'<ellipse cx="{x}" cy="{y+9}" rx="57" ry="10" fill="#24314c" opacity=".13"/>')
    for i,(knee,ankle) in enumerate((back,front)):
        color="#344360" if i==0 else "#263853"
        layers += [line(*hip,*knee,color,11), line(*knee,*ankle,color,10),
                   circle(*knee,6,"#f3c28c"), path(f"M {ankle[0]-7:.1f} {ankle[1]+2:.1f} q 14 5 23 0",stroke="#1d3150",sw=9)]
    layers += [path(f"M {hip[0]-22:.1f} {hip[1]:.1f} Q {x-31} {y-145-bob:.1f} {shoulder[0]-17:.1f} {shoulder[1]:.1f} Q {x+20} {y-210-bob:.1f} {shoulder[0]+20:.1f} {shoulder[1]:.1f} L {hip[0]+22:.1f} {hip[1]:.1f} Z",fill="#f3a047",stroke="#b75f2e",sw=4)]
    for side in (-1,1):
        swing=side*23*math.sin(phase)
        elbow=(shoulder[0]+side*21+swing*.6,shoulder[1]+48)
        hand=(elbow[0]+side*11+swing*.6,elbow[1]+35)
        layers += [line(shoulder[0]+side*15,shoulder[1]+5,*elbow,"#efbb87",11),
                   line(*elbow,*hand,"#efbb87",10),circle(*hand,7,"#efbb87")]
    layers += [line(*shoulder,*neck,"#efbb87",10),
               circle(x,y-257-bob,47,"#f2bf8c","#29334f",5)]
    # Styled hair silhouette and non-symmetric facial expression.
    layers.append(path(f"M {x-45} {y-265-bob:.1f} Q {x-40} {y-320-bob:.1f} {x+1} {y-307-bob:.1f} Q {x+50} {y-320-bob:.1f} {x+43} {y-265-bob:.1f} Q {x+10} {y-290-bob:.1f} {x-45} {y-265-bob:.1f} Z",fill="#273149",stroke="#273149",sw=3))
    for dx in (-16,16):
        layers.append(circle(x+dx,y-254-bob,4.3,"#25314a"))
        layers.append(path(f"M {x+dx-7} {y-266-bob:.1f} q 7 -5 14 0",stroke="#25314a",sw=2.8))
    if mood=="happy":
        layers.append(path(f"M {x-13} {y-235-bob:.1f} Q {x} {y-219-bob:.1f} {x+13} {y-235-bob:.1f}",stroke="#9a4b48",sw=3.5))
    return "".join(layers)

def dog(t,x=250,y=411):
    p=2*math.pi*t
    parts=[f'<ellipse cx="{x+5}" cy="{y+7}" rx="74" ry="9" fill="#25324c" opacity=".12"/>']
    # Dog walks on four independently cycling paws, without sliding a rigid body.
    parts.append(path(f"M {x-40} {y-85} Q {x} {y-108} {x+57} {y-85} Q {x+79} {y-52} {x+32} {y-50} L {x-30} {y-50} Z",fill="#cc8853",stroke="#814e35",sw=4))
    parts.append(path(f"M {x+45} {y-82} Q {x+86} {y-116} {x+100} {y-86} L {x+88} {y-68}",stroke="#814e35",sw=8))
    for i,dx in enumerate((-28,-6,36,55)):
        a=p+(i%2)*math.pi+(i//2)*.38
        fx=x+dx+10*math.sin(a)
        fy=y-max(0,math.cos(a))*11
        parts.append(line(x+dx,y-56,fx,fy,"#a96b42",9))
        parts.append(path(f"M {fx-7:.1f} {fy:.1f} q 7 3 13 0",stroke="#4f3b35",sw=6))
    parts.append(circle(x-49,y-94,28,"#d99b63","#814e35",4))
    parts.append(path(f"M {x-69} {y-112} Q {x-85} {y-128} {x-78} {y-91} Z",fill="#8a5439",stroke="#814e35",sw=3))
    parts.append(circle(x-54,y-99,3.5,"#25314a"))
    parts.append(circle(x-74,y-85,5,"#25314a"))
    parts.append(path(f"M {x-69} {y-76} q 8 9 17 0",stroke="#814e35",sw=2.5))
    return "".join(parts)

def frame(t):
    sky='<defs><linearGradient id="sky" x2="0" y2="1"><stop stop-color="#b9e9ff"/><stop offset="1" stop-color="#fff7d7"/></linearGradient></defs>'
    bg='<rect width="960" height="540" fill="url(#sky)"/><circle cx="795" cy="86" r="44" fill="#fff0a3"/><path d="M 0 360 Q 210 290 440 354 Q 700 288 960 350 L960 540 H0Z" fill="#9dd996"/><rect y="405" width="960" height="135" fill="#6fb87d"/><path d="M 0 440 Q 400 406 960 458" fill="none" stroke="#ecdbc4" stroke-width="95"/>'
    trees=""
    for x,y,s in ((95,386,1.1),(790,373,1.25),(900,385,.8)):
        trees += f'<rect x="{x-8*s:.1f}" y="{y-77*s:.1f}" width="{16*s:.1f}" height="{88*s:.1f}" rx="6" fill="#815a44"/>'
        for dx,dy,r in ((0,-104,37),(-25,-81,28),(24,-82,30)):
            trees+=circle(x+dx*s,y+dy*s,r*s,"#389b68")
    title='<text x="32" y="52" font-family="Arial,sans-serif" font-size="28" font-weight="bold" fill="#293958">REAL CARTOON · STICK STUDIO</text>'
    return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}">{sky}{bg}{trees}{dog(t)}{figure(t)}{title}</svg>'

def main():
    OUT.mkdir(parents=True,exist_ok=True)
    frames=[]
    for i in range(12):
        name=f"frame_{i:02}.svg"
        (OUT/name).write_text(frame(i/12),encoding="utf-8")
        frames.append(name)
    images="".join(f'<img src="{html.escape(name)}" alt="Stick cartoon animation frame" class="f f{i}">' for i,name in enumerate(frames))
    css=f"""body{{margin:0;background:#172238;color:white;font-family:Arial;text-align:center}}.stage{{position:relative;max-width:960px;margin:25px auto;aspect-ratio:16/9;overflow:hidden;border-radius:18px;box-shadow:0 20px 50px #050b19}}.f{{position:absolute;width:100%;height:100%;inset:0;opacity:0;animation:walk 1.2s steps(1,end) infinite}}{''.join(f'.f{i}{{animation-delay:{-i/10:.1f}s}}' for i in range(12))}@keyframes walk{{0%{{opacity:1}}8.3333%,100%{{opacity:0}}}}p{{color:#bfd1ef}}"""
    # Exact frame indexing is achieved through non-overlapping timeline offsets.
    css=f"""body{{margin:0;background:#172238;color:white;font-family:Arial;text-align:center}}.stage{{position:relative;max-width:960px;margin:25px auto;aspect-ratio:16/9;overflow:hidden;border-radius:18px;box-shadow:0 20px 50px #050b19}}.f{{position:absolute;width:100%;height:100%;inset:0;opacity:0;animation:walk 1.2s linear infinite}}{''.join(f'.f{i}{{animation-delay:{-i/10:.1f}s}}' for i in range(12))}@keyframes walk{{0%,8.32%{{opacity:1}}8.34%,100%{{opacity:0}}}}p{{color:#bfd1ef}}"""
    (OUT/"preview.html").write_text(f'<!DOCTYPE html><html><head><meta charset="utf-8"><title>Stick Studio Preview</title><style>{css}</style></head><body><h2>Premium Stick Cartoon · Walk Test</h2><div class="stage">{images}</div><p>Original vector character + dog · 12 pose cycle · private preview, not published</p></body></html>',encoding="utf-8")
    print("Wrote",OUT/"preview.html")

if __name__=="__main__":
    main()
