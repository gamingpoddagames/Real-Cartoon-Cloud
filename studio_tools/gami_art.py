"""Gami-only composition adapter: original scenery, anatomy and ground-contact rigs."""
import math
from gami_animals import reserve,layout as animal_layout
from gami_life import layout as people_layout

def depth_step(t,origin,action,scale_at):
    from motion import pose,walk_progress,ik
    start,end,mode,target=action
    x,y=origin
    distance=target[1]-y
    direction=1 if distance>0 else -1
    yaw=0 if direction>0 else 180
    view='front' if direction>0 else 'back'
    progress=walk_progress(t,start,end)
    cy=y+distance*progress
    z=scale_at(cy)
    # Lock the number of strides for the entire shot, even as perspective changes.
    steps=max(4,round(abs(distance)/(23 if mode=='run' else 18)))
    phase=progress*steps
    feet=[]
    for i in range(2):
        last=2*math.floor((phase-i)/2)+i
        def landing(k):
            return y+distance*(0 if k<0 else 1 if k>=steps-2 else (k+1.43)/steps)
        u=min(1,phase-last)
        ground=landing(last-2)+(landing(last)-landing(last-2))*u*u*(3-2*u)
        lift=10*math.sin(math.pi*u)**2
        feet.append((x+(2*i-1)*16*direction*scale_at(ground)/z,cy+(ground-cy)/z-lift))
    p=pose(x,cy,yaw,yaw,t)
    p.update(view=view,head_view=view,depth_knees={},motion='depth_walk')
    # Feet retain world contacts. Only the projected calf and forearm shorten
    # when a limb swings along the viewing axis.
    envelope=math.sin(math.pi*min(1,phase,steps-phase)/2)**2
    stride=math.cos(math.pi*phase)*envelope
    sway=2.1*stride*direction
    bob=2.3*math.sin(math.pi*phase)**2
    p.update(depth_arms={},stride=stride)
    for name in ('head','neck','shoulder','hip'):
        a,b=p[name];p[name]=(a+sway,b+bob)
    for i,(fx,fy) in enumerate(feet):
        side=(2*i-1)*direction
        leg=p['legs'][i]
        # Rig in the actor's plane, then project the planted footprint.
        root=(leg['root'][0]+sway,p['hip'][1])
        lift=9*math.sin(math.pi*min(1,(phase-i)%2))**2
        knee,ankle,_=ik(root,(fx,cy-10-lift),40,38,(side,0))
        leg.update(root=root,joint=knee,end=ankle,foot=(fx,fy),planted=(phase-i)%2>=1)
        p['depth_knees'][i]=((root[0]+fx)/2,root[1]+.52*(fy-10-root[1]))
        arm=p['arms'][i]
        ax=x+sway+side*29;ay=p['shoulder'][1]+1
        swing=stride*(1-2*i)
        arm['root']=(ax,ay)
        arm['joint'],arm['end'],_=ik((ax,ay),(ax+side*11,ay+71),38,38,(side,0))
        p['depth_arms'][i]=dict(root=(ax,ay),
            joint=(ax+side*(10+2*swing),ay+35-3*swing*swing),
            end=(ax+side*(14-4*swing),ay+70-12*swing*swing-5*swing))
    p['feet']=feet;p['hands']=[a['end'] for a in p['arms']]
    return p

