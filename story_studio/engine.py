"""Sri Lankan Story-to-Cartoon Studio: deterministic Sinhala script -> 2D shot plan.

Entirely offline and free. Reusable cast/world catalog, character pose assets,
script-to-scene mapping and nonpublic review outputs. A verified, approved
transparent PNG character/background (when supplied under assets/) is preferred;
a procedural SVG placeholder is used otherwise and is explicitly NOT final art.

Never asserts that a procedural sketch equals hand-illustrated reference art.
Never publishes automatically; no URL fetch, AI API, secret or media scraping.
"""
from __future__ import annotations
import argparse
import base64
import hashlib
import json
import re
import subprocess
import sys
from html import escape
from io import BytesIO
from pathlib import Path

ROOT=Path(__file__).resolve().parent
REPO=ROOT.parent
sys.path.insert(0,str(REPO/"drawing_studio"))
from illustrator import defs,human,dog,rect,path,ell
from worlds import world

W,H=1280,720
_MAX_LINES=180
_MAX_TEXT=32000
_ALLOWED_POSES={"stand","talk","sit","walk","wave","rail","hold_rail","look","react"}

def read_catalog():
    data=json.loads((ROOT/"library.json").read_text(encoding="utf-8"))
    assert len(data["character_assets"])>=8 and len(data["background_assets"])>=8
    return data

def normalize(s):
    return re.sub(r"\s+"," ",s.strip().casefold())

def select_role(label,characters):
    label=normalize(label)
    if not label:return None
    candidates=[]
    for key,rec in characters.items():
        names=[key,rec["name"]]+rec["aliases"]
        for alias in names:
            alias=normalize(alias)
            if label==alias:
                candidates.append((10000+len(alias),key))
            elif alias and alias in label:
                candidates.append((100+len(alias),key))
    return max(candidates)[1] if candidates else None

def select_world(text,worlds,default="street"):
    """Exact semantic cue matching, no fictitious NLP understanding."""
    norm=normalize(text)
    hits=[]
    for key,rec in worlds.items():
        for alias in rec["aliases"]+[key]:
            alias=normalize(alias)
            if alias and alias in norm:
                # Specific cues such as 'inside bus' outrank generic 'bus'.
                hits.append((len(alias),key))
    return max(hits)[1] if hits else default

def action_from(text,inside=False):
    n=normalize(text)
    if any(k in n for k in ("වාඩි","ඉඳගෙන","අසුන","seat","sit")):
        return "sit"
    if any(k in n for k in ("ඇවිද","ඇවිත්","පයින්","walk")):
        return "stand" if inside else "walk"
    if any(k in n for k in ("අත්වැට","අල්ලගෙන","handrail","hold rail")):
        return "hold_rail"
    if any(k in n for k in ("wave","අත වන")):
        return "wave"
    if any(k in n for k in ("හිනාව","සිනා","laugh","smile")):
        return "react"
    return "talk"

