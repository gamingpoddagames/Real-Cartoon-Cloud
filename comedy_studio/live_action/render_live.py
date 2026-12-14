"""Render an honest live-action (not drawn) Sinhala bus-story MOVING-FOOTAGE preview.

All picture frames come from actual licensed footage. No SVG, cartoon
character, AI image, 3D renderer, photograph animation or deepfake is used.

This is illustrative footage narrated in Sinhala. The people shown are
NOT actors performing our lines, and their mouths are NOT lip-synced.
The edited montage does not pretend otherwise.

Requires local ffmpeg, a produced V10 voice_manifest.json + WAV, and network
access to lawful source footage. Never publishes automatically.
"""
from __future__ import annotations

import argparse
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import time
import urllib.error
import urllib.parse
import urllib.request

ROOT=Path(__file__).resolve().parent
PROJECT=ROOT.parent/"v2"
BASE=ROOT/"output"
MANIFEST=ROOT/"footage_manifest.json"
HEADERS={"User-Agent":"Mozilla/5.0 (compatible; RealCartoonLiveReview/1.0)","Accept":"*/*"}
LICENSES={"Pexels Free License","CC BY-SA 3.0","CC BY 4.0","CC0 1.0"}
LIMIT=160_000_000

def run(cmd,timeout=180):
    result=subprocess.run(cmd,text=True,stdout=subprocess.PIPE,
                          stderr=subprocess.PIPE,timeout=timeout)
    if result.returncode:
        raise RuntimeError(
            f"Command failed ({result.returncode}): {' '.join(map(str,cmd[:8]))}\n"
            +result.stderr[-2500:])
    return result.stdout

def probe(path):
    data=json.loads(run(["ffprobe","-v","error","-show_streams",
                         "-show_format","-of","json",str(path)],timeout=30))
    videos=[s for s in data.get("streams",[]) if s.get("codec_type")=="video"]
    if not videos:
        raise ValueError("Not a video: "+str(path))
    stream=videos[0]
    width=int(stream.get("width",0))
    height=int(stream.get("height",0))
    duration=float(data.get("format",{}).get("duration",0) or 0)
    if width<320 or height<240 or duration<2:
        raise ValueError(f"Invalid real video: {path} ({width}x{height} / {duration}s)")
    return {"width":width,"height":height,"duration":duration}

def wikimedia_url(title):
    query=urllib.parse.urlencode({
        "action":"query","format":"json","prop":"imageinfo",
        "iiprop":"url","titles":title})
    req=urllib.request.Request("https://commons.wikimedia.org/w/api.php?"+query,headers=HEADERS)
    with urllib.request.urlopen(req,timeout=25) as r:
        obj=json.load(r)
    pages=list(obj["query"]["pages"].values())
    return pages[0]["imageinfo"][0]["url"]

def download(source,destination):
    url=(wikimedia_url(source["commons_title"]) if "commons_title" in source
         else source["download"])
    temp=destination.with_suffix(".partial")
    last=None
    for attempt in range(2):
        try:
            req=urllib.request.Request(url,headers=HEADERS)
            with urllib.request.urlopen(req,timeout=40) as stream,open(temp,"wb") as file:
                count=0
                first=b""
                while True:
                    chunk=stream.read(512*1024)
                    if not chunk:break
                    if count==0:first=chunk[:512]
                    count+=len(chunk)
                    if count>LIMIT:
                        raise ValueError("Video exceeds allowed download budget")
                    file.write(chunk)
            if count<20_000 or b"<html" in first[:200].lower() or b"<!doctype" in first[:200].lower():
                raise ValueError("Source returned HTML or an empty video")
            temp.rename(destination)
            info=probe(destination)
            return {"local":str(destination),"bytes":count,"probe":info,"download_url":url}
        except Exception as exc:
            last=exc
            temp.unlink(missing_ok=True)
            destination.unlink(missing_ok=True)
            if attempt==0:time.sleep(.7)
    raise RuntimeError(f"Unable to retrieve licensed footage '{source['id']}': {last}")

def select_footage(manifest,asset_dir):
    asset_dir.mkdir(parents=True,exist_ok=True)
    by_id={s["id"]:s for s in manifest["sources"]}
    attempts=[]
    selected={}
    groups={
        "exterior":("bus_arrives","sri_lanka_road"),
        "interior":("cabin","actual_passengers","bus_cabin_fallback"),
        "passengers":("actual_passengers","women_bus","bus_passenger_fallback"),
        "women":("women_bus","actual_passengers","bus_passenger_fallback")
    }
    for group,options in groups.items():
        for id in options:
            if id in selected:
                continue
            source=by_id[id]
            if source["license"] not in LICENSES:
                raise ValueError("Unknown or unverified license for "+id)
            dest=asset_dir/(id+".media")
            try:
                if dest.exists():
                    probe(dest)
                    result={"local":str(dest),"bytes":dest.stat().st_size,
                            "probe":probe(dest),"download_url":"cached"}
                else:
                    result=download(source,dest)
                selected[group]={"source":source,**result}
                print(f"Real live-footage [{group}]: {id} {result['probe']}",flush=True)
                break
            except Exception as exc:
                attempts.append({"group":group,"source":id,"error":str(exc)[:400]})
                print(f"Footage choice unavailable: {group}:{id}: {exc}",flush=True)
        if group not in selected:
            raise RuntimeError(
                f"No licensed REAL VIDEO for required role '{group}'. "
                "STOP: cannot substitute drawings or pretend human actors were filmed. "
                +str(attempts))
    if not selected["passengers"]["source"].get("human_actors"):
        raise RuntimeError("No real human passengers in footage")
    return selected,attempts

