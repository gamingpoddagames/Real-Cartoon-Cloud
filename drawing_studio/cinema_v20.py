"""V20 — forward-only 2D bus arrival and rebuilt authentic Sri Lankan bus cabin.

Reference-driven layout, original procedural SVG geometry; no imported photos,
no 3D, no reused movie. Camera is at rear of passenger cabin looking forward.
Right-hand driver, front left entrance, center aisle, 2+2 seats, real supports,
blue upholstery, side windows, luggage racks and roof handholds.

Storyboard phase 0–2.8 seconds: bus and passengers physically advance to RIGHT.
Phase 2.8–6: redesigned cabin, seated woman and rail-holding standing man.
"""
from __future__ import annotations
from math import sin,cos,pi
from pathlib import Path
from io import BytesIO
import subprocess

from illustrator import W,H,defs,base_street,bus,tree,plant,path,ell,rect,line,shop
from motion_v19 import actor,F
from human_walk_v21 import body as natural_walker

def wrap(parts):
    return '<svg xmlns="http://www.w3.org/2000/svg" width="1280" height="720" viewBox="0 0 1280 720">'+defs()+''.join(parts)+'</svg>'

def rightbound_bus_x(t):
    """Bus is drawn facing RIGHT, therefore its travel must be rightward too."""
    u=max(0.,min(1.,t/2.5))
    stop=1-(1-u)**3
    return 605+255*stop

def walking_person_x(t,who="male"):
    return (210+36*t) if who=="male" else (329+29*t)

def exterior(t):
    # Preserve the V19 red bus look. Only fix its reversed driving direction.
    q=['<g id="v20-forward-road" data-travel="right">',
       base_street(t),rect(0,557,1280,163,"#444d52"),
       path("M0 574 Q620 558 1280 577",stroke="#d2c09c",sw=5),
       path("M0 647 H1280",stroke="#f0deb6",sw=4,
            extra='stroke-dasharray="68 55"'),
       shop(994,494,.49),
       tree(665,501,.57,t=t),
       plant(56,537,.57,t=t),
       # Bus profile is nose-right; its X strictly increases until stop.
       bus(rightbound_bus_x(t),565,.66,t=t),
       # People face their walking direction, so no backward moonwalk.
       natural_walker("male",walking_person_x(t,"male"),671,1.00,
                      t=t,rate=.83,phase=.13),
       natural_walker("female",walking_person_x(t,"female"),666,.97,
                      t=t,rate=.67,phase=.37),
       # Bus-stop pole is planted in footpath foreground.
       rect(1124,480,12,87,"#89928a","#526565",2,2),
       rect(1090,477,83,27,"#37666a","#dad0b4",2,4),
       '<text x="1131" y="495" font-family="DejaVu Sans" fill="#fcf3da" text-anchor="middle" font-size="13">BUS STOP</text>',
       plant(1217,557,.54,t=t),
       '</g>']
    return wrap(q)

def cabin_seat(x,y,s,row,col):
    """Back-facing camera view of a real supported blue public-bus seat."""
    w=98*s;h=122*s
    ink="#37454b"; blue="#315b72"
    q=[f'<g id="v20-seat-row-{row}-col-{col}" transform="translate({F(x)} {F(y)})">',
       # Silver steel tubes directly supporting seat and ending at the floor.
       path(f"M{F(-w*.42)} {F(-h*.20)} L{F(-w*.43)} {F(h*.31)} "
            f"M{F(w*.42)} {F(-h*.20)} L{F(w*.42)} {F(h*.31)}",
            stroke="#a2aca5",sw=6*s),
       path(f"M{F(-w*.44)} {F(-h*.18)} Q{F(-w*.49)} {F(-h*.83)} "
            f"{F(-w*.34)} {F(-h*1.07)} Q0 {F(-h*1.24)} "
            f"{F(w*.33)} {F(-h*1.08)} Q{F(w*.49)} {F(-h*.83)} "
            f"{F(w*.45)} {F(-h*.18)}Z",blue,ink,3.3*s),
       path(f"M{F(-w*.21)} {F(-h*1.05)} Q{F(-w*.28)} {F(-h*.65)} "
            f"{F(-w*.25)} {F(-h*.25)} L{F(-w*.36)} {F(-h*.23)} "
            f"L{F(-w*.39)} {F(-h*.87)}Z","#547f90","none"),
       path(f"M{F(w*.33)} {F(-h*.96)} Q{F(w*.42)} {F(-h*.59)} "
            f"{F(w*.34)} {F(-h*.23)} L{F(w*.40)} {F(-h*.23)}Z",
            "#234758","none"),
       # Scratched old upholstery and a reachable protective seatback rail.
       path(f"M{F(-w*.32)} {F(-h*.80)} Q0 {F(-h*.86)} "
            f"{F(w*.30)} {F(-h*.79)}",stroke="#9bb8b6",sw=1.3*s,
            extra='opacity=".70"'),
       path(f"M{F(-w*.50)} {F(-h*.17)} L{F(w*.51)} {F(-h*.17)}",
            stroke="#b5b8ab",sw=5*s),
       path(f"M{F(-w*.51)} {F(-h*.08)} L{F(w*.50)} {F(-h*.08)} "
            f"L{F(w*.34)} {F(h*.06)} L{F(-w*.36)} {F(h*.06)}Z",
            "#416b79",ink,2.5*s),
       path(f"M{F(-w*.37)} 0 Q0 {F(h*.04)} {F(w*.34)} 0",
            stroke="#b8c5bc",sw=2*s),
       '</g>']
    return ''.join(q)

