"""Compile a structured Sinhala script into the pinned original series format.
No new artwork or voice synthesis. Reject unsupported assets rather than substitute.
"""
import json, re, sys
from pathlib import Path

ENV = {'andare': {'road_side','court','hut_inside','mud_house','well'},
       'jungle': {'clearing','ridge','burrow','grove'}}
HUMANS = {'andare','villager','king','wife'}
ANIMALS = {'hare','deer','parrot','elephant'}
ROLES = ['son','mother','wife']
SCALE = {'hare':1.65,'deer':1.5,'parrot':1.35,'elephant':1.0}

def compile_script(src):
    kind=src['kind']
    assert kind in ENV, 'Unknown engine kind'
    ident=src['id']
    assert re.fullmatch(r'[a-z0-9-]+',ident), 'Invalid story id'
    registry=src['characters']
    assert registry and len(set(registry.values()))==len(registry) if kind=='andare' else 0<len(registry)<=3
    if kind=='andare':
        assert set(registry.values())<=HUMANS, 'Unsupported human asset'
        roles=dict(registry)
    else:
        assert set(registry.values())<=ANIMALS, 'Unsupported animal asset'
        roles=dict(zip(registry,ROLES))
    out=dict(id=ident,title=src['title'],english_title=src.get('english_title',ident.upper()),category='andare' if kind=='andare' else 'animal',genre='andare folklore' if kind=='andare' else 'animal adventure',story_type='custom_script',series_approved=False,thumbnail_scene=1,scenes=[])
    for i,scene in enumerate(src['scenes']):
        env=scene['env']; assert env in ENV[kind], f'Unsupported environment: {env}'
        names=scene['cast']; assert names and len(names)==len(set(names)) and set(names)<=set(registry)
        pos={n:round(260+760*j/max(1,len(names)-1)) for j,n in enumerate(names)}
        rows=[]
        for j,line in enumerate(scene['lines']):
            speaker=line['speaker']; assert speaker=='narrator' or speaker in names
            act=line.get('act','talk'); assert act in ({'talk','point'} if kind=='andare' else {'talk'})
            assert isinstance(line['text'],str) and line['text'].strip()
            rows.append(dict(n=roles.get(speaker,speaker),si=line['text'],en=f'{ident}-{i}-{j}',act=act,laugh=[]))
        assert rows
        sc=dict(env=env,rows=rows)
        if kind=='andare':
            sc.update(cast=[roles[n] for n in names],positions=[pos[n] for n in names],motion={},ambient_extras=False)
        else:
            sc.update(actors=[[roles[n],registry[n],pos[n],270 if registry[n]=='parrot' else 625,SCALE[registry[n]]] for n in names],starts={},motion=[],perches=[[pos[n],270] for n in names if registry[n]=='parrot'])
        for m in scene.get('moves',[]):
            n=m['character']; assert n in names
            j=m['line']; assert isinstance(j,int) and 0<=j<len(rows)
            x=m['to']; assert isinstance(x,(int,float)) and 0<=x<=1280
            start=m.get('from',pos[n]); assert isinstance(start,(int,float)) and -200<=start<=1480
            role=roles[n]; action=m.get('action','walk')
            if kind=='andare':
                assert action=='walk', 'Unsupported human motion'
                entry=sc['motion'].setdefault(role,[[start,625],[]])
                entry[1].append([j,[x,625]])
            else:
                assert registry[n]!='parrot', 'Bird movement requires explicit flight support'
                assert action in {'walk','run','hop'}
                sc['starts'].setdefault(role,[start,625])
                sc['motion'].append([j,role,x,625,action])
        out['scenes'].append(sc)
    assert len(out['scenes'])>=2 and len(out['scenes'][0]['rows'])>=2, 'Preview requires two scenes and two opening lines'
    return out

if __name__=='__main__':
    src=json.loads(Path(sys.argv[1]).read_text(encoding='utf-8'))
    Path(sys.argv[2]).write_text(json.dumps(compile_script(src),ensure_ascii=False,indent=2),encoding='utf-8')
