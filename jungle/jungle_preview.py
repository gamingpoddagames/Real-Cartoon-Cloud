"""Original 2D Daddabha folktale, using the Real Cartoon Cairo engine.
Animal voices are fictional dialogue. Story adapted from the traditional Jataka."""
import os,sys,math,json,asyncio,subprocess,wave
from pathlib import Path
import numpy as np
import cairo
import andare_sugar as a
import village_vector as village
import village_animals as animals
import living_nature as nature
import bottom_subtitles as sub
import cartoon_intro as intro
import cartoon_cta as cta
from animate import ell,shape,line,ease
from video_verify import verify
from story_thumbnail import create
ROOT=Path(__file__).resolve().parent
OUT=ROOT/'jungle_output';OUT.mkdir(exist_ok=True)
TITLE='ලෝකෙ පෙරළෙනවෝ!'
ID='hare-world-tumbling'
FPS=30;SR=24000
# The roles reuse the previously accepted neural profiles; the actors are animals, not humans.
ROWS=[
 [('narrator','A little hare was resting under a tree in the forest.','කැලේ පුංචි හාවෙක් ගහක් යට විවේක ගනිමින් හිටියා.'),
  ('son','What a lovely quiet morning! I think I will have a little nap.','අද හරිම නිස්කලංක උදෑසනක්! මම ටිකක් නිදාගන්නම්.'),
  ('narrator','Just then, a ripe wood apple fell onto a dry palm leaf with a loud thud.','ඒ එක්කම ඉදුණු බෙලි ගෙඩියක් වියළි තල් කොළයක් මතට මහ හඬින් වැටුණා.'),
  ('son','Oh no! The world is falling apart! Run for your lives!','අයියෝ! ලෝකෙ පෙරළෙනවෝ! පණ බේරගෙන දුවපල්ලෝ!')],
 [('wife','Little hare, why are you running so fast?','පුංචි හාවෝ, ඇයි ඔයා මෙච්චර වේගෙන් දුවන්නේ?'),
  ('son','The world is falling apart! Come with me!','ලෝකෙ පෙරළෙනවා! මාත් එක්ක දුවන්න!'),
  ('wife','Oh dear! Wait for me!','අනේ! මාවත් එක්කගෙන යන්න!')],
 [('andare','What is all this noise? Where are you going?','මොකක්ද මේ කලබලේ? ඔයාලා කොහෙද දුවන්නේ?'),
  ('son','The world is falling apart! Hurry!','ලෝකෙ පෙරළෙනවා! ඉක්මන් කරන්න!'),
  ('villager','Everyone is running! We had better go too!','හැමෝම දුවනවා! අපිත් දුවමු!'),
  ('farmer','Make way! I cannot run as fast as you little hares!','ඉඩ දෙන්න! පුංචි හාවෝ වගේ මට වේගෙන් දුවන්න බෑ!'),
  ('narrator','More and more animals joined the frightened crowd.','බය වෙච්ච සතුන් තව තවත් ඔවුන්ට එකතු වුණා.')],
 [('narrator','A wise lion saw the animals rushing toward the edge of the forest.','නුවණැති සිංහයෙක් සතුන් කැලේ කෙළවරට දුවනවා දැක්කා.'),
  ('king','Stop! Stop, everyone! Where are you going?','නවතින්න! හැමෝම නවතින්න! ඔයාලා කොහෙද යන්නේ?'),
  ('farmer','The world is breaking apart! That is what the others told me.','ලෝකෙ පෙරළෙනවලු! අනිත් අය මට කිව්වේ එහෙමයි.'),
  ('king','Did anyone actually see it happen?','ඇත්තටම ඒක වෙනවා දැක්ක කෙනෙක් ඉන්නවද?'),
  ('son','I heard a terrible sound under the tree. I ran away.','මට ගහ යටදී මහ හඬක් ඇහුණා. මම බයේ දිව්වා.'),
  ('king','Then show me where you heard it. We must find out the truth.','එහෙනම් ඒ හඬ ඇහුණ තැන මට පෙන්වන්න. අපි ඇත්ත හොයාගමු.')],
 [('narrator','The lion took the little hare back to the tree.','සිංහයා පුංචි හාවාව ආපහු ඒ ගහ ළඟට එක්කගෙන ගියා.'),
  ('son','It was right here. I am still a little frightened.','මෙන්න මෙතැන තමයි. මට තාමත් ටිකක් බයයි.'),
  ('king','Look carefully. There is a ripe fruit on that dry leaf. The ground is perfectly safe.','හොඳින් බලන්න. වියළි කොළය උඩ ඉදුණු ගෙඩියක් තියෙනවා. පොළොවට කිසිම හානියක් වෙලා නෑ.'),
  ('son','A wood apple! Oh, what a silly mistake I made!','බෙලි ගෙඩියක්! අනේ, මට වෙච්ච මෝඩකමක්!')],
 [('narrator','Together they returned to the waiting animals.','දෙන්නා එකතු වෙලා බලාගෙන හිටපු සතුන් ළඟට ආපහු ගියා.'),
  ('king','Do not be afraid. A falling fruit made that sound, not the end of the world.','බය වෙන්න එපා. ඒ හඬ ඇහුණේ ගෙඩියක් වැටුණු නිසා. ලෝකෙ පෙරළිලා නෑ.'),
  ('son','I am sorry, friends. I should have looked before I ran.','යාලුවනේ, මට සමාවෙන්න. දුවන්න කලින් මම හොඳින් බලන්න තිබුණා.'),
  ('wife','Next time, let us check before we believe a rumour.','ඊළඟ පාර කටකතාවක් විශ්වාස කරන්න කලින් අපි ඇත්ත හොයා බලමු.'),
  ('narrator','The animals went home safely, and the forest was peaceful once again.','සතුන් ආරක්ෂිතව ගෙවල්වලට ගියා. කැලේට ආපහු සාමය උදා වුණා.')]
]
SOURCE='https://ancient-buddhist-texts.net/English-Texts/Jataka/322.htm'
# Original species art, each with independent body and paw movement.
INK='#503D2C'
def start(c,x,y,face,z):
    animals.shadow(c,x,y,43*z,6*z)
    c.save();c.translate(x,y);c.scale(z*face,z)