def tea_pose(p,t,cues,role,sign):
    from motion import pose,ik,ease
    x,y=p['x'],p['y']
    yaw=90 if sign==1 else 270
    body=pose(x,y+36,yaw,yaw,t)
    p.update({k:body[k] for k in ('head','neck','shoulder','hip','lean','arms','legs','yaw')})
    p.update(view='right' if sign==1 else 'left',motion='seated',depth_knees={},seated=sign,hand_poses={})
    # Sip on a listening beat. Keep the rim clear during this actor's lines.
    sip=0
    for q in cues:
        if q['speaker'] in ('narrator',role) or not q['start']<=t<q['end']:continue
        u=(t-q['start'])/max(.01,q['end']-q['start'])
        sip=ease(u,.08,.42)-ease(u,.62,.94)
    near=1 if sign>0 else 0
    # The inside rim pivots at the drawn lip. Transform the grip from this
    # same origin, so the wrist stays attached throughout the lift.
    angle=-.59*sip
    rx=x+sign*(42-27*sip+8*math.sin(math.pi*sip))
    ry=p['head'][1]+55-37*sip
    grip=(rx+sign*(5*math.cos(angle)-12*math.sin(angle)),
          ry+5*math.sin(angle)+12*math.cos(angle))
    for i,leg in enumerate(p['legs']):
        a,b=leg['root'];foot=(a+sign*(36 if i==near else 46),y)
        knee,end,_=ik((a,b),(foot[0],y-10),40,38,(sign,-1))
        leg.update(joint=knee,end=end,foot=foot,planted=True)
        arm=p['arms'][i];ax,ay=arm['root']
        goal=grip if i==near else (x+sign*31,y-60)
        arm['joint'],arm['end'],_=ik((ax,ay),goal,38,38,(-sign,1))
    p['hand_poses'][near]='grip'
    p['cup']=(rx,ry,sign,sip,t,role)
    p['head_angle']=0
    p['feet']=[leg['foot'] for leg in p['legs']]
    p['hands']=[a['end'] for a in p['arms']]

def stool(c,p):
    c.save();c.translate(p['x'],p['y']);c.scale(p['seated'],1)
    c.set_source_rgb(.30,.145,.062)
    for x in (-24,16):c.rectangle(x,-42,7,44)
    c.rectangle(-25,-18,45,5);c.rectangle(-32,-105,7,66);c.fill()
    c.set_source_rgb(.62,.33,.13);c.rectangle(-32,-49,64,9);c.fill()
    c.restore()

def teacup(c,cup):
    from gami_cast import DESIGN,sh,el,curve,INK
    x,y,sign,sip,t,role=cup
    skin,dark=DESIGN[role][:2]
    c.save();c.translate(x,y);c.scale(sign,1);c.rotate(-.59*sip)
    c.set_line_width(3);c.set_source_rgb(.95,.88,.65)
    c.arc(21,9,6,-math.pi*.6,math.pi*.6);c.stroke()
    sh(c,[('M',0,0),('L',22,0),('L',19,17),('Q',12,21,4,17),('Z',)],'#fff2c7',INK,1)
    curve(c,[('M',2,5),('Q',11,7,21,5)],'#267970',2.8)
    el(c,11,0,11,1.8,'#fffce5',INK,.8)
    el(c,11,.2,9,1.1,'#945024')
    # Thumb and fingers wrap in front of the mug, with the palm behind it.
    el(c,4,13,6,6,skin,dark,.8)
    for j in range(3):
        yy=9+j*3
        sh(c,[('M',3,yy),('Q',14,yy-2,13-j,yy+1),('Q',12,yy+3,3,yy+3)],skin,dark,.65)
    for j in range(2):
        c.move_to(8+j*6,-3);c.rel_curve_to(6*math.sin(t*4+j),-6,-6,-10,0,-17)
        c.set_line_width(1);c.set_source_rgba(1,1,.95,.65*(1-sip));c.stroke()
    c.restore()

