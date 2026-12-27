from kite_friends import Stage,ease
from palace_rig import arm_pose,draw_arm,profile_arm,court_leg,breeches,approach
from math import sin,cos,pi
import numpy as np
import multiprocessing as mp
import subprocess as sp
import random, wave, sys, os, unicodedata
from voice_studio_v4 import role_voice
from pathlib import Path
FPS=24
SECONDS=18
INTRO=3
DIALOGUE=[
(.75,3.06,0,'kal16',1.09,'Your Majesty, what is that?', 'දේවයන් වහන්ස, මේ මොනවාද?'),
(3.3,5.65,1,'rms',.92,'Just sand. Nothing but sand.', 'වැලි, අන්දරේ. නිකම්ම වැලි.'),
(8.18,10.25,1,'rms',.98,'Stop! That is my sugar!', 'නවත්තනු! ඔය මගේ සීනි!'),
(10.65,14.48,0,'kal16',1.09,'Your Majesty, where can I buy this delicious sand?', 'දේවයන් වහන්ස, මේ තරම් රස වැලි ගන්න තියෙන්නේ කොහේද?')]
def score():
    sr=24000
    t=np.arange(SECONDS*sr)/sr
    track=np.zeros_like(t)
    lips=np.zeros((2,SECONDS*FPS))
    subs=[]
    global caption_cues
    caption_cues=[]
    def timestamp(x):
        return '00:00:%02d,%03d'%divmod(round(x*1000),1000)
    for j,(a,b,who,voice,speed,line,sub) in enumerate(DIALOGUE):
        a+=INTRO
        b+=INTRO
        sub=unicodedata.normalize('NFC',sub)
        wav=Path(f'sinhala-line-{j}.wav')
        role_voice(sub,'king' if who else 'andare',wav, 'angry' if j==2 else 'talk')
        cmd=['ffmpeg','-v','error','-i',str(wav),'-ar','24000','-ac','1','-f','s16le','-']
        v=np.frombuffer(sp.check_output(cmd),'<i2').astype(float)
        v*=.74/max(abs(v))
        if len(v)>(b-a)*sr:
            factor=len(v)/((b-a)*sr)
            filters=[]
            while factor>2:filters.append('atempo=2');factor/=2
            filters.append(f'atempo={factor:.6f}')
            v=np.frombuffer(sp.check_output(['ffmpeg','-v','error','-i',str(wav),'-af',','.join(filters),'-ar','24000','-ac','1','-f','s16le','-']),'<i2').astype(float)
            v=v[:int((b-a)*sr)]
            v*=.74/max(abs(v))
        a0=round(a*sr)
        track[a0:a0+len(v)]+=v
        for k in range(int(a*FPS),int(b*FPS)+1):
            lips[who,k]=min(1,np.mean(abs(track[k*1000:(k+1)*1000]))*11)
        captions=[(a,b,sub)]
        if j==3:
            split=a+.47*len(v)/sr
            captions=[(a,split,'දේවයන් වහන්ස, මේ තරම් රස වැලි'),(split,b,'ගන්න තියෙන්නේ කොහේද?')]
        for start,end,caption in captions:
            caption_cues.append((start,end,caption))
            subs.append(f'{len(subs)+1}\n{timestamp(start)} --> {timestamp(end)}\n{caption}\n')
    Path('andare.srt').write_text('\n'.join(subs),encoding='utf8')
    for j,n in enumerate([62,69,74,69,66,69,62,57,62,69,67,64,62,69,74,78,81,78,81,86,50,0,0,0,57,64,69,73,69,64,62,66,69,74,78,74,62,74]):
        if not n:continue
        u=np.maximum(0,t-INTRO-.394*j)
        a=2*pi*440*2**((n-69)/12)*u
        track+=.067*(1-np.exp(-140*u))*np.exp(-5*u)*(np.sin(a)+.35*np.sin(2.01*a)+.2*np.sin(3*a))
    for start,base in [(.62,116),(1.14,118),(1.66,128),(2.18,114),(6.28,1150),(7.2,870),(7.67,1120),(8.02,285),(14.23,242),(14.46,192)]:
        u=np.maximum(0,t-start-(INTRO if start>3 else 0))
        track+=.104*np.sin(2*pi*base*(.56*u+.022*(1-np.exp(-20*u))))*np.exp(-14*u)
    for start in (.1,4.92,5.18,9.94,14.02):
        u=np.clip(t-start,0,.22)
        track+=.03*np.sin(pi*u/.22)**2*np.sin(2*pi*(1650*u+1800*u*u))
    with wave.open('andare.wav','wb') as w:
        w.setparams((1,2,sr,0,'NONE','NONE'))
        w.writeframes((track*np.clip((SECONDS-t)*3,0,1)*32000).clip(-32767,32767).astype('<i2').tobytes())
    return lips
