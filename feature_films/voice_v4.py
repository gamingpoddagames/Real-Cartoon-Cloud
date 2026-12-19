import subprocess as sp
from pathlib import Path
import numpy as np
import wave
import math

def synthesize(lines, models='../models'):
    """Return per-frame mouth envelope and scene length, preserving all speech."""
    clips=[]
    for i,(role,text) in enumerate(lines):
        raw=f'voice-{i}.raw.wav'
        dest=f'voice-{i}.wav'
        sp.run(['piper','-m',str(Path(models)/'si_LK-ashoka-medium.onnx'),'-f',raw],input=text+'\n',text=True,check=True)
        with wave.open(raw) as w: rate=w.getframerate()
        pitch=-2 if role=='farmer' else 4.5
        factor=2**(pitch/12)
        speed=1 if role=='farmer' else 1.05
        sp.run(['ffmpeg','-v','error','-y','-i',raw,'-af',f'asetrate={round(rate*factor)},aresample=24000,atempo={speed/factor:.6f}','-ac','1','-ar','24000',dest],check=True)
        with wave.open(dest) as w: pcm=np.frombuffer(w.readframes(w.getnframes()),dtype='<i2')
        if len(pcm)<7200 or np.max(np.abs(pcm.astype(float)))<120: raise RuntimeError('Missing Sinhala speech')
        clips.append(pcm)
    frames=max(72,math.ceil(max(map(len,clips))/1000)+12)
    audio=np.zeros(len(clips)*frames*1000,dtype='<i2')
    for i,pcm in enumerate(clips): audio[i*frames*1000:i*frames*1000+len(pcm)]=pcm
    with wave.open('kite.wav','wb') as w:
        w.setnchannels(1);w.setsampwidth(2);w.setframerate(24000);w.writeframes(audio.tobytes())
    vol=np.sqrt(np.mean((audio.astype(float).reshape(-1,1000)/32768)**2,axis=1))
    return vol,frames
