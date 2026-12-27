"""Deterministic editable SVG backgrounds; no external assets or GPU."""
import math,random,sys
from pathlib import Path
from gami_artwork_backend import SCENES
def build(scene):
    r=random.Random(310+list(SCENES).index(scene));s=[]
    def add(x):s.append(x)
    def path(d,fill,stroke='none',w=1):add(f'<path d="{d}" fill="{fill}" stroke="{stroke}" stroke-width="{w}" stroke-linecap="round"/>')
    def rect(x,y,w,h,f):add(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{f}"/>')
    def ellipse(x,y,rx,ry,f):add(f'<ellipse cx="{x}" cy="{y}" rx="{rx}" ry="{ry}" fill="{f}"/>')
    def group(x,y,z):add(f'<g transform="translate({x} {y}) scale({z})">')
    def end():add('</g>')
    add('<svg xmlns="http://www.w3.org/2000/svg" width="1280" height="720" viewBox="0 0 1280 720"><defs>')
    for name,a,b in [('sky','#7cb8cf','#f5e8b9'),('earth','#b9a16a','#81623d'),('grass','#8aab55','#456a38'),('wall','#e7ba81','#a66b40'),('roof','#ae6543','#61382d'),('water','#b4c9a0','#527d68')]:
        add(f'<linearGradient id="{name}" x2="0" y2="1"><stop stop-color="{a}"/><stop offset="1" stop-color="{b}"/></linearGradient>')
    add('</defs>')
    def palm(x,y,z):
        group(x,y,z)
        path('M-9 0 Q-4 -100 18 -212 L27 -212 Q10 -90 8 0Z','#98774e','#6e583d',2)
        for j in range(12):
            a=j*math.tau/12;dx=math.cos(a)*95;dy=math.sin(a)*32
            path(f'M22 -212 Q{22+dx*.55} {-255+dy*.4} {22+dx} {-200+dy}','none','#426f36',3)
            for k in range(1,13):
                u=k/13;px=22+dx*u;py=-212-43*math.sin(math.pi*u)+dy*u
                for sign in (-1,1):
                    path(f'M{px:.1f} {py:.1f} q{sign*12:.1f} -5 {sign*20*(1-u)+dx*.12:.1f} {18*(1-u)+5:.1f} q{-sign*8} -3 {-sign*20*(1-u)-dx*.12:.1f} {-18*(1-u)-5:.1f}',r.choice(['#315b30','#527e38','#729745']))
        end()
    def tree(x,y,z):
        group(x,y,z);path('M-12 0 Q-5 -65 -9 -130 L8 -130 Q7 -55 15 0Z','#77583a')
        for j in range(28):
            xx=r.gauss(0,35);yy=r.gauss(-135,24)
            ellipse(round(xx,1),round(yy,1),r.randint(16,35),r.randint(12,25),r.choice(['#315b39','#416f3b','#527e42','#70934c']))
        end()
    def house(x,y,z):
        group(x,y,z);ellipse(0,4,135,14,'#796747')
        rect(-100,-110,200,110,'url(#wall)');path('M100 -110 L145 -140 L145 -25 L100 0Z','#ad794b')
        path('M-125 -105 L-25 -183 L155 -140 L110 -105Z','url(#roof)','#633c2d',3)
        for j in range(8):
            yy=-175+j*9;left=-25-(yy+183)*1.28
            path(f'M{left} {yy} L{min(150,30+(yy+183)*1.6)} {yy+15}','none','#754631',1.5)
        rect(-19,-80,38,80,'#543d2e');rect(-76,-75,33,34,'#76513a');rect(48,-75,33,34,'#76513a')
        for xx in (-76,48):path(f'M{xx+16} -75 v34 M{xx} -58 h33','none','#c99a62',3)
        rect(-112,-6,224,8,'#b58a57');end()
    rect(0,0,1280,720,'url(#sky)')
    for j,col in enumerate(['#91ada0','#759a83','#567e65']):
        pts=' '.join(f'L{x} {int(210+j*43+28*math.sin(x/155+j)+13*math.sin(x/67+j))}' for x in range(0,1281,20))
        path('M0 380 '+pts+' L1280 380Z',col)
    for x in range(-20,1320,32):tree(x,355,r.uniform(.35,.65))
    rect(0,350,1280,370,'url(#grass)')
    if scene=='field':
        rect(0,365,1280,355,'url(#water)')
        rows=[375,405,450,550,690]
        for y in rows:
            w=5+(y-350)*.07
            path(f'M0 {y} Q640 {y-22} 1280 {y+4} L1280 {y+w+4} Q640 {y+w-22} 0 {y+w}Z','#a58c58','#6f7040',2)
        for i in range(2200):
            x=r.uniform(0,1280);y=r.uniform(365,720)
            if any(abs(y-(q-11))<9+(q-350)*.035 for q in rows):continue
            h=3+(y-350)*.065
            path(f'M{x:.1f} {y:.1f} q{-h*.4:.1f} {-h*.6:.1f} {-h*.6:.1f} {-h:.1f} M{x:.1f} {y:.1f} q0 {-h:.1f} {h*.2:.1f} {-h*1.2:.1f} M{x:.1f} {y:.1f} q{h*.4:.1f} {-h*.6:.1f} {h*.6:.1f} {-h*.8:.1f}','none',r.choice(['#547f39','#769e42','#395f31']),1.3)
        house(260,350,.35);house(1000,350,.4)
    elif scene=='hut_inside':
        rect(0,0,1280,720,'#bd8c58');rect(0,0,1280,110,'#604630');rect(0,490,1280,230,'url(#earth)')
        rect(480,125,290,365,'#789b67');rect(490,135,270,140,'url(#sky)')
        for x in range(0,1280,180):path(f'M{x} 0 L{x+90} 115','none','#47372a',20)
        for x in (120,205,1080):ellipse(x,485,38,47,'#9d5635');ellipse(x,445,20,7,'#50392d')
        path('M340 540 L850 540 L1000 675 L230 675Z','#c9a36a','#84683d',3)
    else:
        path('M540 350 C470 430 750 450 630 520 S260 630 100 720 L1160 720 C1000 620 850 570 790 510 S680 420 600 350Z','url(#earth)')
        if scene=='poor':house(240,470,1.05)
        else:house(245,450,1.1);house(1030,425,.8)
        house(790,355,.35)
        if scene=='well':
            ellipse(940,505,75,25,'#5c604c');rect(865,440,150,65,'#9a9881');ellipse(940,440,75,26,'#bcb8a0');ellipse(940,440,55,16,'#465d58')
            for x in (870,1010):rect(x,330,12,115,'#6e5035')
            rect(870,330,152,12,'#6e5035');path('M945 342 V444','none','#b49a65',3)
        if scene=='market':
            for x in (160,1030):
                for dx in (-80,80):rect(x+dx,345,9,145,'#725033')
                path(f'M{x-105} 355 L{x} 295 L{x+105} 355Z','#ad6842');rect(x-90,435,180,14,'#91633d')
                for j in range(24):ellipse(x+r.uniform(-75,75),r.uniform(416,432),8,6,r.choice(['#d1a642','#789143','#b96738']))
        for i in range(450):
            x=r.choice([r.uniform(0,200),r.uniform(1080,1280)]);y=r.uniform(480,720)
            path(f'M{x:.1f} {y:.1f} l-4 -9 m4 9 l5 -12','none','#58763b',1.5)
    if scene!='hut_inside':
        for x,y,z in [(65,470,1.05),(1180,450,1.1),(380,365,.65),(900,360,.6)]:palm(x,y,z)
    return ''.join(s)+'</svg>'
if __name__=='__main__':
    out=Path(sys.argv[1]);out.mkdir(parents=True,exist_ok=True)
    for scene in SCENES:(out/(scene+'.svg')).write_text(build(scene),encoding='utf-8')
