import numpy as np, random, math
from PIL import Image, ImageDraw, ImageFilter

def draw(seed):
    W,H=1920,1080
    rng=np.random.default_rng(seed); r=random.Random(seed)
    y,x=np.mgrid[0:H,0:W]; Y=y/H; X=x/W
    
    def noise(s):
     a=rng.random((max(2,int(H/s)),max(2,int(W/s))))
     return np.asarray(Image.fromarray(a.astype('float32'),'F').resize((W,H),Image.Resampling.BICUBIC))-.5
    n=noise(5)*.25+noise(20)*.4+noise(70)*.65+noise(180)*.6
    sky=np.empty((H,W,3));sky[:]=np.array([122,187,224]); sky+=Y[...,None]*np.array([65,38,12]);cloud=np.clip((noise(200)+noise(65)*.35-.07)*4,0,1)*np.clip(1-Y*2.5,0,1);sky=sky*(1-cloud[...,None])+np.array([245,249,246])*cloud[...,None]
    im=Image.fromarray(np.uint8(np.clip(sky,0,255)));d=ImageDraw.Draw(im)
    def textured(poly,color,strength=45):
     nonlocal im,d
     mask=Image.new('L',(W,H));ImageDraw.Draw(mask).polygon(poly,fill=255)
     arr=np.clip(np.array(color)[None,None,:]+n[...,None]*strength+ rng.normal(0,2,(H,W,1)),0,255).astype('uint8');im.paste(Image.fromarray(arr),mask=mask);d=ImageDraw.Draw(im)
    # Atmospheric mountain ridges, irregular silhouettes and forest texture.
    for k,(base,col) in enumerate([(325,(125,166,171)),(392,(91,145,139)),(451,(68,122,103)),(505,(47,97,65))]):
     xx=np.arange(-20,W+21,5); yy=base-155*np.exp(-((xx-1450)/(420+80*k))**2)-88*np.exp(-((xx-360)/(270+30*k))**2)+32*np.sin(xx/(145+28*k)+k)+15*np.sin(xx/49+k*3)+7*np.sin(xx/17+k)
     textured(list(zip(xx,yy))+[(W,H),(0,H)],col,46)
     for j in range(2000):
      px=r.uniform(0,W);py=r.uniform(base-160,base+40);edge=np.interp(px,xx,yy)
      if edge+5<py<base+20:
       sz=r.uniform(1,8);v=r.uniform(-13,13);c=tuple(int(max(0,min(255,a+v))) for a in col);d.ellipse((px-sz,py-sz*.6,px+sz,py+sz*.6),fill=c)
    # Continuous foothills and irrigated rice terraces, with curved contours.
    textured([(0,455),(260,425),(490,457),(820,488),(1130,435),(1450,390),(1920,420),(1920,1080),(0,1080)],(75,126,50),60)
    # Dark-green tree belt separating mountain forests from rice land.
    for j in range(17000):
     px=r.uniform(0,W); py=r.uniform(430,610); bound=520-40*math.sin(px/270)-35*math.cos(px/600)
     if py<bound:
      z=r.uniform(2,9);v=r.random();d.ellipse((px-z,py-z*.75,px+z,py+z*.6),fill=(int(28+45*v),int(66+67*v),int(24+33*v)))
    # Rice paddies built as connected curving terrace surfaces, with earth edges.
    xx=np.linspace(-20,W+20,300)
    curves=[]
    for k in range(13):
     f=k/12; yy=514+600*f**1.42+(20+42*f)*np.sin(xx/(370+90*f)+.8)+(13+16*f)*np.cos(xx/190+.7)+17*f*np.sin(xx/88)
     curves.append(yy)
    for k in range(12):
     a=curves[k];b=curves[k+1];f=k/12
     d.polygon(list(zip(xx,a))+list(zip(xx,b[::-1])),fill=(int(66+24*f),int(125+20*f),int(41+11*f))) if False else None
     # join reverse coordinates correctly
     col=(int(85+20*math.sin(k*1.7)),int(139+19*math.sin(k*1.7)),int(40+11*math.cos(k*1.2)))
     textured(list(zip(xx,a))+list(zip(xx[::-1],b[::-1])),col,65)
     # narrow retaining embankment
     thick=2+8*f
     d.polygon(list(zip(xx,b-thick))+list(zip(xx[::-1],(b+thick*.6)[::-1])),fill=(94,89,48));d.line(list(zip(xx,b-thick)),fill=(133,148,65),width=max(1,int(2+f*3)))
    # Individual rice shoots in curved perspective rows, arranged within terraces.
    for k in range(12):
     f=k/12; a,b=curves[k],curves[k+1];step=3+int(10*f)
     for px in range(0,W,step):
      lo=np.interp(px,xx,a);hi=np.interp(px,xx,b)
      for py in np.arange(lo+4,hi-4,3+8*f):
       px2=px+r.uniform(-step*.33,step*.33);py2=py+r.uniform(-1,1);h=r.uniform(2,5)*(1+f*2.8);v=r.random();col=(int(43+65*v),int(100+88*v),int(18+41*v))
       d.line((px2,py2,px2+r.uniform(-h*.5,h*.5),py2-h),fill=col,width=1+int(f*.8));
       if f>.55:d.line((px2,py2,px2-h*.4,py2-h*.65),fill=(91,152,39),width=1)
    # Village path leading from foreground toward cottages.
    ys=np.arange(595,1081,3);u=(ys-595)/485;cx=1180-770*u+90*np.sin(u*4);hw=7+130*u**1.4
    path=list(zip(cx-hw,ys))+list(zip((cx+hw)[::-1],ys[::-1]));textured(path,(157,128,85),78)
    for j in range(6000):
     t=r.random();py=595+485*t;cx2=1180-770*t+90*math.sin(t*4);hw2=7+130*t**1.4;px=cx2+r.uniform(-.94,.94)*hw2;sz=r.uniform(.4,3.5)*(0.4+t);v=r.random();d.ellipse((px-sz,py-sz*.5,px+sz,py+sz*.4),fill=(int(105+85*v),int(91+65*v),int(60+55*v)))
    # Traditional clay-tile-roof cottages with visible structural details.
    def cottage(px,py,s):
     def P(a):return [(px+x*s,py+y*s) for x,y in a]
     def poly(a,c):d.polygon(P(a),fill=c)
     def ln(a,c,w=1):d.line(P(a),fill=c,width=max(1,int(w*s)))
     poly([(-107,0),(133,0),(178,22),(-75,29)],(76,101,43))
     poly([(-85,-82),(75,-82),(75,0),(-85,0)],(218,200,153))
     poly([(75,-82),(119,-107),(119,-25),(75,0)],(157,140,99))
     poly([(-112,-79),(-58,-149),(99,-149),(83,-79)],(140,63,37))
     poly([(83,-79),(99,-149),(143,-107),(119,-76)],(96,45,30))
     for yy in range(-145,-80,7):
      f=(yy+149)/70;lo=-58-54*f;hi=99-16*f
      ln([(lo,yy),(hi,yy)],(92,40,27),1.4)
      for xx2 in np.arange(lo+3,hi-2,7):
       ln([(xx2,yy),(xx2-2,yy+6)],(177+r.randint(-18,15),83+r.randint(-10,10),44),1.4)
     ln([(-58,-149),(99,-149)],(189,100,54),4)
     ln([(-112,-79),(83,-79),(143,-107)],(78,49,31),4)
     poly([(-23,-58),(7,-58),(7,0),(-23,0)],(66,52,35));ln([(-20,-56),(-20,-1)],(117,91,56),3)
     for x0 in (-65,34):
      poly([(x0,-55),(x0+25,-55),(x0+25,-29),(x0,-29)],(59,74,57));ln([(x0,-29),(x0+25,-29)],(123,89,57),3);ln([(x0+12,-54),(x0+12,-30)],(152,120,76),2)
     poly([(-92,-9),(80,-9),(83,0),(-88,0)],(139,113,76))
     for xx2 in np.arange(-81,74,3):
      if r.random()<.22:ln([(xx2,-7),(xx2+1,-5)],(186,166,118))
    # Cottages on the hillside above the cultivated plots.
    cottage(1195,597,1.08);cottage(1430,565,.70);cottage(1060,563,.58)
    # Coconut palms with curved, tapering trunks and feathered fronds.
    def palm(px,py,ht):
     lean=r.uniform(-.17,.17)*ht;topx=px+lean;top=py-ht
     for i in range(75):
      t=i/75; x=px+lean*t*t;yy=py-ht*t;ww=ht*.021*(1-.48*t);d.line((x-ww,yy,x+ww,yy),fill=(int(108+18*math.sin(i*.9)),int(100+14*math.sin(i*.9)),66),width=max(2,int(ht/65)))
     for j in range(13):
      a=j*math.tau/13+r.uniform(-.2,.2);dx=math.cos(a)*ht*.32;dy=math.sin(a)*ht*.12;pts=[]
      for k in range(31):
       t=k/30; x=topx+dx*t; y=top+dy*t-ht*.15*math.sin(t*math.pi*.9)+ht*.08*t*t;pts.append((x,y))
       if k>2:
        l=ht*.065*math.sin(math.pi*t)**.6;v=r.random();c=(int(30+50*v),int(86+75*v),int(24+25*v))
        d.line((x,y,x+dx*.075-l*.42,y+l),fill=c,width=max(1,int(ht*.008)));d.line((x,y,x+dx*.075+l*.42,y+l*.8),fill=c,width=max(1,int(ht*.008)))
      d.line(pts,fill=(72,113,42),width=max(1,int(ht*.009)))
     for j in range(4):
      x=topx+r.uniform(-10,10);y=top+r.uniform(0,10);d.ellipse((x-5,y-6,x+5,y+6),fill=(100,103,42))
    for a in [(1030,585,245),(1322,590,305),(1500,568,250),(1565,595,200),(920,555,170),(730,540,125),(1710,580,270)]:palm(*a)
    def tree(px,py,height,width,depth):
     nonlocal d
     top=py-height; sway=r.uniform(-.15,.12)*height
     pts=[(px-width*.68,py),(px-width*.4,py-height*.28),(px+sway*.6-width*.25,py-height*.65),(px+sway-width*.1,top),(px+sway+width*.1,top),(px+sway*.6+width*.25,py-height*.65),(px+width*.42,py-height*.28),(px+width*.7,py)]
     d.polygon(pts,fill=(77,75,47));d.line([(px-width*.28,py),(px-width*.18,py-height*.4),(px+sway,top)],fill=(112,105,66),width=max(1,int(width*.13)))
     for j in range(int(width*2)):
      z=r.random();sy=py-z*height*.85;cx=px+sway*z;xx=cx+r.uniform(-.3,.3)*width*(1-z*.65);ll=r.uniform(5,35)*(width/35);d.line([(xx,sy),(xx+r.uniform(-2,2),sy-ll)],fill=r.choice([(52,55,35),(92,87,51),(127,116,70)]),width=max(1,int(width*.025)))
     for j in range(8):
      z=r.uniform(.47,.9);sx=px+sway*z;sy=py-height*z;ex=sx+r.uniform(-.35,.35)*height;ey=sy-r.uniform(.10,.30)*height
      d.line((sx,sy,ex,ey),fill=(78,78,45),width=max(1,int(width*.2*(1-z*.5))))
      for k in range(int(520*depth)):
       a=r.random()*math.tau;rad=math.sqrt(r.random());rr=height*.17;lx=ex+math.cos(a)*rad*rr;ly=ey+math.sin(a)*rad*rr*.55;size=r.uniform(2,9)*depth;v=r.random();col=(int(23+75*v),int(65+108*v),int(17+43*v));d.ellipse((lx-size,ly-size*.48,lx+size,ly+size*.48),fill=col)
    # Natural foreground framing with trees and ground foliage.
    for a in [(80,850,710,85,1.4),(1850,830,690,83,1.4),(1780,620,310,32,.9),(15,680,300,34,.9)]:tree(*a)
    # Wild grasses in the foreground, not scattered across the road.
    for j in range(9000):
     px=r.randrange(W);py=r.randrange(840,1080);u=(py-595)/485;cx2=1180-770*u+90*math.sin(u*4);hw2=7+130*u**1.4
     if abs(px-cx2)<hw2+8:continue
     if px>200 and px<1650 and r.random()<.8:continue
     h=r.uniform(4,37);v=r.random();d.line((px,py,px+r.uniform(-h*.7,h*.7),py-h),fill=(int(39+75*v),int(88+85*v),int(18+36*v)),width=r.randint(1,3))
    # Natural fine film grain and restrained color balance.
    a=np.asarray(im).astype(np.float32);a+=rng.normal(0,1.1,(H,W,1));im=Image.fromarray(np.uint8(np.clip(a,0,255)))
    return im
