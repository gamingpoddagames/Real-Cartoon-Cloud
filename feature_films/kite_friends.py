"""Linux: python3 kite_friends.py beside river_scene.py.
Requires python3-cairo, python3-numpy, ffmpeg with flite/libass, Noto Sans Sinhala."""
from river_scene import Ravine, np, pi, sin, cos, cairo, random
import subprocess as sp
import wave, multiprocessing as mp
from pathlib import Path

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
        o,p,g=self.oval,self.path,self.grad
        u=self.u
        sky=['69c6df','409eda','8cdbdd','74c9df','ffad78','ea8271'][i]
        self.ink(g(0,530,sky,'fff1bd'))
        self.c.paint()
        sx=[967,310,716,562,411,945][i]
        self.haze(sx,180,322,310,'fff8b6',.75)
        o(sx,180,64,64,'fff6c2')
        for _ in range(9):
            x,y=u(0,1280),u(35,300)
            for _ in range(8):
                o(x+u(-100,100),y+u(-16,16),u(32,88),u(9,28),'fff9dd',0,.3)
        for j,color in enumerate(['95c9bd','58a89b','397e77']):
            y=330+j*61
            pts=[(x,y+45*sin(x/127+i+j*3)+19*sin(x/65+i)) for x in range(-10,1310,10)]
            p(color,pts+[(1300,730),(-10,730)])
            for x,b in pts[::2]:
                self.leaves(x,b,31,18,(color,color),36)
        if i==1:
            p(g(426,320,'b2eddb','469ba4'),[(610,427),(250,512,985,529,119,720),(848,720),(1229,550,384,510,699,426)])
            return
        green=('114844','266842','539436','9ab840','dde660')
        for x in range(-40,1350,45):
            self.leaves(x,u(425,481),85,59,green,240)
        for x in [[96,1233],[],[130,418,1170],[1142],[179,1082],[20,1272]][i]:
            self.tree(x,506,u(495,650),u(52,94),u(-130,130),'523e34',green)
        for x in range(0,1321,41):
            if abs(x-640)>420 or i==2:
                self.leaves(x,u(-30,55),112,68,green,270)
        p(g(470,250,'bfdb54','649b38','276540'),[(0,464),(274,409,878,544,1280,459),(1280,720),(0,720)])
        if i==3:
            p(g(482,238,'87d8cf','328d9a','215e76'),[(0,482),(1280,482),(1280,720),(0,720)])
            for j in range(300):
                x,y=u(0,1280),u(489,720)
                p('e1fff0',[(x,y),(x+u(4,65),y)],.44,1.7)
            for x in [42,194,1076,1232]:
                self.stone(x,587,201,u(70,138))
        else:
            p(g(511,127,'ffe6a3','cd9154'),[(0,550),(450,469,795,567,1280,519),(1280,620),(610,684,544,552,0,622)])
            for _ in range(1300):
                x,y=u(0,1280),u(478,720)
                if 520<y<620:continue
                p('dced73',[(x,y),(x+u(-8,8),y-u(3,17))],.53,1.7)
                if self.r.random()<.12:
                    for n in range(5):
                        o(x+4*cos(n*1.26),y+4*sin(n*1.26),3,3,'fff7db')
                    o(x,y,2,2,'ffac23')
        for x in (-12,73,1217,1290):
            self.herb(x,752,u(145,267))

    def kite(self,x,y,size,angle,end):
        c=self.c
        p=self.path
        a,b=end
        p('503836',[(a,b),(a+min(90,(x-a)*.5),b+15,x-min(98,(x-a)*.5),y+130,x,y)],.68,2.8)
        p('fff2ba',[(a,b-1),(a+90,b+14,x-98,y+129,x,y-1)],1,1.3)
        c.save()
        c.translate(x,y)
        c.rotate(angle)
        c.scale(size,size)
        pts=[(0,-89),(83,-12),(0,105),(-83,-12)]
        for j,col in enumerate(['ff3e50','ffac25','dd253d','ffda45']):
            p(col,[(0,-12),pts[j],pts[(j+1)%4]])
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

    def actor(self,kind,x,y,z=1,d=1,run=0,reach=0,talk=False):
        c=self.c
        o,p,g=self.oval,self.path,self.grad
        t=self.t
        light,mid,dark,scarf=[
          ('fffdf1','f4d9b6','c09679','0e9897'),
          ('8aeffa','218edd','254a96','ffbd24'),
          ('ffbd61','ea6526','9f3821','1c597c'),
          ('d3e769','73b542','34764a','ea6245'),
          ('ffbb75','bc5b32','763330','9e4594')][kind]
        if kind!=1:self.haze(x,y,117*z,17*z,'40322a',.58)
        c.save()
        c.translate(x,y)
        c.scale(d*z,z)
        gait=sin(13*t)
        if kind==4:
            c.save()
            c.translate(-24,-50)
            c.rotate(.14*sin(t*4))
            p(g(-201,198,light,mid,dark),[(0,0),(-103,7,-158,-86,-125,-166),(-95,-231,-14,-183,-48,-136),(-65,-106,-103,-136,-78,-156),(-111,-146,-94,-67,0,-42)])
            p('ffe1a5',[(-32,-34),(-122,-68,-137,-183,-72,-186),(-144,-200,-141,-53,-32,-34)])
            c.restore()
        if kind==2:
            c.save()
            c.translate(-39,-54)
            c.rotate(.24*sin(7*t))
            p(g(-76,109,light,mid,dark),[(0,-8),(-65,-4,-96,-23,-155,-77),(-156,12,-72,54,0,19)])
            p('fff6d8',[(-155,-77),(-151,-38,-148,-27,-121,-3),(-122,-25),(-104,-14),(-111,-39)])
            c.restore()
        if kind==0:o(-58,-47,26,23,'ffefdf')
        if kind!=1:
            for sign in (-1,1):
                dx=sign*(32+run*gait*26)
                dy=-12-23*run*max(0,sign*cos(13*t))
                p(dark,[(sign*25,-60),(dx,dy)],1,26)
                o(dx+6,dy,24,13,mid if sign<0 else light)
        c.translate(0,-run*9*abs(gait)+2*sin(4*t+kind))
        o(0,-76,62,71,g(-144,146,light,mid,dark))
        o(13,-67,42,51,g(-116,106,'fff9db','efbf83'))
        if kind==3:
            o(-37,-77,66,65,g(-143,130,'b09043','67522c','323e26'))
            for n in range(6):
                ox,oy=-40+cos(n*pi/3)*39,-77+sin(n*pi/3)*39
                p('989134',[(ox+20*cos(j*pi/3),oy+20*sin(j*pi/3)) for j in range(6)])
            o(-40,-77,19,20,'bcb142')
        if kind==1:
            for side in (-1,1):
                c.save()
                c.translate(-16,-88)
                c.rotate(side*.87*sin(15*t))
                for j in range(3):
                    o(-66,-j*18,87-j*8,19,g(-60,73,light,mid,dark),.12*j)
                c.restore()
        else:
            for sign in (-1,1):
                hand=78 if sign==1 else -51
                yy=-118 if sign==1 else -44
                if sign==1:
                    hand-=24*run*gait
                    yy+=45*(1-reach)+12*run*gait
                p(mid,[(sign*39,-102),(sign*58,-86,hand,yy+12,hand,yy)],1,27)
                o(hand,yy,16,16,light)
        p(scarf,[(-41,-128),(-109,-138+8*sin(9*t)),(-85,-115),(-94,-104),(-39,-112)])
        o(6,-126,60,18,scarf)
        c.translate(10,-187+3*sin(t*4))
        c.rotate(.052*sin(4*t+kind))
        if kind==0:
            for j in [-1,1]:
                angle=j*.19-.16+.09*cos(t*4+j)
                o(j*37,-92,24,83,g(-170,143,light,mid),angle)
                o(j*37,-93,12,65,'f4a79a',angle)
        if kind in [2,4]:
            for j in [-1,1]:
                p(mid,[(j*71,-7),(j*70,-79,j*63,-101,j*60,-104),(j*11,-47)])
                p('853932',[(j*60,-34),(j*57,-84),(j*30,-48)])
        if kind==1:
            for j in range(3):o(-29+j*13,-62,11,35,mid,-.9+j*.2)
        o(0,0,79,67,g(-67,138,light,mid,dark))
        o(12,28,63,36,'fff2d5' if kind!=3 else 'c5dd6c')
        for j in (-1,1):
            ex=13+j*34
            blink=max(.07,min(1,abs((t+.4*kind)%2.64-2.21)*10))
            o(ex,-6,17,23*blink,'fffef6')
            o(ex+3,-5,12,18*blink,'38252c')
            o(ex+5,-3,8,12*blink,'181c2c')
            if blink>.3:o(ex+7,-12,4,5,'ffffff')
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
        i=k//72
        t=(k%72)/24
        q=t/3
        c=self.c
        c.save()
        c.identity_matrix()
        c.set_source_surface(backs[i].s,0,0)
        c.paint()
        c.restore()
        A,K=self.actor,self.kite
        if i==0:
            f=ease((t-.4)/2.6)
            A(0,320+150*f,596,1.12,1,f,1,True)
            K(743+655*f,201-159*f+22*sin(4*t),1.05,.28+.23*sin(5*t),(409+150*f+686*f**2,462-229*f))
        elif i==1:
            K(675+551*q,279+86*q+26*sin(5*t),.78,.42,(422+518*q,372+120*q))
            A(1,155+595*q,344+56*sin(5*t),.86,1,0,0,True)
        elif i==2:
            A(0,73+560*q,548,.71,1,1)
            A(2,318+717*q,606,1.23,1,1,1,True)
            for n in range(9):
                self.haze(164+717*q-23*n,580+13*sin(t*9+n),29,14,'fff4cb',.58)
        elif i==3:
            f=ease(t/1.26)
            self.stone(350,655,365,98,False)
            A(3,363,577,1.05,1,0,1,True)
            K(827+115*f,144+84*f+14*sin(4*t),.95,.17*sin(t*5),(683-238*f,115+338*f))
            for n in range(3):
                self.oval(341,656+n*9,115+9*sin(t*5+n),3,'bdfff2',0,.65)
        elif i==4:
            f=ease(t/2)
            A(0,947,592,1.04,-1,0,1)
            A(4,218+564*f,591,1,1,1-f,1,True)
            K(467+397*f,124+19*sin(t*3),.72,.22*sin(4*t),(296+564*f+6*ease((t-2)*3),472-3*ease((t-2)*3)))
        else:
            for j,(kind,x,z) in enumerate([(2,192,.83),(3,386,.79),(4,1034,.83),(0,592,.93)]):
                A(kind,x,593-34*max(0,sin(5*t+j))**3,z,1 if x<750 else -1,0,1,kind==0)
            A(1,224+204*q,238+25*sin(4*t),.55)
            K(738+236*q,194-64*q+16*sin(4*t),.8,.2*sin(5*t),(665,483-34*max(0,sin(5*t+3))**3))
        self.s.flush()
        return bytes(self.s.get_data())

