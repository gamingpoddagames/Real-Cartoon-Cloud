import math,io,subprocess,re
from pathlib import Path
import cairosvg
from PIL import Image
OUT=Path(__file__).parent
W,H=960,540
def face_svg(t, mood):
 p=math.sin(t*3); smile={'happy':1,'sad':-1,'angry':-.35,'surprise':0,'talk':.2,'neutral':0}[mood]; blink=max(0,1-abs((t%3.7)-1.6)/.12); eye=max(1,10*(1-blink)*(1.4 if mood=='surprise' else .68 if mood=='angry' else 1)); mouth= (4+12*abs(math.sin(t*10))) if mood=='talk' else 18 if mood=='surprise' else 3+max(0,smile)*6; brow= -8 if mood=='surprise' else 7 if mood=='angry' else -2; sway=2*math.sin(t*1.6)
 s=[f'''<svg xmlns="http://www.w3.org/2000/svg" width="720" height="540" viewBox="0 0 720 540"><defs>
 <radialGradient id="bg"><stop stop-color="#d8e2cf"/><stop offset="1" stop-color="#6b8982"/></radialGradient>
 <radialGradient id="skin" cx="35%" cy="28%" r="80%"><stop stop-color="#efc19a"/><stop offset=".5" stop-color="#bb805b"/><stop offset="1" stop-color="#754331"/></radialGradient>
 <linearGradient id="neck" x2="1" y2="1"><stop stop-color="#81503b"/><stop offset=".55" stop-color="#c48c67"/><stop offset="1" stop-color="#87513b"/></linearGradient>
 <linearGradient id="shirt" x2="1" y2="1"><stop stop-color="#577f83"/><stop offset="1" stop-color="#193d49"/></linearGradient>
 <radialGradient id="cheek"><stop stop-color="#b75a49" stop-opacity=".42"/><stop offset="1" stop-color="#b75a49" stop-opacity="0"/></radialGradient>
 <linearGradient id="hair" x2=".7" y2="1"><stop stop-color="#494039"/><stop offset="1" stop-color="#141719"/></linearGradient>
 </defs><rect width="720" height="540" fill="url(#bg)"/><ellipse cx="360" cy="540" rx="265" ry="30" fill="#334743" opacity=".35"/>
 <path d="M105 540 Q118 444 238 415 L312 390 408 390 484 415 Q602 444 615 540Z" fill="url(#shirt)" stroke="#26434a" stroke-width="2"/>
 <path d="M312 330 L308 393 Q330 423 360 431 Q392 419 412 393 L408 330Z" fill="url(#neck)"/>
 <path d="M308 391 L360 431 331 456 283 410 M412 391 L360 431 389 456 437 410" fill="#739395" stroke="#304e55" stroke-width="2"/>
 <path d="M360 432 L360 540 M176 473 Q200 489 209 540 M544 473 Q520 489 511 540" fill="none" stroke="#284d56" stroke-width="3" opacity=".6"/>
 <g transform="translate({sway} 0)"><path d="M264 207 Q237 190 235 223 Q235 263 267 271 M456 207 Q483 190 485 223 Q485 263 453 271" fill="url(#skin)" stroke="#754331" stroke-width="2"/>
 <path d="M253 217 Q242 211 246 239 L259 248 M467 217 Q478 211 474 239 L461 248" fill="none" stroke="#8d503e" stroke-width="4" stroke-linecap="round"/>
 <path d="M266 143 Q278 85 360 83 Q440 86 455 148 L456 239 Q454 290 428 326 Q398 367 360 374 Q320 369 291 335 Q266 306 263 248Z" fill="url(#skin)" stroke="#694334" stroke-width="1.5"/>
 <ellipse cx="294" cy="262" rx="36" ry="32" fill="url(#cheek)"/><ellipse cx="425" cy="262" rx="36" ry="32" fill="url(#cheek)"/>
 <path d="M263 211 Q249 175 257 140 Q246 113 275 100 Q290 68 332 70 Q376 49 419 77 Q459 80 465 118 Q478 151 457 213 L443 161 Q426 135 424 113 Q389 142 341 132 Q308 143 280 137 L277 183Z" fill="url(#hair)"/>
 ''']
 for i in range(18):
  x=271+i*10; s.append(f'<path d="M{x} {125+8*math.sin(i)} Q{x+8} 94 {x+24} {82+abs(i-8)*2}" fill="none" stroke="#817065" opacity=".23" stroke-width="2"/>')
 for x,side in [(316,1),(404,-1)]:
  inner=brow if mood=='angry' else -9 if mood=='sad' else brow
  s.append(f'<path d="M{x-24} {190+brow-side*inner/3} Q{x} {181+brow} {x+24} {190+brow+side*inner/2}" fill="none" stroke="#392c26" stroke-width="7" stroke-linecap="round"/>')
  s.append(f'<path d="M{x-24} 215 Q{x} {215-eye*1.9} {x+24} 215 Q{x} {215+eye*1.25} {x-24} 215Z" fill="#f6e6d8" stroke="#634337" stroke-width="1.7"/>')
  if eye>3:s.append(f'<ellipse cx="{x+p*2}" cy="215" rx="8" ry="{min(10,eye)}" fill="#514032"/><circle cx="{x+p*2}" cy="215" r="4.7" fill="#171619"/><circle cx="{x-2+p*2}" cy="212" r="2" fill="white"/>')
  s.append(f'<path d="M{x-20} 232 Q{x} 238 {x+20} 232" fill="none" stroke="#905b44" opacity=".55"/>')
 s.append(f'''<path d="M351 216 Q345 244 338 255 Q344 264 358 261 Q371 266 382 255 Q373 249 369 229" fill="#ab6b4e" opacity=".65"/><path d="M355 221 Q350 243 345 252" fill="none" stroke="#e8b18c" stroke-width="5" stroke-linecap="round"/><path d="M340 257 Q347 251 353 258 M367 258 Q374 251 380 257" fill="none" stroke="#633c30" stroke-width="2.5" stroke-linecap="round"/>
 <path d="M329 {291-10*smile} Q346 282 360 289 Q374 282 391 {291-10*smile} Q360 {294+mouth*2} 329 {291-10*smile}Z" fill="#804338" stroke="#724034" stroke-width="1.2"/>
 <path d="M333 {292-10*smile} Q360 290 387 {292-10*smile} Q360 {292+mouth*1.6} 333 {292-10*smile}Z" fill="#49272a"/>
 <path d="M341 292 Q360 291 379 292 L376 {292+min(5,mouth/2)} Q360 {295+min(5,mouth/2)} 344 {292+min(5,mouth/2)}Z" fill="#f5e5ce" opacity="{1 if mouth>5 else 0}"/>
 <path d="M344 {302+mouth*.7} Q360 {307+mouth*.6} 376 {302+mouth*.7}" stroke="#db9a80" stroke-width="3" fill="none" stroke-linecap="round"/>
 <path d="M343 332 Q360 337 377 332" fill="none" stroke="#955b46" opacity=".6"/>
 </g></svg>''')
 return ''.join(s)
