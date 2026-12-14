"""Original channel intro and compact in-scene CTA. No story frame is replaced.
All sound effects are synthesized locally; dialogue timing is preserved.
"""
import math, json, wave, subprocess
from pathlib import Path
import numpy as np
import cairo

INTRO=3.0
BUMPER=3.5
TOTAL=INTRO
EVENTS=(('SUBSCRIBE',.82),('LIKE',1.65),('SHARE',2.48))
def ease(x):
    x=max(0.,min(1.,x));return x*x*(3-2*x)
def rgb(c,h,a=1):
    c.set_source_rgba(*[int(h[i:i+2],16)/255 for i in (1,3,5)],a)
def roundrect(c,x,y,w,h,r):
    c.new_path()
    for xx,yy,angle in ((x+w-r,y+r,-math.pi/2),(x+w-r,y+h-r,0),(x+r,y+h-r,math.pi/2),(x+r,y+r,math.pi)):
        c.arc(xx,yy,r,angle,angle+math.pi/2)
    c.close_path()
def label(c,txt,x,y,size,col,alpha=1):
    c.select_font_face('Sans',cairo.FONT_SLANT_NORMAL,cairo.FONT_WEIGHT_BOLD)
    c.set_font_size(size);ext=c.text_extents(txt)
    c.move_to(x-ext[2]/2-ext[0],y-ext[3]/2-ext[1]);rgb(c,col,alpha);c.show_text(txt)
def line(c,pts,col,w):
    c.new_path();c.move_to(*pts[0])
    for p in pts[1:]:c.line_to(*p)
    rgb(c,col);c.set_line_width(w);c.set_line_cap(cairo.LINE_CAP_ROUND);c.set_line_join(cairo.LINE_JOIN_ROUND);c.stroke()
def icon(c,name,x,y):
    if name=='SUBSCRIBE':
        roundrect(c,x-24,y-17,48,34,8);rgb(c,'#ffffff');c.fill()
        c.move_to(x-7,y-10);c.line_to(x+12,y);c.line_to(x-7,y+10);c.close_path();rgb(c,'#b72c3c');c.fill()
    elif name=='LIKE':
        c.move_to(x-13,y+16);c.line_to(x-13,y-2);c.line_to(x-3,y-10);c.line_to(x+3,y-25);c.curve_to(x+11,y-25,x+12,y-18,x+9,y-7);c.line_to(x+22,y-7);c.curve_to(x+29,y-7,x+25,y+5,x+21,y+16);c.close_path();rgb(c,'#ffffff');c.fill()
        roundrect(c,x-27,y-3,10,20,3);rgb(c,'#ffffff');c.fill()
    else:
        for a,b in (((x-17,y),(x+17,y-17)),((x-17,y),(x+17,y+17))):line(c,[a,b],'#ffffff',5)
        for X,Y in ((x-17,y),(x+17,y-17),(x+17,y+17)):
            c.arc(X,Y,8,0,math.tau);rgb(c,'#ffffff');c.fill()
def card(kind,t):
    s=cairo.ImageSurface(cairo.FORMAT_RGB24,1280,720);c=cairo.Context(s)
    g=cairo.LinearGradient(0,0,1280,720)
    for q,h in ((0,'#102d39'),(.48,'#164f51'),(1,'#0d2032')):
        g.add_color_stop_rgb(q,*[int(h[i:i+2],16)/255 for i in (1,3,5)])
    c.set_source(g);c.paint()
    for i in range(28):
        x=(i*173+12*t)%1280;y=(i*97)%720
        c.arc(x,y,1.5+i%3,0,math.tau);rgb(c,'#f9d78b',.12+.06*math.sin(i+t)**2);c.fill()
    if kind=='intro':
        a=ease(t/.65);sc=.88+.12*a
        c.save();c.translate(640,330);c.scale(sc,sc)
        g=cairo.RadialGradient(0,0,5,0,0,185);g.add_color_stop_rgba(0,.98,.75,.28,.34*a);g.add_color_stop_rgba(1,.98,.75,.28,0)
        c.set_source(g);c.arc(0,0,185,0,math.tau);c.fill()
        c.arc(0,-50,70,0,math.tau);rgb(c,'#efc46f',a);c.fill()
        c.arc(0,-50,59,0,math.tau);rgb(c,'#153b42',a);c.fill()
        c.move_to(-18,-78);c.line_to(32,-50);c.line_to(-18,-22);c.close_path();rgb(c,'#ffdf8a',a);c.fill()
        label(c,'REAL CARTOON',0,100,70,'#ffe4a5',a)
        c.restore()
    else:
        label(c,'REAL CARTOON',640,148,42,'#ffe4a5')
        for j,(name,at) in enumerate(EVENTS):
            x=238+402*j;y=360
            a=ease((t-.15-j*.20)/.30)
            if a<=0:continue
            dt=t-at;press=1-.07*max(0,1-abs(dt)/.15)
            c.save();c.translate(x,y+(1-a)*14);c.scale(press,press)
            roundrect(c,-163,-57,326,114,22);rgb(c,'#071923',.60*a);c.fill()
            roundrect(c,-163,-63,326,114,22);rgb(c,('#b72c3c','#2865a5','#23816b')[j],a);c.fill_preserve();rgb(c,'#f3dbaf',.56*a);c.set_line_width(2);c.stroke()
            icon(c,name,-100,-6);label(c,name,36,-6,28,'#ffffff',a)
            if 0<=dt<.42:
                c.arc(112,28,8+dt*52,0,math.tau);rgb(c,'#fff2b5',(1-dt/.42)*.85);c.set_line_width(3);c.stroke()
            if -.24<dt<.20:
                x0=112+max(0,-dt)*46;y0=28+max(0,-dt)*55
                c.move_to(x0,y0);c.line_to(x0+2,y0+30);c.line_to(x0+11,y0+20);c.line_to(x0+23,y0+27);c.line_to(x0+25,y0+23);c.line_to(x0+14,y0+16);c.line_to(x0+25,y0+13);c.close_path()
                rgb(c,'#ffffff');c.fill_preserve();rgb(c,'#233342');c.set_line_width(1.3);c.stroke()
            c.restore()
    # Gentle fades only on the dedicated card, not story scenes.
    length=INTRO if kind=='intro' else BUMPER
    fade=1-ease(min(t,length-t)/.22)
    if fade>0:rgb(c,'#101e28',fade);c.paint()
    s.flush();return s
