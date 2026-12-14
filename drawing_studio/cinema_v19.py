"""V19 living-world story scene: 100% original painted 2D environments.

The animation test includes an articulated walking pair arriving at a red
Sri Lankan bus, followed by inside-bus seated / standing human acting.
The right-hand-drive driver and front windshield remain in front of the
passengers, with rows of aligned 2+2 seats, central aisle and handrails.
Uses the same V19 2D rig everywhere; no photos, 3D or AI sprites.
"""
from __future__ import annotations
from math import sin
from pathlib import Path
import subprocess
from io import BytesIO

from illustrator import W,H,defs,base_street,bus,plant,tree,path,ell,rect,house,shop,line
from motion_v19 import actor,F

def _base(inner):
    return '<svg xmlns="http://www.w3.org/2000/svg" width="1280" height="720" viewBox="0 0 1280 720">'+defs()+inner+'</svg>'

def exterior(t):
    # Walking foreground actors with anchored feet rather than rotating torsos.
    parallax=sin(t*.26)*4
    p=[f'<g id="v19-exterior-world" transform="translate({F(parallax)} 0)">',
       base_street(t),rect(0,555,1280,165,"#465157"),
       path("M0 582 Q680 567 1280 588",stroke="#d4c49f",sw=5),
       path("M0 657 H1280",stroke="#e5d7b4",sw=4,
            extra='stroke-dasharray="66 58"'),
       # Background pedestrians and small painted shop facade.
       shop(990,499,.48,name="TEA SHOP"),
       tree(690,495,.55,t=t),
       plant(49,521,.68,t=t)]
    # Red bus moves smoothly from one side of view into stopping position.
    arrival=min(t/2.,1.)
    motion=(1-(1-arrival)**3)*133
    p.append(bus(950-motion,561,.66,t=t))
    p.append(actor(170+34*t,663,1.05,"male","walk",
                   view="threequarter",t=t,speed=1.27,phase=.10))
    p.append(actor(345+22*t,659,1.0,"female","walk",
                   view="threequarter",t=t,speed=1.32,phase=.33))
    # Street furniture and foreground plane create depth without fake blur.
    p += [rect(1115,492,16,74,"#64746b"),
          rect(1081,486,87,32,"#3a7777","#e6d2a2",2,5),
          '<text x="1125" y="508" font-family="DejaVu Sans" font-size="13" font-weight="bold" fill="#ffedce" text-anchor="middle">BUS HALT</text>',
          plant(1235,561,.60,t=t),'</g>']
    return _base(''.join(p))

def seat(cx,y,scale=1.,side="left"):
    """Visible connected metal frame, cushion, feet, armrest at real seat row."""
    w=115*scale;h=137*scale
    color="#426c73";outline="#30464a"
    q=[f'<g transform="translate({F(cx)} {F(y)})">',
       # tubes actually reach bus floor
       path(f"M{F(-w*.42)} {F(-h*.06)} L{F(-w*.37)} {F(h*.27)} "
            f"M{F(w*.40)} {F(-h*.06)} L{F(w*.38)} {F(h*.27)}",
            stroke="#80928d",sw=6*scale),
       # upholstered back not floating
       path(f"M{F(-w*.53)} {F(-h*.17)} L{F(-w*.46)} {F(-h)} "
            f"Q0 {F(-h*1.21)} {F(w*.47)} {F(-h)} "
            f"L{F(w*.52)} {F(-h*.17)}Z",color,outline,4*scale),
       path(f"M{F(w*.15)} {F(-h*.98)} Q{F(w*.30)} {F(-h*.65)} "
            f"{F(w*.25)} {F(-h*.25)} L{F(w*.46)} {F(-h*.20)} "
            f"L{F(w*.45)} {F(-h*.98)}Z","#2e535d","none"),
       path(f"M{F(-w*.41)} {F(-h*.40)} Q0 {F(-h*.33)} {F(w*.43)} {F(-h*.40)}",
            stroke="#779ea1",sw=2*scale),
       path(f"M{F(-w*.54)} {F(-h*.16)} L{F(w*.50)} {F(-h*.16)} "
            f"L{F(w*.35)} {F(h*.05)} L{F(-w*.43)} {F(h*.05)}Z",
            "#476d75",outline,3*scale),
       path(f"M{F(-w*.43)} 0 Q0 {F(h*.05)} {F(w*.33)} 0",
            stroke="#b0b5a1",sw=2.3*scale)]
    q.append('</g>')
    return ''.join(q)

