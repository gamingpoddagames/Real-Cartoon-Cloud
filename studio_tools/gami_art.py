"""Gami-only composition adapter: original scenery, anatomy and ground-contact rigs."""
import math
from gami_animals import reserve,layout as animal_layout
from gami_life import layout as people_layout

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
    q=daily.improved_motion.at(t,origin,actions,p['view'],scale_fn=scale_at,width=width)
    for key in ('female','palette','mouth','happy','body_width','design_role','appearance','face_time','royal','hand_poses'):
        if key in p:q[key]=p[key]
    q['scale']=scale_at(q['y'])
    if q['motion'] in ('idle','bend'):
        # Retain the original acting gestures when the route is finished.
        for key in ('head_angle','tilt','blink','surprise'):
            if key in p:q[key]=p[key]
        if p['view']==q['view']:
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
        gami_world.paint(daily,c,sc,t,period,weather)
        village_animals.ACTIVE_EVENTS=sc.get('_animal_events',())
        daily.fact_visual(c,sc,t,cues)
        ps=daily.people(sc,t,cues)
        ps={n:route_pose(daily,sc,t,cues,p,n) for n,p in ps.items()}
        if sc['env']=='field':
            for p in ps.values():
                ground=gami_world.bund_y(p['x'])
                working=(p is ps.get('farmer') and t>2.5 and p.get('motion') not in ('walk','run','depth_walk'))
                if working:
                    ground+=min(1,max(0,(t-2.5)/1.2))*43
                    p['gami_work']=True
                dy=ground-p['y']
                cdy=lambda q:(q[0],q[1]+dy)
                for key in ('head','neck','shoulder'):
                    p[key]=cdy(p[key])
                for limb in p['arms']+p['legs']:
                    for key in ('root','joint','end','foot'):
                        if key in limb:limb[key]=cdy(limb[key])
                p['y']=ground
                p['depth_knees']={i:cdy(q) for i,q in p.get('depth_knees',{}).items()}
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
            animals=animal_layout(sc,occupied)
            extras=people_layout(sc,occupied)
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
            if p.get('gami_work'):
                for j in range(3):
                    u=(t*.85+j/3)%1
                    c.save();c.translate(x,y-2);c.scale(1,.24);c.set_source_rgba(.83,.91,.78,(1-u)*.55);c.set_line_width(1.5);c.arc(0,0,7+35*u,0,math.tau);c.stroke();c.restore()
            c.save();c.translate(x,y);c.scale(z*p['body_width'],z);c.translate(-x,-y)
            render_p=dict(p,legs=[dict(leg,joint=p.get('depth_knees',{}).get(i,leg['joint'])) for i,leg in enumerate(p['legs'])])
            if role=='farmer':
                render_p['arms']=[dict(a) for a in p['arms']]
                moving=p.get('motion') in ('walk','run','depth_walk')
                direction=-1 if p['view']=='left' else 1
                i=1 if direction>0 else 0
                root=render_p['arms'][i]['root']
                sx,sy=root[0],root[1]-5
                target=(sx+direction*(32 if moving else 26),sy+(4 if moving else 48))
                if p.get('gami_work'):
                    cycle=(1-math.cos(t*math.tau/2.1))/2
                    target=(sx+direction*(24+28*cycle),sy+12+58*cycle)
                daily.reach(render_p,i,target,1)
                render_p['hand_poses']=dict(render_p.get('hand_poses',{}), **{})
                render_p['hand_poses'][i]='closed'
                hx,hy=render_p['arms'][i]['end']
                if p.get('gami_work'):
                    angle=.30+1.10*cycle
                    dx=direction*math.cos(angle);dy=math.sin(angle)
                    ax,ay=hx-32*dx,hy-32*dy;bx,by=hx+105*dx,min(y-3,hy+105*dy)
                elif moving:
                    ax,ay=hx+direction*32,hy+4; bx,by=sx-direction*78,sy-10
                else:
                    ax,ay=hx,hy-20; bx,by=hx,y-4
                c.set_source_rgb(.37,.22,.10);c.set_line_width(5);c.move_to(ax,ay);c.line_to(bx,by);c.stroke()
                c.set_source_rgb(.29,.32,.33)
                c.move_to(bx-4,by-5);c.line_to(bx+direction*19,by-5);c.line_to(bx+direction*23,by+4);c.line_to(bx-5,by+4);c.close_path();c.fill()
            gami_cast.draw(c,render_p,role)
            story_acting.face_overlay(c,render_p)
            c.restore()
        if sc['env']!='hut_inside':daily.nature.lighting(c,period,weather,t)
        supervisor.save()
        c.identity_matrix()
        surface.flush()
        return daily.subtitles.compose(surface,t,cues)
    series.configure=configure;series.human_frame=frame