def duration_from_voice(voice_dir):
    meta=Path(voice_dir)/"voice_manifest.json"
    audio=Path(voice_dir)/"sinhala_dialogue.wav"
    if not meta.exists() or not audio.exists():
        raise FileNotFoundError("Voice pipeline must first create manifest + Sinhala WAV")
    obj=json.loads(meta.read_text(encoding="utf-8"))
    if len(obj.get("segments",[]))<2 or obj.get("is_human_recording") is not False:
        raise ValueError("Invalid or unknown voice provenance")
    if audio.stat().st_size<16_000:
        raise ValueError("Voice WAV missing/empty")
    return obj,audio

def timeline(voice):
    """Cut to moving live-footage shots at actual spoken dialogue boundaries."""
    segments=voice["segments"]
    duration=float(voice["duration_seconds"])
    first=min(4.6,float(segments[0]["actual_start"]))
    chunks=[{"from":0.,"to":first,"role":"exterior","purpose":"bus arrival"}]
    cursor=first
    for item in segments:
        start=float(item["actual_start"])
        end=float(item["actual_end"])
        if start>cursor+.02:
            chunks.append({"from":cursor,"to":start,"role":"interior","purpose":"bus ambience"})
        role="women" if item["speaker"]=="කාන්තාව" else "passengers"
        chunks.append({"from":start,"to":end,"role":role,"purpose":"Sinhala narrated scene"})
        cursor=end
    if cursor<duration-.02:
        chunks.append({"from":cursor,"to":duration,"role":"interior","purpose":"outro"})
    if abs(chunks[-1]["to"]-duration)>.01:
        raise ValueError("Timeline does not fill output")
    return [x for x in chunks if x["to"]-x["from"]>.035]

def ass_timestamp(seconds):
    t=max(0,round(float(seconds)*100))
    h,t=divmod(t,360000);m,t=divmod(t,6000);s,c=divmod(t,100)
    return f"{h}:{m:02d}:{s:02d}.{c:02d}"

