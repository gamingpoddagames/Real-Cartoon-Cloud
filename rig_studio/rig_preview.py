"""Independent offline 2-D drawing and contact-constrained walking prototype."""
import argparse, math, json, subprocess
from pathlib import Path
from io import BytesIO
import cairosvg
from PIL import Image
W,H,FPS=1280,720,24
GROUND=605
STEP=.54
SPEED=150
STANCE=.60
UPPER,LOWER=82,81
DURATION=4.32

def f(n):return f'{n:.2f}'
def P(d,fill='none',stroke='none',sw=1):return f'<path d="{d}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}" stroke-linejoin="round" stroke-linecap="round"/>'
def E(x,y,rx,ry,c,s='none',sw=1):return f'<ellipse cx="{f(x)}" cy="{f(y)}" rx="{f(rx)}" ry="{f(ry)}" fill="{c}" stroke="{s}" stroke-width="{sw}"/>'
def R(x,y,w,h,c,rx=0,s='none',sw=1):return f'<rect x="{f(x)}" y="{f(y)}" width="{f(w)}" height="{f(h)}" rx="{rx}" fill="{c}" stroke="{s}" stroke-width="{sw}"/>'
def L(a,b,c,sw):return P(f'M{f(a[0])} {f(a[1])} L{f(b[0])} {f(b[1])}',stroke=c,sw=sw)
def group(x,y,body,scale=1):return f'<g transform="translate({f(x)} {f(y)}) scale({f(scale)})">{body}</g>'
def svg(body):return '<svg xmlns="http://www.w3.org/2000/svg" width="1280" height="720" viewBox="0 0 1280 720"><defs><linearGradient id="sky" x2="0" y2="1"><stop stop-color="#9bc8d2"/><stop offset="1" stop-color="#f7e4b4"/></linearGradient><linearGradient id="path" x2="0" y2="1"><stop stop-color="#d5b385"/><stop offset="1" stop-color="#a98255"/></linearGradient></defs>'+body+'</svg>'

def tree(x,y,s):
    q=P('M-9 0 Q-20 -100 -2 -168 Q15 -187 8 -91 L22 0Z','#76563f','#503e36',3)
    q+=P('M0 -55 Q-45 -95 -65 -136 M5 -89 Q40 -116 53 -164',stroke='#76563f',sw=10)
    for a,b,rx,ry,c in [(-60,-151,67,43,'#476b4c'),(33,-173,69,54,'#42664b'),(-20,-202,72,52,'#537c51'),(75,-132,49,37,'#608653'),(-78,-122,48,29,'#6b9059'),(-17,-166,70,43,'#709657'),(20,-204,45,30,'#8caa64')]:q+=E(a,b,rx,ry,c)
    q+=P('M-8 -8 Q-2 -60 -1 -85',stroke='#b08b5d',sw=2)
    return group(x,y,q,s)

def landscape():
    q=R(0,0,W,H,'url(#sky)')+E(1020,116,60,60,'#f6dfa0')
    q+=P('M0 340 Q160 204 330 320 Q515 196 700 302 Q905 210 1280 320 V520 H0Z','#8db4a2')
    q+=P('M0 392 Q185 310 370 380 Q548 287 763 381 Q1050 293 1280 390 V560 H0Z','#709b86')
    q+=R(0,420,W,300,'#8ea56b')
    for i in range(10):q+=P(f'M0 {430+i*10} Q360 {419+i*11} 800 {445+i*7} T1280 {440+i*9}',stroke=('#b1bd75' if i%2 else '#718e5c'),sw=3)
    q+=E(790,470,220,26,'#72845c')+R(650,303,276,161,'#d8ad79',3,'#9d7757',3)
    q+=P('M618 310 L695 235 L878 235 L958 310Z','#a75e43','#784a3b',3)
    for i in range(11):q+=P(f'M{695+i*17} 238 L{628+i*30} 306',stroke='#bd8060',sw=2)
    q+=R(756,361,58,103,'#73523d',2)+R(676,344,49,60,'#668c8b',3,'#f0d7a5',5)+R(844,344,49,60,'#668c8b',3,'#f0d7a5',5)
    q+=P('M700 346 V402 M677 374 H724 M868 346 V402 M845 374 H891',stroke='#eed9b1',sw=3)
    q+=tree(100,483,1.25)+tree(1090,474,1.1)+tree(360,446,.75)
    q+=P('M0 528 Q335 509 676 526 Q1000 516 1280 531 V720 H0Z','url(#path)')
    q+=P('M0 528 Q335 509 676 526 Q1000 516 1280 531',stroke='#d9c492',sw=6)
    q+=P('M0 670 Q350 655 650 680 T1280 663',stroke='#c5a477',sw=3)
    for i in range(30):
        x=(i*173+31)%W;y=546+(i*37)%151
        q+=E(x,y,3+(i%4),1.4,'#b19570')
    for i in range(16):
        x=(i*81+17)%W;y=520+(i%3)*3
        q+=P(f'M{x} {y} q-5 -14 -10 -19 M{x} {y} q4 -16 9 -21',stroke='#648252',sw=2)
    return q

