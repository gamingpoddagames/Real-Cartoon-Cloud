"""Reuse original pinned village animal artwork without modifying its geometry."""
import village_animals as original
def ambient(c,env,t):
    if env not in ('mud_house','poor','road_side','road_front','market','well'):return
    animals=[('chicken',100,585,.85),('rooster',175,590,.9),('dog',1100,590,.85),('cat',1020,565,.8)]
    if env!='market':animals.extend([('cow',900,555,1.05),('goat',740,550,.95)])
    for kind,x,y,z in sorted(animals,key=lambda a:a[2]):
        if kind=='rooster':original.chicken(c,x,y,t,face=-1,scale=z,rooster=True)
        elif kind=='cow':original.cow(c,x,y,t,face=-1,scale=z)
        else:getattr(original,kind)(c,x,y,t,face=1,scale=z)
