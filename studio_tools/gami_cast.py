"""Hand-authored curved rural character artwork on the existing IK skeleton.
Eight-view silhouettes with continuous foreshortening; clothing follows joints.
No external images. Only Gami uses this renderer."""
import math
import cairo
from andare_adult import sh,el,ln,limb,hand,path,rgb,mix,perp,offset
INK='#493427'
# skin, shade, hair, shirt, shirt shadow, lower, lower shadow, build, head style
DESIGN={
 'farmer':('#bc8758','#85532f','#594438','#e8d9ad','#b29e76','#527d81','#315359',.92,'turban'),
 'villager':('#c48d60','#895a3a','#332b25','#608474','#3c5b4e','#b08b5b','#74543b',1.02,'crop'),
 'mother':('#c18b70','#905b48','#3b2825','#a84f45','#75312f','#558b83','#33635f',.99,'bun'),
 'elderwoman':('#b58b68','#805a44','#cfc8b8','#e9d4ad','#b59c79','#80564a','#583e35',.86,'silver'),
 'son':('#c69368','#966748','#433124','#e3af4b','#b67d30','#567078','#364b55',.78,'crop'),
 'girl':('#ce9679','#a16a53','#392923','#d58b87','#a95e60','#d58b87','#a95e60',.76,'braid')}
VIEWS={'front':0,'right':90,'back':180,'left':270}
def grad(c,cmd,a,b,x1,y1,x2,y2,edge=INK,w=1.2):
    path(c,cmd);g=cairo.LinearGradient(x1,y1,x2,y2);g.add_color_stop_rgb(0,*rgb(a));g.add_color_stop_rgb(1,*rgb(b));c.set_source(g)
    if edge:c.fill_preserve();c.set_source_rgb(*rgb(edge));c.set_line_width(w);c.stroke()
    else:c.fill()
def shade(a,f):
    return '#'+''.join('%02x'%max(0,min(255,round(int(a[i:i+2],16)*f))) for i in (1,3,5))
