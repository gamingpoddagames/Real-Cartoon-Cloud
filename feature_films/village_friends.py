"""Village scenery and story direction; all characters use Kite Stage.actor."""
import kite_friends as k
import forest_friends as f
import multiprocessing as mp
import subprocess as sp

def village(stage,i):
    stage.landscape(0 if i<3 else 4)
    p=stage.path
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

def render(frame):
    return f.scene(k.Stage(frame/24,scale=1.5),frame,cast=('human','human'))

if __name__=='__main__':
    k.lines=[('rms',1.1,'Good morning, friend!','සුබ උදෑසනක් යාළුවේ!'),('slt',1.1,'Good morning!','සුබ උදෑසනක්!'),('rms',1.1,'Let us visit the rice fields.','අපි කුඹුර බලන්න යමු.'),('slt',1.1,'The village is beautiful!','අපේ ගම හරි ලස්සනයි!'),('rms',1.1,'We can help our friends.','අපි යාළුවන්ට උදව් කරමු.'),('slt',1.1,'That is a good idea!','ඒක හොඳ අදහසක්!')]
    k.vol=k.audio()
    k.backs=[]
    for i in range(6):
        b=k.Stage(0,seed=57+i,scale=1.5);village(b,i);k.backs.append(b)
    cmd=['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgra','-s','1920x1080','-r','24','-i','-','-i','kite.wav','-vf',"subtitles=kite.srt:force_style='FontName=Noto Sans Sinhala,FontSize=19,Bold=1,Outline=2'",'-c:v','libx264','-preset','veryfast','-pix_fmt','yuv420p','-c:a','aac','-movflags','+faststart','Village-Friends.mp4']
    with mp.get_context('fork').Pool(4) as pool:
        with sp.Popen(cmd,stdin=sp.PIPE) as enc:
            for frame in pool.imap(render,range(432)):enc.stdin.write(frame)
        if enc.returncode:raise SystemExit(enc.returncode)