def route_pose(daily,sc,t,cues,p,role):
    routes=sorted((r for r in sc.get('gami_routes',[]) if r['role']==role),key=lambda r:r['line'])
    if not routes:return p
    # Match speech by actual row text, not a positional index that can include a laugh.
    def cue_for(r):
        row=sc['rows'][r['line']]
        return next((q for q in cues if q['speaker']==row['n'] and q.get('text')==row['en']),None)
    actions=[]
    for r in routes:
        cue=cue_for(r)
        if cue:actions.append((cue['start'],cue['end'],r['action'],tuple(r['to'])))
    if not actions:return p
    model_scale=daily.ROLES[role][1]*p.get('appearance',{}).get('height',1)
    width=p['body_width']
    def scale_at(y):return model_scale*max(.58,min(1.15,1+(y-625)/420))
    origin=tuple(routes[0]['from'])
    # Use the same perspective scale in the inverse-kinematics and paint transforms.
    q=None
    previous=origin
    for action in actions:
        start,end,mode,target=action
        if (start<=t<end or (action==actions[-1] and t>=end)) and previous[0]==target[0] and previous[1]!=target[1]:
            q=depth_step(min(t,end),previous,action,scale_at)
            if t>=end:
                q.update(motion='idle',blink=p.get('blink',0))
            break
        previous=target
    if q is None:q=daily.improved_motion.at(t,origin,actions,p['view'],scale_fn=scale_at,width=width)
    for key in ('female','palette','mouth','happy','body_width','design_role','appearance','face_time','royal','hand_poses'):
        if key in p:q[key]=p[key]
    q['scale']=scale_at(q['y'])
    if q['motion'] in ('idle','bend'):
        # Retain the original acting gestures when the route is finished.
        for key in ('head_angle','tilt','blink','surprise'):
            if key in p:q[key]=p[key]
        if p['view']==q['view'] and 'depth_arms' not in q:
            for i,a in enumerate(p['arms']):
                root=q['arms'][i]['root'];end=a['end'];old=a['root']
                daily.reach(q,i,(root[0]+end[0]-old[0],root[1]+end[1]-old[1]),1)
    return q

def gaze(ps,t,cues):
    active=next((q for q in cues if q['start']<=t<q['end'] and q.get('kind')!='laugh'),None)
    speaker=active['speaker'] if active else None
    views={'front':0,'right':90,'back':180,'left':270}
    for role,p in ps.items():
        p['head_view']=p['view']
        p['head_yaw']=p.get('yaw',views[p['view']])
        if p.get('motion') in ('walk','run','depth_walk','turn','pivot'):continue
        target=speaker if speaker in ps and speaker!=role else None
        if speaker==role and len(ps)>1:
            target=min((n for n in ps if n!=role),key=lambda n:math.hypot(ps[n]['x']-p['x'],ps[n]['y']-p['y']))
        if target is None:continue
        other=ps[target]
        desire=math.degrees(math.atan2(other['x']-p['x'],other['y']-p['y']))%360
        wanted=min(views,key=lambda v:abs((views[v]-desire+180)%360-180))
        delta=abs((views[wanted]-views[p['view']]+180)%360-180)
        # Do not flip a skull 180 degrees on a stationary shoulder.
        if delta<=90:
            p['head_view']=wanted
            base=p.get('yaw',views[p['view']]);turn=max(-65,min(65,(desire-base+180)%360-180))
            if active:
                u=min(1,max(0,(t-active['start'])/.28),max(0,(active['end']-t)/.28))
                turn*=u*u*(3-2*u)
            p['head_yaw']=(base+turn)%360

def field_pose(p,farmer,t,cues,working_start=False):
    from gami_world import bund_y
    from motion import ease,pose
    import copy
    p=copy.deepcopy(p)
    moving=p.get('motion') in ('walk','run','depth_walk','turn','pivot')
    arrival=max((q['end'] for q in cues if q['speaker']=='narrator' and q['start']<.5),default=2.5)
    if working_start:arrival=-1.83
    entry=ease(t,arrival+.32,arrival+1.38) if farmer and not moving else 0.
    x=p['x'];ground=bund_y(x)+entry*48
    dy=ground-p['y']
    def shift(pt):return (pt[0],pt[1]+dy)
    for key in ('head','neck','shoulder','hip'):
        p[key]=shift(p[key])
    for limb in p['arms']+p['legs']:
        for key in ('root','joint','end','foot'):
            if key in limb:limb[key]=shift(limb[key])
    for key in ('hands','feet'):
        if key in p:p[key]=[shift(pt) for pt in p[key]]
    p['y']=ground
    p['depth_knees']={i:shift(q) for i,q in p.get('depth_knees',{}).items()}
    if entry:
        elapsed=max(0,t-arrival-1.38)
        phase=(elapsed/2.25)%1
        lift=ease(phase,0,.32)-ease(phase,.32,.59)
        dig=ease(phase,.34,.60)-ease(phase,.71,1)
        bend=.13*lift+.53*dig
        body=pose(x,ground,p['yaw'],p['yaw'],t,bend=bend)
        for key in ('head','neck','shoulder','hip','lean','arms','legs','feet','hands','bend'):
            p[key]=body[key]
        p.update(depth_knees={},gami_work=True,entry=entry,lift=lift,dig=dig,phase=phase)
        if entry<1:
            for i,leg in enumerate(p['legs']):
                # Lift alternating feet when stepping off the bank.
                from motion import ik
                rise=13*math.sin(math.pi*min(1,max(0,entry*2-i)))
                foot=leg['foot'];leg['foot']=(foot[0],foot[1]-rise)
                leg['joint'],leg['end'],_=ik(leg['root'],(foot[0],foot[1]-10-rise),40,38,(1,0))
                leg['planted']=False
    return p

