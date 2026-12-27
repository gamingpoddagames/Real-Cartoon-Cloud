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

def bund_y(x):
    return 550+12*__import__('math').sin((x-640)/260)

def paddy(c,t):
    import cairo,math,random
    rng=random.Random(1907)
    def poly(pts,col):
        c.set_source_rgb(*col);c.move_to(*pts[0])
        for q in pts[1:]:c.line_to(*q)
        c.close_path();c.fill()
    def line(pts,col,w):
        c.set_source_rgb(*col);c.set_line_width(w);c.move_to(*pts[0])
        for q in pts[1:]:c.line_to(*q)
        c.stroke()
    def oval(x,y,w,h,col):
        c.save();c.translate(x,y);c.scale(w,h);c.set_source_rgb(*col);c.arc(0,0,1,0,math.tau);c.fill();c.restore()
    g=cairo.LinearGradient(0,0,0,350)
    g.add_color_stop_rgb(0,.40,.68,.83);g.add_color_stop_rgb(1,.91,.92,.76);c.set_source(g);c.paint()
    for j in range(3):
        poly([(0,340)]+[(x,185+j*35+35*math.sin(x/185+j)+15*math.sin(x/83+j)) for x in range(0,1281,16)]+[(1280,340)],(.34+j*.035,.49+j*.045,.40-j*.025))
    for x in range(-20,1320,19):
        h=rng.uniform(15,55);y=rng.uniform(303,330)
        oval(x,y-h*.45,h*.55,h*.65,(.20+rng.random()*.10,.36+rng.random()*.10,.20))
    for x,y,h in [(65,340,128),(190,330,100),(360,326,90),(925,332,115),(1170,345,150)]:
        line([(x,y),(x+7,y-h*.55),(x+20,y-h)],(.43,.33,.22),max(3,h*.045))
        for j in range(10):
            a=j*math.tau/10;dx=math.cos(a)*h*.48;dy=math.sin(a)*h*.17
            poly([(x+20,y-h),(x+20+dx*.55,y-h+dy-12),(x+20+dx,y-h+dy+10),(x+20+dx*.45,y-h+dy+2)],(.20,.39+(j%3)*.035,.18))
    for x,y,z in [(270,333,.6),(1030,339,.75)]:
        poly([(x,y),(x+70*z,y),(x+70*z,y-36*z),(x,y-36*z)],(.72,.55,.36))
        poly([(x-9*z,y-35*z),(x+30*z,y-65*z),(x+82*z,y-35*z)],(.47,.29,.19))
        poly([(x+28*z,y),(x+43*z,y),(x+43*z,y-24*z),(x+28*z,y-24*z)],(.24,.19,.13))
    g=cairo.LinearGradient(0,330,0,720);g.add_color_stop_rgb(0,.43,.57,.38);g.add_color_stop_rgb(1,.30,.46,.35);c.set_source(g);c.rectangle(0,330,1280,390);c.fill()
    def ridge(fn,width):
        xs=list(range(0,1281,16))
        poly([(x,fn(x)-width*.5) for x in xs]+[(x,fn(x)+width*.7) for x in reversed(xs)],(.36,.31,.19))
        poly([(x,fn(x)-width*.5) for x in xs]+[(x,fn(x)+width*.22) for x in reversed(xs)],(.64,.54,.32))
        line([(x,fn(x)-width*.46) for x in xs],(.45,.57,.23),max(2,width*.15))
    rows=[(lambda x:355+4*math.sin(x/130),7),(lambda x:390+7*math.sin(x/200),10),(lambda x:440+9*math.sin(x/230),15),(bund_y,32),(lambda x:680+17*math.sin(x/210),40)]
    for i in range(1800):
        x=rng.uniform(0,1280);y=rng.uniform(335,720)
        if any(abs(y-f(x))<w*.72 for f,w in rows):continue
        h=3+(y-330)*.057;dx=math.sin(t*2+x*.07)*h*.16
        if i%4==0:
            line([(x-h*.7,y+2),(x+h*.7,y+2)],(.55,.65,.49),.7)
        for j in (-2,-1,0,1,2):
            col=(.22+rng.random()*.15,.43+rng.random()*.22,.13+rng.random()*.09)
            line([(x,y),(x+j*h*.16+dx*.4,y-h*.55),(x+j*h*.36+dx,y-h*(.75+rng.random()*.25))],col,max(.65,h*.075))
    for f,w in rows:ridge(f,w)
    for x0 in (180,970):
        pts=[(640+(x0-640)*(0.25+(y-330)/390)+15*math.sin(y/70),y) for y in range(335,721,8)]
        line(pts,(.37,.32,.19),12);line(pts,(.60,.52,.31),7)
    for i in range(320):
        x=rng.uniform(0,1280);y=bund_y(x)+rng.uniform(-9,7)
        oval(x,y,rng.uniform(.5,2.4),.65,(.48,.41,.25))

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