def curve(c,cmd,col,w=1):sh(c,cmd,None,col,w)
def face(c,p,role,sty,yaw):
    skin,dark,hair,top,ts,lower,ls,build,style=sty
    a=math.radians(yaw);d=math.sin(a);v=math.cos(a);side=abs(d);back=v<-.35
    # The contour changes continuously, while eyes, nose and hair retain anatomy.
    f=-1 if d<0 else 1
    width=(21+6*abs(v))*(.94 if role=='elderwoman' else 1.04 if role in ('son','girl') else 1)
    height=27 if role in ('son','girl') else 30
    c.save();c.translate(p['head'][0],p['head'][1]-3);c.rotate(max(-.18,min(.18,p.get('tilt',0)+p.get('head_angle',0))));c.scale(f,1)
    # Hair volumes behind the cheek, anchored to head in every direction.
    if style in ('bun','silver','braid'):
        el(c,-width*.78,11,12,15,hair,INK)
        if style=='braid':
            grad(c,[('M',-width*.85,5),('C',-width-12,23,-width-14,37,-width-8,53),('Q',-width,56,-width+2,48),('C',-width-2,30,-width+7,14,-width*.85,5),('Z',)],hair,shade(hair,.62),-width-14,0,-width,52)
            for j in range(4):curve(c,[('M',-width-8,19+j*7),('Q',-width-3,24+j*7,-width+1,20+j*7)],shade(hair,1.25),1)
    if back:
        grad(c,[('M',-width,-9),('C',-width-6,-height-4,width+5,-height-7,width,-8),('Q',width+3,18,width*.55,27),('Q',0,37,-width*.8,24),('Z',)],shade(hair,1.25),shade(hair,.76),-width,-height,width,27)
        if abs(d)>.48:
            reveal=max(0,(abs(d)-.48)/.52)
            grad(c,[('M',width*.78,-5),('Q',width+1+4*reveal,6,width*.80,19),('Q',width*.48,23,width*.60,7),('Z',)],skin,dark,width*.55,-8,width+3,21,None)
            el(c,width*.57,7,5,8,skin,dark,1)
        if style=='turban':
            sh(c,[('M',-width*.68,18),('Q',0,27,width*.69,18),('L',width*.55,28),('Q',0,34,-width*.55,28),('Z',)],skin,None)
        for j in range(4):curve(c,[('M',-width*.7+j*8,-height*.7),('Q',-width*.4+j*7,0,-width*.5+j*7,22)],shade(hair,1.18),1)
    else:
        nose=width+(7.5*side**2)
        contour=[('M',-width,-12),('C',-width-3,-height-5,width-3,-height-8,width,-13),('Q',width-1,-2,nose,5),('Q',nose+3,9,width,12),('Q',width+2,23,width*.58,29),('C',width*.15,36,-width*.55,35,-width*.83,21),('Q',-width-2,8,-width,-12),('Z',)]
        grad(c,contour,shade(skin,1.15),dark,-width,-height,width,32)
        el(c,-width*.82,5,5.5,9,skin,dark,1)
        curve(c,[('M',-width*.88,1),('Q',-width*.64,4,-width*.79,9)],dark,.9)
        # Side contour has one eye; quarter views show a smaller far eye.
        eyes=[(width*.49,1.)] if side>.86 else [(-width*.43+side*8,1-side*.50),(width*.41+side*3,1)]
        for xx,k in eyes:
            curve(c,[('M',xx-7*k,-10),('Q',xx,-17,xx+7*k,-10)],hair,2)
            if p.get('blink',0)>.68:curve(c,[('M',xx-6*k,-5),('Q',xx,-2,xx+6*k,-5)],INK,1.2)
            else:
                sh(c,[('M',xx-6*k,-4),('Q',xx,-11,xx+6*k,-5),('Q',xx+5*k,2,xx-6*k,-4),('Z',)],'#fff5de',INK,.8)
                el(c,xx+side*1.2,-5,2.5*k,3.4,'#372a24');el(c,xx+side*1.2-.6,-6,1,1,'#f8e6cf')
        if side<.85:curve(c,[('M',side*13,-1),('Q',side*13+4,6,side*13-1,8)],dark,1)
        mx=side*width*.66;m=max(0,min(1,p.get('mouth',0)))
        if role=='farmer':
            sh(c,[('M',mx-9,14),('Q',mx-4,10,mx,13),('Q',mx+4,10,mx+9,14),('Q',mx+6,17,mx,15),('Q',mx-6,17,mx-9,14),('Z',)],hair,None)
        if m>.12:
            sh(c,[('M',mx-7,20),('Q',mx,18,mx+7,20),('Q',mx+5,23+5*m,mx,24+4*m),('Q',mx-5,23+5*m,mx-7,20),('Z',)],'#52312d',INK,.65)
        else:curve(c,[('M',mx-7,20),('Q',mx,23+2*p.get('happy',0),mx+7,20)],'#744139',1.35)
        # Distinct hair shapes: farmer's head wrap, cropped hair, swept bun, silver knot.
        if style!='turban':
            grad(c,[('M',-width-1,-7),('C',-width-7,-height-4,-width*.3,-height-10,width*.43,-height-5),('Q',width+12,-height+2,width,-12),('Q',width*.4,-height+1,-width*.56,-height+8),('Q',-width*.8,-11,-width-1,-7),('Z',)],shade(hair,1.2),shade(hair,.7),-width,-height,width,-8)
            for j in range(3):curve(c,[('M',-width*.72+j*6,-height+6),('Q',0,-height-8+j*3,width*.7,-height+6+j*4)],shade(hair,1.3),1)
        if role=='elderwoman':
            curve(c,[('M',-width*.6,13),('Q',-width*.42,15,-width*.25,13)],dark,.8)
        if role in ('mother','girl'):el(c,-width*.78,13,2.5,3.5,'#d9a650','#93693b',.6)
    if style=='turban':
        grad(c,[('M',-width-3,-14),('C',-width-5,-height-15,width+1,-height-12,width+4,-15),('Q',2,-height+1,-width-3,-14),('Z',)],'#f3e2ba','#b49b6e',-width,-height,width,-10)
        for j in range(3):curve(c,[('M',-width+4,-height+2+j*4),('Q',2,-height+5+j*2,width-3,-height+7+j*3)],'#b19b73',.9)
    c.restore()