def paw(c,x,top,phase,speed,z,coat,dark,width=7):
    # Stance phase matches the root velocity, rather than using an unrelated clock.
    period=.58 if speed>100 else .82
    travel=min(23,speed*period*.60/(2*z))
    q=phase%1
    if speed<1:dx=lift=0
    elif q<.60:dx=travel*(1-2*q/.60);lift=0
    else:u=(q-.60)/.40;dx=travel*(-1+2*u);lift=math.sin(math.pi*u)*min(17,travel*.85)
    kx=x+dx*.5
    line(c,[(x,top),(kx,top*.48),(x+dx,-lift-5)],INK,width+2)
    line(c,[(x,top),(kx,top*.48),(x+dx,-lift-5)],coat,width)
    ell(c,x+dx+2,-lift-2,width*.75,3.8,coat,INK,1)
def hare(c,x,y,t,face,z,speed,mouth=0,sleep=0,pale=False):
    start(c,x,y,face,z)
    col='#B99B77' if not pale else '#E0D2B9';dark='#8B6E53' if not pale else '#BAA488';cream='#F4E8CF'
    phase=(t*(2.55 if speed>110 else 1.65))%1
    bob=(12*math.sin(math.pi*phase)**2 if speed>1 else 0)
    c.translate(0,-bob)
    # Back paws fold under the rump at landing, front paws reach forward.
    for i,xx in enumerate((-24,22)):paw(c,xx,-26,phase+i*.50,speed,z,dark,dark,8)
    ell(c,-39,-30,11,11,cream,INK,1.4)
    ell(c,-12,-34,32,28-sleep*10,col,INK,1.7)
    ell(c,-17,-24,23,19,cream)
    ell(c,-23,-19,17,16,col,INK,1.2)
    for i,xx in enumerate((-23,19)):paw(c,xx,-23,phase+i*.5+.13,speed,z,col,dark,8)
    hx=22;hy=-54+sleep*17
    for i,ex in enumerate((hx-12,hx+4)):
        tilt=-.26-.28*math.sin(t*8+i)*float(speed>1)-.7*sleep
        ell(c,ex-5,hy-27,7,28,col,INK,1.5,tilt)
        ell(c,ex-5,hy-28,3.5,21,'#DFA9AA',None,1,tilt)
    ell(c,hx,hy,24,22,col,INK,1.6);ell(c,hx+13,hy+10,16,12,cream)
    if sleep>.7:line(c,[(hx+3,hy-4),(hx+13,hy-3)],INK,1.8)
    else:animals.eye(c,hx+7,hy-5,t,size=4.3)
    ell(c,hx+27,hy+5,4,3,'#68434A')
    if mouth>.12:ell(c,hx+17,hy+16,7,3+4*mouth,'#753A38',INK,1)
    else:line(c,[(hx+25,hy+9),(hx+21,hy+14),(hx+13,hy+13)],INK,1.2)
    for i in range(2):line(c,[(hx+18,hy+10+i*4),(hx+38,hy+6+i*8)],'#80654F',.8)
    c.restore()
