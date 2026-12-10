"""Post-render inspection of the actual encoded master, not just renderer metadata."""
import json,sys,subprocess,pathlib,math,hashlib
import numpy as np
from PIL import Image,ImageDraw

def run(args):
    return subprocess.check_output(args,stderr=subprocess.PIPE)
def inspect(root):
    root=pathlib.Path(root)
    v=json.loads((root/'verification.json').read_text())
    video=root/v['video']; assert video.is_file()
    out=root/'post_render_review';out.mkdir(exist_ok=True)
    probe=json.loads(run(['ffprobe','-v','error','-show_streams','-show_format','-of','json',str(video)]))
    streams=probe['streams'];vs=next(s for s in streams if s['codec_type']=='video');au=next(s for s in streams if s['codec_type']=='audio')
    duration=float(probe['format']['duration'])
    assert vs['width']>=1280 and vs['height']>=720
    assert abs(duration-float(v['duration']))<1.0
    assert abs(float(vs.get('duration',duration))-float(au.get('duration',duration)))<.8
    subprocess.run(['ffmpeg','-v','error','-xerror','-i',str(video),'-map','0:v','-map','0:a','-f','null','-'],check=True,timeout=1800)
    pcm=np.frombuffer(run(['ffmpeg','-v','error','-i',str(video),'-vn','-ac','1','-ar','16000','-f','s16le','-']),dtype='<i2').astype(np.float32)/32768
    rms=float(np.sqrt(np.mean(pcm**2)));clipping=float(np.mean(np.abs(pcm)>.995))
    assert rms>.002 and clipping<.02, 'Silent or clipped master'
    cues_path=root/'cues.json'
    if not cues_path.exists():cues_path=root/'quality_evidence'/'cues.json'
    cues=json.loads(cues_path.read_text())
    spoken=[q for q in cues if q.get('kind')!='laugh']
    assert spoken and all(q['backend']=='voice-studio-v4-piper' for q in spoken)
    offset=max(0,float(v['duration'])-float(v['story_duration']))
    times={round(min(duration-.1,max(0,offset+float(q['start'])+(float(q['end'])-float(q['start']))*.5)),2) for q in spoken}
    times.update(round(float(t),2) for t in np.arange(offset+.3,duration-.1,3.0))
    times=sorted(times)
    # Decode sequentially once; produce contact sheets at three-second intervals and every speech midpoint.
    thumbs=out/'frames';thumbs.mkdir(exist_ok=True)
    for i,t in enumerate(times):
        target=thumbs/f'{i:04d}.jpg'
        subprocess.run(['ffmpeg','-v','error','-y','-ss',str(t),'-i',str(video),'-frames:v','1','-vf','scale=320:180',str(target)],check=True,timeout=60)
        assert target.is_file()
    dark=[];flat=[]
    for i,t in enumerate(times):
        im=np.asarray(Image.open(thumbs/f'{i:04d}.jpg').convert('RGB'))
        if im.mean()<8:dark.append(t)
        if im.std()<2:flat.append(t)
    for start in range(0,len(times),24):
        chunk=times[start:start+24];sheet=Image.new('RGB',(1280,204*math.ceil(len(chunk)/4)), '#242424');d=ImageDraw.Draw(sheet)
        for k,t in enumerate(chunk):
            x=k%4*320;y=k//4*204
            sheet.paste(Image.open(thumbs/f'{start+k:04d}.jpg'),(x,y));d.text((x+8,y+182),f'{t:.2f}s',fill='white')
        sheet.save(out/f'contact_{start//24:02d}.jpg',quality=91)
    report={'technical_status':'passed' if not dark and not flat else 'failed','visual_status':'review_required','video_sha256':hashlib.file_digest(video.open('rb'),'sha256').hexdigest() if hasattr(hashlib,'file_digest') else hashlib.sha256(video.read_bytes()).hexdigest(),'duration':duration,'sampled_frames':len(times),'speech_cues':len(spoken),'audio_rms':rms,'clipping_fraction':clipping,'dark_frames':dark,'flat_frames':flat,'review_checklist':['Species anatomy and all limbs','Foot contact and direction','Object grip and action continuity','Background depth and scene continuity','Speech ownership and mouth sync','Natural Sinhala pronunciation and story coherence','No overlays covering action']}
    (out/'report.json').write_text(json.dumps(report,indent=2))
    assert report['technical_status']=='passed', 'Black or flat sampled frame'
    print(json.dumps(report))
if __name__=='__main__':inspect(sys.argv[1])
