"""Shared terrain surface and orthographic camera for grounded procedural scenes."""
from dataclasses import dataclass
import math
@dataclass(frozen=True)
class Camera:
 width:int=1280
 height:int=720
 scale:float=80
 pitch:float=.42
 def project(self,x,y,z):
  return self.width/2+x*self.scale, self.height*.78+y*self.scale*self.pitch-z*self.scale
@dataclass(frozen=True)
class Terrain:
 samples:tuple
 def height(self,x):
  if x<=self.samples[0][0]:return self.samples[0][1]
  for (a,h),(b,k) in zip(self.samples,self.samples[1:]):
   if x<=b:
    u=(x-a)/(b-a);return h+(k-h)*u
  return self.samples[-1][1]
 def anchor(self,x,y=0):
  return x,y,self.height(x)
def bank_path(camera,terrain,y=0):
 return [camera.project(x,y,z) for x,z in terrain.samples]
def downhill(points):
 return all(b[2]<=a[2] for a,b in zip(points,points[1:]))
if __name__=="__main__":
 t=Terrain(((-8,1),(0,0),(8,2)))
 assert t.anchor(-4)==(-4,0,.5)
 assert downhill([(0,0,2),(1,0,1),(2,0,0)])
 assert not downhill([(0,0,0),(1,0,1)])
 assert Camera().project(0,0,1)[1]<Camera().project(0,0,0)[1]
 print("Terrain and projection checks passed")