def lion(c,x,y,t,face,z,speed,mouth=0):
    start(c,x,y,face,z);col='#D5A34F';dark='#AF743C';mane='#9D552C'
    phase=t/(.58 if speed>100 else .82)
    for i,xx in enumerate((-43,39)):paw(c,xx,-55,phase+i*.5+.5,speed,z,dark,dark,11)
    shape(c,[('M',-69,-68),('C',-112,-87,-92,-121,-76,-114)],None,dark,5)
    ell(c,-76,-114,9,6,mane)
    ell(c,-14,-68,65,37,col,INK,1.8)
    for i,xx in enumerate((-45,37)):paw(c,xx,-53,phase+i*.5,speed,z,col,dark,12)
    ell(c,44,-87,45,48,mane,INK,2)
    for i in range(9):
        q=i*math.tau/9;ell(c,44+33*math.cos(q),-87+35*math.sin(q),13,17,mane,INK,.8)
    ell(c,50,-97,15,15,col,INK,1.4);ell(c,71,-89,30,31,col,INK,1.6)
    ell(c,84,-75,23,17,'#F2D7A0')
    animals.eye(c,77,-96,t,size=4)
    ell(c,103,-80,7,5,'#503331')
    if mouth>.10:ell(c,91,-64,12,3+7*mouth,'#663333',INK,1.3)
    else:line(c,[(102,-74),(94,-66),(82,-68)],INK,1.3)
    c.restore()
TRUNK_TARGET=None
def elephant(c,x,y,t,face,z,speed,mouth=0):
    start(c,x,y,face,z);col='#889AA2';dark='#657983'
    phase=t/(.65 if speed>100 else .92)
    for i,xx in enumerate((-58,24)):paw(c,xx,-69,phase+i*.5+.5,speed,z,dark,dark,18)
    shape(c,[('M',-79,-92),('Q',-101,-55,-98,-39)],None,dark,4)
    shape(c,[('M',-86,-85),('C',-103,-129,-65,-151,-24,-146),('C',12,-151,46,-142,66,-123),('Q',86,-91,53,-60),('Q',22,-43,-15,-52),('Q',-49,-45,-76,-65),('Z',)],col,INK,1.8)
    shape(c,[('M',-77,-118),('Q',-37,-145,8,-136),('Q',33,-132,49,-116),('Q',-7,-125,-66,-105),('Z',)],'#a7b8be')
    for i,xx in enumerate((-38,47)):paw(c,xx,-65,phase+i*.5,speed,z,col,dark,19)
    shape(c,[('M',53,-149),('C',19,-165,5,-122,21,-83),('Q',40,-58,63,-81),('Q',82,-116,53,-149),('Z',)],dark,INK,1.5)
    shape(c,[('M',42,-137),('Q',17,-123,32,-91),('Q',49,-79,55,-105),('Z',)],'#91a3ac')
    ell(c,79,-105,41,39,col,INK,1.6)
    # Trunk tip follows a physical grip target during the clearing action.
    target=TRUNK_TARGET
    if target is None:
        tx,ty=139,-35+5*math.sin(t*2.1)
    else:
        tx,ty=(target[0]-x)/(face*z),(target[1]-y)/z
    shape(c,[('M',104,-113),('C',130,-105,117,-60,tx-8,ty-4),('Q',tx+4,ty-9,tx+8,ty),('Q',tx+2,ty+12,tx-9,ty+8),('C',102,-24,94,-63,91,-89),('Z',)],col,INK,1.7)
    shape(c,[('M',99,-87),('Q',130,-73,132,-91),('Q',122,-80,101,-98),('Z',)],'#F2E5CA',INK,.9)
    animals.eye(c,92,-114,t,size=4)
    if mouth>.1:ell(c,96,-82,8,3+3*mouth,'#64423E')
    c.restore()
