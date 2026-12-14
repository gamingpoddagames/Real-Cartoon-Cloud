"""Plugin-style 2D episode composer: JSON scenes use the drawing registry.

Extend by adding a new @register("type") function to illustrator.py or by
importing any trusted module that registers additional 2D drawable objects.

No 3D, no external paid API, no synthetic stock footage, no network calls.
Editable vector SVG scenes plus optional CairoSVG/FFmpeg animation.
"""
from __future__ import annotations
import argparse
import json
import math
from pathlib import Path
from html import escape
from illustrator import ASSETS, W,H,defs,base_street,scene,render_png,f,clip

MAX_ASSETS=100
ALLOWED_BG={"street","village","plain"}
ANIM={"none","walk","sway","bus","bounce","breathe"}

def parse_spec(path_or_dict):
    if isinstance(path_or_dict,(str,Path)):
        data=json.loads(Path(path_or_dict).read_text(encoding="utf-8"))
    else:data=path_or_dict
    if not isinstance(data,dict):raise ValueError("Scene must be JSON object")
    if data.get("background","street") not in ALLOWED_BG:
        raise ValueError("Invalid background preset")
    assets=data.get("assets",[])
    if not isinstance(assets,list) or len(assets)>MAX_ASSETS:
        raise ValueError("Invalid asset list or too many objects")
    for asset in assets:
        if not isinstance(asset,dict) or asset.get("type") not in ASSETS:
            raise ValueError(f"Unknown drawing plugin: {asset}")
        if "x" not in asset or "y" not in asset:raise ValueError("Asset needs x and y")
        for key in ("x","y","scale"):
            if key in asset and (not isinstance(asset[key],(float,int)) or not math.isfinite(asset[key])):
                raise ValueError(f"Invalid number for {key}")
        if not -1000<=asset["x"]<=W+1000 or not -1000<=asset["y"]<=H+1000:
            raise ValueError("Asset beyond canvas safety range")
        if not .08<=float(asset.get("scale",1))<=4:
            raise ValueError("Scale out of safe range")
        if asset.get("animation","none") not in ANIM:
            raise ValueError("Unsupported motion type")
    return data

def animate_item(asset,t):
    """Pose+translation motion uses one time axis to avoid frame mismatch."""
    info={k:v for k,v in asset.items()
          if k not in ("type","animation","speed","amplitude","depth","label")}
    mode=asset.get("animation","none")
    speed=float(asset.get("speed",1))
    amp=float(asset.get("amplitude",1))
    if abs(amp)>400 or abs(speed)>12:
        raise ValueError("Unreasonable motion amplitude/speed")
    if mode=="walk":
        info["x"]=asset["x"]+t*speed*amp*15
        if info.get("type")=="human" or asset["type"]=="human":
            info["pose"]="walk"
    elif mode=="sway":
        info["x"]=asset["x"]+math.sin(t*speed*1.2)*amp*3
    elif mode=="bus":
        info["x"]=asset["x"]+t*speed*amp*18
    elif mode=="bounce":
        info["y"]=asset["y"]+math.sin(t*speed*5)*amp*3
    elif mode=="breathe":
        info["y"]=asset["y"]+math.sin(t*speed*.85)*amp*1.2
    info["t"]=t
    return info

def compose(spec,t=0):
    spec=parse_spec(spec)
    background=spec.get("background","street")
    if background=="street":
        backdrop=base_street(t)
    elif background=="village":
        # Shared village original art; convert complete scene to inner fragment.
        original=scene(t,mode="village")
        backdrop=original.split("</defs>",1)[-1].rsplit("</svg>",1)[0]
    else:
        from illustrator import rect
        backdrop=rect(0,0,W,H,spec.get("background_color","#f6f1e7"))
    ordered=sorted(enumerate(spec.get("assets",[])),
                   key=lambda p:(float(p[1].get("depth",0)),p[0]))
    shapes=[backdrop]
    for _,obj in ordered:
        fn=ASSETS[obj["type"]]
        settings=animate_item(obj,t)
        shapes.append(fn(**settings))
    # Text is kept out of art by default; title metadata is not watermark.
    return ('<svg xmlns="http://www.w3.org/2000/svg" width="1280" height="720" '
            'viewBox="0 0 1280 720">'+defs()+"".join(shapes)+"</svg>")

def render(spec,output,t=0):
    return render_png(compose(spec,t),output)

def render_anim(spec,output,seconds=4,fps=12):
    from PIL import Image
    import cairosvg
    from io import BytesIO
    import subprocess
    output=Path(output);output.parent.mkdir(parents=True,exist_ok=True)
    if not .5<=seconds<=60 or not 5<=fps<=30:
        raise ValueError("Unsafe animation length/fps")
    cmd=["ffmpeg","-hide_banner","-loglevel","error","-y",
         "-f","rawvideo","-pix_fmt","rgb24","-s","1280x720",
         "-r",str(fps),"-i","pipe:0","-c:v","libx264",
         "-crf","20","-pix_fmt","yuv420p","-movflags","+faststart",str(output)]
    proc=subprocess.Popen(cmd,stdin=subprocess.PIPE,stderr=subprocess.PIPE)
    try:
        for n in range(round(seconds*fps)):
            raw=cairosvg.svg2png(bytestring=compose(spec,n/fps).encode("utf-8"))
            frame=Image.open(BytesIO(raw)).convert("RGB")
            proc.stdin.write(frame.tobytes())
        proc.stdin.close()
        returncode=proc.wait(timeout=240)
        if returncode:
            raise RuntimeError(proc.stderr.read().decode("utf-8","replace")[-2500:])
    finally:
        if proc.poll() is None:proc.kill();proc.wait()
    return output

if __name__=="__main__":
    ap=argparse.ArgumentParser()
    ap.add_argument("spec",help="Scene JSON path")
    ap.add_argument("--output",default="drawing_studio/output/custom_scene.png")
    ap.add_argument("--time",type=float,default=0.)
    ap.add_argument("--video",action="store_true")
    ap.add_argument("--seconds",type=float,default=4.)
    ap.add_argument("--fps",type=int,default=12)
    args=ap.parse_args()
    spec=parse_spec(args.spec)
    if args.video:render_anim(spec,args.output,args.seconds,args.fps)
    else:render(spec,args.output,args.time)
    print("Created",args.output)