def hoe(p):
    """Solve both hands on one rigid shaft in the actor's local space."""
    from motion import ik
    sign=-1 if math.sin(math.radians(p['yaw']))<0 else 1
    near=1 if sign>0 else 0
    sx,sy=p['shoulder'];y=p['y']
    moving=p.get('motion') in ('walk','run','depth_walk','turn','pivot')
    lift=p.get('lift',0);dig=p.get('dig',0)
    if moving:
        angle=math.radians(9)
        dx,dy=-sign*math.cos(angle),-math.sin(angle)
        bx,by=sx+dx*91,sy-9+dy*91
        grip=133
    else:
        angle=math.pi/2-1.31*lift-.67*dig
        dx,dy=sign*math.cos(angle),math.sin(angle)
        grip=113
        bx=sx+sign*(33-5*lift-12*dig)+dx*grip
        by=y-3-99*lift-10*math.sin(math.pi*lift)-15*dig
    p['hand_poses']=dict(p.get('hand_poses',{}))
    for i in (near,1-near):
        if i!=near and not p.get('gami_work'):continue
        distance=grip if i==near else grip-29
        a=p['arms'][i]
        # Intersect the handle with the reach circle so wrists never float.
        rx,ry=a['root']
        along=(bx-rx)*dx+(by-ry)*dy
        normal=(bx-rx)*dy-(by-ry)*dx
        span=math.sqrt(max(0,75.95**2-normal**2))
        distance=min(146,max(along-span,min(along+span,distance)))
        target=(bx-dx*distance,by-dy*distance)
        a['joint'],a['end'],_=ik(a['root'],target,38,38,(-sign,.7))
        p['hand_poses'][i]='grip'
    p['hoe']=(bx,by,dx,dy,sign)

def paint_hoe(c,p):
    bx,by,dx,dy,sign=p['hoe']
    c.save();c.translate(bx,by);c.rotate(math.atan2(dy,dx))
    c.scale(1,sign if dy>=0 else -sign)
    c.set_line_cap(1)
    for width,color,offset in [(6,(.26,.15,.08),0),(4,(.64,.39,.17),0),(1,(.94,.7,.36),-1)]:
        c.set_line_width(width);c.set_source_rgb(*color)
        c.move_to(-148,offset);c.line_to(0,offset);c.stroke()
    c.set_source_rgb(.17,.22,.23);c.move_to(-7,-4);c.line_to(3,-4)
    c.line_to(3,7);c.line_to(-1,25);c.line_to(-17,25);c.line_to(-7,6);c.close_path();c.fill()
    c.set_source_rgb(.63,.72,.71);c.set_line_width(2);c.move_to(-16,24);c.line_to(-2,24);c.stroke()
    c.restore()

def water_contact(c,p):
    if p['entry']<.55:return
    x,y=p['x'],p['y'];bx,by,*_=p['hoe']
    age=(p['phase']-.57)%1
    c.save()
    c.set_source_rgba(.38,.69,.64,.84);c.rectangle(x-24,y-6,48,12);c.fill()
    for a,b,u in [(x,y,p['phase']),(bx,y,age)]:
        if a==bx and age>.44:continue
        for lag in (0,.12):
            radius=(u+lag)%1
            c.save();c.translate(a,b);c.scale(1,.21)
            c.set_source_rgba(.96,1,.83,.8*(1-radius))
            c.set_line_width(2);c.arc(0,0,11+55*radius,0,math.tau);c.stroke();c.restore()
    if age<.21:
        q=age/.21
        for i in range(8):
            c.arc(bx+(i-3.5)*10*q,y-(14+7*(i%3))*4*q*(1-q),1.9*(1-q),0,math.tau)
            c.set_source_rgba(.85,1,.93,.9);c.fill()
    c.restore()