def monkey(c,x,y,t,face,z,speed,mouth=0):
    start(c,x,y,face,z);col='#95623C';light='#E3B78A'
    phase=t/(.58 if speed>100 else .82)
    shape(c,[('M',-34,-45),('C',-94,-80,-82,-127,-56,-100),('Q',-45,-90,-62,-83)],None,col,7)
    for i,xx in enumerate((-24,20)):paw(c,xx,-39,phase+i*.5+.5,speed,z,col,col,7)
    ell(c,-7,-45,34,26,col,INK,1.7)
    for i,xx in enumerate((-24,20)):paw(c,xx,-37,phase+i*.5,speed,z,col,col,8)
    ell(c,20,-73,10,12,col,INK,1.4);ell(c,38,-70,26,25,col,INK,1.5)
    ell(c,44,-69,19,18,light);animals.eye(c,51,-75,t,size=3.8)
    ell(c,58,-64,4,3,INK)
    if mouth>.1:ell(c,53,-55,8,3+4*mouth,'#6A3533',INK,1)
    else:line(c,[(49,-55),(60,-55)],INK,1)
    c.restore()
def deer(c,x,y,t,face,z,speed,mouth=0):
    animals.deer(c,x,y,t,face=face,scale=z,moving=float(speed>1))
def say(cues,role,t):
    q=next((q for q in cues if q['speaker']==role and q['start']<=t<q['end']),None)
    return q['mouth'][min(len(q['mouth'])-1,int((t-q['start'])*30))] if q and q['mouth'] else 0
def cue(cues,role,prefix=None,default=0):
    q=next((q for q in cues if q['speaker']==role and (not prefix or q['text'].startswith(prefix))),None)
    return q['start'] if q else default
# Fix exact end position and continuity; both velocity and the displayed displacement agree.
def travel(t,begin,end,xa,xb):
    if t<=begin:return xa,0
    if t>=end:return xb,0
    u=(t-begin)/(end-begin);k=.12
    if u<k:p=u*u/(2*k);v=u/k
    elif u>1-k:p=1-k-(1-u)**2/(2*k);v=(1-u)/k
    else:p=u-k/2;v=1
    return xa+(xb-xa)*p/(1-k),abs(xb-xa)*v/((end-begin)*(1-k))
TITLE='දිය පාරේ අලුත් යාළුවා'
ID='jungle-river-friends'
ROWS=[
 [('rabbit','rabbit asks','වඳුරෝ, අද දිය පාරේ වතුර හරි අඩුයි නේද?'),('monkey','monkey answers','ඔව් බං. උඩ පැත්තට ගිහින් බලමු.'),('rabbit','rabbit agrees','හරි, මාත් එන්නම්.')],
 [('elephant','elephant calls','ඒයි, දෙන්නා පොඩ්ඩක් ඉන්න! මේ අත්ත හිර වෙලානේ.'),('monkey','monkey offers','අලි යාළුවේ, ඔයාට ඒක අයින් කරන්න පුළුවන්ද?'),('elephant','elephant agrees','පුළුවන්. ඔයාලා පොඩ්ඩක් අයිනට වෙන්න.')],
 [('rabbit','rabbit thanks','අන්න, දැන් වතුර එනවා! හරිම ෂෝක්!'),('elephant','elephant replies','හොඳයි. දැන් හැමෝටම වතුර බොන්න පුළුවන්.'),('monkey','monkey jokes','එහෙනම් මං නාගන්නත් යනවා!'),('rabbit','rabbit laughs','අපෝ, අපිට වතුර ටිකක් ඉතුරු කරන්න හොඳේ!')]]