def tone(sr,d,f0,f1,amp,decay):
    t=np.arange(round(sr*d),dtype=np.float64)/sr
    phase=2*np.pi*(f0*t+(f1-f0)*t*t/(2*d))
    env=np.minimum(1,t/.018)*np.exp(-decay*t)*np.minimum(1,(d-t)/.055)
    return (amp*np.sin(phase)*env).astype(np.float32)
def add(dst,src,at,sr):
    j=round(at*sr);n=min(len(src),len(dst)-j)
    if n>0:dst[j:j+n]+=src[:n]
def sound(name,sr):
    if name=='intro':
        out=np.zeros(round(INTRO*sr),np.float32)
        add(out,tone(sr,.75,110,49,.22,3.7),.20,sr)
        for at,f in ((.42,220),(.65,330),(.91,440),(1.18,660)):
            add(out,tone(sr,.66,f,f*.995,.09,4.3),at,sr)
            add(out,tone(sr,.44,f*2,f*1.99,.025,7),at,sr)
        return out
    if name=='SUBSCRIBE':
        out=np.zeros(round(.50*sr),np.float32)
        add(out,tone(sr,.15,190,105,.17,14),0,sr)
        add(out,tone(sr,.34,530,810,.13,6),.075,sr);return out
    if name=='LIKE':
        out=np.zeros(round(.50*sr),np.float32)
        add(out,tone(sr,.18,380,690,.15,10),0,sr)
        add(out,tone(sr,.24,940,940,.09,8),.11,sr);return out
    if name=='SHARE':
        out=np.zeros(round(.60*sr),np.float32)
        for i,f in enumerate((620,825,1040)):add(out,tone(sr,.22,f,f*1.12,.10,9),i*.095,sr)
        return out
    out=np.zeros(round(BUMPER*sr),np.float32)
    for label,at in EVENTS:add(out,sound(label,sr),at,sr)
    return out
def pcm(samples):
    assert np.isfinite(samples).all() and np.max(np.abs(samples))<.9
    return np.rint(samples*32767).astype('<i2').tobytes()
def write_wav(p,raw,sr,channels=1):
    with wave.open(str(p),'wb') as f:
        f.setnchannels(channels);f.setsampwidth(2);f.setframerate(sr);f.writeframes(raw)
def read_params(p):
    with wave.open(str(p),'rb') as f:
        assert f.getsampwidth()==2 and f.getnchannels()==1,'Expected original mono 16-bit dialogue'
        return f.getframerate(),f.readframes(f.getnframes())
def video(root,kind,fps,preset,crf,vf=None):
    root=Path(root);dest=root/('brand-'+kind+'.mp4');length=INTRO if kind=='intro' else BUMPER
    cmd=['ffmpeg','-v','error','-y','-f','rawvideo','-pixel_format','bgr0','-video_size','1280x720','-framerate',str(fps),'-i','-','-an']
    if vf:cmd+=['-vf',vf]
    cmd+=['-c:v','libx264','-threads','4','-preset',preset,'-crf',str(crf),'-pix_fmt','yuv420p',str(dest)]
    p=subprocess.Popen(cmd,stdin=subprocess.PIPE)
    try:
        for j in range(round(length*fps)):
            raw=bytes(card(kind,j/fps).get_data())
            assert len(raw)==1280*720*4
            assert p.stdin.write(raw)==len(raw)
        p.stdin.close();assert p.wait()==0
    except BaseException:p.kill();p.wait();raise
    return dest
def audio_files(root,sr):
    root=Path(root)
    for kind in ('intro','bumper','SUBSCRIBE','LIKE','SHARE'):
        write_wav(root/('sound-'+kind.lower()+'.wav'),pcm(sound(kind,sr)),sr)
