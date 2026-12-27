"""Scene-aware placement of the unchanged original animal vector rigs."""
import math

# positions are ground contacts, not sprite centres. Conservative half-width
# and height of the existing artwork, in unscaled stage coordinates.
BOUNDS={'cow':(112,164),'goat':(72,110),'dog':(75,65),'cat':(60,55),'chicken':(38,48),'rooster':(43,57)}
def box(x,y,z,w,h):
    return (x-w*z-8,y-h*z-8,x+w*z+8,y+8)
def overlaps(a,b):
    return a[0]<b[2] and b[0]<a[2] and a[1]<b[3] and b[1]<a[3]
def reserve(sc):
    # Reserve the full route envelope so animals never pop out when a person walks past.
    xs=sc.get('positions',[])
    slots=[box(x,625,1.,65,250) for x in xs]
    for r in sc.get('gami_routes',[]):
        a,b=r['from'],r['to']
        slots.append((min(a[0],b[0])-80,min(a[1],b[1])-260,max(a[0],b[0])+80,max(a[1],b[1])+12))
    for _,(start,events) in sc.get('motion',{}).items():
        points=[start]+[pt for _,pt in events]
        if points and all(isinstance(p,(list,tuple)) and len(p)==2 for p in points):
            xx,yy=zip(*points)
            slots.append((min(xx)-80,min(yy)-260,max(xx)+80,max(yy)+12))
    return slots

# A pond, doorway or dense paddy is not an animal standing area.
# Keep livestock on the verge/yard, away from the central acting lane.
ZONES={
 'mud_house':[('cow',1055,595,.86,-1),('goat',340,585,.84,1),('chicken',105,635,.74,1),('rooster',205,642,.74,-1),('dog',1160,660,.68,-1),('cat',320,660,.65,1)],
 'poor':[('cow',1055,625,.86,-1),('goat',900,574,.84,1),('chicken',100,575,.74,1),('rooster',192,585,.74,-1),('dog',1185,654,.68,-1),('cat',315,575,.65,1)],
 'road_side':[('cow',1055,595,.86,-1),('goat',340,585,.84,1),('chicken',105,635,.74,1),('rooster',205,642,.74,-1),('dog',1160,660,.68,-1),('cat',320,660,.65,1)],
 'road_front':[('cow',1070,620,.86,-1),('goat',230,605,.84,1),('chicken',120,650,.74,1),('dog',1160,675,.68,-1)],
 'field':[('cow',1055,620,.86,-1),('goat',1160,575,.75,1)],
 'market':[('chicken',120,575,.72,1),('dog',1180,610,.68,-1),('cat',1020,575,.65,1)],
 'well':[('goat',240,595,.82,1),('chicken',120,620,.72,1),('dog',1165,650,.68,-1)]}
def layout(sc,occupied):
    out=[]
    for kind,x,y,z,face in ZONES.get(sc['env'],[]):
        b=box(x,y,z,*BOUNDS[kind])
        if any(overlaps(b,o) for o in occupied):continue
        occupied.append(b);out.append((kind,x,y,z,face))
    return out
def paint(c,a,t):
    import village_animals as original
    kind,x,y,z,face=a
    kwargs=dict(face=face,scale=z)
    if kind=='cow':kwargs['drink']=.20+.16*math.sin(t*.7)**2
    elif kind=='goat':kwargs['graze']=.30+.24*math.sin(t*.8)**2
    elif kind=='dog':kwargs['sniff']=.15+.18*math.sin(t*.9)**2
    if kind=='rooster':original.chicken(c,x,y,t,rooster=True,**kwargs)
    else:getattr(original,kind)(c,x,y,t,**kwargs)