def render(k):
    return Stage(k/24,scale=1).scene(k)

if __name__=='__main__':
    vol=audio()
    backs=[Stage(0,seed=57+i,scale=1) for i in range(6)]
    for i,b in enumerate(backs): b.landscape(i)
    import sys
    if '--test' in sys.argv:
        for i in range(6):
            s=Stage(0,scale=1)
            s.scene(i*72+38)
            s.s.write_to_png(f'shot{i}.png')
    else:
        style='FontName=Noto Sans Sinhala,FontSize=21,Bold=1,Outline=2,Shadow=1,MarginV=19'
        cmd='ffmpeg -loglevel error -y -f rawvideo -pix_fmt bgra -s 1280x720 -r 24 -i - -i kite.wav -vf'.split()+["subtitles=kite.srt:force_style='"+style+"'"]+'-c:v libx264 -threads 4 -preset veryfast -crf 16 -pix_fmt yuv420p -c:a aac -b:a 160k -movflags +faststart Kite-Friends.mp4'.split()
        with mp.get_context('fork').Pool(4) as pool,sp.Popen(cmd,stdin=sp.PIPE) as enc:
            for frame in pool.imap(render,range(432)):
                enc.stdin.write(frame)
        if enc.returncode: raise SystemExit(enc.returncode)
