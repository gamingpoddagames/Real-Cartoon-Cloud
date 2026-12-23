"""Standalone rural scenery artwork for the shared Cairo stage."""
import cairo,random,math
def background(env,variant=0,period='day'):
    s=cairo.ImageSurface(cairo.FORMAT_ARGB32,1280,720);c=cairo.Context(s)
    r=random.Random(240+variant)
    def path(cmd,col,edge=None,w=1):
        for op,*v in cmd:
            if op=='M':c.move_to(*v)
            elif op=='L':c.line_to(*v)
            elif op=='C':c.curve_to(*v)
            elif op=='Z':c.close_path()
        c.set_source_rgb(*col)
        if edge:c.fill_preserve();c.set_source_rgb(*edge);c.set_line_width(w);c.stroke()
        else:c.fill()
    def poly(pts,col,edge=None):path([('M',*pts[0])]+[('L',*p) for p in pts[1:]]+[('Z',)],col,edge)
    def oval(x,y,rx,ry,col):
        c.save();c.translate(x,y);c.scale(rx,ry);c.arc(0,0,1,0,math.tau);c.set_source_rgb(*col);c.fill();c.restore()
    def line(pts,col,w):
        c.move_to(*pts[0])
        for p in pts[1:]:c.line_to(*p)
        c.set_source_rgb(*col);c.set_line_width(w);c.stroke()
    def rect(x,y,w,h,col):poly([(x,y),(x+w,y),(x+w,y+h),(x,y+h)],col)
    sky=cairo.LinearGradient(0,0,0,480);sky.add_color_stop_rgb(0,.30,.57,.72);sky.add_color_stop_rgb(1,.89,.88,.67);c.set_source(sky);c.paint()
    for x,y in ((150,90),(520,130),(990,70)):
        for j in range(5):oval(x+j*38,y+r.randrange(-12,12),49,17,(.92,.92,.82))
    for j,col in enumerate(((.38,.55,.48),(.30,.48,.35),(.42,.56,.29))):
        y=270+j*40
        path([('M',0,720),('L',0,y),('C',200,y-130,290,y+45,480,y-40),('C',700,y-140,850,y+50,1280,y-30),('L',1280,720),('Z',)],col)
    rect(0,440,1280,280,(.65,.56,.32))
    def tree(x,y,z):
        path([('M',x-12*z,y),('C',x-8*z,y-90*z,x-24*z,y-140*z,x-8*z,y-210*z),('L',x+10*z,y-210*z),('C',x+3*z,y-140*z,x+15*z,y-70*z,x+17*z,y),('Z',)],(.35,.24,.15))
        for j in range(15):
            xx=x+r.uniform(-75,75)*z;yy=y-r.uniform(170,250)*z
            oval(xx,yy,r.uniform(25,48)*z,r.uniform(20,40)*z,(.19+r.random()*.13,.37+r.random()*.15,.18))
    def house(x,y,z):
        def p(a,b):return (x+a*z,y+b*z)
        poly([p(0,0),p(290,0),p(290,-155),p(0,-155)],(.78,.61,.39),(.40,.28,.17))
        poly([p(290,0),p(365,-35),p(365,-170),p(290,-155)],(.57,.42,.25))
        poly([p(-30,-145),p(125,-245),p(325,-145),p(365,-170),p(190,-255),p(125,-245)],(.46,.24,.14))
        # Irregular overlapping clay tiles, timber eaves and plaster texture.
        for row in range(10):
            yy=-238+row*9
            left=125-(yy+245)*1.5;right=125+(yy+245)*2
            for xx in range(int(left)+5,int(right)-5,13):
                col=(.48+r.random()*.16,.25+r.random()*.09,.13+r.random()*.06)
                path([('M',*p(xx,yy)),('C',*p(xx+3,yy-4),*p(xx+10,yy-4),*p(xx+12,yy)),('L',*p(xx+12,yy+8)),('L',*p(xx,yy+8)),('Z',)],col)
        for j in range(160):
            xx=r.uniform(5,285);yy=r.uniform(-140,-5)
            line([p(xx,yy),p(xx+r.uniform(1,5),yy)],(.72,.55,.35),.7*z)
        for j in range(8):
            yy=-235+j*12;left=125-(yy+245)*1.5;right=125+(yy+245)*2
            line([p(left,yy),p(right,yy)],(.66,.38,.20),2*z)
        poly([p(115,0),p(175,0),p(175,-105),p(115,-105)],(.24,.17,.12))
        poly([p(-8,0),p(300,0),p(310,9),p(-15,9)],(.47,.34,.22))
        for xx in (12,278):
            poly([p(xx,-143),p(xx+8,-143),p(xx+8,0),p(xx,0)],(.36,.24,.15))
        for yy in range(-98,-5,14):
            line([p(120,yy),p(170,yy)],(.37,.25,.15),1.3*z)
        oval(*p(162,-45),3*z,3*z,(.83,.67,.32))
        for xx in (30,215):
            poly([p(xx,-65),p(xx+38,-65),p(xx+38,-115),p(xx,-115)],(.32,.23,.15))
            line([p(xx+19,-65),p(xx+19,-115)],(.72,.53,.30),3*z)
    def banana(x,y,z):
        line([(x,y),(x-5*z,y-115*z)],(.38,.53,.19),12*z)
        for dx,dy in [(-75,-140),(65,-155),(-90,-95),(85,-100),(10,-190)]:
            path([('M',x,y-110*z),('C',x+dx*.3*z,y+(dy-40)*z,x+dx*z,y+(dy-25)*z,x+dx*z,y+dy*z),('C',x+dx*.65*z,y+(dy+25)*z,x+dx*.2*z,y-105*z,x,y-110*z),('Z',)],(.24,.48,.14))
            line([(x,y-110*z),(x+dx*z,y+dy*z)],(.49,.62,.23),1.5*z)
    def flowers(x,y):
        for j in range(8):
            xx=x+j*9;yy=y-r.randrange(12,30)
            line([(xx,y),(xx,yy)],(.25,.43,.16),2)
            for k in range(5):
                a=k*math.tau/5;oval(xx+4*math.cos(a),yy+4*math.sin(a),3,3,(.87,.37,.35))
            oval(xx,yy,2,2,(.96,.78,.24))
    if env=='field':
        for j in range(7):
            y=380+j*29
            poly([(0,y),(1280,y-15),(1280,y+12),(0,y+27)],(.37+j*.025,.53+j*.025,.16))
            line([(0,y+27),(1280,y+12)],(.70,.57,.30),3)
            for x in range(0,1280,13+j*2):
                yy=y+r.randrange(3,20)
                for dx in (-5,0,5):line([(x,yy),(x+dx,yy-9-j)],(.22,.40,.10),1.5)
        house(950,410,.45);tree(85,450,1.1)
        path([('M',0,585),('L',1280,585),('L',1280,720),('L',0,720),('Z',)],(.72,.59,.36))
        line([(0,585),(1280,585)],(.46,.39,.22),3)
    elif env=='hut_inside':
        rect(0,0,1280,540,(.69,.51,.31));rect(0,540,1280,180,(.52,.39,.25))
        for x in range(0,1280,160):rect(x,0,12,540,(.36,.25,.15))
        rect(70,130,240,180,(.24,.40,.36));rect(850,255,150,370,(.28,.19,.12))
        for x in (80,130,190):oval(x,500,27,37,(.53,.27,.16));oval(x,469,15,5,(.26,.16,.11))
    else:
        tree(75,510,1.25);tree(1190,500,1.1)
        house(510,445,.42);banana(390,510,.75);banana(1100,525,.85)
        for x in (60,205,1080,1170):flowers(x,570)
        if env in ('mud_house','poor'):
            house(95,520,1.15)
            for j in range(12):
                x=470+j*24
                line([(x,515),(x-3,448)],(.39,.27,.15),5)
            for y in (462,485):line([(460,y),(755,y-8)],(.52,.36,.19),4)
            for x in (420,445,475):oval(x,522,18,25,(.59,.31,.18));oval(x,501,10,4,(.24,.16,.10))
        else:
            house(115,480,.72);house(930,445,.58)
            tree(780,450,.72)
        path([('M',0,720),('C',300,570,500,500,710,460),('C',850,510,1050,610,1280,720),('Z',)],(.78,.65,.43))
        for x in (80,1160):
            poly([(x,580),(x+28,565),(x+53,582),(x+40,600),(x+4,600)],(.48,.46,.39))
        if env=='well':
            oval(930,520,85,35,(.43,.42,.35));rect(845,460,170,60,(.55,.53,.45));oval(930,460,85,35,(.66,.63,.52));oval(930,460,65,23,(.22,.34,.34))
        if env=='market':
            for x in (80,920):
                rect(x,390,240,90,(.48,.31,.18));poly([(x-20,390),(x+120,310),(x+260,390)],(.69,.35,.21))
                for j in range(9):oval(x+15+j*24,385,11,9,(.72,.59,.19))
    if env!='hut_inside':
        for j in range(180):
            x=r.randrange(1280);y=r.randrange(650,720)
            if 300<x<980:continue
            line([(x,y),(x-4,y-9),(x,y),(x+6,y-12)],(.33,.43,.19),1.5)
    if env!='hut_inside':
        for j in range(240):
            x=r.randrange(1280);y=r.randrange(565,720)
            c.set_source_rgba(.31,.22,.12,.10);c.set_line_width(.7)
            c.move_to(x,y);c.line_to(x+r.randrange(2,12),y+1);c.stroke()
    s.flush();return s
