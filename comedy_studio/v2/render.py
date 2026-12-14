"""Free, standalone GitHub-hosted 2D comedy preview video renderer.

Usage:
    python comedy_studio/v2/render.py --seconds 10 --fps 15
    python comedy_studio/v2/render.py --seconds 10 --fps 24 --width 1920 --height 1080
    python comedy_studio/v2/render.py --seconds 10 --fps 24 --upscale-4k

Optional authentic recorded narration:
    python comedy_studio/v2/render.py --audio path/to/sinhala_recording.wav

No publishing, no paid API, no AI images. Original ambient foley is added automatically; Sinhala speech requires a real recording. Upscaling is labelled accurately.
"""
import argparse
import json
from pathlib import Path
import shutil
import subprocess
import sys
import time

from scene import draw_frame, read_story
from soundscape import write_ambience
import speech_sync

ROOT=Path(__file__).resolve().parent
OUTPUT=ROOT/"output"


def build_video(args):
    if not shutil.which("ffmpeg"):
        raise RuntimeError("ffmpeg executable not on PATH")
    width=1920 if args.upscale_4k else args.width
    height=1080 if args.upscale_4k else args.height
    if width<320 or height<180 or abs(width/height-16/9)>.02:
        raise ValueError("Output must be 16:9 and at least 320x180")
    if args.fps<1 or args.fps>60 or args.seconds<=0 or args.seconds>300:
        raise ValueError("Invalid FPS or duration")
    OUTPUT.mkdir(parents=True,exist_ok=True)
    voice_audio=None
    duration=float(args.seconds)
    if args.voice_manifest:
        if args.audio:
            raise ValueError("Select one dialogue source: --audio OR --voice-manifest")
        path=Path(args.voice_manifest)
        manifest=speech_sync.install(path)
        voice_audio=path.parent/manifest["soundtrack_file"]
        if not voice_audio.is_file() or voice_audio.stat().st_size<10000:
            raise RuntimeError("Verified Sinhala dialogue WAV is missing or empty")
        if len(manifest["segments"])!=len(story_dialogue := read_story()["dialogue"]):
            raise RuntimeError("Sinhala voice count does not match the story")
        duration=float(manifest["duration_seconds"])
    else:
        speech_sync.clear()
    output=Path(args.output) if args.output else OUTPUT/"comedy_v2_preview.mp4"
    output.parent.mkdir(parents=True,exist_ok=True)
    story=read_story()
    cmd=[
        "ffmpeg","-hide_banner","-loglevel","error","-y",
        "-f","rawvideo","-pixel_format","rgb24","-video_size",f"{width}x{height}",
        "-framerate",str(args.fps),"-i","pipe:0",
    ]
    # Automatically add ORIGINAL synthetic environment sounds: traffic/engine/birds,
    # no copyrighted music, no fake Sinhala conversation, no network dependency.
    ambience=write_ambience(OUTPUT/"environment.wav",duration)
    if args.audio or voice_audio:
        audio=voice_audio if voice_audio else Path(args.audio)
        if not audio.is_file(): raise FileNotFoundError(audio)
        cmd+=["-i",str(audio),"-i",str(ambience),
              "-filter_complex",
              "[1:a]volume=1.08[voice];[2:a]volume=0.18[amb];[voice][amb]amix=inputs=2:duration=longest:dropout_transition=0:normalize=0[mix]",
              "-map","0:v:0","-map","[mix]","-shortest",
              "-c:a","aac","-b:a","160k"]
    else:
        cmd+=["-i",str(ambience),"-map","0:v:0","-map","1:a:0","-shortest",
              "-c:a","aac","-b:a","128k"]
    if args.upscale_4k:
        # Source is vector-drawn at 1080p; 4K export is explicitly upscaled.
        cmd+=["-vf","scale=3840:2160:flags=lanczos"]
    cmd+=["-c:v","libx264","-preset",args.preset,"-crf","22",
          "-pix_fmt","yuv420p","-movflags","+faststart",str(output)]
    proc=subprocess.Popen(cmd,stdin=subprocess.PIPE)
    count=round(duration*args.fps)
    start=time.time()
    try:
        for i in range(count):
            now=i/args.fps
            speech_sync.set_frame(now)
            pose_t=speech_sync.visual_time(now)
            image=draw_frame(pose_t,width,height,story)
            proc.stdin.write(image.tobytes())
            if i in (0,count//2,count-1):
                print(f"rendered {i+1}/{count} frames",flush=True)
        proc.stdin.close()
        ret=proc.wait()
        if ret: raise RuntimeError(f"ffmpeg exited {ret}")
    except (Exception,KeyboardInterrupt):
        if proc.stdin and not proc.stdin.closed: proc.stdin.close()
        proc.terminate()
        proc.wait()
        raise
    if not output.is_file() or output.stat().st_size<10_000:
        raise RuntimeError(f"Missing/undersized output: {output}")
    print(f"Preview ready: {output} ({output.stat().st_size:,} bytes, {time.time()-start:.1f}s render)")
    return output


def parse_args():
    p=argparse.ArgumentParser()
    p.add_argument("--width",type=int,default=1280)
    p.add_argument("--height",type=int,default=720)
    p.add_argument("--fps",type=int,default=15)
    p.add_argument("--seconds",type=float,default=10)
    p.add_argument("--upscale-4k",action="store_true",help="Export 3840x2160 upscaled from 1080p vector raster")
    p.add_argument("--preset",choices=("ultrafast","veryfast","fast","medium"),default="veryfast")
    p.add_argument("--audio",default="",help="Optional approved human-recorded Sinhala voice WAV")
    p.add_argument("--voice-manifest",default="",help="Verified two-speaker Sinhala neural soundtrack metadata (never silently skip voice)")
    p.add_argument("--output",default="")
    return p.parse_args()


if __name__=="__main__":
    try:build_video(parse_args())
    except Exception as exc:
        print(f"Render failed: {type(exc).__name__}: {exc}",file=sys.stderr)
        raise