def parse_script(source,catalog=None):
    """Parse dialogue, location cues and stage directions from UTF-8 Sinhala.

    Supported:
      දර්ශනය: බස් නැවතුම
      පිරිමි මගියා: බස් එක එන්නේ කවදාද?
      [කාන්තාව වාඩි වෙයි]
      කාන්තාව: මගේ බෑගය මෙතැන තියන්න.
    A JSON story with explicit scenes and dialogue is supported separately.
    """
    catalog=catalog or read_catalog()
    characters=catalog["character_assets"];backgrounds=catalog["background_assets"]
    if len(source)>_MAX_TEXT:raise ValueError("Script too long")
    if not source.strip():raise ValueError("Empty script")
    lines=[v.strip() for v in source.replace("\r","\n").split("\n") if v.strip()]
    if len(lines)>_MAX_LINES:raise ValueError("Too many dialogue lines")
    scenes=[]
    current={"location":"street","location_evidence":"default",
             "dialogue":[],"actions":[]}
    active=None
    def flush():
        nonlocal current
        if current["dialogue"] or current["actions"]:
            scenes.append(current)
        current={"location":current["location"],
                 "location_evidence":"continuation",
                 "dialogue":[],"actions":[]}
    for ln in lines:
        if re.match(r"^(?:දර්ශනය|ස්ථානය|Scene|Location)\s*[:：]",ln,re.IGNORECASE):
            cue=re.split(r"[:：]",ln,1)[1].strip()
            flush()
            current["location"]=select_world(cue,backgrounds,default="street")
            current["location_evidence"]=cue
            continue
        if ln.startswith("[") and ln.endswith("]"):
            desc=ln[1:-1].strip()
            who=select_role(desc,characters) or active
            current["actions"].append({"character":who,"description":desc,
                                       "pose":action_from(desc,current["location"]=="bus_inside")})
            continue
        parts=re.split(r"[:：]",ln,maxsplit=1)
        if len(parts)==2 and len(parts[0])<65:
            role=select_role(parts[0],characters)
            if role:
                active=role
                speech=parts[1].strip()
                if speech:
                    current["dialogue"].append({"speaker":role,"text":speech})
                continue
        # Plain exposition is kept as narration, never assigned to a random
        # speaking actor; environment may only be inferred when no cue exists.
        if current["location_evidence"] in ("default","continuation"):
            chosen=select_world(ln,backgrounds,default=current["location"])
            current["location"]=chosen
        current["dialogue"].append({"speaker":None,"text":ln})
    flush()
    if not scenes:raise ValueError("No content scenes")
    return {"title":"සිංහල කාටූන් කතාව","language":"si-LK",
            "scenes":scenes}

def parse_explicit_json(data,catalog=None):
    catalog=catalog or read_catalog()
    scenes=data.get("scenes",[])
    if not isinstance(scenes,list) or not scenes:
        raise ValueError("JSON story requires nonempty scenes")
    if len(scenes)>45:raise ValueError("Excessive number of scenes")
    result=[]
    for sc in scenes:
        if not isinstance(sc,dict):raise ValueError("Invalid scene")
        loc=sc.get("location","street")
        if loc not in catalog["background_assets"]:
            loc=select_world(str(loc),catalog["background_assets"])
        dialogue=[]
        for line in sc.get("dialogue",[]):
            speaker=line.get("speaker")
            if speaker not in catalog["character_assets"]:
                speaker=select_role(str(speaker or ""),catalog["character_assets"])
            dialogue.append({"speaker":speaker,"text":str(line["text"])[:900]})
        actions=[]
        for action in sc.get("actions",[]):
            role=action.get("character")
            if role not in catalog["character_assets"]:
                role=select_role(str(role or ""),catalog["character_assets"])
            pose=action.get("pose","stand")
            if pose not in _ALLOWED_POSES:pose="stand"
            actions.append({"character":role,"pose":pose,
                            "description":str(action.get("description",""))})
        result.append({"location":loc,"location_evidence":str(sc.get("location","")),
                       "dialogue":dialogue,"actions":actions})
    return {"title":str(data.get("title","Original Cartoon"))[:200],
            "language":str(data.get("language","si-LK")),"scenes":result}

def load_story(path):
    catalog=read_catalog()
    src=Path(path)
    if not src.is_file():raise FileNotFoundError(path)
    if src.stat().st_size>_MAX_TEXT*4:raise ValueError("Input story file too large")
    raw=src.read_text(encoding="utf-8")
    if src.suffix==".json":
        return parse_explicit_json(json.loads(raw),catalog)
    return parse_script(raw,catalog)

