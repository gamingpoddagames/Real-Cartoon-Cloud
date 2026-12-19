"""Short preview using the original human rig; audio-driven mouth amplitude."""
import json, math, subprocess, wave, sys
from pathlib import Path
import numpy as np
import daily_comedy as d
from stage import reach
from motion import ease
from animate import ell
from locomotion import footfall
from human_locomotion import human_pose
plan=json.loads(Path(sys.argv[1]).read_text())['scenes'][0]
out=Path('sugar_output');out.mkdir(exist_ok=True)
fps=24;rate=24000;duration=plan['duration']
audio=np.zeros(int(rate*duration),dtype=np.int16)
cues=[]
for i,q in enumerate(plan['dialogue']):
    wav=out/f'voice{i}.wav'
    subprocess.run(['espeak-ng','-v','en-us+m3' if q['actor']=='king' else 'en-us+m2','-s','155','-w',str(wav),q['en']],check=True)
    raw=subprocess.check_output(['ffmpeg','-v','error','-i',str(wav),'-f','s16le','-ac','1','-ar',str(rate),'-'])
    samples=np.frombuffer(raw,dtype=np.int16)
    n=int((q['end']-q['start'])*rate)
    if len(samples)>n:
        factor=len(samples)/n
        raw=subprocess.check_output(['ffmpeg','-v','error','-i',str(wav),'-af',f'atempo={min(2,factor*1.02)}','-f','s16le','-ac','1','-ar',str(rate),'-'])
        samples=np.frombuffer(raw,dtype=np.int16)
    assert len(samples)<=n, 'Dialogue exceeds slot'
    start=int(q['start']*rate);audio[start:start+len(samples)]=samples
    mouth=[min(1,float(np.sqrt(np.mean(x.astype(float)**2)))/3500) if len(x) else 0 for x in (samples[j:j+800] for j in range(0,n,800))]
    cues.append(dict(speaker=q['actor'],start=q['start'],end=q['end'],text=q['en'],si=q['si'],mouth=mouth,scene='0'))
with wave.open(str(out/'dialogue.wav'),'wb') as w:
    w.setparams((1,2,rate,0,'NONE','not compressed'));w.writeframes(audio.tobytes())
sc=dict(env='court',cast=['andare','king'],positions=[490,950],facing={'andare':'right','king':'left'},rows=[dict(n=q['actor'],en=q['en'],si=q['si'],act='talk',laugh=[]) for q in plan['dialogue']],royal=True,_story_id='andare-sugar',ambient_extras=False)
# Use original rig and distance-based footfall as a support-phase diagnostic.
assert footfall(0,102,.64,15)[2]
def frame(t):
    s,c=d.v.canvas()
    c.set_source_surface(d.background('court'),0,0);c.paint()
    ps=d.people(sc,t,cues)
    p=ps['andare']
    if t<4:
        model,scale,width=d.ROLES['andare']
        p=d.improved_motion.at(t,(240,625),[(0,4,'walk',(490,625))],'right',scale_fn=lambda y:scale,width=width)
        base=ps['andare']
        p.update({k:base[k] for k in ('female','palette','mouth','happy','appearance','royal','design_role','face_time') if k in base})
        p.update(scale=scale,body_width=width,head_view=p['view']);ps['andare']=p
        gait=human_pose((p['x']-240)/scale, min(1,t*4,(4-t)*4))
        for key in ('legs','arms'):
            for i, limb in enumerate(gait[key]):
                old=p[key][i]; root=old['root']; origin=limb['root']
                for part in ('joint','end'):
                    old[part]=tuple(root[j]+limb[part][j]-origin[j] for j in range(2))
                if key=='legs':old['planted']=limb['planted']
        p['hands']=[arm['end'] for arm in p['arms']]
        p['feet']=[leg['end'] for leg in p['legs']]
    # Place the tray within the actual arm reach of the stationary rig.
    root=p['arms'][1]['root'];grab=(root[0]+42,root[1]+38)
    gx,gy=d.world_point(p,grab)
    if t<4:gx+=490-p['x']
    c.set_source_rgb(.43,.23,.10);c.rectangle(gx-42,gy+9,84,12);c.fill()
    for x in (gx-33,gx+25):
        c.rectangle(x,gy+20,8,max(10,625-gy-20));c.fill()
    ell(c,gx,gy+5,43,10,'#c39a48')
    ell(c,gx,gy,34 if t<14 else 27,9,'#fff7dc')
    if 12<=t<17:
        mouth=(p['head'][0]+18,p['head'][1]+22)
        if t<14:reach(p,1,grab,ease(t,12,14))
        elif t<15:
            u=ease(t,14,15);reach(p,1,tuple(a+(b-a)*u for a,b in zip(grab,mouth)))
        elif t<16:reach(p,1,mouth);p['mouth']=.2+.6*abs(math.sin(t*22))
        else:reach(p,1,mouth,1-ease(t,16,17))
    if t>=23:ps['king']['surprise']=.9;ps['king']['mouth']=.35
    for n,p in ps.items():
        x,y=p['x'],p['y'];c.save();c.translate(x,y);c.scale(p['scale']*p['body_width'],p['scale']);c.translate(-x,-y)
        d.heritage.draw(c,p,n);d.story_acting.face_overlay(c,p);c.restore()
        if n=='andare' and 14<=t<15.5:
            hx,hy=d.world_point(p,p['arms'][1]['end']);ell(c,hx,hy-3,5,4,'#fff7dc')
    s.flush();return d.subtitles.compose(s,t,cues)
dst=out/'andare-sugar.mp4'
proc=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pixel_format','bgr0','-video_size','1280x720','-framerate',str(fps),'-i','-','-i',str(out/'dialogue.wav'),'-c:v','libx264','-preset','veryfast','-pix_fmt','yuv420p','-c:a','aac','-movflags','+faststart',str(dst)],stdin=subprocess.PIPE)
try:
    for i in range(duration*fps):
        s=frame(i/fps);s.flush();proc.stdin.write(bytes(s.get_data()))
    proc.stdin.close()
    assert proc.wait()==0
except BaseException:
    proc.kill();proc.wait();raise
subprocess.run(['ffmpeg','-v','error','-xerror','-i',str(dst),'-f','null','-'],check=True)