def keepsake(c,x,y,z,gift):
    """A child's folded drawing, revealed again in the last shot."""
    c.save();c.translate(x,y);c.scale(z,z);c.rotate(-.052)
    def line(points,col,w=2):
        c.set_source_rgb(*col);c.set_line_width(w);c.move_to(*points[0])
        for pt in points[1:]:c.line_to(*pt)
        c.stroke()
    def dot(x,y,r,col):
        c.set_source_rgb(*col);c.arc(x,y,r,0,math.tau);c.fill()
    ink=(.20,.15,.17)
    c.set_line_cap(1)
    c.set_source_rgba(.09,.06,.04,.32);c.rectangle(-78,-56,164,124);c.fill()
    c.set_source_rgb(1,.965,.8);c.rectangle(-82,-61,164,122);c.fill()
    line([(0,-60),(0,60)],(.93,.85,.67),.8)
    for j in range(4):
        line([(-73,41+j*2),(-38,38+j*2),(9,42+j*2),(73,37+j*2)],(.39,.65,.22),1.3)
    dot(-47,-32,16,(1,.69,.03))
    for a,b in [(5,-40),(29,-28),(63,-39),(-18,-19)]:
        line([(a-4,b),(a+4,b)],(.98,.54,.03))
        line([(a,b-4),(a,b+4)],(.98,.54,.03))
    for j,(a,b,col) in enumerate([(-35,0,(.73,.14,.1)),(-4,13,(.94,.34,.57)),(30,0,(.04,.46,.39))][:3 if gift else 2]):
        dot(a,b-3,10,ink);dot(a,b,9,(.92,.67,.38))
        for dx in (-3,3):dot(a+dx,b-1,1,ink)
        line([(a-4,b+3),(a,b+5),(a+4,b+3)],ink,1)
        for d in (-1,1):
            line([(a+3*d,29),(a+5*d,41)],ink)
            line([(a,b+11),(a+16*d,19)],ink)
        line([(a,b+10),(a,27)],col,9)
        if j<2:
            line([(a,b+12),(a-8,29),(a+8,29),(a,b+12)],col,3)
    if gift:
        for a,b in [(48,14),(58,15),(53,6)]:
            dot(a,b,5,(.75,.34,.04));dot(a,b,1.7,(1,.91,.67))
    c.restore()

def purse(c,x,y,angle):
    c.save();c.translate(x,y);c.rotate(angle)
    c.set_source_rgb(.99,.9,.66);c.rectangle(-10,-15,19,10);c.fill()
    c.set_source_rgb(.64,.072,.066);c.rectangle(-17,-10,34,21);c.fill_preserve()
    c.set_source_rgb(.29,.09,.05);c.set_line_width(1.6);c.stroke()
    c.move_to(-17,-9);c.line_to(0,3);c.line_to(17,-9)
    c.set_source_rgb(.91,.21,.13);c.fill()
    c.set_source_rgb(1,.76,.14);c.arc(0,1,2.6,0,math.tau);c.fill()
    c.restore()