gold='ffc957'
ink='311c24'
def pulse(t,a,b,c,d):
    return ease((t-a)/(b-a))-ease((t-c)/(d-c))
class Court(Stage):
    def rect(self,x,y,w,h,col):
        self.c.rectangle(x,y,w,h)
        self.ink(col)
        self.c.fill()
    def palace(self):
        p,o,g,r=self.path,self.oval,self.grad,self.rect
        self.landscape(4)
        self.haze(619,228,680,408,'ffedbb',.55)
        r(0,484,1280,236,g(484,236,'b97950','f3c087','c88359'))
        for x in range(-600,2100,165):
            p('79412e',[(x,484),(x+(x-640)*.8,720)],.35,2)
        for y in (508,545,601,690):r(0,y,1280,2,'bb754d')
        for x in range(0,1280,55):
            p('8b4428',[(x,405),(x-22,426,x+16,432,x+5,450),(x-3,465,x+16,468,x+15,482),(x-15,482),(x-16,468,x+3,465,x-5,450),(x-16,432,x+22,426,x,405)])
        for y in (395,473):r(0,y,1280,20,g(y,20,'da904c','873e22','572b23'))
        for x in [97,1183]:
            r(x-48,0,96,541,'64291d')
            for j in range(12):
                r(x-47+j*8,0,8,540,['8d3725','aa492a','cb6836','dd8745','b05a30','9b4024','8b3224','79241a','74231c','66231c','60201a','491b18'][j])
            for y,w in [(102,87),(133,70),(158,59),(410,56),(439,64),(475,79),(516,95)]:
                r(x-w,y,w*2,31,g(y,31,'723020','ffcf65','b76b32','69301b'))
            for y in range(199,412,44):
                for dx in (-26,0,26):
                    p('ffba56',[(x+dx,y-18),(x+dx+12,y),(x+dx,y+18),(x+dx-12,y)],.66)
                    o(x+dx,y,5,9,'963820')
        for x in range(0,1280,320):
            p(g(0,114,'600f28','b7253b','6b162c'),[(x,0),(x+320,0),(x+320,28),(x+260,121,x+69,121,x,28)])
            p(gold,[(x,28),(x+69,121,x+260,121,x+320,28)],1,5)
            for j in range(1,11):
                q=j/11
                o(x+320*q,36+280*q*(1-q),3.7,6,gold)
        for x in (206,1074):
            p('5b3320',[(x,0),(x,161)],1,3)
            for j in range(13):o(x,13*j,4,6,gold)
            o(x,175,43,13,'94411d')
            o(x,170,43,8,gold)
            for j in (-1,0,1):
                o(x+24*j,158,5,13,'fffb91',.12)
                self.haze(x+24*j,157,56,54,'ffdf5a',.65)

        for x in (248,1020):self.haze(x,565,205,47,'69331b',.42)
    def sugar(self):
        p,o,g,r=self.path,self.oval,self.grad,self.rect
        self.haze(643,584,201,28,'502017',.57)
        for x in (563,717):
            p('732e1c',[(x-22,447),(x+23,447),(x+4,506,x+12,549,x+24,580),(x-23,580),(x-9,542,x-9,488,x-22,447)])
            for y in (478,558,573):r(x-20,y,40,6,gold)
        r(518,435,246,37,g(435,37,'cd7337','84341d','56221d'))
        for x in range(532,764,27):p(gold,[(x,443),(x+11,453),(x,464),(x-11,453)])
        o(640,434,137,18,'5e2618')
        o(640,428,138,16,gold)
        o(640,425,130,12,'b45a24')
        p(g(372,64,'ffffff','fffcee','ded9cb'),[(525,424),(561,414,598,374,638,376),(686,377,711,409,753,424),(723,438,557,438,525,424)])
        taken=ease((self.t-6.27)/.2)
        if taken:
            hollow=g(396,13,'d7c5ac','ede2ca','fffcee')
            p(hollow,[(591,401),(596,397,604,398,610,395),(619,397,620,400,623,402),(613,409,601,409,591,401)],taken)
            p('ffffff',[(590,402),(598,410,616,412,624,402)],taken,2.2)
        rng=random.Random(50)
        for _ in range(370):
            x=rng.uniform(-97,97)
            y=rng.uniform(378+abs(x)*.43,429)
            col=rng.choice(('ffffff','f4e5c5','d9c4b1'))
            if ((x+33)/16)**2+((y-402)/6)**2>taken**2:
                o(640+x,y,1.8,1.3,col,0,.7)
    def face(self,royal,talk,shock,taste,side=0):
        p,o,g=self.path,self.oval,self.grad
        hair='261c26'
        skin=self.volume(6,0,89,'ffce8c','d9824b','94401f')
        o(-9,-13,86,88,hair)
        if not royal:
            o(-78,-44,26,29,hair)
            o(-82,-53,15,11,'46313a')
        self.c.save()
        self.c.translate(43*side,0)
        o(-65,13,23,29,'a74528')
        o(-67,12,15,21,'e0814d')
        o(-67,18,8,12,'a84831')
        self.c.restore()
        p(skin,[(-67+43*side,-37),(-42+45*side,-93,43,-85,66,-51),(88,-25,66+8*side,2,76,20),(96,69,46+18*side,91,3+21*side,80),(-39+31*side,74,-55+36*side,38,-62+42*side,12),(-68+45*side,-12)])
        if royal:
            p(hair,[(-53,25),(-25,48,-8,63,34,57),(62,54,76,39,76,31),(83,80,40,108,10,101),(-28,96,-49,73,-53,25)])
            o(27,51,35,19,'dd8550')
        p(hair,[(-72,-10),(-80,-86,-12,-97,42,-77),(70,-71,70,-53,76,-37),(57,-40,39,-52,28,-62),(-8+32*side,-38,-20+39*side,-43,-39+44*side,-35),(-41+44*side,-9,-58+47*side,0,-57+47*side,16)])
        if royal:
            p('8a1d32',[(-80,-66),(-67,-116),(-30,-107),(3,-143),(38,-109),(69,-119),(82,-61)])
            for j in range(-2,3):
                x=j*33
                y=-133+abs(j)*13
                p(gold,[(x-19,-71),(x,y),(x+20,-71)])
                o(x,y,8,10,'ffda6c')
                o(x,-89,7,10,'ae2335')
            o(1,-66,86,17,g(-83,36,'fff295','f5a928','ae5b18'))
            o(8,-67,16,19,'fff29d')
            o(8,-67,10,15,'088e82')
        else:
            p(g(-100,55,'fff9d9','efe6c2','c08c54'),[(-86,-54),(-78,-111,37,-118,77,-62),(76,-44),(4,-71,-37,-29,-86,-39)])
            for j in range(3):
                p('bf844c',[(-76,-56-j*9),(-35,-47-j*9,13,-89-j*9,65,-61-j*7)],.68,2)
            p('b42628',[(-84,-49),(-50,-35,16,-76,76,-50)],1,8)
            o(-77,-45,15,13,'e7d0a5')
        if side:
            # The near ear sits over the hairline, not behind the cheek.
            x=-65+43*side
            o(x,13,22,28,'a74528')
            o(x-1,12,15,21,'e0814d')
            o(x-2,18,8,12,'a84831')
        blink=max(.06,min(1,abs((self.t+royal*1.3)%3.2-2.6)*10))*(1-.9*taste)
        gaze=pulse(self.t,5.1,5.88,6.48,7.05) if not royal else pulse(self.t,5.9,6.8,7.65,8.32)
        for eye in (0,1):
            x=49+23*side if eye else -10+53*side
            width=max(0,1-1.26*side) if eye else 1-.16*side
            if width<.03:continue
            self.c.save()
            self.c.translate(x,0)
            self.c.scale(width,1)
            x=0
            h=(19-3*royal+6*shock)*blink
            if blink<=.35:
                p(ink,[(x-16,0),(x-7,-8,x+7,-8,x+16,0)],1,3.3)
                b=-26-10*shock+royal*3
                p(ink,[(x-17,b+2),(x-10,b-8,x+6,b-6,x+16,b+2+4*royal)],1,5+3*royal)
                self.c.restore()
                continue
            o(x,0,18-royal,h,'fff9dd')
            look=5+gaze*2
            dy=(1+7*gaze)*blink
            self.c.save()
            self.c.scale(18-royal,h)
            self.c.arc(0,0,1,0,2*pi)
            self.c.clip()
            self.c.scale(1/(18-royal),1/h)
            o(x+look,dy,10,h*.79,'663217')
            o(x+look,dy,7,h*.6,'251827')
            o(x+look+3,dy-6*blink,3,4*blink,'ffffff')
            self.c.restore()
            b=-26-10*shock+royal*3
            p(ink,[(x-17,b+2),(x-10,b-8,x+6,b-6,x+16,b+2+4*royal)],1,5+3*royal)
            self.c.restore()
        o(-26+46*side,27,16,7,'c45232',0,.38)
        self.c.save()
        self.c.translate(44*side,0)
        self.c.scale(1-.11*side,1)
        o(30,21,16,11,'bd592d')
        o(31,18,14,10,'ed9557')
        gap=max(talk,shock*.46,taste*.42)
        if gap>.08:
            o(31,54,18-6*shock,3+12*gap,'521e23')
            o(30,55+6*gap,10,4*gap,'ee7871')
        else:p(ink,[(10,49),(20,60,46-17*side,58,53-21*side,47)],1,3)
        for sign in (-1,1):
            self.c.save()
            self.c.translate(30,0)
            self.c.scale(1-.76*side if sign>0 else 1,1)
            x=0
            p(hair,[(x,34),(x+sign*9,18,x+sign*30,42,x+sign*43,25),(x+sign*39,47,x+sign*18,48,x,40)])
            self.c.restore()
        self.c.restore()
        if royal:
            for n in range(6):
                p('a08069',[(-30+n*11,64+4*sin(n*.68)),(-23+n*11,76+n%3)],.54,1.4)
        o(-66+43*side,38,8,11,gold)
        o(-66+43*side,37,4,7,'ae502d')
    def court_wrap(self,royal,side,feet,offset,bob):
        """Tie the pleats to the belt, drape the border over both sandals."""
        p,g=self.path,self.grad
        waist=6*side
        half=65-18*side
        # Let the upper wrap follow the pelvis, the middle follow the knees
        # and the lower trim ride up over the swinging ankle.
        def span(v):
            def sample(leg):
                a=leg.hip[0]-offset
                b=leg.knee[0]-offset
                d=leg.ankle[0]-offset
                return a*(1-v)**2+2*b*v*(1-v)+d*v*v
            lo,hi=sorted(sample(leg) for leg in feet)
            radius=35+2*side
            knee=max(leg.knee[0] for leg in feet)-offset
            hi+=max(0,knee-hi)*sin(pi*v**1.55)**2
            blend=ease(v/.60)
            return ((waist-half)*(1-blend)+(lo-radius)*blend,
                    (waist+half)*(1-blend)+(hi+radius)*blend)
        shade,light,band=('41122f','ffaf82','f2ac38') if royal else ('93401e','fffbd7','006e70')
        from functools import lru_cache
        span=lru_cache(maxsize=None)(span)
        motion=max(leg.lift for leg in feet)/23
        def fold(u,v):
            l,r=span(v)
            x=l+(r-l)*u
            lift=max(leg.lift*max(0,1-((x+offset-leg.ankle[0])/76)**2)**2 for leg in feet)
            hem=(-42 if royal else -51)-bob+4*sin(pi*u)-lift
            flutter=motion*v*v*sin(2*pi*u-7*self.t)
            return x+3*flutter,-163+(hem+163)*v+2*flutter
        def row(v):
            return [fold(n/36,v) for n in range(37)]
        def pleat(u,w):
            return [fold(u,i/16) for i in range(17)]+[fold(u+w*i/16,i/16) for i in range(16,-1,-1)]
        cloth=g(-163,148,*(['9d3054','741e44','451538'] if royal else ['e0a054','fff0be','edbc72','bf713b']))
        p(cloth,row(0)+[fold(1,i/24) for i in range(1,24)]+row(1)[::-1]+
          [fold(0,i/24) for i in range(23,0,-1)])
        for u in (.085,.21,.34,.485,.63,.77,.89):
            p(shade,pleat(u,-.054),.24)
            p(light,pleat(u,.045),.33)
            p(shade,[fold(u,i/16) for i in range(17)],.43,1.35)
        # Overlapping panel, with a double woven border following the hem.
        seam=[fold(.57+.19*(i/20)**.65,i/20) for i in range(21)]
        p(shade,seam,.38,4)
        p(light,seam,.9,1.7)
        for v,w,color in ((.85,.015,band),(.887,.065,band),(.908,.013,'ffdc82'),(.982,.018,shade)):
            p(color,row(v)+row(v+w)[::-1])
    def actor(self,royal,k):
        c,p,o,g,r=self.c,self.path,self.oval,self.grad,self.rect
        t=self.t
        travel,weight=approach(t+INTRO)
        if royal: travel,weight=0,0
        side=0 if royal else 1-ease((t+.64)/.58)
        phase=travel/160
        x=955 if royal else 117+travel
        z=1.1 if royal else 1
        shock=pulse(t,7.09,7.53,10.16,10.95) if royal else 0
        scoop=pulse(t,5.38,6.35,7.24,8.25) if not royal else 0
        taste=pulse(t,6.68,7.06,7.62,8.12) if not royal else 0
        ask=pulse(t,1.08,1.64,2.54,3.1)+pulse(t,10.62,11.34,13.99,14.75)
        gesture=min(1,pulse(t,3.18,3.64,4.79,5.34)+shock) if royal else ask
        self.haze(x,601,141,24,'4a2120',.78)
        c.save()
        c.translate(x,598)
        c.scale(-z if royal else z,z)
        c.set_line_join(1)
        suit='ac1639' if royal else '008989'
        deep='5d142d' if royal else '084b54'
        rise=weight*(2-4*cos(4*pi*phase))
        recoil=pulse(t,7.24,7.55,7.6,8.06) if royal else 0
        offset=-23*shock-13*recoil+11*scoop+weight*7*sin(2*pi*phase)
        bob=-8*shock-9*recoil+4*scoop+1.2*sin(t*3.8)-rise
        feet=[]
        if royal:
            cape=[(-47,-268),(-117,-252,-79,-105,-136,-44),(-77,-21,-17,-42,28,-45),(47,-258)]
            p(g(-267,240,'7e112d','ae163a','550d25'),cape)
            p(gold,[(-128,-53),(-111,-47,-94,-43,-61,-44)],1,4)
        for j in (1,-1):
            near=j<0
            leg=court_leg(travel,near,side,offset,bob,royal)
            feet.append(leg)
            fx,fy=leg.ankle
            self.haze(fx+7,fy+18+leg.lift,43,7,'4b2919',.66/(1+leg.lift*.18))
            breeches(self,leg,royal,near)
            c.save()
            c.translate(fx,fy)
            c.rotate(leg.pitch)
            if not near:
                # Pivot around the planted heel into a three-quarter stance.
                c.scale(.69+.31*side,1)
                c.translate(-9*(1-side),0)
            p('3b2022',[(-19,7),(-1,3,33,2,45,8),(49,19,16,18,-18,15)])
            p(g(-9,20,'ee9b58','a94f26'),[(-14,-8),(0,-4,30,-2,41,4),(47,13,7,12,-17,8)])
            p('643024',[(-5,-6),(4,-8,17,1,17,10)],1,9)
            p('ffd078',[(-5,-6),(4,-8,17,1,17,10)],1,4)
            c.restore()
        c.translate(offset,bob)
        if side>.47:
            draw_arm(self,profile_arm(False,phase,weight,side,t),False)
        self.court_wrap(royal,side,feet,offset,bob)
        c.save()
        c.translate(6*side,0)
        lean=-.075*shock-.04*recoil+.035*scoop
        c.rotate(lean)
        c.scale(1-.26*side,1)
        p(g(-284,132,'f44146' if royal else '32c8b3',suit,deep),[(-65,-258),(-38,-290,34,-283,64,-257),(72,-231,93,-192,67,-153),(-59,-147),(-80,-176,-66,-220,-65,-258)])
        p(g(-293,41,'8a3620','dd793e'),[(-27,-295),(29,-295),(30,-268),(10,-247,-6,-247,-27,-268)])
        p(gold,[(-34,-268),(0,-239,24,-258,36,-270)],1,4)
        c.save()
        c.translate(33*side,0)
        c.scale(1-.51*side,1)
        for j in range(3):p(gold if royal else 'ffecb6',[(-45,-270),(-34,-207+j*11,36,-201+j*11,52,-263)],1,4)
        o(5,-208,11,15,gold)
        o(5,-208,6,10,'a51736')
        c.restore()
        r(-69,-168,142,25,g(-168,25,'ffdf75','d87e22','ffbc42') if royal else 'cc2e30')
        c.translate(35*side,0)
        p(gold if royal else 'd63031',[(-49,-158),(-63,-118,-58,-93,-34,-72),(-6,-89),(-33,-113,-25,-127,-26,-159)])
        c.restore()
        h=12*side+12*scoop+9*taste+345*sin(lean)
        hy=-345+11*scoop+5*taste+2*sin(3*t)+3*gesture
        c.save()
        c.translate(h,hy)
        tilt=.035*sin(t*3)+.07*scoop-.10*shock-.08*recoil
        c.rotate(tilt)
        c.scale(.89 if royal else .83,.89 if royal else .85)
        self.face(royal,float(lips[royal,k]),shock,taste,side)
        c.restore()
        if side:
            if side<=.47:
                draw_arm(self,profile_arm(False,phase,weight,side,t),False)
            draw_arm(self,profile_arm(True,phase,weight,side,t),False)
            c.restore()
            return
        pick=ease((t-5.37)/.95)
        eat=ease((t-6.35)/.78)
        release=ease((t-7.49)/.82)
        mouth=(h+25.73*cos(tilt)-45.9*sin(tilt),hy+25.73*sin(tilt)+45.9*cos(tilt))
        for j in (-1,1):
            arm=arm_pose(j,royal,t,0,gesture,shock,pick,eat,release,mouth)
            from palace_rig import Arm
            sx,sy=arm.shoulder
            ax=sx*cos(lean)-sy*sin(lean)
            ay=sx*sin(lean)+sy*cos(lean)
            # Keep the hand target stable during the reach; blend shoulder motion into elbow.
            dx,dy=ax-sx,ay-sy
            blend=1-pick*(1-release) if not royal and j>0 else 1
            arm=Arm((ax,ay),(arm.elbow[0]+dx*.5,arm.elbow[1]+dy*.5),(arm.wrist[0]+dx*blend,arm.wrist[1]+dy*blend),arm.hand_angle)
            food=pulse(t,6.25,6.38,7.06,7.14) if not royal and j>0 else 0
            draw_arm(self,arm,royal,gesture if j==1 else 0,food,pick*(1-release) if not royal and j==1 else 0)
            if food and t<6.68:
                for n in range(8):
                    a=(t*2.3+n*.136)%1
                    o(arm.wrist[0]+13+n,arm.wrist[1]+88*a*a,1.6,1.6,'ffffef',0,(1-a)*food)
        c.restore()

