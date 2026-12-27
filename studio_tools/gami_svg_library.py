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
    for name,a,b in [('sky','#69bade','#f5e8b9'),('earth','#b9a16a','#81623d'),('grass','#8aab55','#456a38'),('wall','#e7ba81','#a66b40'),('roof','#ae6543','#61382d'),('water','#d9edce','#51a4a0')]:
        add(f'<linearGradient id="{name}" x2="0" y2="1"><stop stop-color="{a}"/><stop offset="1" stop-color="{b}"/></linearGradient>')
    add('</defs>')
    def banana(x,y,z):
        group(x,y,z)
        for side in (-1,1):
            path(f'M0 0 l{side*14} -95','none','#87913b',9)
            for j in range(5):
                dx=side*(88-13*j);dy=-55-23*j
                col=['#285d40','#367540','#649d39','#8eaf36','#bad055'][j]
                path(f'M0 -67 Q{dx*.54} {dy-73} {dx} {dy} Q{dx*.69} {dy-25} 0 -67',col)
                path(f'M0 -67 Q{dx*.6} {dy-50} {dx} {dy}','none','#cad367',1.3)
        end()
    def grove(x,y,z):
        group(x,y,z)
        path('M-17 0 Q-4 -34 -14 -115 L-55 -164 L-6 -129 L12 -187 L6 -109 L65 -161 L10 -87 Q4 -30 24 0Z','#514636')
        for j in range(18):
            xx=r.randint(-82,82);yy=-134-j*4+abs(xx)*.36
            group(xx,yy,1)
            for k,col in enumerate(['#17493d','#286440','#47823e','#78a337']):
                for m in range(6):
                    a=r.uniform(-32,32);b=r.uniform(-10,9)+abs(a)*.21-k*9
                    ellipse(a,b,23-k*3,19-k*3,col)
            for m in range(13):
                a=r.randint(-36,29);b=r.randint(-37,-17)
                path(f'M{a} {b} q5 -8 11 -6 q-4 7 -11 6',r.choice(['#adc743','#92b740','#588e38']))
            end()
        end()
    def palm(x,y,z):
        group(x,y,z)
        path('M-10 0 Q-11 -125 23 -218 L30 -218 Q2 -115 9 0Z','#604935')
        path('M-7 0 Q-8 -125 24 -218 L27 -218 Q0 -115 1 0Z','#aa8653')
        for j in range(20):
            u=j/20
            path(f'M{-9+31*u*u} {-209*u} l{15-8*u} -2','none','#584535',1.8)
        for sign in (-1,1):
            for j,(span,rise,drop) in enumerate([(58,17,77),(109,43,43),(122,74,5),(86,98,-27),(34,112,-60)]):
                dx=span*sign;drop+=r.randint(-9,9)
                col=['#184832','#265b34','#427837','#6c9636','#92ac39'][j]
                def at(u):return 25+dx*u,-215-2*rise*u*(1-u)+drop*u*u
                path(f'M25 -215 Q{25+dx/2} {-215-rise} {25+dx} {-215+drop}','none',col,3)
                for k in range(1,24):
                    u=k/24;a,b=at(u);length=(13+23*math.sin(math.pi*u))*(1-.54*u)
                    tx=sign*(7+u*14);ty=length*r.uniform(.7,1.1)
                    path(f'M{a:.1f} {b:.1f} q{tx*.8:.1f} 4 {tx:.1f} {ty:.1f} q{-tx*.6:.1f} {-ty*.6:.1f} {-tx-sign*6:.1f} {-ty:.1f}Z',col)
        for a,b in [(18,-212),(32,-210),(24,-203)]:ellipse(a,b,6,8,'#997625')
        end()
    def house(x,y,z):
        group(x,y,z)
        ellipse(0,3,154,13,'#686039')
        rect(-108,-114,212,111,'#ffde9d')
        path('M104 -112 L144 -134 V-22 L104 -3Z','#ac683e')
        path('M-108 -109 H104 V-67 L-108 -86Z','#d59857')
        rect(-108,-22,212,20,'#ac5831')
        rect(-26,-85,51,85,'#6e3920');rect(-22,-81,43,81,'#372b22')
        for a in (-87,43):
            rect(a,-77,42,46,'#823e24');rect(a+4,-73,34,37,'#332a22')
            for j in range(4):rect(a+7+j*9,-73,3,37,'#bd7941')
            rect(a-4,-33,50,5,'#ffe2a0')
        for a in (-111,-35,35,106):
            rect(a,-101,7,101,'#603823');rect(a,-101,2,101,'#ca8845')
        rect(-124,-6,247,10,'#8c5031');rect(-124,-8,247,4,'#f9c584')
        path('M-135 -99 L-63 -169 H94 L163 -127 L124 -99Z','#6c3827')
        for j in range(10):
            yy=-165+j*6.7
            for a in range(-59-7*j,94+3*j,10):
                path(f'M{a} {yy} l-4 8 q5 3 10 0 l4 -8Z',r.choice(['#b7522e','#d46934','#a94426','#c4562e']),'#80361e',.7)
        path('M-68 -168 H98 L162 -127 M-68 -168 L-136 -99','none','#ee9852',5)
        path('M-136 -96 H125 L164 -125','none','#553022',6)
        end()
    rect(0,0,1280,720,'url(#sky)')
    for x,y,z in [(110,98,.75),(450,122,.53),(885,84,1),(1170,152,.65)]:
        group(x,y,z)
        path('M-170 8 Q-140 -13 -98 -9 Q-93 -40 -54 -31 C-28 -98 56 -62 56 -25 Q105 -35 116 -6 L187 8Z','#fff6d9')
        end()
    for j,col in enumerate(['#82a8ae','#538b85','#356f62']):
        def hill(x):return 171+j*50+39*math.sin(x/168+j)+16*math.sin(x/58+j)+5*math.sin(x/19)
        pts=' '.join(f'L{x} {hill(x):.1f}' for x in range(0,1281,5))
        path('M0 380 '+pts+' L1280 380Z',col)
        for x in range(0,1281,4):
            ellipse(x,hill(x),5,r.randint(2,5+j*3),col)
        for i in range(380):
            x=r.randint(0,1280)
            ellipse(x,hill(x)+r.randint(8,65),r.randint(3,12),r.randint(2,7),['#89aeb0','#5b9186','#417d63'][j])
    for x in range(0,1320,59):grove(x,354,r.uniform(.26,.49))
    for x in (74,153,333,425,854,967,1065,1215):palm(x,351,r.uniform(.41,.77))
    rect(0,350,1280,370,'url(#grass)')
    if scene=='field':
        from gami_world import bund_y
        house(260,350,.42);house(1000,350,.5)
        for x in (175,335,905,1110):banana(x,354,.48)
        rect(0,355,1280,365,'url(#water)')
        for i in range(1300):
            x=r.randrange(1280);y=r.randrange(355,720)
            ellipse(x,y,r.uniform(2,24),.65,r.choice(['#94c6b3','#d3e3be','#72b2a0']))
        for x in (160,1090):
            dx=(x-640)*.58
            path(f'M{x} 355 l{dx} 365 h32 L{x+7} 355Z','#826039','#849735',5)
        for j in range(20):
            y=360+7*j+.58*j*j
            h=5+1.55*j
            for x in range(-10,1300,int(10+j*1.54)):
                a=x+r.uniform(-4,4);b=y+r.uniform(-3,3)
                if abs(b-bund_y(a))<25 or (430<a<760 and 550<b<633):continue
                if min(abs(a-u-(u-640)*.58*(b-355)/365) for u in (160,1090))<23:continue
                group(round(a,1),round(b,1),round(h/25,2))
                ellipse(0,0,12,2,'#488474')
                for k in (-3,3,-2,2,-1,1,0):
                    dx=6*k;dy=-r.randint(22,36)+abs(k)*4
                    path(f'M0 1 Q{dx*.4} {dy} {dx} {dy} Q{dx*.6} {dy*.74} 3 1Z',r.choice(['#266736','#508d23','#82b526','#bdd338']))
                end()
        for j,fn in enumerate([lambda x:366+4*math.sin(x/109),lambda x:389+7*math.cos(x/134),lambda x:435+10*math.sin(x/181),bund_y]):
            w=[5,9,15,36][j]
            for offset,col in [(.65,'#563e24'),(.44,'#8a5a2c'),(.18,'#dca851'),(-.36,'#98b830')]:
                pts=[(x,fn(x)-w*.55) for x in range(0,1281,8)]+[(x,fn(x)+w*offset) for x in range(1280,-1,-8)]
                path('M'+' L'.join(f'{x} {y:.1f}' for x,y in pts)+'Z',col)
            for i in range(420):
                x=r.randrange(1280);y=fn(x)
                ellipse(x,y+r.uniform(-.33,.18)*w,r.uniform(.4,2.5),.6,'#bb8034')
                path(f'M{x} {y-w*.49:.1f} l-3 {-r.randrange(2,6+j*3)} l6 6','#7e9c26')
        path('M0 691 Q190 641 431 712 T910 693 Q1130 644 1280 678 V720 H0Z','#406c2c')
        for x in range(0,1280,4):
            y=697-22*math.cos((x-120)/160)
            path(f'M{x} 725 Q{x-8} {y} {x+r.randint(-28,28)} {y-r.randint(2,36)} L{x+6} 725',r.choice(['#386a2b','#739e1e','#aac92d']))
        grove(17,355,1.16);banana(83,355,.87);palm(1197,355,1.16);banana(1252,355,1)
    elif scene=='hut_inside':
        rect(0,0,1280,720,'#bd8c58');rect(0,0,1280,110,'#604630');rect(0,490,1280,230,'url(#earth)')
        rect(480,125,290,365,'#789b67');rect(490,135,270,140,'url(#sky)')
        for x in range(0,1280,180):path(f'M{x} 0 L{x+90} 115','none','#47372a',20)
        for x in (120,205,1080):ellipse(x,485,38,47,'#9d5635');ellipse(x,445,20,7,'#50392d')
        path('M340 540 L850 540 L1000 675 L230 675Z','#c9a36a','#84683d',3)
    else:
        path('M540 350 C470 430 750 450 630 520 S260 630 100 720 L1160 720 C1000 620 850 570 790 510 S680 420 600 350Z','url(#earth)')
        if scene=='road_side':
            path('M0 514 Q540 578 1280 510 V690 Q600 640 0 697Z','url(#earth)')
        if scene in ('poor','mud_house','market','well'):
            path('M0 466 Q640 412 1280 474 V720 H0Z','url(#earth)')
        for i in range(470):
            x=r.randrange(1280);y=r.randrange(551,690)
            if scene!='road_front' or abs(x-640)<210:ellipse(x,y,r.uniform(1,5),.9,'#b49357')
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
    if scene not in ('field','hut_inside'):
        grove(5,471,1.37);grove(1240,437,1.21)
        banana(414,458,.85);banana(902,441,.93)
        for x,y,z in [(65,470,1.05),(1180,450,1.1),(380,365,.65),(900,360,.6)]:palm(x,y,z)
    return ''.join(s)+'</svg>'
if __name__=='__main__':
    out=Path(sys.argv[1]);out.mkdir(parents=True,exist_ok=True)
    for scene in SCENES:(out/(scene+'.svg')).write_text(build(scene),encoding='utf-8')
