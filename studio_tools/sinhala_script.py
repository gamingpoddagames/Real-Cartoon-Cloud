"""Conservative Sinhala screenplay parser for the original asset library."""
import re
from script_to_scene import compile_script
ASSETS={'අන්දරේ':'andare','රජතුමා':'king','රජු':'king','ගැමියා':'villager','බිරිඳ':'wife','හාවා':'hare','මුවා':'deer','ගිරවා':'parrot','අලියා':'elephant'}
PLACES=[('මාලිග','court'),('රජ සභ','court'),('ළිඳ','well'),('ගෙදර ඇතුළ','hut_inside'),('ගෙදර','mud_house'),('පාර','road_side')]
FOREST=[('ගල්','ridge'),('ගුහ','burrow'),('ගස් අතර','grove'),('කැල','clearing'),('වනාන්තර','clearing')]
def analyze(text,kind,ident,title):
    blocks=re.split(r'(?m)^\s*(?:දර්ශනය|Scene)\s*\d+\s*[:.\-]?\s*',text,flags=re.I)
    blocks=[b.strip() for b in blocks if b.strip()]
    if len(blocks)<2: raise ValueError('Mark at least two scenes with දර්ශනය 1, දර්ශනය 2')
    registry={}; scenes=[]
    for block in blocks:
        lines=block.splitlines(); heading=lines.pop(0)
        env=next((v for k,v in (PLACES if kind=='andare' else FOREST) if k in heading),None)
        if env is None: raise ValueError('Unknown scene location: '+heading)
        rows=[]; cast=[]; moves=[]
        for raw in lines:
            raw=raw.strip()
            if not raw:continue
            speaker,sep,dialogue=raw.partition(':')
            if not sep: speaker='narrator'; dialogue=raw
            speaker=speaker.strip()
            if speaker in ('කථකයා','කතාකරු','විස්තරය','narrator'):speaker='narrator'
            if speaker!='narrator':
                if speaker not in ASSETS:raise ValueError('Unknown speaker: '+speaker)
                registry[speaker]=ASSETS[speaker]
                if speaker not in cast:cast.append(speaker)
            if speaker=='narrator':
                for name,asset in ASSETS.items():
                    if name in dialogue and asset in ({'andare','king','villager','wife'} if kind=='andare' else {'hare','deer','parrot','elephant'}):
                        registry[name]=asset
                        if name not in cast:cast.append(name)
                moving=[n for n in cast if n in dialogue]
                if len(moving)==1 and any(w in dialogue for w in ('ඇවිද','දිව','පැන')):
                    n=moving[0]; action='hop' if 'පැන' in dialogue else 'run' if 'දිව' in dialogue else 'walk'
                    if registry[n]=='parrot' or (kind=='andare' and action!='walk'):raise ValueError('Unsupported motion: '+dialogue)
                    moves.append(dict(character=n,line=len(rows),action=action,**{'from':120,'to':650}))
            rows.append(dict(speaker=speaker,text=dialogue.strip()))
        scenes.append(dict(env=env,cast=cast,lines=rows,moves=moves))
    return compile_script(dict(kind=kind,id=ident,title=title,characters=registry,scenes=scenes))