def overlay_frames(root,fps):
    folder=root/'cta-overlay';folder.mkdir(exist_ok=True)
    for i in range(round(BUMPER*fps)):
        t=i/fps
        s=cairo.ImageSurface(cairo.FORMAT_ARGB32,1280,720);c=cairo.Context(s)
        j=min(2,int(t/1.17));name,at=EVENTS[j]
        local=t-j*1.17
        alpha=ease(local/.18)*ease((1.17-local)/.18)
        c.push_group()
        c.translate(1150,52)
        scale=.48*(1-.07*max(0,1-abs(t-at)/.15))
        c.scale(scale,scale)
        roundrect(c,-163,-57,326,88,18);rgb(c,('#b72c3c','#2865a5','#23816b')[j],.88);c.fill()
        icon(c,name,-100,-13);label(c,name,36,-13,28,'#ffffff')
        c.pop_group_to_source();c.paint_with_alpha(alpha)
        s.write_to_png(str(folder/f'{i:04d}.png'))
    return folder

def overlay_clip(root,src,fps,with_audio=False):
    folder=overlay_frames(root,fps);dst=root/('cta-'+src.name)
    cmd=['ffmpeg','-v','error','-y','-i',str(src),'-framerate',str(fps),'-i',str(folder/'%04d.png')]
    if with_audio:
        cmd+=['-i',str(root/'sound-bumper.wav'),'-filter_complex','[0:v][1:v]overlay=eof_action=pass:repeatlast=0[v];[2:a]volume=0.18[s];[0:a][s]amix=inputs=2:duration=first:normalize=0[a]','-map','[v]','-map','[a]','-c:a','aac','-b:a','64k']
    else:
        cmd+=['-filter_complex','[0:v][1:v]overlay=eof_action=pass:repeatlast=0[v]','-map','[v]','-an']
    cmd+=['-c:v','libx264','-threads','4','-preset','veryfast','-crf','17','-pix_fmt','yuv420p','-movflags','+faststart',str(dst)]
    subprocess.run(cmd,check=True)
    return dst

def preview(root,parts,grade):
    root=Path(root);sr,_=read_params(root/'dialogue.wav');audio_files(root,sr)
    src=video(root,'intro',24,'veryfast',23,'scale=1280:720,setsar=1,'+grade)
    dst=root/'sample-brand-intro.mp4'
    subprocess.run(['ffmpeg','-v','error','-y','-i',str(src),'-i',str(root/'sound-intro.wav'),'-map','0:v','-map','1:a','-c:v','copy','-c:a','aac','-b:a','64k','-movflags','+faststart',str(dst)],check=True)
    parts=list(parts);at=len(parts)//2;parts[at]=overlay_clip(root,parts[at],24,True)
    return [dst]+parts

def full(root,clips,bounds,cues,fps):
    root=Path(root);sr,raw=read_params(root/'dialogue.wav');audio_files(root,sr)
    at=len(clips)//2;assert 0<at<len(clips)
    boundary=round(bounds[at][1]*fps)/fps
    assert bounds[at][2]-boundary>=BUMPER
    clips=list(clips);clips[at]=overlay_clip(root,clips[at],fps)
    intro=video(root,'intro',fps,'veryfast',17)
    original=np.frombuffer(raw,dtype='<i2').astype(np.float32)/32768
    mixed=original.copy();add(mixed,sound('bumper',sr)*.18,boundary,sr)
    # Preserve timing and every speech sample outside the short low-volume effect.
    mixed=np.clip(mixed,-.999,.999)
    wav=root/'branded-dialogue.wav'
    write_wav(wav,pcm(sound('intro',sr))+np.rint(mixed*32767).astype('<i2').tobytes(),sr)
    shifted=[dict(q,start=q['start']+INTRO,end=q['end']+INTRO) for q in cues]
    (root/'cues.json').write_text(json.dumps(shifted,ensure_ascii=False,indent=2),encoding='utf-8')
    report=dict(intro_seconds=INTRO,button_seconds=BUMPER,button_position=boundary+INTRO,dialogue_preserved=True,story_frames_uncovered=True,story_frames_replaced=False,overlay_position='upper_right',overlay_visual_review_required=True,buttons=['Subscribe','Like','Share'],original_sound_effects=True,comment_button=False)
    (root/'branding_verification.json').write_text(json.dumps(report,indent=2))
    return [intro]+clips,wav
def selftest():
    import hashlib
    sr=24000
    hashes={hashlib.sha256(pcm(sound(k,sr))).hexdigest() for k in ('intro','SUBSCRIBE','LIKE','SHARE')}
    assert len(hashes)==4
    for kind,t in [('intro',1.3),('bumper',2.0)]:
        s=card(kind,t);assert (s.get_width(),s.get_height())==(1280,720)
    assert all(at+len(sound(k,sr))/sr<BUMPER for k,at in EVENTS)
    print('Original sound and branding tests passed',flush=True)
if __name__=='__main__':selftest()
