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
        if any(overlaps(b,o) for o in occupied):continue
        occupied.append(b);out.append((role,x,y,z,face))
    return out
def pose(daily,slot,t):
    role,x,y,z,face=slot
    p=daily.v.make(t,daily.ROLES[role][0],(x,y),[],face)
    p.update(scale=z,body_width=.92,design_role=role,head_view=face,face_time=t,mouth=0,happy=.35)
    return role,p