def seat_rows():
    """Exactly four seats per row, both sides of a clear central aisle."""
    # Draw far -> near so overlapping seats paint in realistic depth.
    rows=[
        (529,.48,(470,523,757,810)),
        (572,.63,(412,502,778,866)),
        (626,.79,(339,464,815,940)),
        (716,1.06,(249,414,865,1030))
    ]
    q=['<g id="v20-2plus2-four-row-seat-banks">']
    for r,(y,scale,cols) in enumerate(rows):
        for c,x in enumerate(cols):
            q.append(cabin_seat(x,y,scale,r,c))
    q.append('</g>')
    return ''.join(q)

def driver():
    """Back/threequarter driver's posture at the front RIGHT of windshield.

    This is NOT a passenger looking at the camera and NOT behind seat rows.
    """
    q=['<g id="v20-driver-front-right">',
       # partition shielding the driver position
       path("M859 283 L859 483",stroke="#b5c3bb",sw=5),
       path("M874 300 V472",stroke="#e9d9bd",sw=2),
       # dashboard has steering wheel directly in front of right-hand driver
       path("M853 424 Q947 400 1116 425 L1135 476 L839 473Z",
            "#666f71","#3e4e54",3),
       path("M889 424 Q964 415 1107 431",stroke="#b4c0b8",sw=3),
       # seated driver is drawn looking OUT through windshield
       path("M921 466 Q901 426 910 391 Q937 379 983 387 "
            "Q1000 425 989 462Z","#746e62","#494642",2),
       path("M930 406 Q928 371 948 365 Q972 359 980 382 "
            "Q983 399 968 406Z","#a97656","#5f483c",2.5),
       path("M932 373 Q931 354 946 348 Q963 343 975 360 "
            "L977 376 Q963 364 932 373Z","#2b2928","#20201e",2),
       # Body/back of shirt; face looks towards road, not passengers.
       path("M913 417 Q933 403 980 411 L1000 462 H911Z",
            "#d8d7cf","#637071",2),
       path("M927 410 Q947 419 963 413",stroke="#9ea9a4",sw=2),
       # Arms to actual steering wheel instead of outward gesture.
       path("M982 430 L1021 426 M932 431 L989 426",
            stroke="#bc906d",sw=10),
       # ring and spokes on right front dashboard
       ell(1019,421,35,26,"none","#2e3436",7),
       ell(1019,421,8,8,"#798985","#2b383a",2),
       path("M1019 421 L992 412 M1019 421 L1045 411 M1019 421 V445",
            stroke="#3e4b4b",sw=3),
       # Instruments and small mirror in correct front position.
       ell(1089,442,12,9,"#323b40","#a1aaa5",2),
       rect(890,252,96,14,"#3d484b","#737e78",2,3),
       line(938,266,938,285,"#7b8b89",3),
       '</g>']
    return ''.join(q)

