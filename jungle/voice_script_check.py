"""Validate exact script -> per-line TTS text -> cue mapping before video render.
No claim of ASR or human listening verification."""
import json,pathlib,unicodedata,hashlib,re
def canonical(t):return unicodedata.normalize('NFC',t).strip()
def check_dialogue(text):
    # Match whole Sinhala words, including combining marks, rather than ASCII word boundaries.
    assert not re.search(r'(?<![\u0D80-\u0DFF])(?:බං|බන්|හොඳේ|හොදේ|හොඳෙ|හොදෙ)(?![\u0D80-\u0DFF])',canonical(text)), 'Forbidden casual filler: '+text
def check(root,story,cues):
    from voice_studio_v4 import normalize_text,ROLES
    root=pathlib.Path(root)
    expected=[(str(scene),role,key,canonical(si)) for scene,rows in story for role,key,si in rows]
    spoken=[q for q in cues if q.get('kind')!='laugh']
    assert len(expected)==len(spoken),'Missing or extra speech'
    checks=[];previous_end=0
    for i,(row,q) in enumerate(zip(expected,spoken)):
        scene,role,key,si=row
        check_dialogue(si)
        assert (str(q['scene']),q['speaker'],q['text'],canonical(q['si']))==row, f'Script/cue mismatch line {i}'
        assert canonical(q['spoken'])==si and not re.search('[A-Za-z]',si),f'Wrong spoken language/text line {i}'
        assert q['start']>=previous_end-.001 and q['end']>q['start']
        previous_end=q['end']
        stem=root/f'si_line_{i:03}'
        voice=json.loads(stem.with_suffix('.json').read_text())
        assert voice['character']==role and voice['model']==ROLES[role][0],f'Wrong character voice line {i}'
        assert canonical(voice['text'])==canonical(normalize_text(si)),f'Wrong TTS input line {i}'
        assert abs(voice['duration']-(q['end']-q['start']))<.15,f'Audio timing mismatch line {i}'
        assert q['mouth'] and abs(len(q['mouth'])/30-(q['end']-q['start']))<.08
        checks.append({'scene':scene,'speaker':role,'subtitle':si,'tts_input':voice['text'],'voice':voice['model'],'style':voice['style'],'speed':voice['speed'],'start':q['start'],'end':q['end'],'audio_sha256':hashlib.sha256(stem.with_suffix('.wav').read_bytes()).hexdigest()})
    (root/'voice_script_review.json').write_text(json.dumps({'status':'passed','audible_word_accuracy':'not_verified','lines':checks},ensure_ascii=False,indent=2))
    print('Exact script, voice input, speaker and timeline verified:',len(checks),'lines')
