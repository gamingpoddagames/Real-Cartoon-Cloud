"""Story-only scene direction using the original Kite drawing engine."""
import kite_friends as k
import subprocess as sp
import multiprocessing as mp
from pathlib import Path

def scene(self, frame, cast=(2,0), audio_frame=None):
    self.k=frame if audio_frame is None else audio_frame
    self.grips={}
    i=frame//72
    t=frame%72/24
    q=k.ease(t/3)
    c=self.c
    c.save();c.identity_matrix();c.set_source_surface(k.backs[i].s,0,0);c.paint();c.restore()
    self.boughs(i)
    self.meadow(i,False)
    x=240+240*q if i in (0,2) else 480
    y=1030-230*q if i in (0,2) else 800
    moving=i in (0,2)
    self.actor(cast[0],x,595,1.05,1,float(moving),float(i==3),i%2==0,240*q if moving else 0)
    self.actor(cast[1],y,595,.92,-1,float(moving),float(i==3),i%2==1,230*q if moving else 0,jump=18*max(0,k.sin(t*6))**2 if i==5 else 0)
    self.drifting_leaves(i,6)
    self.meadow(i,True)
    self.s.flush()
    return bytes(self.s.get_data())

def render(frame):
    return scene(k.Stage(frame/24,scale=1.5),frame)

if __name__=='__main__':
    k.lines=[('rms',1.1,'Come with me!','මාත් එක්ක එන්න!'),('slt',1.1,'Where are we going?','අපි කොහෙද යන්නේ?'),('rms',1.1,'Follow the path!','පාර දිගේ එන්න!'),('slt',1.1,'What a lovely forest!','හරි ලස්සන කැලෑවක්!'),('rms',1.1,'We are good friends.','අපි හොඳ යාළුවෝ.'),('slt',1.1,'Yes, best friends!','ඔව්, හොඳම යාළුවෝ!')]
    k.vol=k.audio()
    k.backs=[]
    for i in (0,2,2,4,4,5):
        b=k.Stage(0,seed=57+i,scale=1.5);b.landscape(i);k.backs.append(b)
    cmd=['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgra','-s','1920x1080','-r','24','-i','-','-i','kite.wav','-vf',"subtitles=kite.srt:force_style='FontName=Noto Sans Sinhala,FontSize=19,Bold=1,Outline=2'",'-c:v','libx264','-preset','veryfast','-pix_fmt','yuv420p','-c:a','aac','-movflags','+faststart','Forest-Friends.mp4']
    with mp.get_context('fork').Pool(4) as pool:
        with sp.Popen(cmd,stdin=sp.PIPE) as enc:
            for frame in pool.imap(render,range(432)):enc.stdin.write(frame)
        if enc.returncode:raise SystemExit(enc.returncode)