def foot(t,phase):
    period=2*STEP; k=math.floor((t+phase)/period); u=(t+phase)-k*period
    landed=k*period-phase
    x=230+SPEED*landed+44
    if u<STANCE:return x,GROUND-9,True
    a=(u-STANCE)/(period-STANCE); ease=a*a*(3-2*a)
    return x+SPEED*period*ease,GROUND-9-27*math.sin(math.pi*a),False

def knee(hip,ankle):
    dx=ankle[0]-hip[0];dy=ankle[1]-hip[1];d=math.hypot(dx,dy)
    if not abs(UPPER-LOWER)<d<UPPER+LOWER:raise ValueError(f'unreachable leg: {d}')
    ux,uy=dx/d,dy/d;a=(UPPER**2-LOWER**2+d*d)/(2*d);h=math.sqrt(max(0,UPPER**2-a*a))
    return hip[0]+ux*a+uy*h,hip[1]+uy*a-ux*h

def skeleton(t):
    root=230+SPEED*t
    hip=(root,GROUND-153-2.2*math.cos(2*math.pi*t/STEP))
    legs=[]
    for phase,offset in ((0,-5),(STEP,5)):
        x,y,planted=foot(t,phase);a=(x,y);p=(hip[0]+offset,hip[1]);legs.append((p,knee(p,a),a,planted))
    return root,hip,legs