def interior(t):
    q=['<g id="v19-right-hand-drive-cabin">',
       rect(0,0,W,H,"#e4d9c6"),
       # front looking windshield behind driver, not behind passengers
       path("M35 106 L1246 106 L1122 429 L131 430Z","#c9dbd2","#657b78",7),
       path("M150 119 H1129 L1065 412 H211Z","#81b0b6","#526c76",4),
       path("M160 322 Q590 281 1090 326 L1060 412 H210Z","#8da690","none"),
       path("M190 254 Q555 218 1103 260",stroke="#d6ebdd",sw=8,extra='opacity=".55"'),
       # dashboard must precede right-hand driver
       path("M180 412 Q614 379 1113 413 L1190 470 H113Z","#667378","#44555a",4),
       path("M170 416 Q626 391 1132 419",stroke="#bdc4b3",sw=4),
       # right-hand drive position at front, behind the rail (farther away)
       path("M975 410 L1005 362",stroke="#333d3d",sw=13),
       ell(1020,359,37,39,"#404b4a","#29373b",5),
       ell(1020,359,10,10,"#a6ada3"),
       path("M973 346 Q999 336 1030 346",stroke="#718886",sw=4),
       actor(998,462,.58,"male","sit",view="side",t=t,phase=.2),
       # ceiling and bus wall sides provide physical roof shape
       path("M0 0 H1280 L1245 100 H35Z","#d5c9b2","#a69e8d",5),
       path("M0 3 L80 121 V486 H0Z","#b9b09d","#8c9288",3),
       path("M1280 3 L1200 121 V490 H1280Z","#b9b09d","#8c9288",3),
       path("M28 110 L1237 110",stroke="#eee4d1",sw=11),
       path("M130 76 H1149",stroke="#9ba8a1",sw=8),
       path("M129 73 H1149",stroke="#f9f4e5",sw=2.6),
       # aisle perspective: vanishing point in the FRONT, larger foreground near camera
       path("M575 463 L710 463 L943 720 H342Z","#727774","#525e5d",3),
       path("M590 469 L691 469 L868 720 H419Z","#505b5d","none"),
       path("M586 466 L410 720 M702 466 L872 720",stroke="#9ba8a1",sw=4),
       path("M625 465 L625 720",stroke="#85918b",sw=2,extra='opacity=".55"'),
       # horizontal roof rack/hand straps, each attached at ceiling
       path("M138 142 H1138",stroke="#a5aea5",sw=6)]
    for xx in range(170,1130,123):
        q.append(path(f"M{xx} 140 V185",stroke="#b1b7ae",sw=3.2))
        q.append(path(f"M{xx-14} 186 Q{xx} 201 {xx+14} 186 L{xx+10} 176 "
                      f"L{xx-10} 176Z","#9b8b6e","#536263",2))
    # Aligned seat rows taper toward front, with rails and plausible foot locations.
    for i in range(5):
        dep=1-i*.105
        yy=694-i*47
        left_x=215+i*52
        right_x=1074-i*52
        q.append(seat(left_x,yy,dep,"left"))
        q.append(seat(left_x+113*dep,yy+2,dep*.86,"left"))
        q.append(seat(right_x,yy,dep,"right"))
        q.append(seat(right_x-109*dep,yy+2,dep*.86,"right"))
    # Rails near passenger, but behind near-side human hands.
    q += [
      path("M507 151 L501 716",stroke="#879790",sw=12),
      path("M507 151 L501 716",stroke="#f0e7d6",sw=3.5,extra='opacity=".7"'),
      path("M812 151 L826 716",stroke="#879790",sw=12),
      path("M812 151 L826 716",stroke="#f0e7d6",sw=3.5,extra='opacity=".7"')]
    # Story character: woman's pelvis on seat, male on aisle stands holding strap.
    q.append(actor(331,665,.94,"female","sit",view="threequarter",t=t,
                   expression="smile",phase=.34))
    q.append(actor(734,685,1.04,"male","hold_rail",view="threequarter",t=t,
                   rail=(47,-344),phase=.22))
    # foreground seatbacks / shadows create camera depth and occlusion
    q.append(path("M0 680 Q149 640 253 699 L260 720 H0Z","#3e6069","#314d53",3))
    q.append(path("M1009 693 Q1132 636 1280 682 V720 H1001Z","#3e6069","#314d53",3))
    # small time-aware highlight crossing window, subtle not pseudo3D.
    offset=sin(t*.5)*9
    q.append(path(f"M{F(342+offset)} 425 L{F(388+offset)} 425 L{F(442+offset)} 690 "
                  f"L{F(380+offset)} 690Z","#f2e8c9","none",0,
                  extra='opacity=".09"'))
    q.append('</g>')
    return _base(''.join(q))

