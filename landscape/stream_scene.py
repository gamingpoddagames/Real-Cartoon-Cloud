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
    # Mountain layers, irregular silhouettes.
    for k,(base,col) in enumerate([(310,(107,151,145)),(375,(75,128,108)),(445,(43,100,64)),(520,(38,90,43))]):
     xx=np.arange(-20,W+21,9); yy=base-95*np.exp(-((xx-1360)/(450+70*k))**2)-58*np.sin(xx/(220+20*k)+k)-24*np.sin(xx/67+k*3)-12*np.sin(xx/28+k)
     textured(list(zip(xx,yy))+[(W,H),(0,H)],col,50)
    # distant canopy clusters
    for k in range(6000):
     px=r.uniform(0,W);py=r.uniform(290,600); scale=r.uniform(2,11)*(0.35+py/700); shade=r.random(); color=(int(28+45*shade),int(76+65*shade),int(25+32*shade))
     if py>440-80*math.sin(px/240):d.ellipse((px-scale,py-scale*.7,px+scale,py+scale*.7),fill=color)
    # foreground grassy banks
    textured([(0,480),(400,450),(780,510),(1120,500),(1550,420),(1920,470),(1920,H),(0,H)],(66,113,34),85)
    # winding stream polygon: far narrow -> broad front, natural continuous banks
    rows=np.arange(490,H+1,3);u=(rows-490)/(H-490);center=810+390*u+115*np.sin(u*5.0); half=12+365*u**1.65
    left=center-half;right=center+half
    poly=list(zip(left,rows))+list(zip(right[::-1],rows[::-1]));textured(poly,(73,111,106),100)
    # water pixel detail constrained to channel, perspective ripples and reflections
    mask=Image.new('L',(W,H));ImageDraw.Draw(mask).polygon(poly,fill=255);m=np.asarray(mask)>0
    arr=np.asarray(im).copy().astype(float); water=(.6*noise(10)+.5*noise(45)+.35*np.sin(y/(2+Y*4)+noise(65)*7)+.2*np.sin(x/14+y/9))*40
    for c,v in enumerate([.7,1,1.15]):arr[:,:,c][m]+=water[m]*v
    im=Image.fromarray(np.uint8(np.clip(arr,0,255)));d=ImageDraw.Draw(im)
    # stones rendered individually as irregular convex shapes with coherent shading and mottling
    
    def rock(px,py,rx,ry):
     nonlocal d
     pts=[]
     for i in range(16):
      a=2*math.pi*i/16; q=r.uniform(.82,1.12);pts.append((px+math.cos(a)*rx*q,py+math.sin(a)*ry*q))
     box=(max(0,int(px-rx*1.3)),max(0,int(py-ry*1.3)),min(W,int(px+rx*1.3)+1),min(H,int(py+ry*1.3)+1));a,b,c,e=box
     if c<=a or e<=b:return
     ma=Image.new('L',(c-a,e-b));ImageDraw.Draw(ma).polygon([(xx-a,yy-b) for xx,yy in pts],fill=255)
     yy,xx=np.mgrid[b:e,a:c];nx=(xx-px)/rx;ny=(yy-py)/ry;z=np.sqrt(np.maximum(0,1-nx*nx-ny*ny));light=np.clip(.52+.42*z-.27*nx-.24*ny,0,1);v=r.uniform(73,115);tex=rng.normal(0,6,light.shape)+np.sin(xx*.23+np.sin(yy*.14)*3)*5+np.sin(yy*.47)*4; moss=np.clip((np.sin(xx*.06+yy*.07)+np.sin(xx*.12-yy*.17))*.5,0,1)*np.clip(-ny+.5,0,1)
     colors=np.stack([v*light+tex+20-15*moss,v*light+tex+23+17*moss,v*light+tex+19-25*moss],-1);im.paste(Image.fromarray(np.uint8(np.clip(colors,0,255))), (a,b),ma);d=ImageDraw.Draw(im)
    for k in range(180):
     py=r.uniform(493,1080);u=(py-490)/590;cx=810+390*u+115*math.sin(u*5);h=12+365*u**1.65;px=cx+r.choice([-1,1])*h*r.uniform(.83,1.45);rx=r.uniform(5,28)*(0.4+u*2.4);rock(px,py,rx,rx*r.uniform(.4,.7))
    for px,py,rx,ry in [(825,600,48,26),(1000,700,85,52),(1220,805,112,64),(1050,930,105,55),(1440,1020,140,68),(690,755,85,48),(1380,715,95,59)]:
     rock(px,py,rx,ry)
     for j in range(35):
      xx=px+r.uniform(-rx*1.3,rx*1.3); yy=py+ry*r.uniform(.7,1.6);q=r.uniform(8,40)
      d.line((xx,yy,xx+q,yy+r.uniform(-2,3)),fill=r.choice([(165,190,181),(210,225,212),(134,170,165)]),width=r.randint(1,3))
    # grass blades and small ground foliage, varying size by perspective
    for i in range(36000):
     px=r.randrange(W);py=r.randrange(490,H);u=(py-490)/590
     if m[py,px]:continue
     h=r.uniform(3,18)*(0.35+u*1.8);w=r.uniform(1,3)*(0.5+u);a=r.uniform(-h*.8,h*.8);v=r.random();col=(int(35+78*v),int(78+99*v),int(15+35*v))
     d.polygon([(px-w,py),(px+w,py),(px+a,py-h)],fill=col)
    # layered trees with tapering branches, bark grain and individually rendered leaves.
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
    for i in range(27):
     px=r.choice([r.uniform(-40,650),r.uniform(1250,W+50)]);py=r.uniform(500,670);ht=r.uniform(160,340);tree(px,py,ht,ht*.075,.65)
    for px,py,ht,wd in [(85,1020,950,125),(320,800,650,67),(1810,900,780,92),(1670,690,480,42)]:tree(px,py,ht,wd,1.4)
    # foreground ferns, leaf clusters
    for i in range(50):
     px=r.choice([r.uniform(0,500),r.uniform(1600,W)]);py=r.uniform(760,1100);size=r.uniform(25,85)
     for j in range(9):
      a=(j/8-.5)*2.6;ex=px+math.sin(a)*size;ey=py-math.cos(a)*size;d.line((px,py,ex,ey),fill=(91,135,37),width=2)
      for k in range(1,9):
       t=k/9;lx=px+(ex-px)*t;ly=py+(ey-py)*t;leaf=size*.15*(1-t*.75);d.ellipse((lx-leaf,ly-leaf*.3,lx+leaf,ly+leaf*.3),fill=r.choice([(60,128,30),(98,160,40),(119,177,45)]))
    return im