def side_windows(t):
    # Fixed structural windows; landscape scrolls left outside as bus goes
    # forward. Actual passengers/bus never move backward with it.
    q=['<g id="v20-side-windows">',
       # left window band and frame, perspective recedes toward front
       path("M0 176 L416 218 L435 419 L0 493Z","#7799a1","#425d68",5),
       path("M864 218 L1280 176 L1280 493 L845 419Z",
            "#789da3","#425d68",5)]
    for side in ("left","right"):
        for i in range(3):
            if side=="left":
                x=17+i*126
                d=f"M{x} {178+i*12} L{x+120} {193+i*13} L{x+130} {439-i*10} L{x} 477Z"
            else:
                x=868+i*128
                d=f"M{x} {220-i*13} L{x+116} {206-i*12} L{x+112} 476 L{x-9} {437+i*9}Z"
            q.append(path(d,"#b0d0c8","#eadcc5",4.5))
        # Blue-tinted scene glimpses are clipped to windows, not spliced into
        # cabin geometry. Gentle horizontal motion implies travel.
    q.extend([
       path("M25 396 Q200 363 417 386",stroke="#598c76",sw=12,
            extra='opacity=".55"'),
       path("M867 390 Q1059 364 1268 395",stroke="#588874",sw=12,
            extra='opacity=".55"'),
       path("M17 256 L425 298 M862 298 L1260 256",
            stroke="#e7eeea",sw=2.5),
       path("M0 490 L445 423 M838 423 L1280 490",
            stroke="#d1c8b4",sw=10),
       '</g>'])
    return ''.join(q)

def ceiling():
    q=['<g id="v20-ceiling-racks-and-handrails">',
       path("M0 0 H1280 L845 181 H435Z","#ddd6c3","#b6ad99",5),
       path("M30 22 L440 163 M1250 22 L838 163",
            stroke="#aeae9c",sw=8),
       path("M80 85 L467 186 M1200 85 L817 186",
            stroke="#bfc6bd",sw=6),
       path("M52 150 L500 242 M1228 150 L780 242",
            stroke="#6b8a88",sw=7),
       # two narrow luggage racks above left/right windows
       path("M10 124 L493 217 M1270 124 L792 217",
            stroke="#596967",sw=5),
       path("M30 110 L500 205 M1250 110 L782 205",
            stroke="#d1d1bb",sw=3),
       path("M450 142 L831 142",stroke="#6e817b",sw=9),
       path("M450 139 L831 139",stroke="#f6efe0",sw=2.4)]
    for xx in (489,566,642,718,794):
        q.append(line(xx,142,xx,197,"#a9aea0",3))
        q.append(path(f"M{xx-13} 200 Q{xx} 218 {xx+13} 200 "
                      f"L{xx+9} 193 L{xx-9} 193Z",
                      "#c7b291","#647571",2))
    q.extend([
       rect(584,72,115,15,"#e6decb","#b8b7a5",1.5,5),
       path("M587 82 H696",stroke="#f7f6e9",sw=3),
       '</g>'])
    return ''.join(q)

