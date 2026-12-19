"""Village scenery and story direction; all characters use Kite Stage.actor."""
import kite_friends as k
import forest_friends as f
import multiprocessing as mp
import subprocess as sp

def village(stage,i):
    stage.landscape(0 if i<3 else 4)
    p=stage.path
    if i>=3:
        p('849c53',[(0,395),(1280,395),(1280,720),(0,720)])
        for j in range(6):
            y=410+j*49
            p('a7c4ad',[(0,y),(1280,y+12),(1280,y+37),(0,y+25)])
            p('786a40',[(0,y+30),(1280,y+43)],1,9)
            for x in range(15,1280,38):
                for dx in (-9,0,9):
                    p('487d35',[(x,y+24),(x+dx,y+5)],1,2.5)
        p('b99b65',[(0,580),(1280,560),(1280,630),(0,655)])
        return
    for x,y,s in [(130,390,.8),(880,365,.95),(1100,420,.65)]:
        def poly(color,pts):
            p(color,[(x+a*s,y+b*s) for a,b in pts])
        poly('d9b77e',[(0,0),(150,0),(150,105),(0,105)])
        poly('87432b',[(-18,5),(72,-65),(168,5)])
        poly('593d2b',[(58,42),(93,42),(93,105),(58,105)])
        poly('684b35',[(12,25),(40,25),(40,55),(12,55)])
        poly('684b35',[(110,25),(138,25),(138,55),(110,55)])
    p('c7a77b',[(565,480),(700,480),(1150,720),(120,720)])
    for side in (-1,1):
        for j in range(10):
            x=640+side*(170+j*43)
            p('789844',[(x,505),(x+side*80,550)],.8,3)

CAST=(
    dict(species='human',identity='farmer',shirt='467d91',skin='a96c43',width=1.05),
    dict(species='human',identity='youth',shirt='d78b32',skin='dfaa77',width=.9,style='curly'))

def render(frame):
    i,local=divmod(frame,scene_frames)
    q=local/max(1,scene_frames-1)
    s=k.Stage(frame/24,scale=1.5)
    s.k=frame;s.grips={}
    c=s.c
    c.save();c.identity_matrix();c.set_source_surface(k.backs[i].s,0,0);c.paint();c.restore()
    s.boughs(i)
    # Screen-space travel is continuous across cuts in the same location.
    # Each tuple: cast index, start x/y, end x/y, scale, facing, speaking.
    shots=[
      [(0,130,570,510,590,1.12,1,True)],
      [(0,510,590,550,590,1.12,1,False),(1,750,590,690,590,1.04,-1,True)],
      [(0,550,590,1190,605,1.12,1,True),(1,690,590,1320,605,1.04,1,False)],
      [(0,-90,600,460,605,1.12,1,False),(1,50,600,600,605,1.04,1,True)],
      [(0,460,605,470,605,1.12,1,True),(1,600,605,610,605,1.04,1,False)],
      [(0,470,605,790,585,1.12,1,False),(1,610,605,930,585,1.04,1,True)]]
    for who,x0,y0,x1,y1,z,d,talk in shots[i]:
        x=x0+(x1-x0)*q;y=y0+(y1-y0)*q
        distance=((x1-x0)**2+(y1-y0)**2)**.5
        s.actor(CAST[who],x,y,z,d,min(1,distance/100),.8 if i==4 else 0,talk,distance*q)
    s.drifting_leaves(i,6)
    s.s.flush()
    return bytes(s.s.get_data())

if __name__=='__main__':
    k.lines=[('rms',1.1,'Good morning, friend!','සුබ උදෑසනක් යාළුවේ!'),('slt',1.1,'Good morning!','සුබ උදෑසනක්!'),('rms',1.1,'Let us visit the rice fields.','අපි කුඹුර බලන්න යමු.'),('slt',1.1,'The village is beautiful!','අපේ ගම හරි ලස්සනයි!'),('rms',1.1,'We can help our friends.','අපි යාළුවන්ට උදව් කරමු.'),('slt',1.1,'That is a good idea!','ඒක හොඳ අදහසක්!')]
    from voice_v4 import synthesize
    k.vol,scene_frames=synthesize([('farmer' if i%2==0 else 'boy',line[3]) for i,line in enumerate(k.lines)])
    k.backs=[]
    for i in range(6):
        b=k.Stage(0,seed=57+i,scale=1.5);village(b,i);k.backs.append(b)
    cmd=['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgra','-s','1920x1080','-r','24','-i','-','-i','kite.wav','-c:v','libx264','-preset','veryfast','-pix_fmt','yuv420p','-c:a','aac','-movflags','+faststart','Village-Friends.mp4']
    with mp.get_context('fork').Pool(4) as pool:
        with sp.Popen(cmd,stdin=sp.PIPE) as enc:
            for frame in pool.imap(render,range(6*scene_frames)):enc.stdin.write(frame)
        if enc.returncode:raise SystemExit(enc.returncode)
