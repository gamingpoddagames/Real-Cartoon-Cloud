"""V22 corrected 2D bus short: no reversed torsos and NO walking inside.

Two independently rendered new shots: original red-bus exterior + right-facing
jointed walkers, then genuinely stationary inside-bus seated/standing actors.
This does not replace YouTube/FB automation or reuse an old MP4.
"""
from __future__ import annotations
from pathlib import Path
from io import BytesIO
import json
import subprocess
import hashlib
import cairosvg
from PIL import Image

from illustrator import base_street,bus,shop,tree,plant,path,rect,defs
from cinema_v20 import wrap,rightbound_bus_x
from human_walk_clean import draw
from bus_inside_clean import interior,passenger_positions

W,H=1280,720
CUT=2.8

def root_x(t,who):
    return (209+50*t) if who=="male" else (339+45*t)

def exterior(t):
    if not 0<=t<CUT:
        raise ValueError("Exterior limited to first shot")
    q=[
      '<g id="v22-exterior-travel-forward" data-motion-direction="right">',
      base_street(t),
      rect(0,557,1280,163,"#454f54"),
      path("M0 578 Q700 560 1280 580",stroke="#d4c3a0",sw=5),
      path("M0 654 H1280",stroke="#ecdeb9",sw=4,extra='stroke-dasharray="68 55"'),
      shop(993,494,.49),
      tree(665,501,.57,t=t),
      plant(57,535,.56,t=t),
      # PRESERVE user's well-liked V20 red side-profile bus design.
      bus(rightbound_bus_x(t),565,.66,t=t),
      # Whole body, skull, torso and shoes share same RIGHT-facing root.
      # root velocity = stride * cadence / .60 = 50px/s (male),
      # 30 * .90 / .60 = 45px/s (female) -> planted foot stays still.
      draw("male",root_x(t,"male"),671,1.00,state="walk",
           t=t,rate=1.,phase=.15,stride=30.),
      draw("female",root_x(t,"female"),666,.97,state="walk",
           t=t,rate=.90,phase=.53,stride=30.),
      rect(1125,481,12,85,"#88938c","#536263",2,2),
      rect(1090,477,85,27,"#3c7071","#d9ceb7",2,4),
      '<text x="1132" y="495" font-family="DejaVu Sans" font-size="13" fill="#fff3d8" text-anchor="middle">BUS STOP</text>',
      plant(1215,557,.57,t=t),
      '</g>',
    ]
    return wrap(q)

def scene(t):
    return exterior(t) if t<CUT else interior(t-CUT)

SHOTS=[
    (.30,"right_facing_walk_early"),
    (1.55,"grounded_walk_mid"),
    (2.65,"bus_arrival"),
    (3.30,"stationary_seated_bus"),
    (5.40,"stationary_rail_grip"),
]

def snapshots(out):
    out=Path(out);out.mkdir(parents=True,exist_ok=True)
    for t,name in SHOTS:
        svg=scene(t)
        (out/(name+".svg")).write_text(svg,encoding="utf-8")
        cairosvg.svg2png(bytestring=svg.encode(),
                         write_to=str(out/(name+".png")))
    return out

def movie(destination,seconds=6.0,fps=24):
    destination=Path(destination)
    destination.parent.mkdir(parents=True,exist_ok=True)
    if seconds<5.8 or seconds>30 or fps<12 or fps>30:
        raise ValueError("Unexpected preview duration/fps")
    cmd=["ffmpeg","-hide_banner","-loglevel","error","-y",
         "-f","rawvideo","-pix_fmt","rgb24","-video_size",f"{W}x{H}",
         "-r",str(fps),"-i","pipe:0",
         "-c:v","libx264","-preset","veryfast","-crf","20",
         "-pix_fmt","yuv420p","-movflags","+faststart",str(destination)]
    proc=subprocess.Popen(cmd,stdin=subprocess.PIPE,stderr=subprocess.PIPE)
    try:
        for i in range(round(seconds*fps)):
            raw=cairosvg.svg2png(bytestring=scene(i/fps).encode("utf-8"))
            frame=Image.open(BytesIO(raw)).convert("RGB")
            proc.stdin.write(frame.tobytes())
        proc.stdin.close()
        rc=proc.wait(timeout=250)
        if rc!=0:
            raise RuntimeError(proc.stderr.read().decode("utf-8","replace")[-3000:])
    finally:
        if proc.poll() is None:
            proc.kill()
            proc.wait()
    if not destination.is_file() or destination.stat().st_size<100000:
        raise RuntimeError("New video not created")
    return destination

def make(output="drawing_studio/clean_output/v22_corrected_walk_bus.mp4"):
    dest=Path(output);shots=snapshots(dest.parent)
    movie(dest)
    meta={
        "version":"V22",
        "source":"freshly drawn procedural 2D; NOT older V21 MP4 or stock footage",
        "direction":"right",
        "cut_at_seconds":CUT,
        "exterior":"fixed facing right; plantar contact world-stable",
        "interior":"no walk; woman sit, man fixed hold_rail, driver at front right",
        "created_video":str(dest),
        "video_sha256":hashlib.sha256(dest.read_bytes()).hexdigest(),
        "public_upload":False,
        "audio_included":False,
    }
    (shots/"v22_review.json").write_text(json.dumps(meta,indent=2),encoding="utf-8")
    print("NEW V22 SOURCE/VIDEO VERIFIED:",dest,meta["video_sha256"],flush=True)
    return dest

if __name__=="__main__":
    import argparse
    p=argparse.ArgumentParser()
    p.add_argument("--output",default="drawing_studio/clean_output/v22_corrected_walk_bus.mp4")
    args=p.parse_args()
    make(args.output)
