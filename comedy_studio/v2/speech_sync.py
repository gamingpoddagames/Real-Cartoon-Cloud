"""Map produced Sinhala voice time to editable 2D animation pose time.

A 2-second spoken phrase must be shown for two seconds, not crammed into the
old ~1-second storyboard slot. This mapper preserves the original scene
motions/acting/camera cuts while stretching their timeline to ACTUAL audio.
Lip movements use measured speech loudness every 40ms, not random sine waves.

No network, model, or TTS process is needed at render time.
"""
import json
from pathlib import Path

_MANIFEST=None
_ACTUAL_TIME=0.
_MAP=()

def _clamp(x,low,high):
    return max(low,min(high,x))

def install(manifest):
    global _MANIFEST,_MAP
    if isinstance(manifest,(str,Path)):
        manifest=json.loads(Path(manifest).read_text(encoding="utf-8"))
    if manifest.get("schema_version")!=1 or not manifest.get("segments"):
        raise ValueError("Invalid spoken-dialogue manifest")
    if manifest.get("method")!="synthetic_neural_si_lk_two_voices":
        raise ValueError("Unsupported speech mode; never treat unknown audio as verified")
    points=[(0.,0.),(4.4,4.4)]
    prev=0.
    for item in manifest["segments"]:
        aa=float(item["actual_start"]);ab=float(item["actual_end"])
        ca=float(item["canonical_start"]);cb=float(item["canonical_end"])
        if aa<prev or ab<=aa or cb<=ca:
            raise ValueError("Voice timeline not monotonic")
        points.extend(((aa,ca),(ab,cb)))
        prev=ab
    points.append((float(manifest["duration_seconds"]),
                   float(manifest["canonical_duration_seconds"])))
    if any(x2<=x1 or y2<=y1 for (x1,y1),(x2,y2) in zip(points,points[1:])):
        raise ValueError("Non-monotonic voice-to-story time map")
    _MAP=tuple(points)
    _MANIFEST=manifest
    return manifest

def clear():
    global _MANIFEST,_MAP,_ACTUAL_TIME
    _MANIFEST=None
    _MAP=()
    _ACTUAL_TIME=0.

def has_voice():
    return _MANIFEST is not None

def set_frame(actual_seconds):
    global _ACTUAL_TIME
    _ACTUAL_TIME=float(actual_seconds)

def visual_time(actual_seconds):
    """Real playback seconds -> canonical 0–10-sec storyboard timing."""
    t=float(actual_seconds)
    if not _MAP:
        return t
    if t<=0:return 0.
    for (ax,ay),(bx,by) in zip(_MAP,_MAP[1:]):
        if t<=bx:
            f=_clamp((t-ax)/(bx-ax),0.,1.)
            f=f*f*(3-2*f)
            return ay+(by-ay)*f
    return _MAP[-1][1]

def actual_time(canonical_seconds):
    """Inverse: original storyboard pose time -> actual voiced video time."""
    t=float(canonical_seconds)
    if not _MAP:
        return t
    if t<=0:return 0.
    for (ax,ay),(bx,by) in zip(_MAP,_MAP[1:]):
        if t<=by:
            f=_clamp((t-ay)/(by-ay),0.,1.)
            # Binary inverse of smoothstep.
            low,high=0.,1.
            for _ in range(24):
                m=(low+high)*.5
                if m*m*(3-2*m)<f:low=m
                else:high=m
            return ax+(bx-ax)*(low+high)*.5
    return _MAP[-1][0]


def voice_level(kind):
    """Get measured amplitude for current speaker; None before install."""
    if _MANIFEST is None:return None
    speaker="කාන්තාව" if kind=="woman" else "මගියා" if kind=="man" else ""
    for item in _MANIFEST["segments"]:
        if item["speaker"]!=speaker:
            continue
        st=float(item["actual_start"])
        ed=float(item["actual_end"])
        if st<=_ACTUAL_TIME<ed:
            values=item["lip_levels"]
            if not values:return 0.
            pos=(_ACTUAL_TIME-st)*_MANIFEST["sample_rate"]/_MANIFEST["hop_samples"]
            lo=min(len(values)-1,max(0,int(pos)))
            hi=min(len(values)-1,lo+1)
            frac=_clamp(pos-lo,0.,1.)
            return max(0.,min(1.,values[lo]*(1-frac)+values[hi]*frac))
    return 0.
