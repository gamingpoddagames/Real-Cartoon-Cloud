"""Linux: python3 kite_friends.py beside river_scene.py and locomotion.py.
Requires python3-cairo, python3-numpy, ffmpeg with flite/libass, Noto Sans Sinhala."""
from river_scene import Ravine, np, pi, sin, cos, cairo, random
import subprocess as sp
import wave, multiprocessing as mp
from pathlib import Path
from locomotion import pose, draw_body, arm_chain, draw_arm

lines=[
 ('slt',1.14,'Oh no! My kite!','අනේ! මගේ සරුංගලේ!'),
 ('slt',1.32,'I see it! By the river!','මට පේනවා! ගඟ ළඟ!'),
 ('rms',1.04,'Quick! Follow me!','ඉක්මනට මාත් එක්ක එන්න!'),
 ('awb',.95,'I caught the string!','මං නූල අල්ලගත්තා!'),
 ('kal16',1.24,'Here you go, little bunny!','මෙන්න හාවෝ, ඔයාගේ සරුංගලේ!'),
 ('slt',1.14,'Thank you, my friends!','ස්තුතියි යාළුවනේ!')]
def audio():
    rate=24000
    t=np.arange(rate*18)/rate
    rng=np.random.default_rng(42)
    track=np.zeros(len(t))

    subs=''
    for i,(voice,speed,line,si) in enumerate(lines):
        cmd=['ffmpeg','-v','error','-f','lavfi','-i',f"flite=text='{line}':voice={voice}",'-af',f'aresample=24000,asetrate={int(rate*speed)},aresample=24000','-f','s16le','-']
        a=np.frombuffer(sp.check_output(cmd),'<i2').astype(float)
        a=a/max(abs(a))*.72
        start=i*3*rate+rate//2
        track[start:start+len(a)]+=a

        print(i,len(a)/rate)
        subs+=f'{i+1}\n00:00:{3*i:02},350 --> 00:00:{3*i+2:02},750\n{si}\n\n'
    Path('kite.srt').write_text(subs,encoding='utf8')
    env=np.sqrt(np.mean(track.reshape(-1,1000)**2,axis=1))
    for j,note in enumerate([62,66,69,74,71,69,66,62,64,67,71,76,74,71,69,66,62,69,67,64,62,66,69,74,71,67,64,67,69,73,74,78,81,78,74,62]):
        b=np.maximum(t-j*.5,0)
        p=2*pi*440*2**((note-69)/12)*b
        track+=.064*(1-np.exp(-b*95))*np.exp(-3.6*b)*(np.sin(p)+.28*np.sin(p*2)+.15*np.sin(p*3))
    for tick in [0.25,2.24,3.09,5.46,8.51,10.96,14.34,17.25]:
        b=np.clip(t-tick,0,.28)
        track+=.047*np.sin(2*pi*(510*b+1150*b*b))*np.sin(pi*b/.28)**2
    noise=np.convolve(rng.normal(size=len(t)),np.ones(15)/15,mode='same')
    track+=noise*(.018+.065*np.exp(-((t-10.5)/1.7)**2)+.09*np.exp(-((t-2.1)/.45)**2))
    with wave.open('kite.wav','wb') as w:
        w.setparams((1,2,rate,0,'NONE','NONE'))
        w.writeframes((track*np.clip((18-t)*3,0,1)*32000).clip(-32767,32767).astype('<i2').tobytes())
    return env

def ease(a):
    q=max(0,min(1,a))
    return q*q*(3-2*q)