def purse_action(c,sc,ps,t,cues):
    from motion import ease,ik
    action=sc['wallet']
    def beat(i):
        q=next((q for q in cues if q.get('text')==sc['rows'][i]['en']),cues[i])
        return max(0,min(1,(t-q['start'])/max(.01,q['end']-q['start'])))
    def grip(role,sign,x,y):
        p=ps[role];z=p['scale'];w=z*p['body_width']
        i=int(sign>0);a=p['arms'][i]
        goal=(p['x']+(x-p['x'])/w,p['y']+(y-p['y'])/z)
        a['joint'],a['end'],_=ik(a['root'],goal,38,38,(-sign,1))
        p.setdefault('hand_poses',{})[i]='grip'
        hx,hy=a['end']
        return p['x']+(hx-p['x'])*w,p['y']+(hy-p['y'])*z
    if action=='gift':
        u=beat(0);v=beat(2)
        return None,ease(u,.1,.7)*(1-ease(v,.76,1))
    p=ps['villager']
    if action=='find':
        side=1 if p['view']=='right' else -1
        x=p['x']+side*55;y=p['y']-95*p['scale']
        c.set_source_rgb(.31,.16,.06)
        for a in (x-24,x+18):c.rectangle(a,y+11,7,p['y']-y-11)
        c.fill();c.set_source_rgb(.56,.29,.1);c.rectangle(x-34,y+11,68,10);c.fill()
        u=beat(2);reach=ease(u,0,.31);lift=ease(u,.32,.77)
        hx,hy=grip('villager',side,p['x']+side*(28+17*reach),y+15*(1-reach)-43*lift)
        return (x+(hx+side*10-x)*reach,y+(hy-y)*reach,-side*.13*lift),0
    u=beat(3);v=beat(4)
    a,b=ps['villager'],ps['mother']
    mid=(a['x']+b['x'])/2
    y=(a['y']+b['y'])/2-117
    extend=ease(u,.02,.47);release=ease(u,.62,1)
    ax,ay=grip('villager',1,a['x']+34+extend*(mid-10-a['x']-34)-release*18,y+release*28)
    bx,by=grip('mother',-1,b['x']-33+extend*(mid+10-b['x']+33)+release*15,y+27*(1-extend)+3*math.sin(v*4))
    transfer=ease(u,.46,.61)
    show=ease(beat(2),.04,.37)*(1-ease(beat(2),.79,1))
    return (ax+10+(bx-ax-20)*transfer,ay+(by-ay)*transfer,.07),show

