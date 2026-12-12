"""Exact user-supplied lion sheet rig. No image generation."""
from pathlib import Path
import math
from PIL import Image,ImageDraw
import numpy as np
from scipy.ndimage import label,binary_fill_holes
BOXES={'head':(0,0,489,546),'body':(299,499,819,812),'front_far':(8,893,205,1243),'front_near':(190,895,385,1244),'hind_far':(391,827,649,1244),'hind_near':(643,839,899,1244),'tail':(837,750,1248,987)}
class Lion:
 def __init__(self,source):
  im=Image.open(source).convert('RGB');self.parts={}
  for n,b in BOXES.items():
   p=im.crop(tuple(round(q*(im.width/1248 if i%2==0 else im.height/1244)) for i,q in enumerate(b)))
   a=np.asarray(p);mask=(a.min(axis=2)<220)&((a.max(axis=2).astype(int)-a.min(axis=2).astype(int)>18)|(a.max(axis=2)<165))
   labs,_=label(mask);counts=np.bincount(labs.ravel());counts[0]=0
   assert counts.max()>0,n
   mask=binary_fill_holes(labs==counts.argmax())
   p=p.convert('RGBA');p.putalpha(Image.fromarray((mask*255).astype('uint8')));self.parts[n]=p.crop(p.getbbox())
 def draw(self,background,x,y,t,walk=0,mouth=0,face=1):
  layer=Image.new('RGBA',background.size)
  # Sheet faces left; draw in source coordinate system and flip entire rig once.
  X=background.width-x if face==1 else x
  q=t*math.tau*1.35; amp=14*walk;bob=3*walk*math.cos(2*q)
  def paste(n,xy,width,angle=0,pivot=(.5,.1)):
   p=self.parts[n].copy()
   if n=='head' and mouth>.07:
    d=ImageDraw.Draw(p);w,h=p.size
    d.ellipse((w*.055,h*.59,w*.27,h*(.60+.045*mouth)),fill='#66332a')
   p=p.resize((round(width),round(width*p.height/p.width)),Image.Resampling.LANCZOS)
   px,py=p.width*pivot[0],p.height*pivot[1];r=math.radians(angle);co,si=math.cos(r),math.sin(r)
   xx,yy=xy;mat=(co,-si,px-co*xx+si*yy,si,co,py-si*xx-co*yy)
   layer.alpha_composite(p.transform(layer.size,Image.Transform.AFFINE,mat,Image.Resampling.BICUBIC))
  paste('tail',(X+153,y-231+bob),230,8*math.sin(t*3),(.08,.08))
  for n,xx,phase,w in [('front_far',-125,math.pi,97),('hind_far',115,0,135)]:paste(n,(X+xx,y-180+bob),w,amp*math.sin(q+phase),(.55,.13))
  paste('body',(X,y-226+bob),365,0,(.5,.5))
  for n,xx,phase,w in [('front_near',-143,0,98),('hind_near',128,math.pi,138)]:paste(n,(X+xx,y-180+bob),w,amp*math.sin(q+phase),(.55,.13))
  paste('head',(X-151,y-285+bob),312,1.5*math.sin(t*2),(.58,.64))
  if face==1:layer=layer.transpose(Image.Transpose.FLIP_LEFT_RIGHT)
  background.alpha_composite(layer)
  return background