def character(t,debug=False):
    root,hip,legs=skeleton(t);hx,hy=hip; ink='#493e38';skin='#bd8768';light='#e0ae87';shirt='#427d92'; dark='#315665'
    q=E(root+4,GROUND+1,61,10,'#92784e')
    def leg(j,far):
        p,k,a,_=j; c='#46565e' if far else '#6b7776'; w=19 if far else 24
        out=L(p,k,ink,w+3)+L(k,a,ink,w-1)+L(p,k,c,w)+L(k,a,c,w-4)+E(*k,(w-1)/2,(w-1)/2,c)
        x,y=a;out+=P(f'M{f(x-11)} {f(y-7)} Q{f(x+3)} {f(y-11)} {f(x+12)} {f(y-3)} L{f(x+28)} {f(y+2)} Q{f(x+31)} {f(y+8)} {f(x+23)} {f(y+8)} H{f(x-12)}Z','#5a463c',ink,2)
        return out
    q+=leg(legs[0],True)
    def arm(far):
        a=math.sin(2*math.pi*t/(2*STEP)+(0 if far else math.pi))*.52
        sx=hx+3;sy=hy-88
        ex=sx+math.sin(a)*45;ey=sy+math.cos(a)*45
        wx=ex+math.sin(a+.34)*40;wy=ey+math.cos(a+.34)*40
        out=L((sx,sy),(ex,ey),ink,20)+L((sx,sy),(ex,ey),dark if far else shirt,16)
        out+=L((ex,ey),(wx,wy),ink,13)+L((ex,ey),(wx,wy),skin,10)+E(wx,wy,7,10,skin,ink,1.4)
        return out
    q+=arm(True)
    q+=leg(legs[1],False)
    q+=group(hx,hy,P('M-22 -18 Q0 -29 23 -17 L20 8 Q0 15 -20 6Z','#6b7776',ink,2)+P('M-15 -103 Q-33 -95 -32 -69 L-22 -12 Q0 -4 23 -14 L29 -73 Q24 -100 9 -105Z',shirt,ink,2.5)+P('M10 -100 Q26 -88 23 -46 L17 -15 L6 -16 Q11 -49 10 -100Z',dark)+P('M-17 -96 L-7 -76 L8 -98',stroke='#bfd0ce',sw=2)+P('M-8 -12 L-5 4',stroke='#4b5455',sw=2)+R(-22,-15,43,6,'#554b41',1))
    q+=arm(False)
    head=P('M-10 16 L-12 39 Q2 48 13 37 L10 13Z',skin,ink,2)
    head+=P('M-28 -34 Q-38 -13 -25 9 L-14 25 Q-1 34 12 22 L18 12 L29 6 Q33 2 25 -3 L20 -16 Q17 -43 -5 -46 Q-22 -48 -28 -34Z',light,ink,2.5)
    head+=P('M-28 -34 Q-13 -58 14 -42 Q27 -36 25 -22 Q10 -32 -5 -28 L-12 -5 L-24 1 Q-34 -15 -28 -34Z','#312e2a',ink,2)
    head+=E(-14,1,8,10,skin,ink,1.3)+P('M-16 -2 Q-8 -6 -11 5',stroke='#986345',sw=1.5)+P('M5 -14 Q12 -19 18 -15',stroke='#48382f',sw=2.5)+E(14,-9,3,3.5,'#302e28')+P('M16 13 Q21 16 25 12',stroke='#855644',sw=1.7)+P('M-2 26 Q7 28 12 22',stroke='#9d6c53',sw=1.4)
    q+=group(hx+3,hy-132,head)
    if debug:
        for p,k,a,_ in legs:q+=L(p,k,'#ffd568',2)+L(k,a,'#ffd568',2)+E(*p,4,4,'#fff')+E(*k,4,4,'#fff')+E(*a,4,4,'#fff')
    return q

def validate():
    last=[None,None];checked=0
    for n in range(round(DURATION*FPS)):
        t=n/FPS;_,_,legs=skeleton(t)
        for i,(p,k,a,planted) in enumerate(legs):
            assert abs(math.dist(p,k)-UPPER)<1e-5 and abs(math.dist(k,a)-LOWER)<1e-5
            assert a[1]<=GROUND-9+1e-5
            if planted and last[i] and last[i][1]:assert abs(a[0]-last[i][0])<1e-5
            last[i]=(a[0],planted);checked+=1
    return {'frames':round(DURATION*FPS),'leg_samples':checked,'fixed_bone_lengths':True,'stance_foot_no_sliding':True,'foot_above_ground':True,'visual_review_required':True,'publication_enabled':False}

def render(out):
    out=Path(out);out.mkdir(parents=True,exist_ok=True)
    audit=validate();(out/'motion_checks.json').write_text(json.dumps(audit,indent=2))
    for name,t,debug in [('drawing',1.2,False),('rig',1.2,True)]:
        xml=svg(landscape()+character(t,debug));(out/(name+'.svg')).write_text(xml);cairosvg.svg2png(bytestring=xml.encode(),write_to=str(out/(name+'.png')))
    bg=landscape();movie=out/'walking_preview.mp4'
    cmd=['ffmpeg','-hide_banner','-loglevel','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-c:v','libx264','-preset','fast','-crf','19','-pix_fmt','yuv420p','-movflags','+faststart',str(movie)]
    proc=subprocess.Popen(cmd,stdin=subprocess.PIPE)
    try:
        for n in range(audit['frames']):
            png=cairosvg.svg2png(bytestring=svg(bg+character(n/FPS)).encode());proc.stdin.write(Image.open(BytesIO(png)).convert('RGB').tobytes())
        proc.stdin.close();assert proc.wait()==0
    finally:
        if proc.poll() is None:proc.kill();proc.wait()
    subprocess.run(['ffmpeg','-v','error','-xerror','-i',str(movie),'-f','null','-'],check=True)
    print(json.dumps(audit),movie)
if __name__=='__main__':
    ap=argparse.ArgumentParser();ap.add_argument('--out',default='rig_studio/output');render(ap.parse_args().out)
