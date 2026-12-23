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
    old_config=series.configure;old_frame=series.human_frame
    def configure(story,kind):
        old_config(story,kind)
        if story.get('series_profile')!='gami':return
        for sc in story['scenes']:
            sc['_gami_art']=True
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
        if sc.get('_gami_art'):return daily.draw(sc,t,cues,genre)
        return old_frame(sc,t,cues,genre)
    series.configure=configure;series.human_frame=frame
