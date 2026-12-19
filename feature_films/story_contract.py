"""Structured script direction contract. Never silently discard unsupported beats."""
from math import hypot, atan2, pi

def validate(story):
    cast=story['characters']
    assert cast and story['scenes']
    supported={'human','rabbit','fox','bird','turtle','squirrel'}
    for name,actor in cast.items():
        if actor['species'] not in supported: raise ValueError('Unsupported character: '+name)
    covered=[]
    for scene in story['scenes']:
        for key in ('location','duration','beats','objects','actors'):
            if key not in scene: raise ValueError('Missing scene '+key)
        if scene['duration']<=0: raise ValueError('Invalid duration')
        for actor in scene['actors']:
            if actor not in cast: raise ValueError('Unknown actor '+actor)
        for beat in scene['beats']:
            if beat['actor'] not in scene['actors']: raise ValueError('Actor absent from scene')
            if beat['action'] not in ('walk','talk','stand'): raise ValueError('Unimplemented action: '+beat['action'])
            if beat['action']=='walk' and len(beat.get('path',[]))<2: raise ValueError('Walking needs a path')
            if beat['action']=='talk' and not beat.get('dialogue'): raise ValueError('Missing dialogue')
            covered.append(beat['source_id'])
    expected=story['source_ids']
    if len(covered)!=len(set(covered)) or set(covered)!=set(expected): raise ValueError('Script beat coverage mismatch')
    return story

def path_pose(points, progress):
    """Continuous distance, position and eight-way heading along a polyline."""
    lengths=[hypot(b[0]-a[0],b[1]-a[1]) for a,b in zip(points,points[1:])]
    total=sum(lengths)
    distance=max(0,min(1,progress))*total
    left=distance
    for a,b,length in zip(points,points[1:],lengths):
        if not length: continue
        if left<=length:
            u=left/length
            heading=round(atan2(b[1]-a[1],b[0]-a[0])*4/pi)%8
            return a[0]+u*(b[0]-a[0]),a[1]+u*(b[1]-a[1]),distance,heading
        left-=length
    return *points[-1],distance,0