def plan(story,catalog=None):
    catalog=catalog or read_catalog()
    chars=catalog["character_assets"]
    result={"version":"story-studio-2","title":story["title"],
            "language":story.get("language","si-LK"),"scenes":[]}
    last_location=None
    remembered_poses={}
    for i,sc in enumerate(story["scenes"]):
        where=sc["location"]
        if where not in catalog["background_assets"]:
            raise ValueError("Unsupported location: "+where)
        cast=[]
        for d in sc.get("dialogue",[]):
            if d["speaker"] is not None and d["speaker"] not in cast:
                cast.append(d["speaker"])
        for action in sc.get("actions",[]):
            if action.get("character") and action["character"] not in cast:
                cast.append(action["character"])
        poses={name:("sit" if where=="bus_inside" and name in
                     ("young_woman","elder_woman","school_boy","school_girl")
                     else "stand") for name in cast}
        # Carry true physical posture between consecutive shots of the SAME
        # place: a seated woman cannot suddenly stand in a reaction shot,
        # and a rail-holding passenger does not abandon the pole.
        if last_location==where:
            for name in poses:
                if name in remembered_poses:
                    poses[name]=remembered_poses[name]
        expressions={}
        for a in sc.get("actions",[]):
            name=a.get("character")
            if name in poses:
                val=a.get("pose","stand")
                if where=="bus_inside" and val=="walk":
                    val="stand"
                if val in ("react","look") and poses[name] in ("sit","hold_rail"):
                    expressions[name]=val  # facial expression, NOT body state
                else:
                    poses[name]=val
        if where=="bus_inside":
            # A person must NEVER begin walking just because a line says
            # 'walking'. Interior requires an explicit vetted aisle shot.
            for name in poses:
                if poses[name]=="walk":poses[name]="stand"
        last_location=where
        remembered_poses=dict(poses)
        # Context props come from actual script content, not random assets.
        full_text=" ".join(d.get("text","") for d in sc.get("dialogue",[]))
        props=["handbag"] if where=="bus_inside" and any(
            w in full_text.casefold() for w in ("බෑග්","බෑගය","bag")) else []
        # A line of dialogue implies mouth motion only, never walking.
        result["scenes"].append({
            "index":i+1,"location":where,
            "background_name":catalog["background_assets"][where]["name"],
            "cast":cast,"poses":poses,"expressions":expressions,
            "props":props,
            "dialogue":sc.get("dialogue",[]),"actions":sc.get("actions",[]),
            "duration_sec":min(4.0,max(2.4,len(sc.get("dialogue",[]))*1.45)),
            "camera":"medium" if len(cast)<3 else "wide",
            "location_evidence":sc.get("location_evidence",""),
        })
    return result

def _authorized_png(file,credit_key,credits):
    if not file.is_file():return None
    try:
        relative=file.resolve().relative_to((ROOT/"assets").resolve())
    except ValueError:
        raise ValueError("Art must live under story_studio/assets/")
    if file.suffix.lower()!=".png" or file.stat().st_size>6_000_000:
        raise ValueError("Only PNG assets <= 6MB accepted")
    meta=credits.get(credit_key,{})
    if not meta.get("approved") or not meta.get("source"):
        return None
    data=file.read_bytes()
    if not data.startswith(b"\x89PNG\r\n\x1a\n"):
        raise ValueError("Invalid PNG file: "+str(relative))
    return "data:image/png;base64,"+base64.b64encode(data).decode("ascii")

def approved_art_catalog():
    file=ROOT/"assets"/"credits.json"
    return json.loads(file.read_text(encoding="utf-8")) if file.exists() else {}

def audited_images(plan_data):
    """Audit only characters/worlds *actually used*; do not falsely claim
    that a generated procedural human is approved finished character art."""
    credit=approved_art_catalog()
    used_cast=set();used_worlds=set()
    for sc in plan_data["scenes"]:
        used_cast.update(sc["cast"])
        used_worlds.add(sc["location"])
    unresolved=[]
    for name in sorted(used_cast):
        folder=ROOT/"assets"/"characters"/name
        file=folder/"stand.png"
        if not _authorized_png(file,"character/"+name+"/stand",credit):
            unresolved.append("character/"+name+"/stand")
    for name in sorted(used_worlds):
        file=ROOT/"assets"/"backgrounds"/(name+".png")
        if not _authorized_png(file,"background/"+name,credit):
            unresolved.append("background/"+name)
    return {"publish_ready":False,"art_ready":len(unresolved)==0,
            "missing_approved_art":unresolved,
            "review_status":"PREVIEW ONLY - ART APPROVAL REQUIRED" if unresolved
                          else "ART APPROVED - FULL ANIMATION STILL NEEDS REVIEW",
            "human_motion_verified":False,"sinhala_voice_verified":False,
            "auto_publish_enabled":False}