def path(d,f='none',s='#684535',w=1.5):return f'<path d="{d}" fill="{f}" stroke="{s}" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round"/>'
def el(x,y,rx,ry,f,s='none'):return f'<ellipse cx="{x}" cy="{y}" rx="{rx}" ry="{ry}" fill="{f}" stroke="{s}"/>'
def limb(a,b,c,w,f):
 def normal(p,q):
  x,y=q[0]-p[0],q[1]-p[1];l=max(.01,math.hypot(x,y));return -y/l,x/l
 n=normal(a,b);m=normal(b,c);z=(n[0]+m[0],n[1]+m[1]);l=max(.01,math.hypot(*z));z=(z[0]/l,z[1]/l)
 def p(v,n,k):return f'{v[0]+n[0]*k:.2f} {v[1]+n[1]*k:.2f}'
 return path(f'M{p(a,n,w*.5)} Q{p(b,z,w*.48)} {p(c,m,w*.32)} L{p(c,m,-w*.32)} Q{p(b,z,-w*.48)} {p(a,n,-w*.5)}Z',f)
def head(t,mood,king):
 s=face_svg(t,mood);d=s[s.index('<defs>'):s.index('</defs>')+7];b=s[s.index('<g transform="translate('):s.rindex('</svg>')]
 if king:
  b+=path('M265 145 L254 89 284 108 299 57 330 88 360 41 390 88 421 57 437 108 466 89 454 145 Q360 161 265 145Z','#dca632','#78511c',3)
  for x,y in [(300,105),(360,80),(420,105)]:b+=el(x,y,9,13,'#a52d4c','#ffe6a3')
  b+=path('M360 270 Q342 263 328 278 Q316 284 305 276 Q315 299 341 288 L360 282 L379 288 Q405 299 415 276 Q404 284 392 278 Q378 263 360 270Z','#3b2923')+path('M293 310 Q319 359 360 379 Q401 359 427 310 Q414 366 360 398 Q306 366 293 310Z','#42332d')
 else:b+=path('M259 145 Q247 102 275 78 Q360 39 442 77 Q474 100 462 145 Q360 122 259 145Z','#b9874a')+path('M257 129 Q360 147 463 129 L462 145 Q360 163 259 145Z','#e5bb79')
 uid='K' if king else 'A';s=d+b
 for n in re.findall(r'id="([^"]+)"',d):s=s.replace(f'id="{n}"',f'id="{uid}{n}"').replace(f'url(#{n})',f'url(#{uid}{n})')
 return f'<svg x="-44" y="-103" width="88" height="118" viewBox="228 30 264 375">{s}</svg>'
