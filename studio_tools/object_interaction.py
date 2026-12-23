"""Opt-in door interaction using original human rig and Cairo scene compositor."""
import math
def state(sc,t,cues):
    cfg=sc.get('door_action')
    if not cfg:return None
    q=cues[cfg['line']]
    u=max(0,min(1,(t-q['start'])/max(.1,q['end']-q['start'])))
    p=max(0,min(1,(u-.30)/.48));p=p*p*(3-2*p)
    return cfg,u,p if cfg['action']=='open' else 1-p
def install(series):
    daily=series.daily
    old_config=series.configure
    old_frame=series.human_frame
    def configure(story,kind):
        old_config(story,kind)
        if kind!='andare':return
        visual=daily.fact_visual; people=daily.people
        def draw(c,sc,t,cues):
            result=visual(c,sc,t,cues)
            st=state(sc,t,cues)
            if not st:return result
            cfg,u,p=st
            x=cfg.get('x',850);y=625;w=150;h=255
            def rect(x,y,w,h,rgb):
                c.set_source_rgb(*rgb);c.rectangle(x,y,w,h);c.fill()
            rect(x-12,y-h-12,w+24,h+12,(.32,.21,.13))
            rect(x,y-h,w,h,(.13,.10,.08))
            edge=x+w*math.cos(p*1.35)
            c.move_to(x,y-h);c.line_to(edge,y-h+25*p);c.line_to(edge,y-25*p);c.line_to(x,y);c.close_path()
            c.set_source_rgb(.53,.33,.18);c.fill_preserve();c.set_source_rgb(.25,.15,.08);c.set_line_width(3);c.stroke()
            for f in (.25,.5,.75):
                xx=x+(edge-x)*f;c.move_to(xx,y-h+25*p*f);c.line_to(xx,y-25*p*f);c.stroke()
            c.set_source_rgb(.83,.66,.31);c.arc(x+(edge-x)*.86,y-110,5,0,math.tau);c.fill()
            return result
        def poses(sc,t,cues):
            ps=people(sc,t,cues);st=state(sc,t,cues)
            if not st:return ps
            cfg,u,p=st
            if .12<u<.9:
                actor=ps[cfg['role']]
                x=cfg.get('x',850)+150*math.cos(p*1.35)*.86;y=515
                # Convert world target to original rig coordinates before IK.
                sx=actor['scale']*actor['body_width'];sy=actor['scale']
                target=(actor['x']+(x-actor['x'])/sx,actor['y']+(y-actor['y'])/sy)
                hand=1 if actor['view']=='right' else 0
                weight=min(1,(u-.12)/.18,(.9-u)/.12)
                series.reach(actor,hand,target,weight)
                actor['hand_poses']={hand:'grip'}
            return ps
        daily.fact_visual=draw;daily.people=poses
    def frame(sc,t,cues,genre):
        return daily.draw(sc,t,cues,genre) if sc.get('door_action') else old_frame(sc,t,cues,genre)
    series.configure=configure;series.human_frame=frame