CAST={'rabbit':(hare,1.65),'monkey':(monkey,1.45),'elephant':(elephant,1.55)}
def render(i,t,cues,duration=None,global_t=0):
    s=cairo.ImageSurface(cairo.FORMAT_RGB24,1280,720);c=cairo.Context(s)
    env,variant=[('jungle',2),('jungle',4),('jungle',4)][i]
    village.render(c,env,variant,'day',t,'clear');nature.motion(c,env,t,'day','clear')
    global TRUNK_TARGET
    TRUNK_TARGET=None
    entries=[]
    def add(role,x,y,face=1,speed=0):
        fn,z=CAST[role];m=say(cues,role,t)
        entries.append((y,lambda:fn(c,x,y,t,face,z,speed,m)))
    def move(role,xa,xb,y,end):
        x,v=travel(t,0,end,xa,xb);add(role,x,y,1 if xb>xa else -1,v)
    if i==0:
        move('rabbit',205,510,650,2.6);add('monkey',745,624,-1)
    else:
        q=next((q for q in cues if q['speaker']=='elephant' and q['text']=='elephant agrees'),None)
        at=q['end'] if q else 0
        u=ease(t,at-.9,at+1.1) if i==1 else 1.
        # Foreground creek: pool upstream, dry channel downstream until log clears.
        shape(c,[('M',575,420),('Q',640,490,590,550),('L',530,720),('L',810,720),('Q',735,620,760,550),('Q',790,490,690,420),('Z',)],'#a7926b','#756343',3)
        shape(c,[('M',587,420),('Q',650,490,609,552),('L',744,552),('Q',775,490,679,420),('Z',)],'#419dba','#307991',2)
        flow=ease(u,.65,1.)
        if flow>0:
            c.save();c.rectangle(0,550,1280,170*flow);c.clip()
            shape(c,[('M',609,550),('Q',600,630,550,720),('L',790,720),('Q',720,630,744,550),('Z',)],'#419dba','#307991',2)
            for k in range(7):
                yy=557+(t*45+k*25)%165
                line(c,[(630,yy),(697,yy+3)],'#a6e2e6',2)
            c.restore()
        # Log spans the actual channel before the grip; ends on dry right bank.
        lx=675+u*280;ly=552+u*120
        c.save();c.translate(lx,ly);c.rotate(-.04+u*.12)
        line(c,[(-90,0),(90,0)],'#594029',30)
        line(c,[(-80,-6),(80,-6)],'#a47a48',8)
        ell(c,90,0,12,15,'#c39a62','#594029',2)
        c.restore()
        if i==1:
            move('rabbit',205,335,650,2.5);move('monkey',345,495,605,3.2)
        else:
            add('rabbit',330,660,1);add('monkey',495,620,1)
        # Elephant faces the log and reaches before it moves; grip persists throughout lift.
        TRUNK_TARGET=(lx-55,ly-6) if i==1 and at-.9<=t<=at+1.1 else None
        add('elephant',1035,630,-1)
    for _,paint in sorted(entries,key=lambda q:q[0]):paint()
    TRUNK_TARGET=None
    # Keep promotional overlays out of the story action.
    s.flush();return sub.compose(s,t,cues)
def story_data():
    return dict(id=ID,title=TITLE,category='animal',youtube={'thumbnail_scene':3},
                scenes=[dict(rows=[dict(n=n,en=en,si=si,laugh=[]) for n,en,si in rows],visual={'animals':True}) for rows in ROWS])
def tests():
    sub.selftest()
    for i,rows in enumerate(ROWS):
        cues=[dict(speaker=n,start=3*j,end=3*j+2.7,text=en,si=si,mouth=[.5]*81) for j,(n,en,si) in enumerate(rows)]
        for t in (1.,4.,7.):
            render(i,t,cues).write_to_png(str(OUT/f'preview_{i+1}_{t}.png'))
    for xa,xb in [(0,800),(800,0)]:
        assert travel(0,0,4,xa,xb)==(xa,0) and travel(4,0,4,xa,xb)==(xb,0)
        assert all(0<=travel(i/30,0,4,xa,xb)[0]<=800 for i in range(121))
    print('Three animated scenes and motion tests ready',flush=True)
