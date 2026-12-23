"""Ambient villagers on the original human pose engine."""
import math
def populate(daily,sc,t,ps):
    if sc['env'] not in ('road_side','road_front','market','mud_house','poor','well'):return ps
    result=dict(ps)
    for i,(role,x,y) in enumerate((('son',155,555),('girl',235,555),('elderwoman',1080,550))):
        if role in ps:continue
        model=daily.ROLES[role][0]
        dx=18*math.sin(t*.8+i) if role!='elderwoman' else 0
        p=daily.v.make(t,model,(x+dx,y),[],'right' if i==0 else 'left')
        p.update(scale=.48 if role!='elderwoman' else .56,body_width=1.,design_role=role,face_time=t,mouth=0,happy=.5)
        result[role]=p
    return result