class Stage(Ravine):
    def oval(self,x,y,w,h,col,angle=0,alpha=1):
        c=self.c
        c.save()
        c.translate(x,y)
        c.rotate(angle)
        c.scale(w,h)
        c.arc(0,0,1,0,2*pi)
        c.restore()
        self.ink(col,alpha)
        c.fill()

    def landscape(self,i):
        """Paint the still layers at output resolution before animating the cast."""
        u,p,o,g=self.u,self.path,self.oval,self.grad
        if i==3:
            self.forest()
            self.cliff(460)
            self.haze(370,337,338,238,'ffedad',.56)
            return
        sky=['8ecfc9','57b1cb','b9d4ac','87d4d5','f0b37b','d77478'][i]
        self.ink(g(0,445,sky,'ffebb7','fff9de'))
        self.c.paint()
        sx=[813,357,569,0,496,879][i]
        self.haze(sx,143,421,363,'fff9c7',.87)
        o(sx,143,59,59,'fffad3')
        for _ in range(15):
            x,y=u(0,1280),u(20,226)
            for _ in range(40):
                self.haze(x+u(-122,122),y+u(-19,19),u(33,87),u(12,36),'fff5d2',.14)
        green=('0b3334','155241','367544','7aab48','bbcd5b')
        for j,(color,hi) in enumerate([('88bab0','bed2a1'),('529587','83b680'),('337363','5c9652')]):
            y=225+j*98
            pts=[(x,y+50*sin(x/142+i+j*3)+20*sin(x/55+i)-.23*abs(x-640)) for x in range(-60,1360,12)]
            p(color,pts+[(1360,730),(-60,730)])
            for x,b in pts:
                self.leaves(x,b,36,24,(color,color,hi),91)
            self.haze(643,y+38,940,248,'fff5c8',.67)
        if i==1:
            # A winding channel bordered by foliage, seen from above.
            self.ink(g(302,428,'caeadd','6cbbb4','25808a'))
            self.c.rectangle(0,310,1280,410)
            self.c.fill()
            for _ in range(650):
                x,y=u(0,1280),u(311,720)
                p('fff4bb',[(x,y),(x+u(3,62),y)],u(.1,.39),u(.3,2))
            for side in (-1,1):
                edge=[]
                for y in range(310,793,7):
                    d=(y-310)/410
                    x=655+205*sin(6*d)*d+side*(55+293*d)
                    edge.append((x,y))
                bound=640+side*740
                p('236056',edge+[(bound,792),(bound,310)])
                for x,y in edge:
                    d=(y-310)/410
                    for j in range(14):
                        xx=x+side*(j*52+u(-13,13))
                        self.leaves(xx,y,34+55*d,13+36*d,green[:4],108)
            self.haze(680,310,900,183,'ffeec0',.85)
            return
        for x in range(-20,1320,39):
            self.tree(x,458,u(220,430),u(7,24),u(-68,56),'356256',green[:3])
        self.haze(sx,258,849,428,'fff6c4',.79)
        self.haze(643,427,787,238,'96caa0',.64)
        for x in range(0,1321,29):
            self.leaves(x,u(394,452),77,60,green,280)
        for x in [[68,229,1216],[],[35,244,677,1125,1271],[],[65,363,1200],[0,1267]][i]:
            self.tree(x,480,u(541,769),u(47,109),u(-152,154),'342e28',green)
        for x in range(-60,1390,48):
            if abs(x-640)>362 or i==2:
                self.leaves(x,22+43*cos(x/72+i),130,85,green,470)
        for x in range(0,1321,22):
            self.leaves(x,u(454,482),55,34,green,200)
        p(g(478,248,'95b645','547e3a','103d37'),[(0,476),(240,452,946,510,1280,478),(1280,720),(0,720)])
        for x in range(0,1330,87):
            self.stone(x,u(486,511),u(71,159),u(30,74))
        p(g(510,144,'d1aa63','f8d38d','ae703d'),[(0,541),(406,463,813,554,1280,511),(1280,650),(720,696,473,584,0,648)])
        for _ in range(4000):
            x,y=u(0,1280),u(480,720)
            if 516<y<635:
                o(x,y,u(.5,9),u(.3,2.1),self.r.choice(('89572c','fff3bc')),0,.22)
            else:
                p(self.r.choice(('d4da63','376333','95b538')),[(x,y),(x+u(-9,9),y-u(4,24))],.65,u(.8,2))
        for _ in range(89):
            self.haze(u(0,1280),u(506,633),u(17,97),u(3,16),'fff7b6',.37)

        self.haze(sx,118,430,458,'ffdf8c',.46)
        for n in range(13):
            x=sx+u(-180,160)
            p('fff3c5',[(x,0),(x+u(9,58),0),(x-229,570),(x-345,566)],.045)
        if i>=4:
            self.ink('ff7939',.14)
            self.c.paint()

    def volume(self,x,y,r,light,mid,dark):
        grad=cairo.RadialGradient(x-r*.31,y-r*.48,1,x,y,r*1.09)
        for offset,col in [(0,light),(.56,mid),(.94,dark),(1,mid)]:
            grad.add_color_stop_rgb(offset,*[v/255 for v in bytes.fromhex(col)])
        return grad

    def fur(self,x,y,w,h,seed):
        rng=random.Random(seed)
        for _ in range(194):
            a=rng.random()*pi*2
            d=rng.random()**.5
            xx=x+w*cos(a)*d
            yy=y+h*sin(a)*d
            self.path('fff3cd' if rng.random()<.55 else '592830',
                      [(xx,yy),(xx+3*cos(a),yy+2,xx+6*cos(a),yy+4,xx+8*cos(a),yy+3)],
                      .21 if d>.74 else .09,rng.uniform(.45,1.25))

    def kite(self,x,y,size,angle,end):
        o=self.oval
        c=self.c
        p=self.path
        a,b=end
        p('503836',[(a,b),(a+min(90,(x-a)*.5),b+15,x-min(98,(x-a)*.5),y+130,x,y)],.68,2.8)
        p('fff2ba',[(a,b-1),(a+min(90,(x-a)*.5),b+14,x-min(98,(x-a)*.5),y+129,x,y-1)],1,1.3)
        c.save()
        c.translate(x,y)
        c.rotate(angle)
        c.scale(size,size)
        pts=[(0,-89),(83,-12),(0,105),(-83,-12)]
        for j,col in enumerate(['ff3e50','ffac25','dd253d','ffda45']):
            p(col,[(0,-12),pts[j],pts[(j+1)%4]])
        self.haze(-16,-26,60,60,'fff2b1',.47)
        for j in range(12):
            r=j*pi/6
            o(24*cos(r),-12+24*sin(r),4,9,'fff1b8',r+pi/2)
        o(0,-12,13,13,'fff7bd')
        p('fff1b8',pts+[pts[0]],1,4)
        for j in range(2):p('fff3bf',[pts[j],pts[j+2]],1,3)
        prev=(0,105)
        for n in range(1,20):
            q=(-n*4+n*1.7*sin(self.t*6-n*.34),105+n*6)
            p('ab2944',[prev,q],1,2.7)
            if n%5==0:
                xx,yy=q
                p('f94452',[(xx-15,yy-8),(xx+15,yy+8),(xx+14,yy-8),(xx-13,yy+8)])
            prev=q
        c.restore()

    def human(self,x,y,z=1,d=1,run=0,reach=0,talk=False,travel=None,jump=0,shirt='467d91',skin='c88b58',hair='302723',face=38,width=1,style='short',identity='human'):
        from locomotion import joint
        c=self.c
        p,o,g=self.path,self.oval,self.grad
        t=self.t
        distance=(x*d if travel is None else travel)/z
        motion=pose('human',distance,run)
        self.haze(x,y,65*z,12*z,'38252a',.55)
        c.save();c.translate(x,y-jump*z);c.scale(d*z*width,z)
        for side,(fx,lift,contact) in zip((-1,1),motion.feet):
            hip=(side*17+motion.sway,-64-motion.rise)
            ankle=(fx,-9-lift)
            knee=joint(hip,ankle,54,1)
            p('394451',[hip,knee,ankle],1,21)
            o(fx+7,-7-lift,19,8,'49332b')
        c.translate(motion.sway,-motion.rise);c.rotate(motion.tilt)
        for far in (True,False):
            if not far:
                p(self.volume(0,-92,52,'a8d4da',shirt,'284959'),[(-39,-116),(-43,-130,35,-130,39,-116),(48,-90,35,-70,32,-60),(-10,-52,-32,-60,-32,-60),(-44,-82,-46,-100,-39,-116)])
                p(g(-64,45,'fff4dc','d6c4a3','91816d'),[(-32,-64),(32,-64),(38,-27),(0,-22,-38,-27,-38,-27)])
                p('a49c87',[(0,-60),(0,-29)],1,2)
            a,b,w=arm_chain(motion,distance,run,reach,far,t)
            p('895133',[a,b,w],1,19);p(g(-124,100,'f4c49a',skin,'a76a45'),[a,b,w],1,16)
            p(shirt,[a,((a[0]+b[0])/2,(a[1]+b[1])/2)],1,22)
            o(*w,9,10,skin)
            if far:
                hx,hy=c.user_to_device(*w);self.grips[identity]=(hx/self.scale,hy/self.scale)
        o(0,-126,12,17,skin)
        o(0,-163,face,43,self.volume(0,-170,45,'ffe0b5',skin,'895133'))
        o(-32,-160,7,11,skin);o(32,-160,7,11,skin)
        p(hair,[(-34,-168),(-37,-206,27,-219,34,-174),(12,-190),(-15,-186),(-34,-168)])
        if style=='bun': o(-30,-198,19,20,hair)
        if style=='elder':
            o(-19,-139,15,6,hair);o(13,-139,15,6,hair)
        if style=='curly':
            for j in range(5): o(-28+j*14,-198,13,13,hair)
        for ex in (-12,15):
            o(ex,-164,9,12,'fff8e8');o(ex+2,-164,6,9,g(-174,20,'302723','875331','b98a52'));o(ex+3,-166,3,5,'302723');o(ex+4,-169,2,2,'ffffff');p('493126',[(ex-8,-180),(ex,-184,ex+7,-180,ex+8,-179)],.9,2.5);o(ex,-148,8,4,'e99579',0,.5)
        o(6,-151,5,7,skin)
        gap=min(1,float(vol[self.k])*8) if talk else 0
        o(4,-140,10,2+5*gap,'743e35')
        c.restore()

    def actor(self,kind,x,y,z=1,d=1,run=0,reach=0,talk=False,travel=None,jump=0):
        if isinstance(kind,dict):
            spec=dict(kind); species=spec.pop('species'); identity=spec.pop('identity',species)
            if species=='human': return self.human(x,y,z,d,run,reach,talk,travel,jump,identity=identity,**spec)
            kind=species
        if isinstance(kind,str) and kind!='human': kind=('rabbit','bird','fox','turtle','squirrel').index(kind)
        if kind=='human':
            return self.human(x,y,z,d,run,reach,talk,travel,jump)
        c=self.c
        o,p,g=self.oval,self.path,self.grad
        t=self.t
        light,mid,dark,scarf=[
          ('fffdf1','f4d9b6','c09679','0e9897'),
          ('8aeffa','218edd','254a96','ffbd24'),
          ('ffbd61','ea6526','9f3821','1c597c'),
          ('d3e769','73b542','34764a','ea6245'),
          ('ffbb75','bc5b32','763330','9e4594')][kind]
        species=('rabbit','bird','fox','turtle','squirrel')[kind]
        distance=(x*d if travel is None else travel)/z
        motion=pose(species,distance,run)
        if kind!=1:
            air=max(0,jump+motion.rise-motion.build.leg_extension)
            self.haze(x,y,104*z,14*z,'38252a',.65/(1+air/58))
        c.save()
        c.translate(x,y-jump*z)
        c.scale(d*z,z)
        c.set_line_join(cairo.LINE_JOIN_ROUND)
        gait=motion.arm
        c.save()
        c.translate(motion.sway,-motion.rise)
        c.rotate(motion.tilt)
        if kind==4:
            c.save()
            c.translate(-24,-50)
            c.rotate(.12*sin(t*4)+.15*gait)
            p(g(-201,198,light,mid,dark),[(0,0),(-103,7,-158,-86,-125,-166),(-95,-231,-14,-183,-48,-136),(-65,-106,-103,-136,-78,-156),(-111,-146,-94,-67,0,-42)])
            p('ffe1a5',[(-32,-34),(-122,-68,-137,-183,-72,-186),(-144,-200,-141,-53,-32,-34)])
            c.restore()
        if kind==2:
            c.save()
            c.translate(-39,-54)
            c.rotate(.12*sin(5*t)+.17*gait)
            p(g(-76,109,light,mid,dark),[(0,-8),(-65,-4,-96,-23,-155,-77),(-156,12,-72,54,0,19)])
            p('fff6d8',[(-155,-77),(-151,-38,-148,-27,-121,-3),(-122,-25),(-104,-14),(-111,-39)])
            c.restore()
        if kind==0:o(-58,-47,26,23,'ffefdf')
        if kind!=1:
            # Save the true wrist in stage coordinates before drawing the torso.
            far=arm_chain(motion,distance,run,reach,True,t)
            draw_arm(self,far,(light,mid,dark),True)
            hx,hy=c.user_to_device(*far[-1])
            self.grips[kind]=(hx/self.scale,hy/self.scale)
        c.restore()
        draw_body(self,motion,(light,mid,dark),kind,t,kind==1)
        if kind==3:
            o(-37,-77,66,65,g(-143,130,'b09043','67522c','323e26'))
            for n in range(6):
                ox,oy=-40+cos(n*pi/3)*39,-77+sin(n*pi/3)*39
                p('989134',[(ox+20*cos(j*pi/3),oy+20*sin(j*pi/3)) for j in range(6)])
            o(-40,-77,19,20,'bcb142')
        if kind==1:
            # Folded talons and tail feathers trail the belly during flight.
            for j in (-1,1):
                p('d47d25',[(j*12,-40),(j*13-6,-24),(j*13+5,-21)],1,5)
            for side in (-1,1):
                c.save()
                c.translate(-16,-88)
                c.rotate(side*.95*sin(13*t))
                for j in range(3):
                    o(-66,-j*18,87-j*8,19,g(-60,73,light,mid,dark),.12*j)
                    p("bff9fb",[(-140+j*10,-j*19),(-82,-j*16)],.52,2)
                c.restore()
        else:
            near=arm_chain(motion,distance,run,reach,False,t)
            draw_arm(self,near,(light,mid,dark),False)
        p(scarf,[(-41,-128),(-109,-138+8*sin(9*t)),(-85,-115),(-94,-104),(-39,-112)])
        o(6,-126,61,19,scarf)
        p("ffffff",[(-48,-121),(-25,-107,29,-108,57,-121)],.58,2)
        o(-40,-119,12,11,scarf)
        o(-43,-122,6,3,"ffffff",-.5,.3)
        c.translate(10,-187+2*sin(t*4))
        c.rotate(.042*sin(4*t+kind)-motion.tilt*.66)
        if kind==0:
            for j in [-1,1]:
                angle=j*.19-.16+.09*cos(t*4+j)-.21*gait
                o(j*37,-92,24,83,g(-170,143,light,mid),angle)
                o(j*37,-93,12,65,'f4a79a',angle)
        if kind in [2,4]:
            for j in [-1,1]:
                p(mid,[(j*71,-7),(j*70,-79,j*63,-101,j*60,-104),(j*11,-47)])
                p('853932',[(j*60,-34),(j*57,-84),(j*30,-48)])
        if kind==1:
            for j in range(3):o(-29+j*13,-62,11,35,mid,-.9+j*.2)
        # Cheek tufts, a curved jaw and a lit forehead.
        outline=[(-76,4),(-88,-40,-46,-71,-6,-69),(55,-72,83,-30,76,8),
                 (84,21),(77,20),(83,32),(65,35),(44,76,-22,78,-57,46),
                 (-81,38),(-74,32),(-88,24),(-76,19)]
        p(self.volume(0,-4,81,light,mid,dark),outline)
        p("572d29",outline+[outline[0]],.66,1.45)
        self.fur(0,-6,69,55,kind)
        if kind!=3:
            p(light,[(-30,-59),(-23,-75,-42,-82,-40,-84),(-21,-83,-11,-75,-7,-67),
                     (-8,-78,-13,-83,-17,-88),(8,-82,12,-76,15,-64)])
        p(g(6,62,"fff9e5","efc597" if kind!=3 else "bede75"),
          [(-57,15),(-31,36,-18,3,12,9),(47,9,48,27,74,12),(76,63,-32,93,-57,15)])
        if kind in (0,2,4):
            for j in (-1,1):
                for dy in (-6,1,9):
                    p("64352b",[(16+j*38,27+dy),(16+j*86,24+dy*1.85)],.59,.95)
        for j in (-1,1):
            ex=13+j*34
            blink=max(.07,min(1,abs((t+.4*kind)%2.64-2.21)*10))
            o(ex,-6,17,23*blink,'fffef6')
            o(ex+3,-5,12,18*blink,g(-21,33,'26192a','814524','d29149'))
            o(ex+5,-3,8,12*blink,'181c2c')
            if blink>.3:
                o(ex+7,-12,4,5,'ffffff')
                o(ex-1,1,1.8,2,'fffce9')
            else:
                p('3a2430',[(ex-16,-6),(ex-5,0,ex+6,0,ex+16,-6)],1,3)
            o(ex-4,23,12,6,'fc8e72',0,.58)
            p('55312d',[(ex-12,-34),(ex-5,-41,ex+4,-41,ex+10,-36)],.87,3)
        gap=min(1,float(vol[self.k])*8) if talk else 0
        if kind==1:
            p('f69124',[(0,18),(52,23+gap*9),(13,38+gap*10)])
            p('ffd649',[(0,18),(20,10),(52,23)])
        else:
            o(18,15,10,7,'d98279' if kind==0 else '4a292a')
            p('623138',[(3,30),(9,40,25,40,34,28)],1,3)
            if gap>.08:
                o(19,35,14,12*gap,'532536')
                o(19,35+6*gap,9,5*gap,'fa7b7c')
        c.restore()

    def scene(self,k):
        self.k=k
        self.grips={}
        i=k//72
        t=(k%72)/24
        q=t/3
        c=self.c
        c.save()
        c.identity_matrix()
        c.set_source_surface(backs[i].s,0,0)
        c.paint()
        c.restore()
        if i!=1:
            self.boughs(i)
        else:
            self.drifting_leaves(i,10)
        if i==3:
            # Animated highlights and local reflections from the same ravine as River Family.
            rng=random.Random(46)
            for x,y,h,w,d in [(922,140,147,117,-26),(804,306,154,44,-42),(891,306,154,96,-35),(966,306,154,25,-13)]:
                for _ in range(74):
                    a=rng.uniform(-.48,.48)
                    v=(rng.random()+t*.92)%1
                    self.path("ffffff",[(x+a*w+(d+a*w*.32)*r**1.4,y+h*r*r) for r in (v,min(1,v+.07))],.54,2)
            self.pool(460)
            for x in (30,1160,1277):
                self.stone(x,563,226,109)
                self.herb(x,478,131)
        if i not in (1,3):
            self.meadow(i,False)
        A,K=self.actor,self.kite
        if i==0:
            f=ease((t-.4)/2.6)
            A(0,320+150*f,596,1.27,1,ease(f*15),1-f,True,150*f)
            gx,gy=self.grips[0]
            K(743+655*f,201-159*f+22*sin(4*t),1.05,.28+.23*sin(5*t),(gx+686*f**2,gy-229*f))
        elif i==1:
            K(675+551*q,279+86*q+26*sin(5*t),.78,.42,(422+518*q,372+120*q))
            A(1,182+565*q,376+54*sin(5*t),1.05,1,0,0,True)
        elif i==2:
            A(0,73+560*q,548,.71,1,1,travel=560*q)
            A(2,348+687*q,594,1.19,1,1,0,True,687*q)
            for n in range(9):
                self.haze(194+687*q-23*n,580+13*sin(t*9+n),29,14,'fff4cb',.58)
        elif i==3:
            f=ease(t/1.26)
            self.stone(350,655,365,98,False)
            A(3,363,577,1.27,1,0,1,True)
            K(827+115*f,144+84*f+14*sin(4*t),.95,.17*sin(t*5),(683*(1-f)+f*self.grips[3][0],115*(1-f)+f*self.grips[3][1]))
            for n in range(3):
                self.path('bdfff2',[(185,655+n*7),(274,664+n*8,359,665+n*8,503+14*sin(t*3+n),655+n*7)],.55,1.8)
        elif i==4:
            f=ease(t/2)
            A(0,961,587,1.04,-1,0,1)
            A(4,218+564*f,591,1,1,ease(20*f)*ease(20*(1-f)),1,True,564*f)
            swap=ease((t-2)*3)
            grip=tuple(a+(b-a)*swap for a,b in zip(self.grips[4],self.grips[0]))
            K(467+405*f,135+15*sin(t*3),.72,.22*sin(4*t),grip)
        else:
            for j,(kind,x,z) in enumerate([(2,192,.83),(3,386,.79),(4,1034,.83),(0,592,.93)]):
                A(kind,x,593,z,1 if x<750 else -1,0,1,kind==0,jump=32*max(0,sin(5*t+j))**2)
            A(1,224+204*q,238+25*sin(4*t),.55)
            K(738+236*q,194-64*q+16*sin(4*t),.8,.2*sin(5*t),self.grips[0])
        if i!=1:
            self.drifting_leaves(i,6)
            if i!=3:
                self.meadow(i,True)
            else:
                self.meadow(i,True,bank=True)
        for n in range(28):
            a=n*15.103
            self.haze(640+611*sin(a+t*.105),320+285*sin(2*a+t*.27),5,5,'fff09a',.67*sin(a+t*3)**2)
        for edge in (0,1280):
            self.haze(edge,713,317,293,'082a37',.51)
        # Ease the camera toward the catch and exchange. Follow the runners.
        z=[1+.065*q,1.07,1.09,1+.12*ease(q),1+.19*ease(q),1.082-.08*q][i]
        cx=[350,1280*q,1280*q,477,848,612][i]
        cy=[335,312,462,374,173,320][i]
        out=cairo.ImageSurface(cairo.FORMAT_ARGB32,1920,1080)
        lens=cairo.Context(out)
        lens.translate((1-z)*cx*self.scale,(1-z)*cy*self.scale)
        lens.scale(z,z)
        lens.set_source_surface(self.s,0,0)
        lens.paint()
        self.s=out
        self.s.flush()
        return bytes(out.get_data())