def sound_mix(duration,cues,bounds):
    import shutil
    shutil.copy2(OUT/'dialogue.wav',OUT/'dialogue_animals.wav')
def main():
    if '--preflight' in sys.argv:tests();return
    studio=os.environ.get('CARTOON_VOICE_STUDIO_V4')=='1'
    os.environ['CARTOON_EXACT_VOICES']='0' if studio else '1'
    a.OUT=OUT;a.STORY=[(str(i),r) for i,r in enumerate(ROWS)];a.LAUGH_BEATS={}
    a.PROFILES.update(king=('en-US-BrianNeural','-7%','-12Hz'),villager=('en-US-AndrewNeural','-2%','-5Hz'),farmer=('en-GB-ThomasNeural','-10%','-14Hz'))
    if studio:
        import sinhala_dub
        a.SI_ACTIONS={key: ('talk' if not si.rstrip().endswith('?') else 'question') for rows in ROWS for role,key,si in rows}
        from voice_studio_v4 import ROLES
        ROLES.update(monkey=('si_LK-ashoka-medium.onnx',2,1.22,'comedy'),elephant=('si_LK-ashoka-medium.onnx',-3.6,1.13,'calm'))
        duration,cues,bounds=asyncio.run(sinhala_dub.audio(a))
        assert all(q['backend']=='voice-studio-v4-piper' for q in cues)
        from voice_script_check import check
        check(OUT,a.STORY,cues)
    else:
        duration,cues,bounds=asyncio.run(a.audio())
        assert all(q['backend']=='edge-tts' and q['voice']==a.PROFILES[q['speaker']][0] for q in cues)
    sound_mix(duration,cues,bounds);__import__('shutil').copy2(OUT/'dialogue_animals.wav',OUT/'dialogue_cta.wav')
    frames,info=intro.prepare(a,OUT,cues,duration)
    local=[[dict(q,start=q['start']-lo,end=q['end']-lo) for q in cues if q['scene']==name] for name,lo,hi in bounds]
    for i,cs in enumerate(local):
        t= max(.5,(cs[-1]['end']*.52)) if i==2 else 2.8
        render(i,t,cs).write_to_png(str(OUT/f'scene_{i+1}.png'))
    proc=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pixel_format','bgr0','-video_size','1280x720','-framerate','30','-i','-','-an','-c:v','libx264','-threads','4','-preset','veryfast','-crf','21','-pix_fmt','yuv420p',str(OUT/'silent.mp4')],stdin=subprocess.PIPE)
    for j in range(frames):proc.stdin.write(intro.frame(j/30,frames/30).get_data())
    i=0
    for j in range(duration*FPS):
        t=j/FPS
        while i+1<len(bounds) and t>=bounds[i+1][1]:i+=1
        proc.stdin.write(render(i,max(0,t-bounds[i][1]),local[i],duration,t).get_data())
        if j%900==0:print('Rendered',j,'/',duration*FPS,flush=True)
    proc.stdin.close();assert proc.wait()==0
    mp4=OUT/(ID+'.mp4')
    subprocess.run(['ffmpeg','-v','error','-y','-i',str(OUT/'silent.mp4'),'-i',str(OUT/'dialogue_with_intro.wav'),'-map','0:v','-map','1:a','-c:v','copy','-c:a','aac','-b:a','160k','-movflags','+faststart',str(mp4)],check=True)
    verified=verify(mp4,frames+duration*FPS)
    report=dict(id=ID,title=TITLE,category='animal',genre='original_jungle_adventure',sources=[],video=mp4.name,duration=(frames+duration*FPS)/FPS,story_duration=duration,scenes=len(ROWS),dialogue_language='si-LK' if studio else 'en',voice_backends=sorted({q['backend'] for q in cues}),subtitle_style=sub.VERSION,animal_dialogue='fictional dramatization',character_renderer='original_articulated_animals',intro=info,stream_verification=verified,preview=True,manual_review_required=True)
    (OUT/'verification.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8')
    create(story_data(),OUT,OUT/'thumbnail.jpg')
    (OUT/'story_sources.txt').write_text('Original fictional jungle story.\n',encoding='utf-8')
    print('Verified',mp4,flush=True)
if __name__=='__main__':main()