def install(series):
    daily=series.daily
    import gami_quality
    supervisor=gami_quality.Supervisor()
    old_config=series.configure;old_frame=series.human_frame
    def configure(story,kind):
        old_config(story,kind)
        if story.get('series_profile')!='gami':return
        for sc in story['scenes']:
            sc['_gami_art']=True
            # Keep route endpoints and door blocking; centre generic dialogue slots.
            if not sc.get('door_action'):
                n=len(sc['cast'])
                slots=[round(640+(j-(n-1)/2)*180) for j in range(n)]
                # The generic script compiler's default 260..1020 endpoints
                # are not conversational positions. Use a shared acting lane.
                if sc.get('wallet')=='return':slots=[580,700]
                sc['positions']=slots
                for route in sc.get('gami_routes',[]):
                    sc['positions'][sc['cast'].index(route['role'])]=route['to'][0]
            supervisor.scene(sc)
    def frame(sc,t,cues,genre):
        if not sc.get('_gami_art'):return old_frame(sc,t,cues,genre)
        import cairo,gami_world,gami_animals,gami_life,gami_cast
        import village_animals,story_acting
        period,weather=daily.nature.settings(sc)
        surface=cairo.ImageSurface(cairo.FORMAT_ARGB32,1280,720)
        c=cairo.Context(surface)
        # A restrained 2D dolly/pan, not a fabricated 3D camera orbit.
        # No crop on walk beats; slowly tighten after the narration.
        first=next((q for q in cues if q['speaker']=='narrator'),None)
        z=1.0;pan=0.0
        if first and t>first['end']:
            u=min(1,max(0,(t-first['end'])/1.5));z=1+.037*u*u*(3-2*u)
            shot=next((q for q in cues if q['start']<=t<q['end']),None)
            if shot and shot['speaker'] in sc['cast']:
                sx=sc['positions'][sc['cast'].index(shot['speaker'])]
                fade=min(1,max(0,(t-shot['start'])/.6),max(0,(shot['end']-t)/.6))
                pan=max(-12,min(12,(640-sx)*.08))*u*fade*fade*(3-2*fade)
        c.translate(640+pan,580);c.scale(z,z);c.translate(-640,-580)
        if sc.get('seated'):
            c.translate(640,527);c.scale(1.48,1.48);c.translate(-640,-527)
        if sc.get('wallet') in ('find','return'):
            c.translate(640,397);c.scale(1.61,1.61);c.translate(-640,-520)
        gami_world.paint(daily,c,sc,t,period,weather)
        village_animals.ACTIVE_EVENTS=sc.get('_animal_events',())
        daily.fact_visual(c,sc,t,cues)
        ps=daily.people(sc,t,cues)
        ps={n:route_pose(daily,sc,t,cues,p,n) for n,p in ps.items()}
        if sc['env']=='field':
            ps={n:field_pose(p,n=='farmer',t,cues,sc.get('working_start',False)) for n,p in ps.items()}
        for role,p in ps.items():
            if role in sc.get('seated',[]):
                tea_pose(p,t,cues,role,1 if p['x']<=640 else -1)
            elif role=='farmer' and sc['env']=='field':hoe(p)
        item_pose,reveal=purse_action(c,sc,ps,t,cues) if sc.get('wallet') else (None,0)
        gaze(ps,t,cues)
        for event in sc.get('comedy',[]):
            if event['action'] not in ('startle','laugh') or event['role'] not in ps:continue
            row=sc['rows'][event['line']]
            cue=next((q for q in cues if q['speaker']==row['n'] and q.get('text')==row['en'] and q['start']<=t<q['end']),None)
            if cue:
                p=ps[event['role']]
                u=(t-cue['start'])/max(.1,cue['end']-cue['start'])
                strength=math.sin(math.pi*u)**2
                if event['action']=='laugh':p['happy']=strength;p['head_angle']=.06*strength*math.sin(18*t)
                else:p['surprise']=strength
        for role,p in ps.items():
            supervisor.pose(role,p,t,id(sc))
        # Plan once per shot, including all movement envelopes. No animal can
        # blink out or change size when an actor crosses the stage.
        if '_gami_population' not in sc:
            occupied=reserve(sc)
            site=dict(sc,env=sc.get('gami_location',sc['env']))
            animals=animal_layout(site,occupied)
            extras=people_layout(site,occupied)
            sc['_gami_population']=(animals,extras)
        animals,extras=sc['_gami_population']
        entries=[(a[2],0,a) for a in animals]
        entries.extend((p['y'],1,(n,p)) for n,p in ps.items())
        for slot in extras:
            n,p=gami_life.pose(daily,slot,t)
            supervisor.pose('ambient_'+n,p,t,id(sc))
            entries.append((p['y'],1,(n,p)))
        for _,kind,item in sorted(entries,key=lambda e:e[0]):
            if kind==0:gami_animals.paint(c,item,t);continue
            role,p=item;x,y=p['x'],p['y'];z=p['scale']
            c.save();c.translate(x,y);c.scale(z*p['body_width'],z);c.translate(-x,-y)
            render_p=dict(p,legs=[dict(leg,joint=p.get('depth_knees',{}).get(i,leg['joint'])) for i,leg in enumerate(p['legs'])])
            if 'seated' in render_p:stool(c,render_p)
            if 'hoe' in render_p:paint_hoe(c,render_p)
            gami_cast.draw(c,render_p,role)
            story_acting.face_overlay(c,render_p)
            if 'cup' in render_p:teacup(c,render_p['cup'])
            if p.get("gami_work"):water_contact(c,p)
            c.restore()
        if item_pose:purse(c,*item_pose)
        if reveal:
            c.save();c.identity_matrix()
            c.set_source_rgba(.11,.07,.02,.46*reveal);c.paint()
            keepsake(c,640,327,3.8*reveal,sc['wallet']=='gift')
            c.restore()
        if sc['env']!='hut_inside':daily.nature.lighting(c,period,weather,t)
        supervisor.save()
        c.identity_matrix()
        surface.flush()
        return daily.subtitles.compose(surface,t,cues)
    old_poster=daily.poster_scene
    def poster(sc,t,cues):
        if sc.get('wallet')=='return':
            return frame(sc,t,cues,'village folklore')
        return old_poster(sc,t,cues)
    daily.poster_scene=poster
    series.configure=configure;series.human_frame=frame