def captions(segments,path):
    # Libass/Noto installed on Ubuntu; caption lines are text, not drawn bodies.
    header="""[Script Info]
Title: Real footage, Sinhala narrated comedy
ScriptType: v4.00+
PlayResX: 1280
PlayResY: 720
WrapStyle: 0
ScaledBorderAndShadow: yes

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Default,Noto Sans Sinhala,38,&H00FFFFFF,&H00FFFFFF,&H00222825,&H90000000,0,0,0,0,100,100,0,0,1,3,1,2,95,95,53,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
    lines=[header]
    for s in segments:
        body=str(s["text"]).replace("\\","").replace("{","").replace("}","").replace("\n"," ")
        speaker=str(s["speaker"])
        # Word-wrap is handled by ASS for lines exceeding safe margin width.
        lines.append(
            f"Dialogue: 0,{ass_timestamp(s['actual_start'])},{ass_timestamp(s['actual_end'])},"
            f"Default,,0,0,0,,{speaker}: {body}\n")
    path.write_text(''.join(lines),encoding="utf-8")
    return path

def make_clip(source,seconds,index,out,w=1280,h=720,fps=24):
    source_file=source["local"]
    dest=out/f"shot_{index:02d}.mp4"
    # Images are actual motion video frames only. A short source is looped
    # rather than manufacturing persons from photographs.
    vf=(f"fps={fps},scale={w}:{h}:force_original_aspect_ratio=increase,"
        f"crop={w}:{h},setsar=1,format=yuv420p")
    run(["ffmpeg","-hide_banner","-loglevel","error","-y",
         "-stream_loop","-1","-i",source_file,
         "-t",f"{seconds:.4f}","-vf",vf,
         "-an","-r",str(fps),"-c:v","libx264","-crf","21",
         "-preset","veryfast","-pix_fmt","yuv420p",str(dest)],timeout=120)
    if not dest.exists() or dest.stat().st_size<50_000:
        raise RuntimeError("Missing rendered real-footage segment")
    return dest

def render(voice_dir=PROJECT/"output",out_dir=BASE):
    if not shutil.which("ffmpeg") or not shutil.which("ffprobe"):
        raise RuntimeError("ffmpeg/ffprobe needed")
    spec=json.loads(MANIFEST.read_text(encoding="utf-8"))
    voice,wav=duration_from_voice(voice_dir)
    out_dir=Path(out_dir)
    out_dir.mkdir(parents=True,exist_ok=True)
    chosen,attempts=select_footage(spec,out_dir/"stock_cache")
    chunks=timeline(voice)
    segment_dir=out_dir/"segments"
    segment_dir.mkdir(exist_ok=True)
    files=[]
    for i,shot in enumerate(chunks):
        seconds=shot["to"]-shot["from"]
        print(f"Cutting real shot {i+1}/{len(chunks)} [{shot['role']}] ({seconds:.1f}s)",flush=True)
        files.append(make_clip(chosen[shot["role"]],seconds,i,segment_dir))
    concat=out_dir/"concat.txt"
    concat.write_text(''.join("file '"+str(f.resolve())+"'\n" for f in files))
    subtitles=captions(voice["segments"],out_dir/"sinhala_captions.ass")
    from pathlib import Path as _Path
    sys.path.insert(0,str(PROJECT))
    from soundscape import write_ambience
    ambient=write_ambience(out_dir/"real_footage_ambient.wav",
                           float(voice["duration_seconds"]))
    target=out_dir/"real_life_footage_preview.mp4"
    fontdir="/usr/share/fonts/truetype/noto"
    ass_path=str(subtitles).replace("\\","\\\\").replace(":","\\:")
    video_filter=f"ass={ass_path}:fontsdir={fontdir}"
    run([
        "ffmpeg","-hide_banner","-loglevel","error","-y",
        "-f","concat","-safe","0","-i",str(concat),
        "-i",str(wav),"-i",str(ambient),
        "-filter_complex",
        "[1:a]volume=1.13[voice];[2:a]volume=.13[amb];"
        "[voice][amb]amix=inputs=2:duration=first:normalize=0[mix]",
        "-map","0:v:0","-map","[mix]","-vf",video_filter,
        "-c:v","libx264","-crf","21","-preset","veryfast",
        "-pix_fmt","yuv420p","-c:a","aac","-b:a","160k",
        "-movflags","+faststart","-t",str(voice["duration_seconds"]),
        str(target)],timeout=240)
    info=probe(target)
    if abs(info["duration"]-float(voice["duration_seconds"]))>.75:
        raise RuntimeError("Rendered duration does not match Sinhala speech")
    if target.stat().st_size<250_000:
        raise RuntimeError("Tiny/empty finished live-footage video")
    # Audit proof: no drawn frames, never imply displayed stock people speak.
    credits=out_dir/"FOOTAGE_SOURCES_AND_LICENSES.md"
    lines=[
        "# Licensed REAL video footage — illustrative review\n\n",
        "The original Sinhala characters are fictional. Real people shown in stock "
        "footage DID NOT perform these dialogue lines, and are not lip-synced. "
        "The audio contains synthetic Sinhala male/female narration.\n\n",
        "Not filmed as one continuous scene or necessarily in Sri Lanka.\n\n",
        "The completed preview uses modified/reframed/cut licensed footage. "
        "The license of each source continues to apply; CC BY-SA footage carries "
        "attribution/share-alike obligations for adaptations.\n\n"
    ]
    seen=set()
    for shot in chunks:
        obj=chosen[shot["role"]]["source"]
        if obj["id"] in seen:continue
        seen.add(obj["id"])
        lines.append(
            f"- {obj['id']}: {obj['attribution']} — {obj['license']} — "
            f"{obj['source_page']} — country: {obj['country']}.\n")
    credits.write_text(''.join(lines),encoding="utf-8")
    report={
      "status":"rendered_real_video",
      "visual_method":"100% licensed actual MOTION footage (no drawings or 3D)",
      "story_method":"Sinhala narrated illustrative footage, not filmed character acting",
      "synthetic_voice":True,"characters_actually_speaking_on_camera":False,
      "duration_seconds":info["duration"],"dimensions":[info["width"],info["height"]],
      "clip_count":len(chunks),"segments":chunks,
      "sources":[chosen[k]["source"] for k in sorted(chosen)],
      "download_failures":attempts,
      "public_upload":False}
    (out_dir/"real_footage_report.json").write_text(
        json.dumps(report,ensure_ascii=False,indent=2),encoding="utf-8")
    # Thumb/contact actual source video frames with no illustrated substitutes.
    for pos,at in enumerate((2.,6.,max(8.,float(info["duration"])-2.))):
        run(["ffmpeg","-hide_banner","-loglevel","error","-y",
             "-ss",str(at),"-i",str(target),"-frames:v","1",
             str(out_dir/f"live_frame_{pos+1}.png")],timeout=30)
    print("LIVE FOOTAGE video ready:",target,flush=True)
    return target

if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("--voice-dir",default=str(PROJECT/"output"))
    p.add_argument("--output-dir",default=str(BASE))
    a=p.parse_args()
    render(a.voice_dir,a.output_dir)
