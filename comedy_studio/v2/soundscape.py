"""Original, royalty-free synthesized environment sound for Comedy V2.

Foley ambience only (no dialogue or music). Uses Python standard library;
does not imitate human voices or claim to be a field recording.
"""
import math
from pathlib import Path
import random
import struct
import wave

RATE = 16000

def clamp(v,lo=0.,hi=1.):
    return max(lo,min(hi,v))

def write_ambience(path,seconds=10):
    path=Path(path)
    path.parent.mkdir(parents=True,exist_ok=True)
    if not 0<seconds<=300:
        raise ValueError("seconds out of range")
    rng=random.Random(242)
    n=int(RATE*seconds)
    wind=0
    engine=0
    waveform=bytearray()
    for i in range(n):
        t=i/RATE
        noise=(rng.random()*2-1)
        wind=.997*wind+.003*noise
        engine=.97*engine+.03*noise
        fade=min(1,t/.25, (seconds-t)/.4) if seconds>.5 else 1
        outside=clamp((4.7-t)/.55)
        interior=1-outside
        bus_approach=clamp((t-.45)/1.8) * (1-clamp((t-3.2)/.9))
        # Soft wind/tires and low engine harmonics.
        rumble=(math.sin(2*math.pi*59*t)+.39*math.sin(2*math.pi*117*t))*(.045+.064*bus_approach+.034*interior)
        road=(wind*.14 + engine*.04 + noise*.006)*(.7+.4*bus_approach)
        horn_phase=t-2.45
        horn=0
        if 0<=horn_phase<.32:
            env=math.sin(math.pi*horn_phase/.32)**.7
            horn=env*(.033*math.sin(2*math.pi*385*t)+.016*math.sin(2*math.pi*487*t))
        # Small bird chirps in the exterior only, spaced to avoid busy cartoon sound.
        chirps=0
        for start in (.92,1.25,3.66):
            dt=t-start
            if 0<=dt<.13:
                env=math.sin(math.pi*dt/.13)**1.5
                chirps+=outside*.023*env*math.sin(2*math.pi*(2350*dt+1350*dt*dt))
        # Subtle rattle inside moving bus and footsteps by boarding time.
        rattle=interior*.011*math.sin(2*math.pi*6.4*t)*(engine+noise*.1)
        step=0
        for start in (4.49,4.78):
            d=t-start
            if 0<=d<.09:
                step+=.022*math.sin(math.pi*d/.09)*(noise*.22 + math.sin(2*math.pi*68*d)*.78)
        sample=fade*(rumble+road+horn+chirps+rattle+step)
        sample=max(-.91,min(.91,sample))
        waveform += struct.pack("<h",int(sample*32767))
    with wave.open(str(path),"wb") as wav:
        wav.setnchannels(1)
        wav.setsampwidth(2)
        wav.setframerate(RATE)
        wav.writeframes(waveform)
    return path


if __name__=="__main__":
    print(write_ambience(Path(__file__).resolve().parent/"output"/"environment.wav"))