def character_svg(key,x,y,pose,t,library,credits,street_scale=False,world_name=None):
    rec=library["character_assets"][key]
    target=ROOT/"assets"/"characters"/key
    # Require an approved individual pose file; do not fake walking by sliding
    # a static PNG across the screen.
    file=target/(pose+".png")
    cref="character/"+key+"/"+pose
    uri=_authorized_png(file,cref,credits)
    if uri is None:
        uri=_authorized_png(target/"stand.png","character/"+key+"/stand",credits)
    if uri:
        size=(125 if key.startswith("school_") else 156) if street_scale else (475 if key in ("school_boy","school_girl") else 530)
        # Source is independently painted, human reviewed transparent art.
        return f'<image x="{x-160}" y="{y-size}" width="320" height="{size}" preserveAspectRatio="xMidYMax meet" href="{uri}"/>'
    if rec["builtin"]=="dog":
        return dog(x,y,.34 if street_scale else .68,t=t,walking=(pose=="walk"))
    # Procedural fallback is ONLY a storyboard placeholder, not 2D art
    # at quality of the user's reference character sheet.
    target_pose={"hold_rail":"rail","react":"talk","look":"stand"}.get(pose,pose)
    if target_pose=="sit":
        target_pose="sit"
    if target_pose not in ("sit","walk","stand","wave","rail","talk"):
        target_pose="stand"
    scale=(.377 if key.startswith("school_") else .46) if street_scale else (.78 if key.startswith("school_") else .95)
    if world_name in ("village", "market"):
        scale=.52 if key.startswith("school_") else .72
    # Static hold/stand in bus. No moving a walk pose within the interior.
    return human(x,y,scale,kind=rec["kind"],pose=target_pose,view="side" if target_pose=="walk" else "threequarter",
                 expression="neutral",t=t if target_pose in ("talk","wave","walk") else 0,
                 shirt=rec.get("base_color"))

def svg_scene(shot,t=0,catalog=None):
    catalog=catalog or read_catalog()
    credits=approved_art_catalog()
    loc=shot["location"]
    base_file=ROOT/"assets"/"backgrounds"/(loc+".png")
    uri=_authorized_png(base_file,"background/"+loc,credits)
    if uri:
        background=f'<image x="0" y="0" width="{W}" height="{H}" preserveAspectRatio="xMidYMid slice" href="{uri}"/>'
    else:
        background=world(loc,t)
    q=[background]
    from staging import stage_positions,rail_hand_local,handbag_svg,RAIL_X,RAIL_HAND_Y
    from human_walk_clean import draw as jointed_human
    placements=stage_positions(shot)
    if loc=="bus_inside" and "handbag" in shot.get("props",[]):
        q.append(handbag_svg(1008,612))
    # Only the actual dialogue speaker receives a talking pose. Keep
    # seated/rail-holding/walking physical states intact.
    lines=shot.get("dialogue",[])
    speaker=None
    if lines:
        segment=float(shot.get("duration_sec",2.4))/len(lines)
        speaker=lines[min(len(lines)-1,int(max(0,t)/segment))].get("speaker")
    for actor in placements:
        role=actor.role
        pose=actor.pose
        # Explicit walking actions get actual locomotion on the dry village path.
        # Do not move seated passengers or characters who are simply speaking.
        x=actor.x
        if loc=="village" and pose=="walk":
            if role=="dog":
                lead=next((p for p in placements if p.role!="dog" and p.pose=="walk"),None)
                if lead is not None:x=lead.x-145
            x=min(1160,x+max(0,t)*30)
        if loc in ("village","market","home") and pose in ("stand","talk","look","react"):
            pose="talk" if role==speaker else "stand"
        if loc=="bus_inside" and pose in ("hold_rail","rail") and (
                catalog["character_assets"][role]["builtin"]=="human"):
            # Hand target is converted from the real drawn vertical pole
            # into this actor's local coordinate system. The foot and hand
            # stay planted for all frames, unlike the old raised-arm sketch.
            scale=.93
            local_hand=rail_hand_local(actor,scale)
            q.append(f'<g id="story-connected-pole-actor" data-grip-world-x="{RAIL_X}" '
                     f'data-grip-world-y="{RAIL_HAND_Y}" data-feet-y="{actor.feet_y}">')
            q.append(jointed_human(
                catalog["character_assets"][role]["kind"],
                actor.x,actor.feet_y,scale,
                state="hold_rail",t=0,rail=local_hand
            ))
            q.append("</g>")
        else:
            q.append(character_svg(
                role,x,actor.feet_y,pose,t,catalog,credits,
                street_scale=(loc=="bus_stop"),world_name=loc
            ))
    # No Sinhala text overlay until a font shaping/lip-sync gate is verified.
    # Narration captions and voice line timings are exported as JSON instead.
    return '<svg xmlns="http://www.w3.org/2000/svg" width="1280" height="720" viewBox="0 0 1280 720">'+defs()+''.join(q)+'</svg>'

