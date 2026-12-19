"""Procedural ravine. All coordinates are in a 1280 x 720 stage."""
import random
from math import sin, cos, pi
import cairo
import numpy as np

def rgb(col):
    return tuple(v/255 for v in bytes.fromhex(col.lstrip('#')))

class Ravine:
    def __init__(self, t, seed=42, scale=1.5):
        self.t, self.scale = t, scale
        self.r = random.Random(seed)
        self.u = self.r.uniform
        self.s = cairo.ImageSurface(cairo.FORMAT_ARGB32, int(1280*scale), int(720*scale))
        self.c = cairo.Context(self.s)
        self.c.scale(scale, scale)
        self.c.set_line_cap(cairo.LINE_CAP_ROUND)

    def ink(self, col, a=1):
        if isinstance(col,str):
            self.c.set_source_rgba(*rgb(col),a)
        else:
            self.c.set_source(col)

    def grad(self,y,h,*cols):
        g=cairo.LinearGradient(0,y,0,y+h)
        for i,col in enumerate(cols):
            g.add_color_stop_rgb(i/(len(cols)-1),*rgb(col))
        return g

    def path(self,col,pts,a=1,w=0):
        c=self.c
        c.move_to(*pts[0])
        for p in pts[1:]:
            (c.line_to if len(p)==2 else c.curve_to)(*p)
        self.ink(col,a)
        if w:
            c.set_line_width(w)
            c.stroke()
        else:
            c.fill()

    def haze(self,x,y,w,h,col,a):
        c=self.c
        c.save()
        c.translate(x,y)
        c.scale(w,h)
        g=cairo.RadialGradient(0,0,0,0,0,1)
        g.add_color_stop_rgba(0,*rgb(col),a)
        g.add_color_stop_rgba(1,*rgb(col),0)
        c.set_source(g)
        c.rectangle(-1,-1,2,2)
        c.fill()
        c.restore()

    def leaves(self,x,y,w,h,palette,n=100):
        u=self.u
        for _ in range(n):
            q=u(0,2*pi)
            d=u(0,1)**.5
            xx=x+w*d*cos(q)
            yy=y+h*d*sin(q)+.15*(xx-x)
            l=u(.035,.23)*w
            dy=u(-.7,.7)*l
            col=palette[int(max(0,min(.99,.48-.39*d*sin(q)+u(-.25,.25)))*len(palette))]
            self.path(col,[(xx,yy),(xx+l*.3,yy-l*.54,xx+l*.75,yy+dy-l*.5,xx+l,yy+dy),
                           (xx+l*.4,yy+dy+l*.46,xx,yy+l*.21,xx,yy)],.86)

    def tree(self,x,y,h,w,lean,bark,palette):
        # Continuous trunk with tapering branches and buttress roots.
        u=self.u
        def axis(q):
            return x+lean*q+sin(q*6)*w*.28,y-h*q
        for sign in (-1,1):
            for _ in range(3):
                end=x+sign*w*u(1,2.8)
                self.path(bark,[(x-w*.42,y-h*.2),(x,y-8,end,y-11,end,y+3),(x,y+4)])
        for i in range(9):
            q=.42+i*.068
            a,b=axis(q)
            l=h*u(.18,.43)*(-1 if i%2 else 1)
            m=a+l
            n=b-h*u(.16,.35)
            self.path(bark,[(a,b+w*.17),(a+l*.8,b-h*.08,m-l*.34,n+18,m,n),
                            (m-l*.4,n+5,a+l*.56,b-h*.11,a,b-w*.29)])
            self.leaves(m,n,h*.24,h*.1,palette,240)
        for j,col in enumerate((bark,'a48758','e4bc72','081f25')):
            a,b=[(-.56,.56),(.04,.47),(.35,.47),(-.49,-.22)][j]
            pts=[]
            for side,seq in [(a,range(41)),(b,range(40,-1,-1))]:
                for k in seq:
                    q=k/40
                    xx,yy=axis(q)
                    pts.append((xx+side*w*(1-.87*q+.7*(1-q)**20),yy))
            self.path(col,pts,[1,.24,.28,.3][j])
        for _ in range(23):
            q=u(0,.65)
            offset=u(-.46,.44)
            pts=[]
            for k in range(11):
                p=q+k*.032
                a,b=axis(p)
                pts.append((a+w*(offset+.04*sin(p*26))*(1-.87*p),b))
            self.path(self.r.choice(('102623','edce84')),pts,.26,u(.4,2))

    def stone(self,x,y,w,h,moss=True):
        u=self.u
        def pt(a,b):
            return x+a*w,y-b*h
        a,b,d,e,f,g,i,j=[pt(*p) for p in [(-.55,0),(-.47,u(.34,.78)),(-.28,u(.81,1)),
            (.19,u(.8,1)),(.48,.63),(.56,.08),(.18,-.04),(-.3,.02)]]
        k=pt(u(-.23,.25),u(.36,.66))
        rim=[a,b,d,e,f,g,i,j]
        outline=[]
        for idx,v in enumerate(rim):
            prev,nxt=rim[idx-1],rim[(idx+1)%len(rim)]
            def toward(other,t):
                return tuple(m+(n-m)*t for m,n in zip(v,other))
            outline.extend([toward(prev,.28),(*v,*v,*toward(nxt,.26))])
        self.c.save()
        self.path(self.grad(y-h,h,'788473','485b57','183338'),outline)
        self.c.move_to(*outline[0])
        for pt2 in outline[1:]:
            (self.c.line_to if len(pt2)==2 else self.c.curve_to)(*pt2)
        self.c.clip()
        self.path('afab87',[b,d,e,k],.29)
        self.path('1a2931',[k,e,f,g,i],.28)
        self.path('152831',[a,k,i,j],.22)
        for _ in range(22):
            q=u(0,1)
            xx=b[0]+q*(k[0]-b[0])
            yy=b[1]+q*(k[1]-b[1])+u(-.11,.17)*h
            self.path('e2d6a3',[(xx,yy),(xx+u(0,.15)*w,yy-u(0,.04)*h)],.16,u(.4,1.9))
        noise=random.Random(int(x*19+y))
        for _ in range(280):
            xx=x+w*noise.uniform(-.52,.52)
            yy=y-h*noise.random()
            l=w*noise.uniform(.008,.09)
            self.path(noise.choice(('102931','ebd9a5','769248')),[(xx,yy),(xx+l,yy-l*.3),(xx+l*.33,yy+l*.4)],noise.uniform(.03,.19))
        self.haze(x-w*.26,y-h*.78,w*.43,h*.43,'e2dbab',.32)
        self.c.restore()
        if moss:
            self.leaves(d[0]+.14*w,d[1],.31*w,.105*h,('294533','4e702d','88a640','c2c95f'),170)

    def forest(self):
        u=self.u
        self.ink(self.grad(0,470,'ffedbe','dbe8bf','8ac5aa'))
        self.c.paint()
        for layer,(base,col,light) in enumerate([(123,'a4c2a1','d7dca2'),(215,'639e88','92b98a'),(321,'317864','7ba563')]):
            for x in range(-60,1400,37):
                y=base-abs(x-465)*.29+u(-42,35)
                self.path(col,[(x-45,y),(x+45,y),(x+47,480),(x-45,480)])
                self.leaves(x,y,84,55,(col,col,light),320)
            self.haze(490,base+35,680,235,'fff9d2',.63)
        for x in range(-45,820,44):
            self.tree(x,440,u(255,520),u(8,30),u(-80,60),'31554b',('244e40','397454','77984c'))
        self.haze(460,308,550,365,'c6e9ba',.87)
        self.haze(414,30,360,460,'fff7c3',.86)
        green=('0c3933','15513e','327544','79a63c','c9d960')
        self.path('143e34',[(0,265),(250,398,538,288,820,442),(1280,430),(1280,475),(0,475)])
        for x in range(0,810,30):
            self.leaves(x,381-abs(x-530)*.16+u(-27,20),79,62,green,330)
        for x,h,w,l in [(268,507,45,-85),(70,690,106,91),(173,450,29,72)]:
            self.tree(x,437,h,w,l,'253b30',green)
        for x in range(0,800,33):
            self.leaves(x,424+u(-16,11),60,32,green,220)
        for x in range(-10,850,62):
            self.stone(x,463,u(65,132),u(21,72))
        for x in (140,240,366,415,471):
            y=u(125,296)
            self.path('314e2f',[(x,0),(x+8,y*.6,x-28,y*.72,x-19,y)],.85,2)
            for k in range(10):
                self.leaves(x-19,y-k*6,9,6,green,22)
        for x in range(-20,530,42):
            self.leaves(x,25+53*sin(x*.012),106,66,green,480)

    def cascade(self,x,y,end,width,drift):
        # Strands fan out along a common lip and accelerate toward the basin.
        u=self.u
        height=end-y
        for _ in range(195):
            q=u(-.5,.5)
            start=x+width*q
            dx=drift+q*width*.32+u(-7,7)
            def point(p):
                return start+dx*p**.7,y+height*p
            col=self.r.choice(('b1e2dd','e4ffff','ffffff','86c8cc'))
            self.path(col,[point(k/20) for k in range(21)],u(.15,.52),u(.6,6))
            p=((self.t*.94+u(0,1))%1)**2
            self.path('ffffff',[point(p),point(min(1,p+u(.025,.23)))],u(.25,.95),u(.4,2.2))
        self.haze(x+drift,end,width*1.13,67,'ebfffc',.91)
        for _ in range(300):
            xx=x+drift+u(-.76,.76)*width
            yy=end-abs(self.r.gauss(0,10))
            self.haze(xx,yy,u(2,18),u(2,14),'f4ffff',u(.15,.73))

    def cliff(self,shore):
        u=self.u
        self.path('213c39',[(578,shore),(727,217),(814,143),(989,123),(1280,9),(1280,shore)])
        for row in range(4):
            for x in range(707-row*26,1400,126):
                self.stone(x,196+row*87-u(0,22),u(157,277),u(117,204))
        for x in range(706,1320,29):
            self.leaves(x,103-abs(936-x)*.26+u(-18,17),80,47,('123c33','256040','458242','a1bc4d'),360)
        self.path('81c9c4',[(891,118),(940,116),(974,124,965,133,985,142),(859,146),(898,128,942,124,891,118)])
        self.stone(803,184,187,101)
        self.stone(1073,169,173,128)
        for i in range(100):
            self.haze(925+u(-55,55),139+u(-5,5),u(5,18),u(2,8),'eeffff',.54)
        self.cascade(922,140,287,117,-26)
        for x in (752,836,937,1049,1168,1274):
            self.stone(x,360,u(135,210),u(63,99),x<820 or x>990)
        self.path('b3e8e2',[(817,289),(957,284),(991,310),(776,316)])
        for i in range(160):
            self.haze(882+u(-98,98),301+u(-12,9),u(5,23),u(3,12),'f3ffff',.53)
        for x,w,d in [(804,44,-42),(891,96,-35),(966,25,-13)]:
            self.cascade(x,306,shore,w,d)
        for x in (575,664,1063,1155,1270):
            self.stone(x,shore+6,u(130,235),u(63,157))
        vines=random.Random(38)
        for cx,cy,r in [(707,204,62),(648,309,54),(725,148,55),(1158,161,115),(1228,269,123),(1064,245,52)]:
            for _ in range(36):
                a=cx+vines.uniform(-r,r)
                b=cy+vines.uniform(-r*.48,r*.5)
                for j in range(vines.randrange(2,14)):
                    a+=vines.uniform(-3,3)
                    self.leaves(a,b+j*6,32-j*1.4,15,('12372e','235035','598235','9cb74b'),34)
        self.haze(867,410,285,160,'b9f4eb',.36)

    def reflect(self,surface,level,alpha):
        c=self.c
        for i in range(int((720-level)*self.scale)):
            d=i/self.scale
            dx=(1+d*.055)*(sin(d*.44+self.t)+.6*sin(1.73*d-self.t)+.4*sin(d*3.6))
            c.save()
            c.rectangle(0,level+d,1280,1/self.scale)
            c.clip()
            c.translate(dx,level+d)
            c.scale(1/self.scale,-.71/self.scale)
            c.set_source_surface(surface,0,-(level-d*1.34+dx*.55)*self.scale)
            c.paint_with_alpha(alpha*(1-d/360))
            c.restore()

    def ripples(self,x,y,w,h,n,col):
        u=self.u
        for _ in range(n):
            a=x+u(-w,w)
            b=y+u(-h,h)
            l=u(2,w*.21)
            self.path(col,[(a,b),(a+l*.4,b-2,a+l*.6,b+1,a+l,b)],u(.09,.53),u(.35,1.8))

    def pool(self,y):
        c=self.c
        snapshot=cairo.ImageSurface(cairo.FORMAT_ARGB32,self.s.get_width(),self.s.get_height())
        copy=cairo.Context(snapshot)
        copy.set_source_surface(self.s,0,0)
        copy.paint()
        c.rectangle(0,y,1280,720-y)
        self.ink(self.grad(y,720-y,'306d63','46b3a6','147c7b','073541'))
        c.fill()
        self.reflect(snapshot,y,.69)
        self.haze(851,y+22,276,82,'ccfff6',.87)
        self.ripples(843,y+14,177,15,225,'ffffff')
        self.ripples(640,596,635,125,590,'80decc')
        self.ripples(799,564,195,90,145,'f5ffdf')

    def wade(self,draw,x,feet,depth):
        level=feet-depth
        c=self.c
        layer=cairo.ImageSurface(cairo.FORMAT_ARGB32,self.s.get_width(),self.s.get_height())
        lc=cairo.Context(layer)
        lc.scale(self.scale,self.scale)
        draw(lc,x,feet)
        self.haze(x,level+4,249,39,'082a31',.88)
        self.reflect(layer,level,.54)
        c.save()
        c.move_to(0,0)
        c.line_to(1280,0)
        for i in range(1280,-1,-2):
            c.line_to(i,level+sin(i*.08+self.t)*1.3+.56*sin(i*.24))
        c.clip()
        c.scale(1/self.scale,1/self.scale)
        c.set_source_surface(layer,0,0)
        c.paint()
        c.restore()
        self.ripples(x,level+3,185,5,56,'bbf3da')

    def wind(self,x,y=0):
        # A gust travels left to right, with smaller eddies in the undergrowth.
        f=self.t-x/465
        return .35+.63*sin(2.8*f)+.24*sin(5.6*f+y*.018)+.09*sin(9*f+x*.011)

    def blade(self,x,y,angle,length,width,tone):
        c=self.c
        c.save()
        c.translate(x,y)
        c.rotate(angle)
        self.path(tone,[(0,0),(length*.26,-width*1.32,length*.8,-width,length,0),
                        (length*.58,width*.58,length*.29,width,0,0)])
        if length>22:
            self.path('ecf397',[(0,0),(length*.7,-width*.1)],.39,.9)
        c.restore()

    def boughs(self,seed=0):
        # Each child starts on a moving parent. Roots stay outside the frame.
        r=random.Random(137+seed)
        for side in (1,-1):
            start=0 if side==1 else 1280
            for row in range(3):
                x=start+side*r.uniform(4,115)
                y=-35
                for j in range(6):
                    a=.67-.13*j+.17*row+.12*self.wind(x,y)*(j+1)/6
                    l=r.uniform(37,72)
                    nx,ny=x+side*l*cos(a),y+l*sin(a)
                    self.path('23372c',[(x,y),(nx,ny)],1,10-j*1.6)
                    x,y=nx,ny
                    for k in (-1,1):
                        angle=a+k*r.uniform(.38,1.09)+.17*self.wind(x,y)
                        u,v=x,y
                        for m in range(3):
                            angle+=.11*self.wind(u,v)
                            xx,yy=u+side*17*cos(angle),v+17*sin(angle)
                            self.path('40572e',[(u,v),(xx,yy)],1,2.2-m*.55)
                            u,v=xx,yy
                            for flip in (-1,1):
                                b=angle+flip*.68+.27*self.wind(u,v)+.09*sin(self.t*7+u*.14)
                                col=r.choice(('174738','235936','346e39','62943e','87ad46'))
                                self.blade(u,v,b if side==1 else pi-b,r.uniform(21,44),r.uniform(7,15),col)
        for n in range(10):
            x=(n*139+34)%1280
            self.haze(x+19*self.wind(x),473+32*sin(n),69,15,'ffec9b',.17+.09*sin(self.t*2+n))

    def meadow(self,seed,front,bank=False):
        r=random.Random(706+seed+17*front)
        if front:
            for x in (-18,68,1216,1300):
                self.herb(x,752,156 if bank else 212)
        for j in range(41 if front else 53):
            x=r.uniform(0,1280)
            if bank and 174<x<1106:
                continue
            y=r.uniform(669,749) if front else r.uniform(490,515)
            size=r.uniform(.65,1.25) if front else r.uniform(.34,.68)
            if front and 240<x<1040:
                y+=31
            breeze=self.wind(x,y)
            for _ in range(12):
                a=-pi/2+r.uniform(-.93,.93)+.31*breeze
                self.blade(x+r.uniform(-16,16),y,a,r.uniform(28,76)*size,
                           r.uniform(2,7)*size,r.choice(('377641','90bd45','5b9b38','b1ce50')))
            if j%3==0:
                continue
            length=size*r.uniform(76,114)
            dx=length*(.32*breeze+r.uniform(-.3,.3))
            tip=x+dx
            top=y-length+.43*dx**2/length
            self.path('387337',[(x,y),(x,y-length*.4,tip-dx*.23,top+length*.34,tip,top)],1,3*size)
            for sign in (-1,1):
                self.blade(x+dx*.36,y-length*.51,-pi/2+sign*1.04+.32*breeze,27*size,8*size,'7cae37')
            c=self.c
            c.save()
            c.translate(tip,top)
            c.rotate(breeze*.43)
            c.scale(size,size*.84)
            tone=r.choice(('ff956c','fff6da','ffd150','fffef1','ff7c78'))
            for n in range(7):
                self.blade(0,0,n*2*pi/7,15,7,tone)
            c.arc(0,0,5,0,2*pi)
            self.ink('d57527')
            c.fill()
            c.restore()

    def drifting_leaves(self,seed,count):
        r=random.Random(52+seed)
        for j in range(count):
            x=(r.uniform(0,1430)+self.t*r.uniform(72,147))%1430-65
            y=(r.uniform(0,850)+self.t*r.uniform(62,109))%850-60
            self.blade(x+21*sin(self.t*3+j),y+11*cos(self.t*4+j),self.t*2+j,
                       r.uniform(12,24),3+3*abs(sin(self.t*4+j)),r.choice(('bfca55','f0b14c','8fbe51')))

    def herb(self,x,y,size):
        for i in range(15):
            a=self.u(-1.43,1.43)
            h=size*self.u(.38,1.16)
            c=self.c
            c.save()
            c.translate(x,y)
            c.rotate(a+.16*self.wind(x+30*a,y)+.04*sin(self.t*5+i))
            self.path(self.grad(-h,h,self.r.choice(('b1cb4a','599932','67ad59')),'165b3d','09282b'),
                      [(0,0),(-h*.21,-h*.66,-h*.03,-h*.85,h*.23,-h),
                       (h*.04,-h*.78,h*.22,-h*.62,0,0)])
            self.path('d5e567',[(0,0),(0,-h*.36,-h*.06,-h*.74,h*.23,-h)],.44,1)
            c.restore()

    def render(self,draw,actor_x=443,feet=621,depth=52):
        shore=460
        self.forest()
        self.cliff(shore)
        self.boughs()
        self.pool(shore)
        for x,y,h in [(108,527,111),(1236,523,146),(1147,703,114),(1247,724,167),(67,741,142),(221,742,56)]:
            self.stone(x,y,h*1.86,h)
            self.herb(x-23,y-h*.72,h*.89)
        self.wade(draw,actor_x,feet,depth)
        for x in (-8,142,268,1081,1228,1271):
            self.herb(x,768,self.u(95,212))
        self.ripples(97,530,110,5,46,'88c6ab')
        self.ripples(1180,529,110,5,46,'88c6ab')
        self.drifting_leaves(0,6)
        self.meadow(0,True,bank=True)
        self.haze(324,79,403,420,'ffe692',.23)
        self.s.flush()
        data=np.frombuffer(self.s.get_data(),np.uint8).reshape(self.s.get_height(),-1,4)
        grain=np.random.default_rng(120).normal(0,2.1,(*data.shape[:2],1))
        data[:,:,:3]=np.clip(data[:,:,:3]+grain,0,255)
        self.s.mark_dirty()
        return self.s

def preview(draw_animal,folder):
    """Use a character callback to keep scene and rig dependencies separate."""
    shots = [(0,443,621,52,1.85,1),(24,524,583,42,1.49,-1),
             (48,445,640,64,2.18,1),(72,546,609,47,1.68,-1)]
    for k,x,feet,depth,z,face in shots:
        t=k/24
        def actor(c,a,b):
            draw_animal(c,a,b,t,face,z,0,0)
        surface=Ravine(t).render(actor,x,feet,depth)
        surface.write_to_png(f'{folder}/frame{k:03}.png')
