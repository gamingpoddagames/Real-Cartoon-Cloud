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
    def cottage(x,y,z,style):
        group(x,y,z)
        ellipse(0,0,146,15,'#64522e')
        if style=='thatch':
            rect(-105,-112,210,111,'#c6804b')
            for i in range(100):
                ellipse(r.randint(-98,98),r.randint(-90,-12),r.randint(1,6),1,'#b36b39')
            rect(-48,-75,41,75,'#472819')
            rect(27,-72,42,37,'#372c1e')
            for i in range(5):rect(28+i*9,-73,3,40,'#81522a')
            path('M-138 -87 L-41 -167 H60 L140 -87Z','#825024')
            for i in range(88):
                a=i*3-131
                path(f'M{a*.36} -166 L{a} {-86+r.randint(-6,6)}','none',r.choice(['#a56930','#d89c43','#e1b75a']),3)
            for a in (-114,118):rect(a,-82,6,86,'#5b351a')
        else:
            rect(-115,-120,230,120,'#fff3c9')
            path('M-130 -120 L0 -202 L130 -120Z','#eff0c4','#715332',7)
            path('M-144 -116 L0 -206 L144 -116','none','#4b5550',11)
            rect(-116,-25,232,25,'#418278')
            rect(30,-91,45,91,'#265653');rect(-90,-89,74,49,'#345450')
            for j in range(7):rect(-88+11*j,-86,3,46,'#eee1a2')
            for j in range(3):rect(-19,-164+j*8,38,4,'#755734')
            path('M-119 -109 H116 L138 -87 H-136Z','#975032')
            for a in (-123,-1,120):rect(a,-88,8,88,'#875432')
            for j in range(3):rect(16-j*5,j*4,74+j*10,4,'#b87643')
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
        house(260,350,.42);cottage(1000,350,.5,'thatch')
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
    elif scene=='market':
        rect(0,418,1280,302,'url(#earth)')
        cottage(587,414,.68,'gable');house(737,398,.58)
        for x,z,shade in [(70,.72,'#287973'),(1210,.72,'#a13f25'),(322,1.1,'#b63a23'),(972,1.1,'#116867')]:
            group(x,491,z)
            ellipse(0,0,184,24,'#846139')
            rect(-146,-191,292,184,'#573426')
            for a in range(-140,144,27):rect(a,-184,23,162,'#673f29')
            for a in (-153,142):rect(a,-196,12,199,'#4e321d')
            rect(-150,-132,300,9,'#331c12')
            for j in range(13):
                a=-138+j*22
                rect(a,-161,16,28,r.choice(['#e6ba5c','#9b3931','#c6d995']));rect(a,-166,16,6,'#423320')
            for j in range(12):
                a=-180+j*30
                col=shade if j%2 else '#ffdc95'
                path(f'M{a} -173 L{a*.77} -244 H{(a+30)*.77} L{a+30} -173 v10 q-15 20 -30 0Z',col)
            rect(-146,-69,292,65,'#794126')
            for a in range(-146,145,18):rect(a,-66,14,59,'#a25b31')
            rect(-160,-76,320,12,'#ebaf5e')
            for a,col in zip((-108,-37,37,108),('#d34825','#9cab1b','#ed9824','#6eae44')):
                for j in range(20):
                    dx=r.randint(-29,29);dy=-93+abs(dx)*.4-r.randint(0,17)
                    ellipse(a+dx,dy,8,8,col);ellipse(a+dx-3,dy-2,2,2,'#ffdf78')
                path(f'M{a-36} -91 h72 l-8 15 h-56Z','#c2853c','#744321',2)
            for a in (-133,128):
                path(f'M{a} -169 v48','none','#39281a',3)
                for j in range(9):path(f'M{a} {-153+j*5} q{(j%2*2-1)*30} 20 {(j%2*2-1)*19} -2','none','#e5c52c',7)
            end()
        for i in range(350):
            ellipse(r.randrange(1280),r.randrange(521,720),r.randint(1,6),1,'#a87f42')
        for a in (55,1209):palm(a,407,1.2)
    elif scene=='tea_shop':
        # Open front, timber rafters, tiled counter, loose leaf tea tins.
        rect(0,0,1280,720,'#705038')
        for x in range(0,1280,46):rect(x,0,44,526,r.choice(['#90613c','#865835','#835436']))
        rect(0,495,1280,225,'url(#earth)')
        for x in range(-480,1800,95):path(f'M{640+(x-640)*.51} 495 L{x} 720','none','#93673f',2)
        for y in (513,542,581,639,716):rect(0,y,1280,2,'#89633c')
        rect(56,116,422,291,'url(#sky)')
        rect(56,287,422,120,'url(#grass)')
        for x in (120,390):grove(x,300,.49)
        house(257,305,.47);palm(151,314,.65)
        for x in (48,246,467):rect(x,98,18,321,'#462519')
        for y in (106,388):rect(42,y,450,16,'#502d1b')
        rect(0,0,1280,96,'#412a20')
        for x in range(0,1300,142):path(f'M{x} 0 l75 98','none','#69432a',18)
        rect(0,90,1280,20,'#321e17')
        for x in (568,893,1120):
            rect(x,105,3,65,'#301f18')
            path(f'M{x-39} 186 l28 -27 h25 l26 27Z','#185553')
            ellipse(x,187,37,6,'#ffe6a0')
        for yy in (267,337):
            rect(753,yy,513,11,'#42251a')
            for j in range(10):
                xx=766+49*j
                rect(xx,yy-44,35,43,r.choice(['#973c26','#457265','#c09a45','#633822']))
                rect(xx-2,yy-47,39,6,'#d0ae62');rect(xx,yy-32,35,16,'#f4da91')
                ellipse(xx+17,yy-24,6,6,'#4b753b')
        rect(700,409,580,100,'#683a21')
        for x in range(705,1280,31):rect(x,417,28,86,'#9e6434')
        rect(675,395,605,18,'#482a19');rect(675,394,605,6,'#e5bb74')
        for x in (959,1043,1127,1211):
            rect(x,345,60,49,'#b7d2bc')
            for i in range(16):ellipse(x+r.randint(7,53),r.randint(355,388),6,5,r.choice(['#b97123','#edb34e']))
            rect(x-2,338,64,9,'#90432b');rect(x+3,352,4,30,'#fbf9e1')
        path('M728 365 L691 335 L705 334 L749 355Z','#b2b7a6')
        ellipse(751,345,33,34,'#28201a');ellipse(751,345,26,27,'#885b39')
        ellipse(752,366,41,28,'#afb6a5');ellipse(752,345,34,7,'#6a786d');ellipse(752,337,8,5,'#35241e')
        for x in range(66,447,112):
            rect(x,445,13,90,'#4b2918')
        rect(35,427,410,18,'#482717');rect(35,426,410,6,'#ca8443')
        for x in (118,266,376):
            ellipse(x,421,33,5,'#e7d5a4')
            for k in range(5):ellipse(x+9*(k-2),414-4*(2-abs(k-2)),11,6,'#c28535')
        for x in (112,1098):
            ellipse(x,633,70,11,'#805632')
            rect(x-35,541,13,94,'#49291b');rect(x+24,541,13,94,'#49291b')
            ellipse(x,537,58,12,'#b77a41')
    elif scene=='school':
        rect(0,410,1280,310,'url(#earth)')
        rect(195,240,895,162,'#ffe2a0');rect(195,365,895,38,'#ac4d36')
        path('M122 255 L229 170 H1048 L1152 255Z','#aa442b')
        for i in range(10):rect(225-i*10,173+i*8,831+i*20,3,'#d8783e')
        rect(140,250,1000,10,'#6d3927')
        for x in (216,332,448,762,878,994):
            rect(x,280,77,65,'#376265')
            for a in range(x+4,x+78,14):rect(a,280,3,65,'#f2d397')
            rect(x-5,346,87,6,'#f6bc63')
        for x in range(198,1099,111):rect(x,259,12,144,'#fff0c9')
        rect(531,225,218,179,'#f5cc7b')
        path('M493 229 L640 122 L787 229Z','#ffe8b8','#9c4026',13)
        ellipse(640,185,26,26,'#743a29');ellipse(640,185,22,22,'#fffbe9')
        path('M640 166 V185 L654 192','none','#343d37',3)
        rect(578,270,124,133,'#463628');rect(593,280,95,123,'#213d37')
        for x in (531,728):rect(x,228,20,175,'#fff3ce')
        for j in range(3):rect(538-j*15,401+j*8,204+j*30,7,'#cc9263')
        for x in (0,767):
            rect(x,398,513,72,'#ffdc99');rect(x,394,513,8,'#bc5937')
            for j in range(0,515,24):rect(x+j,357,5,39,'#27504a')
            rect(x,364,513,5,'#2c5245')
        for x in (480,758):
            rect(x,339,42,139,'#fff2c4');rect(x-5,332,52,12,'#9a4226')
        for x in (86,1196):grove(x,483,1.48)
        for x in (240,973):
            rect(x,474,5,112,'#5a3b21');rect(x+90,474,5,112,'#5a3b21')
            rect(x-8,483,110,15,'#a35429');rect(x-8,520,110,16,'#6a371a')
        for x in (95,1182):banana(x,531,.92)
    elif scene=='forest':
        rect(0,0,1280,720,'#81af80')
        for layer in range(3):
            for x in range(-30,1340,63+layer*45):
                w=12+layer*10
                path(f'M{x-w} 510 l{r.randint(-30,30)} -510 h{w} L{x+w} 510Z',['#68996f','#46795a','#265442'][layer])
                grove(x,r.randint(335,470),r.uniform(.85,1.6))
        rect(0,435,1280,285,'url(#grass)')
        path('M525 433 Q409 487 250 498 T80 720 H605 Q178 594 452 541 T556 433Z','#5cb9b2')
        path('M646 430 Q649 497 770 545 T1157 720 H495 Q555 569 614 525 T615 430Z','url(#earth)')
        for i in range(80):
            x=r.randint(66,361);y=r.randint(539,714)
            ellipse(x,y,r.randint(6,24),1,'#b1e2cc')
        for x,y in [(70,550),(164,512),(319,492),(423,524),(295,576),(334,632),(420,675),(920,527)]:
            ellipse(x,y,43,17,'#405a50');ellipse(x-4,y-6,34,15,'#81947a');ellipse(x-6,y-13,23,5,'#acb394')
        for x in (90,1140):
            group(x,545,1)
            path('M-128 26 Q-16 -28 -70 -550 H78 Q-20 -34 137 30 L30 2 L8 54 L-17 -5Z','#503e2a')
            for j in range(7):path(f'M{-51+j*18} -550 q-45 313 {j*8-20} 530','none','#785837',7)
            end()
            banana(x,571,1.2)
        for x in range(0,1280,132):
            grove(x,230,r.uniform(.85,1.29))
            n=r.randint(150,320)
            path(f'M{x} 0 q-55 90 0 {n} q22 36 0 75','none','#244b29',4)
        for i in range(110):
            x=r.choice([r.randint(0,125),r.randint(998,1279)]);y=r.randint(557,745)
            for dx in (-35,-14,16,32):
                path(f'M{x} {y} q{dx*.2} -40 {dx} -38 q-3 23 {-dx} 38',r.choice(['#225737','#49842b','#7aaa34']))
    elif scene=='hut_inside':
        rect(0,0,1280,720,'#bd8c58');rect(0,0,1280,110,'#604630');rect(0,490,1280,230,'url(#earth)')
        rect(480,125,290,365,'#789b67');rect(490,135,270,140,'url(#sky)')
        for x in range(0,1280,180):path(f'M{x} 0 L{x+90} 115','none','#47372a',20)
        for x in (120,205,1080):ellipse(x,485,38,47,'#9d5635');ellipse(x,445,20,7,'#50392d')
        path('M340 540 L850 540 L1000 675 L230 675Z','#c9a36a','#84683d',3)
    else:
        if scene=='road_front':
            # Project the road and shoulders around the walkable centre lane.
            for pad,col in ((22,'#9d9e44'),(8,'#c59854'),(0,'url(#earth)')):
                path(f'M{601-pad} 350 Q{555-pad} 399 {548-pad} 448 C{529-pad} 556 {260-pad} 596 {108-pad} 720 H{1162+pad} C{995+pad} 590 {786+pad} 547 {738+pad} 448 Q{721+pad} 387 {660+pad} 350Z',col)
            for sign in (-1,1):
                for j in range(170):
                    u=r.random();y=421+290*u
                    x=633+sign*(107+433*u*u+r.uniform(0,25))
                    path(f'M{x} {y} l-5 {-4-u*12} l6 7 l5 -9 l-4 14Z',r.choice(['#709037','#607832','#9ca337']))
        else:path('M540 350 C470 430 750 450 630 520 S260 630 100 720 L1160 720 C1000 620 850 570 790 510 S680 420 600 350Z','url(#earth)')
        if scene=='road_side':
            path('M0 514 Q540 578 1280 510 V690 Q600 640 0 697Z','url(#earth)')
        if scene in ('poor','mud_house','market','well'):
            path('M0 466 Q640 412 1280 474 V720 H0Z','url(#earth)')
        for i in range(470):
            x=r.randrange(1280);y=r.randrange(551,690)
            if scene!='road_front' or abs(x-640)<210:ellipse(x,y,r.uniform(1,5),.9,'#b49357')
        if scene=='poor':cottage(240,470,1.05,'thatch')
        elif scene=='mud_house':cottage(250,455,1.31,'thatch');cottage(1020,421,.72,'gable')
        else:house(245,450,1.1);cottage(1030,425,.8,'gable')
        cottage(790,355,.35,'thatch')
        if scene=='mud_house':
            for a,b in [(386,516),(429,524),(466,510)]:
                banana(a,b,.34)
                path(f'M{a-14} {b-4} h28 l-4 23 h-20Z','#433829')
        if scene=='well':
            ellipse(940,505,75,25,'#5c604c');rect(865,440,150,65,'#9a9881');ellipse(940,440,75,26,'#bcb8a0');ellipse(940,440,55,16,'#465d58')
            for x in (870,1010):rect(x,330,12,115,'#6e5035')
            rect(870,330,152,12,'#6e5035');path('M945 342 V444','none','#b49a65',3)
        for i in range(450):
            x=r.choice([r.uniform(0,200),r.uniform(1080,1280)]);y=r.uniform(480,720)
            path(f'M{x:.1f} {y:.1f} l-4 -9 m4 9 l5 -12','none','#58763b',1.5)
    if scene not in ('field','hut_inside','school','tea_shop','forest','market'):
        grove(5,471,1.37);grove(1240,437,1.21)
        banana(414,458,.85);banana(902,441,.93)
        for x,y,z in [(65,470,1.05),(1180,450,1.1),(380,365,.65),(900,360,.6)]:palm(x,y,z)
    return ''.join(s)+'</svg>'
if __name__=='__main__':
    out=Path(sys.argv[1]);out.mkdir(parents=True,exist_ok=True)
    for scene in SCENES:(out/(scene+'.svg')).write_text(build(scene),encoding='utf-8')
