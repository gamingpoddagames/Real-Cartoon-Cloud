"""Human skeleton adapter for the shared cartoon locomotion engine."""
from math import sin, cos, tau, hypot
from locomotion import footfall, joint

def human_pose(travel, effort=1., reach_target=None):
    effort=max(0.,min(1.,effort))
    stride=82.
    phase=travel/stride
    rise=3*effort*cos(2*tau*phase)
    hip=(0.,-76-rise)
    shoulder=(0.,-144-rise)
    legs=[];arms=[]
    for i,offset in enumerate((0.,.5)):
        dx,lift,planted=footfall(travel,stride,.64,18,offset)
        ankle=(dx*effort,-5-lift*effort)
        # Keep both leg segments reachable without moving the planted foot.
        hip_i=(hip[0],max(hip[1],ankle[1]-(max(0,79.9**2-ankle[0]**2))**.5))
        knee=joint(hip_i,ankle,40,1)
        legs.append(dict(root=hip_i,joint=knee,end=ankle,planted=planted or effort==0))
        angle=-.65*effort*cos(tau*(phase+offset))
        elbow=(shoulder[0]+32*sin(angle),shoulder[1]+32*cos(angle))
        hand=(elbow[0]+32*sin(angle+.35),elbow[1]+32*cos(angle+.35))
        if i==1 and reach_target is not None:
            dx=reach_target[0]-shoulder[0];dy=reach_target[1]-shoulder[1]
            length=hypot(dx,dy)
            ratio=min(1.,63.9/max(.001,length))
            hand=(shoulder[0]+dx*ratio,shoulder[1]+dy*ratio)
            elbow=joint(shoulder,hand,32,-1)
        arms.append(dict(root=shoulder,joint=elbow,end=hand))
    return dict(hip=hip,shoulder=shoulder,legs=legs,arms=arms,rise=rise)
