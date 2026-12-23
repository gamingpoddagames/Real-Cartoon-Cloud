"""Rural-only artwork layer over the original articulated Cairo rig."""
import math,random,hashlib
PROFILES={
'farmer':(1.02,1.12,1.15,.96,('#eee0b8','#80512e','#a67b42')),
'villager':(1.08,.91,.89,1.10,('#a1b9a0','#664b35','#425b43')),
'mother':(.96,1.08,1.04,.95,('#a74b36','#e2b36c','#76472e')),
'elderwoman':(.89,1.04,1.09,1.02,('#9b795b','#d4c5a2','#654d39')),
'son':(.91,.88,.94,1.02,('#d3a342','#637b52','#785435')),
'girl':(.90,.90,1.02,.96,('#b45e75','#e5c18a','#71504d'))}
def scenery(surface,env):
    import cairo
    s=cairo.ImageSurface(cairo.FORMAT_ARGB32,1280,720)
    c=cairo.Context(s);c.set_source_surface(surface,0,0);c.paint()
    def poly(points,col):
        c.set_source_rgb(*col);c.move_to(*points[0])
        for p in points[1:]:c.line_to(*p)
        c.close_path();c.fill()
    def line(points,col,w):
        c.set_source_rgb(*col);c.set_line_width(w);c.move_to(*points[0])
        for p in points[1:]:c.line_to(*p)
        c.stroke()
    rng=random.Random(82)
    if env=='field':
        # Perspective rice terraces with a clear foreground walking strip.
        for j in range(5):
            y=390+j*34
            poly([(0,y),(1280,y-18),(1280,y+14),(0,y+30)],(.38+j*.025,.55+j*.025,.18))
            line([(0,y+30),(1280,y+14)],(.65,.52,.26),4)
            for x in range(8,1280,19):
                yy=y+rng.randrange(4,24)
                for dx in (-5,0,5):
                    line([(x,yy),(x+dx,yy-10-j)],(.22,.42,.12),1.5)
    elif env in ('road_side','road_front','mud_house','poor'):
        # Woven village boundary fence, outside the central actor space.
        for x in list(range(12,235,24))+list(range(1080,1270,24)):
            poly([(x,515),(x+5,515),(x+5,445),(x,440)],(.42,.29,.15))
        for x0,x1 in ((8,230),(1080,1275)):
            for y in (460,485,505):line([(x0,y),(x1,y-5)],(.57,.40,.22),5)
    return s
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
            supervisor.scene(sc)
            if not sc.get('motion') and not sc.get('door_action'):
                n=len(sc['cast']);sc['positions']=[round(640+(j-(n-1)/2)*150) for j in range(n)]
        import gami_cast
        old_draw=daily.heritage.draw
        def draw(c,p,role):
            if role in gami_cast.CAST:return gami_cast.draw(c,p,role)
            return old_draw(c,p,role)
        daily.heritage.draw=draw
        original=daily.natural.appearance
        def appearance(story_id,role):
            base=original(story_id,role)
            if role not in PROFILES:return base
            h,w,fw,fh,cloth=PROFILES[role]
            seed=int(hashlib.sha256((story['id']+role).encode()).hexdigest()[:8],16)
            r=random.Random(seed)
            return dict(base,height=h*r.uniform(.96,1.04),width=w,face_width=fw,face_height=fh,cloth=cloth,hair_style=seed%3)
        daily.natural.appearance=appearance
        bg=daily.background
        import functools
        @functools.lru_cache(maxsize=32)
        def rural_background(kind,variant=0,period='day'):
            import gami_world
            return gami_world.background(kind,variant,period)
        daily.background=rural_background
    def frame(sc,t,cues,genre):
        if sc.get('_gami_art'):
            import cairo,gami_world,gami_cast
            period,weather=daily.nature.settings(sc)
            surface=gami_world.background(sc['env'],sc.get('_variant',0),period)
            c=cairo.Context(surface)
            import gami_animals
            gami_animals.ambient(c,sc['env'],t)
            daily.fact_visual(c,sc,t,cues)
            ps=daily.people(sc,t,cues)
            for route in sc.get('gami_routes',[]):
                role=route['role']
                if role not in ps or route['line']>=len(cues):continue
                cue=cues[route['line']]
                old=ps[role];origin=tuple(route['from']);dest=tuple(route['to'])
                base=old['scale'];width=old['body_width']
                def depth(y):return base*max(.55,min(1.25,1+(y-625)/420))
                # Restore the original ground-contact gait, with one scale for IK and paint.
                q=daily.improved_motion.at(t,origin,[(cue['start'],cue['end'],route.get('action','walk'),dest)],old['view'],scale_fn=depth,width=width)
                for key in ('female','palette','mouth','happy','body_width','design_role','appearance','face_time','royal'):
                    if key in old:q[key]=old[key]
                q['scale']=depth(q['y'])
                dx,dy=dest[0]-origin[0],dest[1]-origin[1]
                q['gami_yaw']=q['yaw']%360
                ps[role]=q
            for event in sc.get('comedy',[]):
                if event['action']!='fall' or event['line']>=len(cues):continue
                cue=cues[event['line']]
                u=(t-cue['start'])/max(.1,cue['end']-cue['start'])
                if not .2<u<1:continue
                for role,p in ps.items():
                    if role==event['role']:continue
                    p['surprise']=1;p['mouth']=.65;p['happy']=0
                    for i in (0,1):
                        root=p['arms'][i]['root']
                        daily.reach(p,i,(root[0]+(-1 if i==0 else 1)*35,root[1]-35),min(1,(u-.2)*8))
            active=next((i for i,cue in enumerate(cues) if cue['start']<=t<cue['end']),None)
            speaker=sc['rows'][active]['n'] if active is not None and active<len(sc['rows']) else None
            for role,p in ps.items():
                moving=any(r['role']==role and cues[r['line']]['start']<=t<cues[r['line']]['end'] for r in sc.get('gami_routes',[]) if r['line']<len(cues))
                target=speaker if speaker in ps and speaker!=role else next((n for n in ps if n!=role),None) if speaker==role else None
                if target and not moving:
                    other=ps[target];yaw=p.get('gami_yaw',p['yaw'])
                    desired=math.degrees(math.atan2(other['x']-p['x'],other['y']-p['y']))%360
                    delta=(desired-yaw+180)%360-180
                    p['head_yaw']=(yaw+max(-80,min(80,delta)))%360
                supervisor.pose(role,p,t,id(sc))
            supervisor.save()
            import gami_life
            ps=gami_life.populate(daily,sc,t,ps)
            for role,p in sorted(ps.items(),key=lambda item:item[1]['y']):
                x,y=p['x'],p['y'];angle=0;dy=0
                for event in sc.get('comedy',[]):
                    if event['role']!=role or event['line']>=len(cues):continue
                    cue=cues[event['line']]
                    u=(t-cue['start'])/max(.1,cue['end']-cue['start'])
                    if not 0<=u<=1:continue
                    if event['action']=='fall':
                        angle=-.18*math.sin(math.pi*min(1,u/.22)) if u<.22 else 1.48*min(1,((u-.22)/.35)**2)*min(1,(1-u)*4)
                        dy=-12*math.sin(math.pi*u)-35*math.sin(angle)
                        x+=55*max(0,u-.22)
                        for i in (0,1):
                            root=p['arms'][i]['root'];daily.reach(p,i,(root[0]+(-1 if i==0 else 1)*55,root[1]-20),min(1,u*5))
                    elif event['action']=='roll':
                        angle=math.tau*u;x+=110*math.sin(math.pi*u)
                    elif event['action']=='startle':
                        dy=-65*math.sin(math.pi*u);p['surprise']=1
                    elif event['action']=='laugh':
                        dy=-4*abs(math.sin(u*math.tau*5));p['happy']=1
                c.save();c.translate(x,y+dy);c.rotate(angle)
                scale=p['scale']
                c.scale(scale*p['body_width'],scale);c.translate(-p['x'],-p['y'])
                render_p=dict(p,legs=[dict(leg,joint=p.get('depth_knees',{}).get(i,leg['joint'])) for i,leg in enumerate(p['legs'])])
                gami_cast.draw(c,render_p,role);c.restore()
            surface.flush()
            return daily.subtitles.compose(surface,t,cues)
        return old_frame(sc,t,cues,genre)
    series.configure=configure;series.human_frame=frame