def draw(c,p,role):
    if role not in DESIGN:role='villager'
    sty=DESIGN[role];skin,dark,hair,top,ts,lower,ls,build,style=sty
    yaw=p.get('gami_yaw',p.get('yaw',VIEWS.get(p.get('view'),0)))%360
    a=math.radians(yaw);d=math.sin(a);v=math.cos(a);side=abs(d);sign=-1 if d<0 else 1
    far=0 if d>=0 else 1
    # Rear/front use separate arm order so both sockets and both sleeves are visible.
    near=1-far;moving=p.get('motion') in ('walk','run','depth_walk')
    c.save();c.set_line_cap(cairo.LINE_CAP_ROUND);c.set_line_join(cairo.LINE_JOIN_ROUND)
    c.save();c.translate(p['x'],p['y']+2);c.scale(29*build,5);c.set_source_rgba(.16,.11,.07,.27);c.arc(0,0,1,0,math.tau);c.fill();c.restore()
    depth=side<.12
    for i in sorted((far,near),key=lambda j:p['legs'][j]['foot'][1]):
        l=p['legs'][i];r,k,e=l['root'],l['joint'],l['end'];col=dark if side>.55 and i==far else skin
        if p.get('depth_knees'):
            k=p['depth_knees'][i];e=(l['foot'][0],l['foot'][1]-10)
        limb(c,r,k,e,(11*build,8*build,5.8*build),col)
        if role=='son':
            end=mix(r,k,.87);n=perp(r,k);w=12*build
            grad(c,[('M',*offset(r,n,w)),('Q',*offset(mix(r,end,.45),n,w+3),*offset(end,n,w)),('L',*offset(end,n,-w)),('Q',*offset(mix(r,end,.45),n,-w-3),*offset(r,n,-w)),('Z',)],lower,ls,*r,*end)
        c.save();c.translate(*l['foot']);c.scale(sign if side>.4 else 1,1)
        if depth:
            c.scale((2*i-1)*(1 if v>0 else -1),1)
            sandal=role not in ('son','girl','farmer')
            if sandal:el(c,1,0,9,3,'#54311f')
            grad(c,[('M',-6,-11),('Q',-7,-5,-7,0),('Q',1,5,9,0),('Q',10,-5,6,-11),('Z',)],col,dark,0,-9,1,3)
            if v>0:
                if sandal:curve(c,[('M',-6,-5),('L',0,-2),('L',8,-6)],'#624029',2)
                for j in range(3):el(c,-4+4*j,0,1.6,1.2,col,dark,.5)
            elif moving and not l.get('planted',True):
                el(c,0,-1,7,3,'#704629' if sandal else dark)
            c.restore()
            continue
        if moving and not l.get('planted',True):c.rotate(.12)
        grad(c,[('M',-7,-10),('Q',-3,-14,3,-9),('Q',7,-7,13+3*side,-3),('Q',15,2,1,3),('Q',-9,4,-7,-10),('Z',)],col,dark,-8,-10,14,2)
        if role not in ('son','girl','farmer'):curve(c,[('M',-6,-1),('Q',3,-9,9,-2)],'#694c35',2.6)
        c.restore()
    def arm(i):
        a=p.get('depth_arms',{}).get(i,p['arms'][i]);r,k,e=a['root'],a['joint'],a['end'];color=dark if side>.55 and i==far else skin
        limb(c,r,k,e,(10*build,8*build,5.4*build),color)
        # Curved sleeve cut follows the actual upper arm; farmer has rolled cuff,
        # women use shorter blouse sleeves, and villager has longer work shirt.
        end=mix(r,k,.70 if role=='villager' else .50 if role=='farmer' else .35)
        n=perp(r,k);w=10.5*build
        if role!='farmer':
            if depth:
                a1=offset(r,n,w);a2=offset(r,n,-w)
                grad(c,[('M',*a1),('Q',*offset(mix(r,end,.45),n,w+2),*offset(end,n,w)),('Q',end[0],end[1]+3,*offset(end,n,-w)),('L',*a2),('Q',r[0],r[1]-14,*a1),('Z',)],top,ts,*r,*end)
            else:grad(c,[('M',*offset(r,n,w)),('Q',*offset(mix(r,end,.48),n,w+3),*offset(end,n,w)),('Q',*end,*offset(end,n,-w)),('Q',*offset(mix(r,end,.4),n,-w-2),*offset(r,n,-w)),('Z',)],top,ts,*r,*end)
        hand(c,e,k,1 if i==0 else -1,p.get('hand_poses',{}).get(i,'relaxed'),color,profile=side>.65,scale=.85 if role in ('son','girl') else .94)
    if not depth:arm(far)
    # Neck is an actual bridge between the torso and skull, not a detached oval.
    s=p['shoulder'];h=p['head'];n=p['neck']
    grad(c,[('M',s[0]-9,s[1]+5),('Q',n[0]-8,n[1]+1,h[0]-7,h[1]+23),('L',h[0]+8,h[1]+23),('Q',n[0]+8,n[1],s[0]+9,s[1]+5),('Z',)],skin,dark,s[0]-9,s[1],s[0]+9,s[1])
    c.save();c.translate(*s);c.rotate(p.get('lean',0));c.scale(sign if side>.01 else 1,1)
    # Width derives from projected shoulder sockets, so the torso changes with yaw.
    w=(25+10*abs(v))*build;waist=w*(.76 if role in ('mother','girl') else .90)
    hip=w*(1.09 if role=='mother' else .94)
    hem=143 if role in ('mother','elderwoman') else 127 if role=='villager' else 113 if role=='farmer' else 112
    if moving:hem-=4
    sw=0
    if moving:
        sw=max(-8,min(8,(p['legs'][near]['joint'][0]-p['legs'][far]['joint'][0])*sign*.20))
    if 'stride' in p:sw=2.5*p['stride']
    if role!='son':
        c.save()
        if p.get('gami_work'):
            c.translate(0,62);c.rotate(-p.get('lean',0)*sign);c.translate(0,-62)
        skirt=[('M',-waist,62),('Q',-hip-5,85,-hip-6+sw,hem-2),('Q',0,hem+5,hip+7+sw,hem),('Q',hip+4,89,waist,62),('Z',)]
        if p.get('seated'):
            skirt=[('M',-waist,62),('Q',-hip-5,95,6,95),('L',28,95),('L',31,111),('L',55,111),('Q',59,77,waist,62),('Z',)]
        grad(c,skirt,lower,ls,-hip,65,hip,hem)
        c.save();path(c,skirt);c.clip()
        for j in (-2,-1,1,2):
            xx=j*hip/3
            curve(c,[('M',xx*.6,67),('C',xx,88,xx*.8+sw*.6,hem-12,xx+sw,hem)],shade(ls,.85),.9)
        if role=='farmer':
            for yy in range(78,hem,12):curve(c,[('M',-hip-8,yy),('Q',0,yy+3,hip+8,yy)],'#8ca4a0',1.4)
            for xx in range(-24,28,12):curve(c,[('M',xx,67),('Q',xx+sw*.4,92,xx+sw,hem)],'#9db1aa',1)
        elif role=='mother':
            for j in range(3):curve(c,[('M',-hip-8,hem-7-j*4),('Q',0,hem-3-j*4,hip+9,hem-6-j*4)],'#d6b56f',1.7)
        elif role=='elderwoman':curve(c,[('M',-hip-8,hem-8),('Q',0,hem-4,hip+8,hem-8)],'#cab695',2.4)
        else:curve(c,[('M',-hip-8,hem-5),('Q',0,hem+1,hip+8,hem-5)],shade(lower,1.2),2)
        c.restore()
        c.restore()
    chest=waist+(w-waist)*.75
    # Cloth silhouette has neck opening, shoulder roll, waist, and soft hem.
    body=[('M',-w+6,-7),('Q',-w-4,0,-w,17),('C',-chest,30,-waist-2,47,-waist-2,62),('Q',0,69,waist+3,63),('C',waist+7,49,chest+5,30,w,13),('Q',w+2,-1,w-7,-7),('Q',0,1,-w+6,-7),('Z',)]
    grad(c,body,skin if role=='farmer' else top,dark if role=='farmer' else ts,-w,-8,w,65)
    if role=='farmer':
        if v>-.35:
            for side_sign in (-1,1):
                curve(c,[('M',side_sign*w*.75,14),('Q',side_sign*w*.4,25,side_sign*3,22)],shade(skin,.8),1.2)
            el(c,0,52,1.8,2.1,dark)
        else:
            curve(c,[('M',0,8),('Q',-2,32,0,54)],shade(skin,.82),1.2)
    elif v>-.35:
        if role in ('farmer','villager','son'):
            if role=='farmer':
                sh(c,[('M',-12,-7),('L',-4,5),('L',-13,9),('L',-18,-3),('Z',)],'#f2e8ca',INK,.8)
                sh(c,[('M',9,-7),('L',3,5),('L',13,10),('L',16,-2),('Z',)],'#f2e8ca',INK,.8)
            px=w*side*.45
            curve(c,[('M',px,5),('Q',px-2,33,px+1,62)],shade(ts,.82),1.1)
            for yy in (19,34,49):el(c,px,yy,1.55,1.55,'#e9d4a5')
            if role=='villager':sh(c,[('M',-w*.83,17),('Q',-w*.45,19,-w*.19,17),('L',-w*.15,33),('Q',-w*.55,39,-w*.84,33),('Z',)],top,ts,.9)
        elif role=='mother':
            sash=[('M',-w+5,-7),('Q',-w*.37,19,w*.83,46),('L',w*.83,64),('Q',-w*.48,35,-w+2,8),('Z',)]
            grad(c,sash,'#6faba0','#3d746c',-w,3,w,57)
            curve(c,[('M',-w+5,-4),('Q',-w*.25,23,w*.84,48)],'#d9bd79',2.8)
        elif role=='elderwoman':
            curve(c,[('M',-10,-6),('Q',0,7,10,-6)],'#957954',2)
            curve(c,[('M',-w+6,58),('Q',0,64,w-4,59)],'#f5e3b9',1.4)
        else:
            curve(c,[('M',-11,-5),('Q',0,9,11,-5)],'#f3d8b5',2.2)
            for xx in (-8,6):el(c,xx,41,2.2,2.2,'#f6c5b4')
    else:
        curve(c,[('M',-w*.52,2),('Q',0,12,w*.52,2)],shade(ts,.92),1)
        if role=='mother':
            grad(c,[('M',-w+5,-7),('Q',-w*.3,20,w*.82,48),('L',w*.8,62),('Q',-w*.47,34,-w+2,8),('Z',)],'#6faba0','#3d746c',-w,0,w,56)
            curve(c,[('M',-w+5,-4),('Q',-w*.25,23,w*.84,48)],'#d9bd79',2.8)
        curve(c,[('M',0,10),('Q',-2,35,1,62)],shade(ts,.9),.9)
    c.restore()
    if depth:arm(far)
    arm(near)
    headyaw=p.get('head_yaw',VIEWS.get(p.get('head_view'),yaw))
    # On an authored turnaround use continuous body orientation, not a 4-view sprite swap.
    face(c,p,role,sty,headyaw);c.restore()

