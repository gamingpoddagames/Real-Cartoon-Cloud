"""Gami-only adapter for the existing layered village scenery."""
def paint(daily,c,sc,t,period,weather):
    env=sc['env'];variant=sc.get('_variant',0)
    if env=='field':
        paddy(c,t)
    elif env in ('mud_house','poor','road_side','road_front','well','market'):
        village(c,env,t)
    elif env in daily.nature.OUTDOOR or env=='hut_inside':
        import village_vector
        village_vector.render(c,env,variant,period,t,weather)
    else:
        # Original market and poor-house architecture, not the rough prototype.
        c.set_source_surface(daily.background(env,variant,period));c.paint()
    daily.nature.motion(c,env,t,period,weather)

def paddy(c,t):
    """Original perspective paddy landscape with irrigated plots and earthen bunds."""
    import cairo,math,random
    def poly(points,col):
        c.set_source_rgb(*col);c.move_to(*points[0])
        for p in points[1:]:c.line_to(*p)
        c.close_path();c.fill()
    g=cairo.LinearGradient(0,0,0,360)
    g.add_color_stop_rgb(0,.48,.73,.86);g.add_color_stop_rgb(1,.88,.91,.75)
    c.set_source(g);c.paint()
    for j in range(3):
        pts=[(0,360)]+[(x,260+j*24+25*math.sin(x/170+j*2)) for x in range(0,1281,32)]+[(1280,360)]
        poly(pts,(.31+j*.07,.49+j*.06,.30+j*.035))
    poly([(0,350),(1280,350),(1280,720),(0,720)],(.46,.58,.27))
    rng=random.Random(72)
    for row in range(5):
        y0=350+row*row*11;y1=350+(row+1)**2*11
        for j in range(4):
            def edge(k,y):return 640+(k-2)*(100+(y-350)*1.2)
            x0=edge(j,y0);x1=edge(j+1,y0);x2=edge(j+1,y1);x3=edge(j,y1)
            poly([(x0+3,y0+3),(x1-3,y0+3),(x2-5,y1-4),(x3+5,y1-4)],(.28,.47+row*.025,.29))
            for k in range(65):
                y=rng.uniform(y0+3,max(y0+4,y1-4));x=rng.uniform(edge(j,y)+6,edge(j+1,y)-6)
                h=3+(y-350)*.045
                c.set_source_rgb(.38,.64,.19);c.set_line_width(max(.6,h*.12))
                for d in (-1,0,1):
                    c.move_to(x,y);c.line_to(x+d*h*.5+math.sin(t*2+x)*h*.1,y-h);c.stroke()
    poly([(0,600),(1280,600),(1280,720),(0,720)],(.61,.46,.28))
    poly([(0,600),(1280,600),(1280,610),(0,610)],(.40,.37,.19))

def village(c,env,t):
    """Gami-specific rural courtyard and road, with distant homes and palms."""
    import cairo,math,random
    def poly(pts,col):
        c.set_source_rgb(*col);c.move_to(*pts[0])
        for q in pts[1:]:c.line_to(*q)
        c.close_path();c.fill()
    def oval(x,y,w,h,col):
        c.save();c.translate(x,y);c.scale(w,h);c.set_source_rgb(*col);c.arc(0,0,1,0,math.tau);c.fill();c.restore()
    g=cairo.LinearGradient(0,0,0,720);g.add_color_stop_rgb(0,.48,.73,.85);g.add_color_stop_rgb(.5,.89,.91,.73);g.add_color_stop_rgb(.51,.47,.60,.29);g.add_color_stop_rgb(1,.53,.59,.30);c.set_source(g);c.paint()
    rng=random.Random(15)
    for x in range(-30,1350,35):
        oval(x,340,rng.randrange(25,70),rng.randrange(45,105),(.25,.43,.24))
    for x,y,h in [(80,450,260),(350,380,190),(780,420,240),(1170,470,300)]:
        poly([(x-7,y),(x+9,y),(x+24,y-h),(x+15,y-h)],(.44,.32,.19))
        for j in range(9):
            a=j*math.tau/9;dx=math.cos(a)*95;dy=math.sin(a)*36
            poly([(x+20,y-h),(x+20+dx*.55,y-h+dy-20),(x+20+dx,y-h+dy+14),(x+20+dx*.55,y-h+dy+4)],(.20,.40,.19))
    def house(x,y,z):
        def p(q):return (x+q[0]*z,y+q[1]*z)
        def shape(pts,col):poly([p(q) for q in pts],col)
        shape([(0,0),(220,0),(220,-112),(0,-112)],(.73,.49,.28))
        shape([(220,0),(275,-30),(275,-135),(220,-112)],(.53,.35,.20))
        shape([(-25,-105),(95,-185),(246,-108)],(.42,.28,.15))
        shape([(95,-185),(167,-203),(300,-135),(246,-108)],(.55,.37,.19))
        for j in range(12):
            a=p((-10+j*21,-109));b=p((95+(j-6)*4,-181))
            c.set_source_rgb(.66,.46,.24);c.set_line_width(z*1.8);c.move_to(*a);c.line_to(*b);c.stroke()
        shape([(82,0),(126,0),(126,-77),(82,-77)],(.24,.18,.12))
        shape([(20,-45),(60,-45),(60,-80),(20,-80)],(.31,.23,.15))
    house(840,420,.65)
    house(80,490,1.15)
    poly([(900,420),(940,420),(1050,520),(1280,580),(1280,720),(0,720),(0,590),(760,520)],(.68,.51,.32))
    for j in range(250):
        x=rng.randrange(1280);y=rng.randrange(480,720)
        oval(x,y,rng.uniform(1,4),1,(.58,.45,.29))
    if env=='well':
        oval(850,520,64,20,(.32,.31,.26));poly([(786,520),(914,520),(914,565),(786,565)],(.48,.46,.39));oval(850,520,64,18,(.23,.28,.25))
    if env=='market':
        for x in (380,700):
            poly([(x,460),(x+8,460),(x+8,565),(x,565)],(.35,.24,.14))
            poly([(x-45,460),(x+180,460),(x+145,410),(x-15,410)],(.59,.36,.18))
            poly([(x,525),(x+145,525),(x+145,540),(x,540)],(.44,.29,.16))
