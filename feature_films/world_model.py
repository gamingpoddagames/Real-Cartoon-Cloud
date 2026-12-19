"""Renderer-independent world constraints. Units are world-space metres, z is elevation."""
from dataclasses import dataclass,field
import math
@dataclass
class Entity:
 id:str
 kind:str
 position:tuple
 support:str|None=None
 velocity:tuple=(0.,0.,0.)
 medium:str="air"
 source:str|None=None
 target:str|None=None
 fixed:bool=False
@dataclass
class World:
 entities:dict=field(default_factory=dict)
 gravity:float=9.81
 def add(self,e):
  if e.id in self.entities:raise ValueError("duplicate entity "+e.id)
  self.entities[e.id]=e
 def validate(self):
  errors=[]
  for e in self.entities.values():
   if len(e.position)!=3 or not all(math.isfinite(v) for v in e.position):
    errors.append((e.id,"invalid position"));continue
   if e.kind in {"tree","building","rock","person","animal","vehicle"} and not e.support and not (e.kind in {"person","animal","vehicle","rock"} and e.medium in {"water","airborne"}):
    errors.append((e.id,"missing physical support"))
   if e.support:
    s=self.entities.get(e.support)
    if not s:errors.append((e.id,"unknown support"))
    elif e.support==e.id:errors.append((e.id,"self support"))
    elif abs(e.position[2]-s.position[2])>.1:errors.append((e.id,"support elevation mismatch"))
   if e.kind=="tree" and e.support and e.support in self.entities and self.entities[e.support].kind not in {"terrain","soil"}:
    errors.append((e.id,"tree requires soil support"))
   if e.kind=="waterflow":
    s=self.entities.get(e.source);d=self.entities.get(e.target)
    if not s or not d:errors.append((e.id,"watercourse requires source and destination"))
    elif s.position[2]<=d.position[2]:errors.append((e.id,"gravity flow requires downhill elevation"))
   if e.kind=="splash":
    s=self.entities.get(e.source)
    if not s or math.sqrt(sum(v*v for v in s.velocity))<.15:errors.append((e.id,"splash requires moving source"))
  return errors
 def require_valid(self):
  errors=self.validate()
  if errors:raise ValueError(str(errors))
 def step(self,dt):
  if not 0<dt<=.1:raise ValueError("invalid time step")
  for e in self.entities.values():
   if e.fixed or e.support or e.medium!="airborne":continue
   x,y,z=e.position;vx,vy,vz=e.velocity
   e.position=(x+vx*dt,y+vy*dt,z+vz*dt-.5*self.gravity*dt*dt)
   e.velocity=(vx,vy,vz-self.gravity*dt)
if __name__=="__main__":
 w=World()
 w.add(Entity("ground","terrain",(0,0,0),fixed=True))
 w.add(Entity("tree","tree",(0,0,0),support="ground"))
 w.add(Entity("floating","tree",(0,0,2),support="ground"))
 w.add(Entity("flow","waterflow",(0,0,1)))
 w.add(Entity("splash","splash",(0,0,0),source="tree"))
 assert {x[0] for x in w.validate()}=={"floating","flow","splash"}
 print("World constraint smoke test passed")