BG='''<defs><linearGradient id="wall" x2="0" y2="1"><stop stop-color="#f6e1b8"/><stop offset="1" stop-color="#c59b65"/></linearGradient><linearGradient id="floor" x2="0" y2="1"><stop stop-color="#bfa580"/><stop offset="1" stop-color="#ecd1a4"/></linearGradient><linearGradient id="skinbody" x2="1" y2=".3"><stop stop-color="#e8b28b"/><stop offset=".5" stop-color="#c28b64"/><stop offset="1" stop-color="#986147"/></linearGradient></defs><rect width="960" height="540" fill="url(#wall)"/><rect y="55" width="960" height="35" fill="#89583a"/><rect y="90" width="960" height="10" fill="#dfb773"/><rect y="360" width="960" height="180" fill="url(#floor)"/>'''
for x in [85,480,875]:BG+=path(f'M{x-35} 350 V180 Q{x} 90 {x+35} 180 V350Z','#659089','#a37848',5)+path(f'M{x-18} 350 V182 Q{x} 137 {x+18} 182 V350Z','#a3c8ae','#cba575',3)
for x in [25,225,735,935]:BG+=path(f'M{x-15} 100 H{x+15} L{x+11} 344 H{x-11}Z','#e6c18b','#ad885f',2)+path(f'M{x-23} 100 H{x+23} V112 H{x-23}Z','#b17e4a')+path(f'M{x-22} 344 H{x+22} V358 H{x-22}Z','#b17e4a')
for x in range(-500,1500,130):BG+=path(f'M480 360 L{x} 540','none','#aa916f',1)
for y in [380,405,445,500]:BG+=path(f'M0 {y} H960','none','#aa916f',1)
BG+=path('M210 444 H750 L830 520 H130Z','#9e5541','#784333',2)+path('M235 452 H725 L790 510 H170Z','none','#e4b575',3)
def chain(p,w,color):
 s=''
 for (a,b),(r,v) in zip(zip(p,p[1:]),zip(w,w[1:])):
  dx,dy=b[0]-a[0],b[1]-a[1]; l=max(.01,math.hypot(dx,dy)); nx,ny=-dy/l,dx/l
  s+=path(f'M{a[0]+nx*r/2} {a[1]+ny*r/2} L{b[0]+nx*v/2} {b[1]+ny*v/2} L{b[0]-nx*v/2} {b[1]-ny*v/2} L{a[0]-nx*r/2} {a[1]-ny*r/2}Z',color,'none')
 for (x,y),r in zip(p,w):s+=el(x,y,r/2,r/2,color)
 return s

