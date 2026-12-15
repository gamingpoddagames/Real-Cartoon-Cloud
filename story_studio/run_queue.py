"""Automatic story queue for new UTF-8 scripts added to Story Studio.

GitHub Actions can run all stories, not only the initial bus example.
Only files within story_studio/stories are accepted. No publication, secrets,
external websites or untrusted file reads.
"""
from __future__ import annotations
import argparse
import hashlib
import json
import subprocess
from pathlib import Path
from engine import render

ROOT=Path(__file__).resolve().parent
STORIES=(ROOT/"stories").resolve()
MAX_STORIES=24
# New episodes marked here get playable private MP4s even when the normal
# batch is in storyboard mode. Older stories are not repeatedly encoded.
VIDEO_PREVIEW_STORIES={"village_dog_guard_episode_02.json"}

def resolve_story(raw):
    p=Path(raw)
    if not p.is_absolute():
        candidate=(ROOT.parent/p).resolve()
        if not candidate.is_file():
            candidate=(STORIES/p).resolve()
    else:candidate=p.resolve()
    if not candidate.is_file() or candidate.suffix.lower() not in (".txt",".json"):
        raise ValueError("Story must be an existing UTF-8 text or JSON file")
    if STORIES not in candidate.parents:
        raise ValueError("Scripts must stay inside story_studio/stories")
    if candidate.stat().st_size>128000:
        raise ValueError("Story file too large")
    return candidate

def discover():
    stories=[]
    for p in sorted(STORIES.iterdir()):
        if p.is_file() and p.suffix.lower() in (".txt",".json"):
            stories.append(resolve_story(p))
    if not stories:raise ValueError("No scripts found")
    if len(stories)>MAX_STORIES:raise ValueError("Over queue limit")
    return stories

def run(paths,output,video=False):
    output=Path(output)
    output.mkdir(parents=True,exist_ok=True)
    seen=set()
    results=[]
    for name in paths:
        story=resolve_story(name)
        digest=hashlib.sha256(story.read_bytes()).hexdigest()
        if digest in seen:
            results.append({"file":story.name,"status":"duplicate-skipped","sha256":digest})
            continue
        seen.add(digest)
        folder=output/story.stem
        make_video=video or story.name in VIDEO_PREVIEW_STORIES
        result=render(story,folder,make_video=make_video)
        media=None
        if make_video:
            movie=folder/"story_to_cartoon_preview.mp4"
            info=json.loads(subprocess.check_output(["ffprobe","-v","error","-show_streams","-show_format","-of","json",str(movie)],text=True))
            stream=next(x for x in info["streams"] if x["codec_type"]=="video")
            if (int(stream["width"]),int(stream["height"]))!=(1280,720) or float(info["format"]["duration"])<=0:
                raise RuntimeError("Invalid preview video: "+story.name)
            # Decode the complete movie before putting it in the review package.
            subprocess.run(["ffmpeg","-v","error","-xerror","-i",str(movie),"-map","0:v:0","-f","null","-"],check=True,timeout=120)
            media={"file":movie.name,"width":1280,"height":720,"duration_sec":float(info["format"]["duration"]),"decoded":True}
        results.append({
            "file":story.name,"status":"preview-created","sha256":digest,
            "scenes":len(result["storyboard"]["scenes"]),
            "locations":[s["location"] for s in result["storyboard"]["scenes"]],
            "characters":sorted({c for s in result["storyboard"]["scenes"] for c in s["cast"]}),
            "publish_ready":result["audit"]["publish_ready"],
            "art_ready":result["audit"]["art_ready"],
            "artifact_dir":str(folder.relative_to(output)),
            "video":media
        })
    out={"engine":"story-studio-1","all_stories":len(paths),"processed":len(seen),
         "outputs":results,"social_publication":False}
    (output/"queue_results.json").write_text(
        json.dumps(out,ensure_ascii=False,indent=2),encoding="utf-8")
    return out

if __name__=="__main__":
    ap=argparse.ArgumentParser(description="Prepare all original story scripts automatically")
    ap.add_argument("--only",default="",help="optional path inside story_studio/stories")
    ap.add_argument("--output",default="story_studio/output/all_stories")
    ap.add_argument("--video",action="store_true",help="render short preview MP4 per story")
    args=ap.parse_args()
    paths=[resolve_story(args.only)] if args.only else discover()
    summary=run(paths,args.output,video=args.video)
    print("Stories prepared:",summary["processed"],"publish enabled: false")
