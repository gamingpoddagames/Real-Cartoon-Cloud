"""Original silent stick short: The runaway ball. Vector animation, no AI assets."""
import math, pathlib, subprocess
import cairosvg, imageio_ffmpeg
from premium_stick import line,circle,path
FPS=30
def smooth(x):
    x=max(0,min(1,x));return x*x*(3-2*x)
def leg(x,y,fx,fy,L=48):
    dx,dy=fx-x,fy-y
    d=math.hypot(dx,dy)
    assert 0<d<=2*L+1e-6
    h=math.sqrt(max(0,L*L-d*d/4))
    k=(x+dx/2+dy/d*h,y+dy/2-dx/d*h)
    return line(x,y,*k,width=8)+line(*k,fx,fy,width=8)+line(fx-3,fy,fx+12,fy,width=8)
def human(x,t,walk,reach=0):
    y=380; hip=y-88; sh=hip-76
    s=''
    for i in range(2):
        p=(t*1.5+i*.5)%1
        # Stance moves backwards at exactly the forward travel speed.
        off=18-72*p if p<.5 else -18+72*(p-.5)
        lift=0 if p<.5 else 15*math.sin(math.pi*(p-.5)*2)
        s+=leg(x,hip,x+(off if walk else (-9 if i else 9)),y-(lift if walk else 0))
    s+=line(x,hip,x,sh,width=10)
    for i in (-1,1):
        swing=i*16*math.sin(t*math.pi*3) if walk else 0
        ex=x+swing+reach*20;ey=sh+34-reach*12
        s+=line(x,sh,ex,ey,width=7)+line(ex,ey,ex+swing+reach*28,ey+25-reach*30,width=7)
    s+=circle(x+4,sh-30,25,'#ffe1b0','#25324d',5)+circle(x+15,sh-33,3,'#25324d')
    s+=path(f'M {x+10} {sh-20} q 8 5 13 -2',stroke='#25324d',sw=2)
    return s
def dog(x,t,walk):
    y=380;s=''
    for i,dx in enumerate((-23,-12,19,29)):
        p=(t*2+(i%2)*.5+(i//2)*.5)%1
        off=12-48*p if p<.5 else -12+48*(p-.5)
        lift=0 if p<.5 else 9*math.sin(2*math.pi*(p-.5))
        s+=line(x+dx,y-31,x+dx+(off if walk else 0),y-(lift if walk else 0),'#794a32',6)
    s+=f'<ellipse cx="{x}" cy="{y-40}" rx="37" ry="19" fill="#bd8050" stroke="#794a32" stroke-width="3"/>'
    s+=path(f'M {x-32} {y-45} q -22 {-20+8*math.sin(t*12)} -29 -28',stroke='#794a32',sw=6)
    s+=circle(x+35,y-57,19,'#d59a63','#794a32',3)+circle(x+51,y-51,8,'#d59a63')+circle(x+57,y-53,4,'#25324d')+circle(x+43,y-63,3,'#25324d')
    s+=path(f'M {x+25} {y-69} q -15 -4 -9 22 q 12 4 14 -14 Z',fill='#794a32',stroke='#794a32',sw=2)
    return s
def frame(t):
    # Walk, ball rolls away, dog fetches, reunion. All coordinates in world space.
    hx=130+54*min(t,4)
    dx=65+54*min(t,4)
    if t>=4: dx+= min(4,t-4)*48
    if t>=8: dx-=min(4,t-8)*48
    bx=410+smooth((t-4)/3)*130
    if t>=8: bx=dx+55
    if t>=12: bx=hx+47
    cam= max(0,hx-240)
    bg='<rect width="960" height="540" fill="#c9eafa"/><circle cx="790" cy="80" r="43" fill="#fff2ad"/><path d="M0 310 Q180 180 400 300 T960 270 V540 H0Z" fill="#a3c997"/><rect y="350" width="960" height="190" fill="#8fc47b"/><rect y="374" width="960" height="84" fill="#ead7ad"/>'
    world=''
    for x in range(50,1300,170):
        world+=f'<rect x="{x}" y="225" width="16" height="125" rx="5" fill="#795c45"/>'
        for a,b,r in [(-18,225,36),(24,220,39),(0,190,42)]:
            world+=circle(x+a,b,r,'#4d9860')
    world+= '<path d="M650 350 V250 H780 V350Z" fill="#fff1cc" stroke="#936e4d" stroke-width="3"/><path d="M630 250 L715 190 800 250Z" fill="#b45d46"/><rect x="700" y="285" width="30" height="65" fill="#896449"/>'
    world+=human(hx,t,t<4,smooth((t-12)/.5))+dog(dx,t,t<12)+circle(bx,355 if t>=8 else 369,10,'#e85b46','#963e31',2)
    return f'<svg xmlns="http://www.w3.org/2000/svg" width="960" height="540" viewBox="0 0 960 540">{bg}<g transform="translate({-cam} 0)">{world}</g></svg>'
def main():
    out=pathlib.Path('stick-preview');out.mkdir(exist_ok=True)
    p=subprocess.Popen([imageio_ffmpeg.get_ffmpeg_exe(),'-y','-f','image2pipe','-vcodec','png','-r','30','-i','-','-c:v','libx264','-pix_fmt','yuv420p','-movflags','+faststart',str(out/'stick-story-v2.mp4')],stdin=subprocess.PIPE)
    for i in range(420):
        p.stdin.write(cairosvg.svg2png(bytestring=frame(i/FPS).encode(),output_width=1280,output_height=720))
    p.stdin.close()
    assert p.wait()==0
    assert (out/'stick-story-v2.mp4').stat().st_size>10000
if __name__=='__main__':main()