def render(story_file,out,make_video=True,limit=None):
    import cairosvg
    from PIL import Image
    story=load_story(story_file)
    storyboard=plan(story)
    if limit is not None:storyboard["scenes"]=storyboard["scenes"][:int(limit)]
    out=Path(out);out.mkdir(parents=True,exist_ok=True)
    audit=audited_images(storyboard)
    (out/"storyboard.json").write_text(json.dumps(storyboard,ensure_ascii=False,indent=2),encoding="utf-8")
    (out/"asset_audit.json").write_text(json.dumps(audit,ensure_ascii=False,indent=2),encoding="utf-8")
    timing=[];at=0
    for shot in storyboard["scenes"]:
        lines=shot["dialogue"]
        duration=float(shot["duration_sec"])
        gap=duration/max(1,len(lines))
        for j,line in enumerate(lines):
            timing.append({"scene":shot["index"],"start_sec":round(at+j*gap,3),
                           "speaker":line["speaker"],"text":line["text"]})
        at+=duration
        image=out/(f"scene_{shot['index']:02d}.png")
        xml=svg_scene(shot)
        (out/(f"scene_{shot['index']:02d}.svg")).write_text(xml,encoding="utf-8")
        cairosvg.svg2png(bytestring=xml.encode("utf-8"),write_to=str(image))
    (out/"dialogue_timing.json").write_text(json.dumps(timing,ensure_ascii=False,indent=2),encoding="utf-8")
    if make_video:
        fps=15
        output=out/"story_to_cartoon_preview.mp4"
        cmd=["ffmpeg","-hide_banner","-loglevel","error","-y",
             "-f","rawvideo","-pix_fmt","rgb24","-s",f"{W}x{H}",
             "-r",str(fps),"-i","pipe:0","-c:v","libx264",
             "-pix_fmt","yuv420p","-preset","veryfast","-crf","21",
             "-movflags","+faststart",str(output)]
        proc=subprocess.Popen(cmd,stdin=subprocess.PIPE,stderr=subprocess.PIPE)
        try:
            for shot in storyboard["scenes"]:
                frame_count=round(shot["duration_sec"]*fps)
                for n in range(frame_count):
                    sv=svg_scene(shot,n/fps)
                    data=cairosvg.svg2png(bytestring=sv.encode("utf-8"))
                    im=Image.open(BytesIO(data)).convert("RGB")
                    proc.stdin.write(im.tobytes())
            proc.stdin.close()
            ret=proc.wait(timeout=240)
            if ret!=0:raise RuntimeError(proc.stderr.read().decode("utf-8","replace")[-1200:])
        finally:
            if proc.poll() is None:proc.kill();proc.wait()
        if output.stat().st_size<50000:raise RuntimeError("Preview output too small")
    return {"storyboard":storyboard,"audit":audit,"output":str(out)}

if __name__=="__main__":
    ap=argparse.ArgumentParser(description="Free Sinhala script-to-cartoon storyboard + preview")
    ap.add_argument("--story",default=str(ROOT/"stories"/"bus_comedy_original.txt"))
    ap.add_argument("--output",default=str(ROOT/"output"))
    ap.add_argument("--no-video",action="store_true")
    ap.add_argument("--limit-scenes",type=int)
    args=ap.parse_args()
    result=render(args.story,args.output,make_video=not args.no_video,limit=args.limit_scenes)
    print("Scene plan:",len(result["storyboard"]["scenes"]))
    print("Art gate:",result["audit"]["review_status"])
    print("Generated:",result["output"])
