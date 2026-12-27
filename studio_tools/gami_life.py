"""Background villagers with original articulated poses, grounded and depth sorted."""
from gami_animals import box,overlaps
SLOTS={
 'mud_house':[('son',125,570,.51,'right'),('girl',215,570,.53,'left'),('elderwoman',860,565,.64,'left')],
 'poor':[('son',125,570,.51,'right'),('girl',215,570,.53,'left'),('elderwoman',860,565,.64,'left')],
 'road_side':[('son',125,570,.51,'right'),('girl',215,570,.53,'left'),('elderwoman',860,565,.64,'left')],
 'road_front':[('son',125,570,.51,'right'),('girl',245,590,.53,'left'),('elderwoman',1180,570,.64,'left')],
 'market':[('son',165,590,.51,'right'),('elderwoman',1120,590,.64,'left')],
 'well':[('girl',145,585,.53,'right'),('elderwoman',865,595,.64,'left')]}
def layout(sc,occupied):
    out=[]
    for role,x,y,z,face in SLOTS.get(sc['env'],[]):
        if role in sc['cast']:continue
        b=box(x,y,z,55,250)
        if role=='son':b=(b[0]-30,b[1],b[2],b[3])
        if role=='elderwoman':b=(b[0]-65,b[1]-35,b[2]+20,b[3])
        if any(overlaps(b,o) for o in occupied):continue
        occupied.append(b);out.append((role,x,y,z,face))
    return out
def pose(daily,slot,t):
    role,x,y,z,face=slot
    p=daily.v.make(t,daily.ROLES[role][0],(x,y),[],face)
    if role in ('son','elderwoman'):
        # A single small approach to his companion, not perpetual screen drift.
        start=x-30 if role=='son' else x+20
        q=daily.improved_motion.at(t,(start,y),[(.1,1.65,'walk',(x,y))] if role=='son' else [(.1,5.5,'walk',(x-65,y-35))],face,scale_fn=lambda y:z,width=.92)
        for key in ('female','palette'):
            if key in p:q[key]=p[key]
        p=q
    p.update(scale=z,body_width=.92,design_role=role,head_view=p['view'],face_time=t,mouth=0,happy=.35)
    if role in ('girl','son'):
        # Repeating playful arm movements, independent of dialogue.
        import math
        u=((t+.6*(role=='son'))%2.4)/2.4
        strength=math.sin(math.pi*u)**2
        a=p['arms'][0]['root']
        daily.reach(p,0,(a[0]-23,a[1]+20+8*math.sin(12*t)),strength*.85)
        p['hand_poses']={0:'open'}
    elif role=='elderwoman':
        import math
        p['head_angle']=.035*math.sin(t*1.6)
    return role,p