def frame(k):
    t=k/FPS-INTRO
    s=Court(t)
    c=s.c
    c.save()
    c.identity_matrix()
    c.set_source_surface(bg.s,0,0)
    c.paint()
    c.restore()
    s.drifting_leaves(8,4)
    for x in (25,1250):
        s.herb(x,572,162)
    for x in (206,1074):
        for j in (-1,0,1):
            y=145+3*sin(t*9+j+x)
            a=x+24*j
            s.path('fffdb5',[(a,165),(a-9,165,a-4,152,a+3*sin(t*6+j),y),(a+5,154,a+8,165,a,165)],.88)
    s.sugar()
    s.actor(1,k)
    s.actor(0,k)
    for x in (206,1074):s.haze(x,154,72,74,'fff583',.22+.09*sin(t*10+x))
    s.meadow(9,True,bank=True)
    if t<0:
        zoom=1+.14*(1-ease((t+.88)/.88))
        px,py=approach(t+INTRO)[0]*.9,350
    elif t<3.2: zoom,px,py=1+.065*ease(t/3),550,344
    elif t<5.5: zoom,px,py=1.79,1240,60
    elif t<7.95: zoom,px,py=2.07+.14*ease((t-5.5)/2.45),293,222
    elif t<10.48: zoom,px,py=1.8,1240,55
    elif t<13.85: zoom,px,py=2.05,251,246
    else: zoom,px,py=1.05,682,320
    import cairo
    out=cairo.ImageSurface(cairo.FORMAT_ARGB32,1920,1080)
    lens=cairo.Context(out)
    lens.translate((1-zoom)*px*1.5,(1-zoom)*py*1.5)
    lens.scale(zoom,zoom)
    lens.set_source_surface(s.s,0,0)
    lens.paint()
    # Shape complete Sinhala strings with the original verified RAQM font.
    from PIL import Image, ImageDraw, ImageFont, features
    assert features.check_feature('raqm')
    for start,end,caption in caption_cues:
        if start<=k/FPS<end:
            font=ImageFont.truetype(os.environ['CARTOON_SINHALA_FONT'],44,layout_engine=ImageFont.Layout.RAQM)
            overlay=Image.new('RGBA',(1920,1080))
            draw=ImageDraw.Draw(overlay)
            draw.text((960,1015),caption,font=font,anchor='ms',language='si',fill='white',stroke_width=1,stroke_fill='black')
            raw=bytearray(overlay.tobytes('raw','BGRA'))
            arr=np.frombuffer(raw,dtype=np.uint8).reshape(-1,4)
            arr[:,:3]=(arr[:,:3].astype(np.uint16)*arr[:,3:4]//255).astype(np.uint8)
            layer=cairo.ImageSurface.create_for_data(raw,cairo.FORMAT_ARGB32,1920,1080)
            painter=cairo.Context(out);painter.set_source_surface(layer);painter.paint()
            break
    return bytes(out.get_data())
if __name__=='__main__':
    lips=score()
    bg=Court(0,seed=67)
    bg.palace()
    style='FontName=Noto Sans Sinhala,FontSize=12,Bold=0,Outline=2,Shadow=1,MarginV=12,MarginL=35,MarginR=35'
    cmd='ffmpeg -loglevel error -y -f rawvideo -pix_fmt bgra -s 1920x1080 -r 24 -i - -i andare.wav '.split()+'-c:v libx264 -threads 4 -preset veryfast -crf 16 -pix_fmt yuv420p -c:a aac -b:a 160k -movflags +faststart Andare-Side-Walk.mp4'.split()
    with mp.get_context('fork').Pool(4) as pool,sp.Popen(cmd,stdin=sp.PIPE) as enc:
        for data in pool.imap(frame,range(SECONDS*FPS)):enc.stdin.write(data)
        enc.stdin.close()
        if enc.wait():raise SystemExit(enc.returncode)
