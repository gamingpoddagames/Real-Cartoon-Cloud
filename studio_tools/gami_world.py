"""Gami-only adapter for the existing layered village scenery."""
def paint(daily,c,sc,t,period,weather):
    env=sc['env'];variant=sc.get('_variant',0)
    if env=='field':
        paddy(c,t)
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