def interior(t):
    sway=.55*sin(t*1.55)
    q=[f'<g id="v20-authentic-sri-lankan-bus-interior" transform="translate(0 {F(sway)})">',
       rect(0,0,1280,720,"#ddd5c3"),
       # Side-window scenery is BEHIND the structural front and doorway.
       side_windows(t),
       # front cabin partition, windshield and a clearly separated left door
       path("M410 172 H872 L866 454 L414 453Z",
            "#c6d3cb","#657773",5),
       path("M422 190 H861 L850 425 H429Z","#9fc5c5","#667b78",4),
       path("M442 341 Q612 280 847 334 L849 429 H431Z",
            "#7c9b82","none"),
       path("M470 271 Q619 248 820 279",
            stroke="#dceadd",sw=7,extra='opacity=".75"'),
       # driver on FRONT RIGHT; front-left entrance stays clear
       path("M268 266 L402 260 L405 476 L264 474Z",
            "#829fa5","#5d7273",4),
       path("M291 279 H388 L389 415 H291Z",
            "#bad6cd","#526c76",3),
       path("M266 418 H407",stroke="#728178",sw=6),
       path("M288 456 H403 M302 469 H403",stroke="#a19e8b",sw=3),
       # Front bulkhead floor, before passenger aisle.
       path("M248 463 L1070 463 L1140 504 H169Z",
            "#7b7c6c","#536061",4),
       ceiling(),
       # Front fascia and correct driver's compartment: not between riders.
       driver(),
       # Narrow *central* aisle opens toward rear/camera.
       path("M592 480 L697 480 L806 720 H483Z",
            "#626c69","#3f5056",3),
       path("M599 490 L689 490 L781 720 H507Z","#536467","none"),
       path("M602 489 L511 720 M687 489 L777 720",
            stroke="#a1ada7",sw=3),
       path("M639 488 L639 720",stroke="#acb7ac",sw=1.5,
            extra='opacity=".36"'),
       # Six seat rails will be drawn at correct perspective with 2+2 seats.
       seat_rows(),
       # The two continuous metal handholds are ATTACHED to the ceiling
       # and stop near floor; actor's hand touches right bar at x735.
       path("M543 180 L518 716",stroke="#9daca8",sw=10),
       path("M543 180 L518 716",stroke="#eee8d9",sw=3),
       path("M735 180 L735 715",stroke="#9daca8",sw=10),
       path("M735 180 L735 715",stroke="#eee8d9",sw=3)]
    # A far seated rider should be *behind* our main speaking couple.
    # The woman is seated on the aisle-side seat. Her pelvis and the seat
    # cushion are at the SAME y (~696). No tiny person floating in the aisle.
    q.append(actor(414,825,.93,"female","sit",view="threequarter",t=t,
                   expression="smile",phase=.34))
    q.append(actor(665,710,.96,"male","hold_rail",view="threequarter",t=t,
                   rail=(73,-341),phase=.21))
    # Closest row at the rear camera edge is partially cropped like a real
    # camera view, giving backrests their correct near-field scale.
    # Place ONLY the outside backs in front of the figures, never across
    # the center aisle or seated woman's face.
    q.append(cabin_seat(64,838,1.50,4,0))
    q.append(cabin_seat(1220,838,1.50,4,3))
    q.extend([
       # Window-side upholstery in close foreground adds natural occlusion
       path("M0 665 Q97 641 190 685 L205 720 H0Z",
            "#37596c","#263f50",3),
       path("M1082 685 Q1171 635 1280 658 V720 H1072Z",
            "#37596c","#263f50",3),
       # No cartoon face or seat crosses steering/front doorway.
       '</g>'])
    return wrap(q)

def render_scene(t):
    return exterior(t) if t<2.8 else interior(t-2.8)

def preview_files(out):
    import cairosvg
    out=Path(out);out.mkdir(parents=True,exist_ok=True)
    for t,name in ((.2,"v20_forward_arrival"),(2.4,"v20_forward_walk"),
                   (3.3,"v20_bus_inside"),(5.55,"v20_bus_passengers")):
        s=render_scene(t)
        (out/(name+".svg")).write_text(s,encoding="utf-8")
        cairosvg.svg2png(bytestring=s.encode(),
                         write_to=str(out/(name+".png")))
    return out

def render_mp4(out,secs=6,fps=18):
    import cairosvg
    from PIL import Image
    out=Path(out);out.parent.mkdir(parents=True,exist_ok=True)
    cmd=["ffmpeg","-hide_banner","-loglevel","error","-y",
         "-f","rawvideo","-pix_fmt","rgb24","-video_size","1280x720",
         "-r",str(fps),"-i","pipe:0","-c:v","libx264",
         "-preset","veryfast","-crf","20","-pix_fmt","yuv420p",
         "-movflags","+faststart",str(out)]
    proc=subprocess.Popen(cmd,stdin=subprocess.PIPE,stderr=subprocess.PIPE)
    try:
        for n in range(round(secs*fps)):
            svg=render_scene(n/fps)
            png=cairosvg.svg2png(bytestring=svg.encode())
            frame=Image.open(BytesIO(png)).convert("RGB")
            proc.stdin.write(frame.tobytes())
        proc.stdin.close()
        result=proc.wait(timeout=230)
        if result:
            raise RuntimeError(proc.stderr.read().decode("utf-8","replace")[-2500:])
    finally:
        if proc.poll() is None: proc.kill();proc.wait()
    if not out.exists() or out.stat().st_size<120000:
        raise RuntimeError("V20 render incomplete")
    return out

if __name__=="__main__":
    import argparse
    ap=argparse.ArgumentParser()
    ap.add_argument("--output",required=True)
    ap.add_argument("--seconds",type=float,default=6)
    ap.add_argument("--fps",type=int,default=18)
    args=ap.parse_args()
    preview_files(Path(args.output).parent)
    render_mp4(args.output,args.seconds,args.fps)
    print("V20 FORWARD WALK / REAL BUS INTERIOR SUCCESS:",args.output)