def viewhead(t,a,k,mood='neutral'):
 f=math.cos(a); h=math.sin(a); sign=1 if h>=0 else -1
 if f>.8:return head(t,mood,k)
 skin='url(#skinbody)'
 if f<-.8:
  s=path('M-28 -69 Q-34 -100 0 -104 Q34 -100 28 -69 L23 -27 Q0 -17 -23 -27Z','#29221f')+path('M-20 -29 Q0 -23 20 -29 L11 -10 H-11Z',skin)
  for j in range(-3,4):s+=path(f'M{j*7} -98 Q{j*8} -65 {j*6} -31','none','#554039',1)
 else:
  s=path('M-25 -67 Q-30 -98 -5 -105 Q22 -108 29 -86 L29 -71 Q32 -62 42 -54 Q44 -50 32 -48 L33 -40 Q39 -37 32 -33 L32 -25 Q24 -12 9 -16 L-13 -26 Q-27 -42 -25 -67Z',skin)+path('M-27 -52 Q-33 -73 -27 -93 Q-19 -114 6 -110 Q26 -111 30 -90 L20 -85 Q2 -97 -10 -79 L-12 -60 -19 -55Z','#29221f')+el(-13,-58,7,10,skin,'#81503b')
  if f>-.3:
   e=max(.7,3*(1-max(0,1-abs(t%3.4-1.3)/.1)));s+=path('M14 -71 Q21 -76 29 -71','none','#392c26',2.7)+el(23,-65,6,e,'#f4e5d1','#76503d')+el(26,-65,2.5,min(e,2.5),'#30231d')+path('M23 -36 Q30 -35 34 -37','none','#753e34',1.8)
   if k:s+=path('M12 -46 Q22 -52 33 -43 L36 -39 Q22 -41 12 -46Z','#392b23')+path('M-8 -35 Q9 -18 32 -34 Q34 -9 13 -5 Q-7 -9 -8 -35Z','#42332d')
 if k:s+=path('M-30 -91 L-34 -116 -20 -106 -8 -127 5 -110 18 -126 31 -110 32 -90 Q0 -79 -30 -91Z','#dca632','#78511c',2)
 else:s+=path('M-30 -90 Q-34 -115 -7 -120 Q24 -123 32 -92 Q0 -82 -30 -90Z','#b9874a','#775434',1.8)+path('M-30 -95 Q0 -85 32 -96 L32 -89 Q0 -78 -30 -89Z','#e5bb79')
 return f'<g transform="scale({sign} 1) translate(0 23)">'+s+'</g>'