def render(k):
    return Stage(k/24,scale=1.5).scene(k)

if __name__=='__main__':
    vol=audio()
    backs=[Stage(0,seed=57+i,scale=1.5) for i in range(6)]
    def paint(i):
        b=backs[i]
        b.landscape(i)
        return bytes(b.s.get_data())
    with mp.get_context('fork').Pool(4) as pool:
        for b,buf in zip(backs,pool.imap(paint,range(6))):
            b.s.get_data()[:]=buf
            b.s.mark_dirty()
    import sys
    if '--test' in sys.argv:
        for i in range(6):
            s=Stage(0,scale=1.5)
            s.scene(i*72+38)
            s.s.write_to_png(f'shot{i}.png')
    else:
        style='FontName=Noto Sans Sinhala,FontSize=19,Bold=1,Outline=2,Shadow=1,MarginV=12'
        cmd='ffmpeg -loglevel error -y -f rawvideo -pix_fmt bgra -s 1920x1080 -r 24 -i - -i kite.wav -vf'.split()+["subtitles=kite.srt:force_style='"+style+"'"]+'-c:v libx264 -threads 4 -preset veryfast -crf 16 -pix_fmt yuv420p -c:a aac -b:a 160k -movflags +faststart Kite-Friends-Breeze.mp4'.split()
        with mp.get_context('fork').Pool(4) as pool,sp.Popen(cmd,stdin=sp.PIPE) as enc:
            for frame in pool.imap(render,range(432)):
                enc.stdin.write(frame)
        if enc.returncode: raise SystemExit(enc.returncode)