def render_scene(t=0):
    # 2.8-sec exterior and a 3.2-sec interior acting scene.
    if t<2.8:return exterior(t)
    return interior(t-2.8)

def render_mp4(output,seconds=6.0,fps=18,width=1280,height=720):
    import cairosvg
    from PIL import Image
    output=Path(output);output.parent.mkdir(parents=True,exist_ok=True)
    command=["ffmpeg","-hide_banner","-loglevel","error","-y",
             "-f","rawvideo","-pix_fmt","rgb24","-s",f"{width}x{height}",
             "-r",str(fps),"-i","pipe:0","-c:v","libx264","-crf","20",
             "-preset","veryfast","-pix_fmt","yuv420p",
             "-movflags","+faststart",str(output)]
    process=subprocess.Popen(command,stdin=subprocess.PIPE,stderr=subprocess.PIPE)
    try:
        for n in range(round(seconds*fps)):
            data=cairosvg.svg2png(bytestring=render_scene(n/fps).encode(),
                                 output_width=width,output_height=height)
            from io import BytesIO
            image=Image.open(BytesIO(data)).convert("RGB")
            process.stdin.write(image.tobytes())
        process.stdin.close()
        status=process.wait(timeout=210)
        if status:
            raise RuntimeError(process.stderr.read().decode("utf-8","replace")[-2200:])
    finally:
        if process.poll() is None:process.kill();process.wait()
    if output.stat().st_size<180000:raise RuntimeError("Video too small/empty")
    return output

def preview_files(out):
    import cairosvg
    out=Path(out);out.mkdir(parents=True,exist_ok=True)
    for seconds,label in ((.3,"street_start"),(2.5,"street_walk"),
                          (3.25,"bus_seated_rail"),(5.65,"bus_life")):
        svg=render_scene(seconds)
        (out/(label+".svg")).write_text(svg,encoding="utf-8")
        cairosvg.svg2png(bytestring=svg.encode(),write_to=str(out/(label+".png")))
    return out

if __name__=="__main__":
    import argparse
    ap=argparse.ArgumentParser()
    ap.add_argument("--output",required=True)
    ap.add_argument("--seconds",type=float,default=6)
    ap.add_argument("--fps",type=int,default=18)
    args=ap.parse_args()
    out=Path(args.output)
    preview_files(out.parent)
    render_mp4(out,args.seconds,args.fps)
    print("V19 NEW 2D ACTING FILM:",out)