def person(x,y,t,a,k,walking=True,mood='neutral'):
 a=math.radians(a); sx,sy=math.sin(a),math.cos(a)*.48; wx,wy=math.cos(a),-math.sin(a)*.48
 skin='url(#skinbody)';cloth='#91392f' if k else '#d6c099';trim='#e2b34f' if k else '#8b4939';period=1.05;ph=t/period;bob=1.7*math.cos(ph*4*math.pi) if walking else 0
 def gait(off):
  q=(ph+off)%1; stance=.62; step=40*period*stance
  if not walking:return 0,0
  if q<stance:return step/2-40*period*q,0
  u=(q-stance)/(1-stance);return -step/2+step*(u*u*(3-2*u)),15*math.sin(math.pi*u)
 def pt(w,f,z):return (wx*w+sx*f,wy*w+sy*f-z)
 hz=112+bob; sz=214+bob; nz=225+bob; sides=sorted([-1,1],key=lambda j:wy*j);s=el(x,y+3,42,7,'#78604a')+f'<g transform="translate({x} {y})">'
 for j in sides:
  f,l=gait(0 if j==1 else .5);ankle=pt(j*17,f,8+l);s+=chain([pt(j*17,0,hz),pt(j*17,f*.48+l*.5,60+bob*.3),ankle],[29,22,16],'#a88a64' if not k else '#b78b43')+chain([ankle,pt(j*17,f+12,6+l)],[17,14],skin if not k else '#6d4130')
 def arm(j):
  f,_=gait(.5 if j==1 else 0);f*=.8; c=pt(j*35,f,sz-82+max(0,f)*.12)
  r=chain([pt(j*29,0,sz-5),pt(j*35,f*.45,sz-44),c],[21,16,12],skin)+el(c[0],c[1]+4,7,10,skin,'#80543c')
  for n in range(3):r+=path(f'M{c[0]-3+n*3} {c[1]+4} v5','none','#80543c',.6)
  return r
 s+=arm(sides[0]);w=19+16*abs(wx);top=-sz;bot=-hz+30
 s+=path(f'M{-w} {top} Q0 {top-17} {w} {top} L{w*.84} {-hz-9} Q{w+7} {-hz+10} {w+7} {bot} Q0 {bot+8} {-w-7} {bot} Q{-w-7} {-hz+10} {-w*.84} {-hz-9}Z',cloth,'#795039')+path(f'M{-w*.85} {-hz-12} Q0 {-hz-6} {w*.85} {-hz-12} L{w*.9} {-hz} Q0 {-hz+5} {-w*.9} {-hz}Z',trim)
 if wx>-.7:s+=path(f'M{-w*.65} {top-3} L{-w*.27} {top-7} L{w*.76} {-hz-12} L{w*.43} {-hz-6}Z',trim)
 for j in range(-2,3):s+=path(f'M{j*w/3} {-hz+5} Q{j*w/2.8} {-hz+17} {j*w/2.5} {bot}','none','#92704d',.8)
 s+=arm(sides[1])+f'<g transform="translate({sx*3} {-nz})">'+path('M-11 -25 V12 Q0 17 11 12 V-25Z',skin)+viewhead(t,a,k,mood)+'</g></g>'
 return s


def picture(t):
    # Original technical acting exercise, not a traditional folk tale.
    # Both actors use the same articulated renderer; feet follow heading.
    import math
    def route(t, start, segments):
        x,y=start
        for duration,angle,speed in segments:
            dt=min(max(t,0),duration)
            a=math.radians(angle)
            x+=math.sin(a)*speed*dt
            y+=math.cos(a)*speed*.48*dt
            if t<duration:return x,y,angle,speed>0
            t-=duration
        return x,y,segments[-1][1],False
    a=route(t,(175,420),[(4,90,40),(2,0,40),(2,90,40),(4,90,0),(2,180,40),(4,270,40),(2,180,0),(2,0,40),(2,90,0)])
    k=route(t,(770,410),[(4,270,0),(4,270,40),(4,270,0),(2,180,40),(4,90,40),(2,0,40),(4,270,0)])
    actors=[]
    for actor,is_king in [(a,False),(k,True)]:
        x,y,angle,walking=actor
        mood='neutral'
        if not walking and 8<=t<12:mood='talk' if (t<10)!=is_king else 'surprise'
        actors.append((y,person(x,y,t,angle,is_king,walking,mood)))
    svg='<svg xmlns="http://www.w3.org/2000/svg" width="960" height="540">'+BG+''.join(p for _,p in sorted(actors))+'</svg>'
    return Image.open(io.BytesIO(cairosvg.svg2png(bytestring=svg.encode()))).convert('RGB')

if __name__=='__main__':
    import os
    out=Path(os.environ.get('OUTPUT_DIR','out-human-preview'))
    out.mkdir(parents=True,exist_ok=True)
    fps=24
    for i,t in enumerate([1,5,9,13,17,21]):
        picture(t).save(out/f'scene-{i+1}.jpg',quality=95)
    p=subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','rawvideo','-pix_fmt','rgb24','-s','960x540','-r',str(fps),'-i','-','-c:v','libx264','-preset','fast','-pix_fmt','yuv420p','-movflags','+faststart',str(out/'andare-king-new-preview.mp4')],stdin=subprocess.PIPE)
    for n in range(fps*24):p.stdin.write(picture(n/fps).tobytes())
    p.stdin.close()
    if p.wait():raise RuntimeError('Encoding failed')
    subprocess.run(['ffmpeg','-v','error','-xerror','-i',str(out/'andare-king-new-preview.mp4'),'-f','null','-'],check=True)
