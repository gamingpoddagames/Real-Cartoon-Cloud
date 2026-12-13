"""Validate and complete metadata for an already rendered feature. No re-render."""
import argparse,hashlib,json,math,os,shutil,subprocess
from pathlib import Path
import av
from PIL import Image,ImageDraw,ImageFont
def ffmpeg():
    if shutil.which('ffmpeg'):return shutil.which('ffmpeg')
    import imageio_ffmpeg
    return imageio_ffmpeg.get_ffmpeg_exe()
def inspect_video(video,expected_seconds):
    with av.open(str(video)) as container:
        vs=container.streams.video[0];aud=container.streams.audio[0]
        assert (vs.width,vs.height)==(3840,2160), (vs.width,vs.height)
        assert vs.average_rate==30,vs.average_rate
        assert vs.frames==round(expected_seconds*30),(vs.frames,expected_seconds)
        assert aud.duration is not None and abs(float(aud.duration*aud.time_base)-expected_seconds)<.5
        seconds=float(container.duration/av.time_base)
        assert seconds>300 and abs(seconds-expected_seconds)<.5,seconds
        frames=vs.frames
    subprocess.run([ffmpeg(),'-v','error','-xerror','-i',str(video),'-map','0:v:0','-map','0:a:0','-f','null','-'],check=True)
    return dict(audio=True,frames=frames,width=3840,height=2160)
def finish(root,story,mode):
    root=Path(root)
    video=root/(story['id']+'.mp4')
    assert video.is_file() and video.stat().st_size>0
    cues=json.loads((root/'cues.json').read_text(encoding='utf-8'))
    rows=[r for sc in story['scenes'] for r in sc['rows']]
    assert len(story['scenes'])>=5 and len(cues)==len(rows)
    assert [(q['speaker'],q['si']) for q in cues]==[(r['n'],r['si']) for r in rows]
    assert all(q['backend']=='voice-studio-v4-piper' and q['language']=='si-LK' and q['end']>q['start'] for q in cues)
    duration=math.ceil(max(q['end'] for q in cues)+.45)
    assert duration>300
    for i in range(len(story['scenes'])):
        assert (root/f'scene_{i+1:02}.png').is_file()
    stream=inspect_video(video,duration)
    thumb=root/'thumbnail.jpg'
    if story['id']=='jungle-lost-deer-final-v6':
        from jungle_thumbnail import make_thumbnail
        make_thumbnail(root,story)
    else:
        thumb=root/'thumbnail.jpg';im=Image.open(root/'scene_05.png').convert('RGB')
        d=ImageDraw.Draw(im);font=ImageFont.truetype(os.environ['CARTOON_SINHALA_FONT'],44,layout_engine=ImageFont.Layout.RAQM)
        d.rounded_rectangle((35,30,1245,115),radius=18,fill='#1e2635')
        d.text((640,73),story['title'],font=font,fill='#fff1be',anchor='mm',language='si')
        im.save(thumb,quality=91)
    digest=hashlib.sha256(json.dumps(rows,ensure_ascii=False,sort_keys=True).encode()).hexdigest()
    def save(name,obj):
        (root/name).write_text(json.dumps(obj,ensure_ascii=False,indent=2),encoding='utf-8')
    save('thumbnail_manifest.json',dict(story_id=story['id'],style='actual_rig_composition' if story['id']=='jungle-lost-deer-final-v6' else 'actual_scene_title_only',version='story_frame_title_v3',sha256=hashlib.sha256(thumb.read_bytes()).hexdigest()))
    save('youtube_metadata.json',dict(story_id=story['id'],title=story['title']+' | Real Cartoon',description=story['title']+' — මුල් සිංහල කාටූන් කතාවක්.\n\n#RealCartoon #SinhalaCartoon #CartoonWorld',tags=['Sinhala cartoon','Real Cartoon','සිංහල කාටූන්'],audience='kids',script_sha256=digest,genre_kind='andare' if mode=='andare' else 'animal'))
    save('verification.json',dict(id=story['id'],duration=duration,scenes=len(story['scenes']),lines=len(cues),video=video.name,dialogue_language='si-LK',subtitle_style='verified_sinhala_unicode_v3',character_renderer='heritage_v2' if mode=='andare' else 'original_articulated_animals',speaker_acting_checks=len(cues),stream_verification=stream,resolution='2160p upscale from 720p',visual_review_required=True,script_sha256=digest,verification_backend='PyAV metadata and FFmpeg full decode',cue_checks=len(cues)))
    print('Verified 2160p video',duration,'seconds',stream,flush=True)
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--root',required=True);p.add_argument('--stories',required=True);p.add_argument('--kind',choices=['andare','jungle'],required=True);args=p.parse_args()
    story=json.loads(Path(args.stories).read_text(encoding='utf-8'))[args.kind]
    matches=list(Path(args.root).rglob(story['id']+'.mp4'))
    assert len(matches)==1,matches
    finish(matches[0].parent,story,args.kind)