def turnaround(output):
    """Silent 360° character design turntable, not a camera orbit."""
    import subprocess
    from motion import pose
    W,H=1280,720;fps=24;frames=144
    proc=subprocess.Popen(['ffmpeg','-hide_banner','-loglevel','error','-y','-f','rawvideo','-pixel_format','bgr0','-video_size',f'{W}x{H}','-framerate',str(fps),'-i','-','-c:v','libx264','-preset','fast','-crf','20','-pix_fmt','yuv420p',str(output)],stdin=subprocess.PIPE)
    try:
        for i in range(frames):
            t=i/fps;yaw=360*i/(frames-1);s=cairo.ImageSurface(cairo.FORMAT_ARGB32,W,H);c=cairo.Context(s)
            g=cairo.LinearGradient(0,0,0,H);g.add_color_stop_rgb(0,.95,.91,.80);g.add_color_stop_rgb(1,.78,.80,.69);c.set_source(g);c.paint()
            for j,role in enumerate(DESIGN):
                x=125+j*205;y=550;z=1.38 if role not in ('son','girl') else 1.02
                p=pose(x,y,yaw,yaw,t);p.update(gami_yaw=yaw,head_yaw=yaw,head_view='front',view='front',mouth=0,face_time=t)
                c.save();c.translate(x,y);c.scale(z,z);c.translate(-x,-y);draw(c,p,role);c.restore()
                c.set_source_rgb(.25,.22,.17);c.select_font_face('Sans');c.set_font_size(18);c.move_to(x-45,590);c.show_text(role)
            c.set_font_size(22);c.move_to(40,55);c.show_text(f'Gami Katha character turnaround  •  {round(yaw)}°')
            s.flush();proc.stdin.write(s.get_data())
    finally:
        proc.stdin.close()
    if proc.wait():raise RuntimeError('Turnaround video encode failed')
