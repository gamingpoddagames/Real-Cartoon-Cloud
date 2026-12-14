"""Two-character Sinhala dialogue with speaking-time metadata.

Neural TTS voices: si-LK-SameeraNeural (male), si-LK-ThiliniNeural
(female). These are SYNTHETIC voices, not actual human recordings.
No key, paid account, video upload, or third-party image is required.

The Edge consumer speech network must be reachable at build time. The
workflow FAILS CLOSED if speech is unavailable, instead of quietly
publishing a silent 'Sinhala voice' preview.

The generated timeline follows actual spoken duration, so we do not
speed speech up to cram it into the original 10-second animatic.
"""
import argparse
import array
import asyncio
import json
import math
from pathlib import Path
import subprocess
import sys
import wave

ROOT=Path(__file__).resolve().parent
OUT=ROOT/"output"
SAMPLE_RATE=16000
HOP=640
VOICES={"මගියා":"si-LK-SameeraNeural","කාන්තාව":"si-LK-ThiliniNeural"}
MIN_SPEECH_SECONDS=.36
MAX_SPEECH_SECONDS=18.

def _as_pcm(mp3):
    p=subprocess.run(
        ["ffmpeg","-hide_banner","-loglevel","error","-y","-i",str(mp3),
         "-ac","1","-ar",str(SAMPLE_RATE),"-f","s16le","pipe:1"],
        capture_output=True,check=True)
    out=array.array("h")
    out.frombytes(p.stdout)
    if sys.byteorder!="little":out.byteswap()
    seconds=len(out)/SAMPLE_RATE
    if not MIN_SPEECH_SECONDS<=seconds<=MAX_SPEECH_SECONDS:
        raise RuntimeError(f"Bad/no Sinhala speech in {mp3.name}: {seconds:.2f} seconds")
    if max(abs(x) for x in out[::max(1,len(out)//4000)])<120:
        raise RuntimeError("TTS returned silent or near-silent Sinhala audio")
    return out

async def _synthesize_line(text,voice,dest):
    try:
        import edge_tts
    except ImportError as exc:
        raise RuntimeError("Install edge-tts; do not substitute silence") from exc
    last=None
    for attempt in range(3):
        try:
            audio=bytearray()
            boundaries=[]
            client=edge_tts.Communicate(text,voice=voice,rate="+2%",boundary="WordBoundary")
            async for chunk in client.stream():
                if chunk["type"]=="audio":
                    audio.extend(chunk["data"])
                elif chunk["type"]=="WordBoundary":
                    boundaries.append({
                        "text":str(chunk.get("text","")),
                        "offset_seconds":float(chunk.get("offset",0))/10_000_000,
                        "duration_seconds":float(chunk.get("duration",0))/10_000_000})
            if len(audio)<5000:
                raise RuntimeError(f"Too little audio from {voice}: {len(audio)} bytes")
            dest.write_bytes(audio)
            return boundaries
        except Exception as exc:
            last=exc
            if attempt<2:
                await asyncio.sleep(1.0+attempt)
    raise RuntimeError(f"Sinhala TTS unavailable for {voice}: {last}") from last

def pcm_envelope(samples):
    """40ms short-term RMS, normalized per phrase; mouth 0 when silent."""
    values=[]
    for i in range(0,len(samples),HOP):
        portion=samples[i:i+HOP]
        if not portion:continue
        rms=math.sqrt(sum(float(v)*v for v in portion)/len(portion))
        values.append(rms)
    if not values:
        raise RuntimeError("No samples for lip-sync")
    ordered=sorted(values)
    peak=max(800.,ordered[min(len(ordered)-1,int(.93*len(ordered)))])
    # Silence and stops should close the mouth.
    result=[round(max(0.,min(1.,(v/peak-.09)/.91)),3) for v in values]
    if max(result)<.18:
        raise RuntimeError("Cannot derive lip-sync envelope from quiet TTS")
    return result

def _new_timeline(story,pcm_entries,gap=.33):
    """Generate monotonic real-time spans preserving original dialogue order."""
    segments=[]
    cursor=4.6
    for entry,pcm in pcm_entries:
        orig=entry["source"]
        start=max(cursor,4.6)
        duration=len(pcm)/SAMPLE_RATE
        end=start+duration
        if segments and start<segments[-1]["actual_end"]+.10:
            raise RuntimeError("Overlapping voices")
        segments.append({
          "speaker":orig["speaker"],
          "text":orig["text"],
          "voice":entry["voice"],
          "canonical_start":float(orig["start"]),
          "canonical_end":float(orig["end"]),
          "actual_start":round(start,5),
          "actual_end":round(end,5),
          "duration_seconds":round(duration,5),
          "lip_levels":pcm_envelope(pcm),
          "boundaries":entry.get("boundaries",[])})
        cursor=end+gap
    duration=round(max(10.,cursor+.38),5)
    return segments,duration

def _write_soundtrack(entries,segments,duration,path):
    n=round(duration*SAMPLE_RATE)
    samples=array.array("h",[0])*n
    for (_,pcm),segment in zip(entries,segments):
        left=round(segment["actual_start"]*SAMPLE_RATE)
        # Fade 25ms to avoid waveform clicks at phrase boundaries.
        fade=int(.025*SAMPLE_RATE)
        for i,value in enumerate(pcm):
            if left+i>=n:raise RuntimeError("Voice exceeds soundtrack duration")
            factor=min(1.,i/max(1,fade),(len(pcm)-1-i)/max(1,fade))
            value=int(value*factor)
            # Normal speech never clips; preserve actual synthesized dynamics.
            samples[left+i]=max(-32767,min(32767,samples[left+i]+value))
    if sys.byteorder!="little":samples.byteswap()
    with wave.open(str(path),"wb") as audio:
        audio.setnchannels(1)
        audio.setsampwidth(2)
        audio.setframerate(SAMPLE_RATE)
        audio.writeframes(samples.tobytes())
    return path

def assemble(story,items,output_dir=OUT):
    """Offline-testable assembly: items contain {'source','voice','pcm'}."""
    output_dir=Path(output_dir)
    output_dir.mkdir(parents=True,exist_ok=True)
    pcms=[({"source":p["source"],"voice":p["voice"],
            "boundaries":p.get("boundaries",[])},p["pcm"]) for p in items]
    segments,duration=_new_timeline(story,pcms)
    soundtrack=output_dir/"sinhala_dialogue.wav"
    _write_soundtrack(pcms,segments,duration,soundtrack)
    manifest={
       "schema_version":1,
       "method":"synthetic_neural_si_lk_two_voices",
       "is_human_recording":False,
       "provider":"Microsoft Edge read-aloud via edge-tts (requires network)",
       "sample_rate":SAMPLE_RATE,
       "hop_samples":HOP,
       "duration_seconds":duration,
       "canonical_duration_seconds":float(story["duration_seconds"]),
       "soundtrack_file":soundtrack.name,
       "segments":segments}
    mf=output_dir/"voice_manifest.json"
    mf.write_text(json.dumps(manifest,ensure_ascii=False,indent=2),encoding="utf-8")
    return manifest

async def generate(story_path=ROOT/"story.json",output_dir=OUT):
    story=json.loads(Path(story_path).read_text(encoding="utf-8"))
    voices=[line for line in story["dialogue"]]
    if not voices or len(voices)>80:
        raise ValueError("Missing or unreasonable story dialogue")
    output_dir=Path(output_dir)
    output_dir.mkdir(parents=True,exist_ok=True)
    items=[]
    for i,line in enumerate(voices):
        voice=VOICES.get(line["speaker"])
        if not voice:
            raise ValueError("No approved Sinhala speaker assignment: "+line["speaker"])
        mp3=output_dir/f"sinhala_line_{i+1:02d}.mp3"
        boundary=await _synthesize_line(line["text"],voice,mp3)
        pcm=_as_pcm(mp3)
        items.append({"source":line,"voice":voice,"boundaries":boundary,"pcm":pcm})
        print(f"Sinhala line {i+1}: {line['speaker']}, {len(pcm)/SAMPLE_RATE:.2f}s",flush=True)
    manifest=assemble(story,items,output_dir)
    print(f"Audio ready: {manifest['duration_seconds']:.2f}s, {len(items)} lines / 2 Sinhala neural voices")
    return manifest

if __name__=="__main__":
    parser=argparse.ArgumentParser()
    parser.add_argument("--story",default=str(ROOT/"story.json"))
    parser.add_argument("--output-dir",default=str(OUT))
    args=parser.parse_args()
    asyncio.run(generate(args.story,args.output_dir))
