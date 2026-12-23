"""Original rural artwork; only joint and hand primitives are shared."""
from andare_adult import sh,el,ln,limb,hand,INK
import math
CAST={
'farmer':('#ad7145','#78472e','#30251e','#e8d5a6','#84613e',1.12,False),
'villager':('#c18b58','#925b39','#29231f','#718d83','#344f54',.91,False),
'mother':('#c58c61','#935b3e','#30231e','#b95c42','#806044',1.03,True),
'elderwoman':('#b98259','#875438','#c9c2b4','#827a55','#b6a58b',.93,True),
'son':('#d4a071','#a06a45','#352820','#d9a342','#72563c',.78,False),
'girl':('#d2a078','#a16a48','#30251f','#b96983','#596e82',.78,True)}
def draw(c,p,role):
    S,D,H,T,L,b,female=CAST[role]
    yaw=p.get('gami_yaw',{'front':0,'right':90,'back':180,'left':270}.get(p['view'],0))%360
    direction=int((yaw+22.5)//45)%8
    side=direction in (1,2,3,5,6,7);back=direction in (3,4,5);sign=-1 if direction in (5,6,7) else 1
    diagonal=direction%2==1
    # A single orientation controls both the body silhouette and face.
    profile=direction in (2,6)
    far=0 if sign==1 else 1;near=1-far
    c.save()
    for i in (far,near):
        leg=p['legs'][i];limb(c,leg['root'],leg['joint'],leg['end'],(11*b,8*b,6*b),S)
        c.save();c.translate(*leg['foot']);c.scale(sign if side else 1,1)
        sh(c,[('M',-7,-12),('Q',3,-15,6,-7),('Q',20,-6,16,1),('Q',2,5,-8,0),('Z',)],S,INK,1);c.restore()
    def arm(i):
        a=p['arms'][i];limb(c,a['root'],a['joint'],a['end'],(10*b,8*b,5.8*b),D if side and i==far else S)
        hand(c,a['end'],a['joint'],1 if i==0 else -1,p.get('hand_poses',{}).get(i,'relaxed'),S,profile=side,scale=.9)
    arm(far)
    sh(c,[('M',p['neck'][0]-8,p['neck'][1]-12),('L',p['neck'][0]+8,p['neck'][1]-12),('L',p['shoulder'][0]+10,p['shoulder'][1]+8),('L',p['shoulder'][0]-10,p['shoulder'][1]+8),('Z',)],S,INK,1)
    c.save();c.translate(*p['shoulder']);c.scale(sign if side else 1,1)
    w=(29 if diagonal else 24 if profile else 34)*b
    hem=115 if female else 104 if role=='farmer' else 121
    sh(c,[('M',-w,58),('Q',-w-8,90,-w-4,hem),('Q',0,hem+7,w+5,hem),('Q',w+8,90,w,58),('Z',)],L,INK,1.3)
    for k in (-1,0,1):sh(c,[('M',k*w*.5,65),('Q',k*w*.7,90,k*w*.9,hem)],None,'#493b30',1)
    sh(c,[('M',-w+4,-8),('Q',0,-19,w-4,-8),('Q',w+6,8,w,32),('Q',w+9,52,w+2,66),('Q',0,74,-w-2,66),('Q',-w-7,32,-w+4,-8),('Z',)],S if role=='farmer' else T,INK,1.4)
    if role=='farmer':
        sh(c,[('M',-w+3,-9),('Q',-w+13,-16,-w+20,-8),('L',-w+12,49),('Q',-w+5,54,-w-3,48),('Z',)],T,INK,1)
    elif female:
        sh(c,[('M',-w+4,5),('Q',0,22,w-4,5)],None,'#e6bd8a',2)
    else:
        ln(c,[(0,4),(0,60)],'#344f54',1.3)
        for y in (17,32,47):el(c,0,y,1.8,2,'#e9d6ae')
    c.restore();arm(near)
    direction=int((p.get('head_yaw',yaw)+22.5)//45)%8
    side=direction in (1,2,3,5,6,7);back=direction in (3,4,5);sign=-1 if direction in (5,6,7) else 1
    diagonal=direction%2==1;profile=direction in (2,6)
    c.save();c.translate(*p['head']);c.scale(sign if side else 1,1)
    rw=(24 if diagonal else 22 if side else 26)*b;rh=29 if role!='villager' else 34
    if female:el(c,-rw*.8,9,14,16,H,INK,1)
    if back:
        el(c,0,0,rw,rh,H,INK,1.3)
        if diagonal:
            sh(c,[('M',rw*.65,-12),('Q',rw+5,0,rw,12),('Q',rw*.7,25,rw*.35,28),('L',rw*.48,9),('Z',)],S,INK,.8)
            el(c,rw*.62,5,4,7,S,D,.8)
        for k in (-1,0,1):sh(c,[('M',k*rw*.35,-rh+5),('Q',k*rw*.5,0,k*rw*.4,rh-5)],None,'#594438',.8)
    else:
        sh(c,[('M',-rw,-15),('Q',-rw,-rh-8,0,-rh),('Q',rw,-rh,rw,-8),('Q',rw+2,1,rw+(8 if profile else 3 if diagonal else 0),7),('Q',rw+2,12,rw,15),('Q',rw*.8,rh,0,rh),('Q',-rw,rh-3,-rw,-15),('Z',)],S,INK,1.4)
        el(c,-rw*.8,5,5,8,S,D,1)
        for x in ([rw*.48] if profile else [-rw*.12,rw*.57] if diagonal else [-rw*.43,rw*.43]):
            sh(c,[('M',x-7,-7),('Q',x,-11,x+7,-7)],None,H,2)
            blink=abs(math.sin(p.get('face_time',0)*1.3+1.1))>.997
            if blink:ln(c,[(x-4,-1),(x+4,-1)],H,1.2)
            else:
                el(c,x,-1,4.5,3.2+1.5*p.get('surprise',0),'#fff4df',INK,.7);el(c,x+1,-1,1.8,2.5,H)
        mx=rw*.68 if profile else rw*.42 if diagonal else 0
        if not profile:
            nx=rw*.37 if diagonal else 0
            sh(c,[('M',nx,1),('Q',nx+5,7,nx+2,10)],None,D,1.3)
        if role=='farmer':
            sh(c,[('M',mx-8,10),('Q',mx-4,7,mx,10),('Q',mx+4,7,mx+8,10),('L',mx+7,12),('Q',mx,10,mx-7,12),('Z',)],H,None)
        opening=max(0,min(1,p.get('mouth',0)))
        if opening>.15:el(c,mx,19,5,1+3*opening,'#633b31',INK,.6)
        else:sh(c,[('M',mx-6,18),('Q',mx,20+3*p.get('happy',0),mx+6,18)],None,'#633b31',1.2)
        sh(c,[('M',-rw,-12),('Q',-rw-4,-rh-10,0,-rh-5),('Q',rw+5,-rh-5,rw,-12),('Q',rw*.3,-rh+3,-rw*.6,-rh+7),('Z',)],H,INK,1)
    if role=='farmer':
        sh(c,[('M',-rw-2,-23),('Q',0,-rh-13,rw+3,-23),('L',rw+2,-16),('Q',0,-26,-rw-2,-16),('Z',)],T,INK,1)
    c.restore();c.restore()
