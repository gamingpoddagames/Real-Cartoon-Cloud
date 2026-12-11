"""Scene contract for code-drawn cartoons. Reject unsupported actions instead of inventing motion."""
import hashlib, json, re
ANIMALS={
 'hare':{'hop','bound','rest','graze','sniff','drink','listen'},
 'rabbit':{'hop','bound','rest','graze','sniff','drink','listen'},
 'deer':{'walk','run','bound','graze','drink','rest','listen'},
 'elephant':{'walk','run','swim','drink','feed','rest','trunk_reach','dust_bathe'},
 'monkey':{'walk','run','climb','leap','feed','rest'},
 'kingfisher':{'fly','perch','dive','feed','preen'},
 'bird':{'fly','perch','hop','feed','preen'},
 'fish':{'swim','feed','rest'},
}
def resolve_action(species,action,medium='ground'):
    if species in ('hare','rabbit') and action in ('walk','run'):action='hop' if action=='walk' else 'bound'
    if species=='fish' and medium!='water':raise ValueError('Fish requires water')
    if action=='swim' and medium!='water':raise ValueError('Swimming requires water')
    if action=='fly' and medium!='air':raise ValueError('Flight requires air')
    if species in ANIMALS and action not in ANIMALS[species]:raise ValueError((species,action))
    return action
def fingerprint(story):
    text=' '.join(str(r.get('si','')) for s in story['scenes'] for r in s['rows'])
    return hashlib.sha256(re.sub(r'[^\w\u0d80-\u0dff]+','',text.casefold()).encode()).hexdigest()
def audit(story,history=()):
    issues=[]
    if not story.get('sources'):issues.append('source provenance not verified')
    if story['id'] in history or fingerprint(story) in history:issues.append('duplicate story')
    for i,s in enumerate(story['scenes']):
        cast=set(s['cast'])
        if not s.get('env'):issues.append(f'scene {i}: no environment')
        for r in s['rows']:
            if r.get('speaker') not in cast|{'narrator'}:issues.append(f'scene {i}: speaker not in cast')
    return issues
if __name__=='__main__':
    assert resolve_action('hare','walk')=='hop'
    assert resolve_action('deer','walk')=='walk'
    assert resolve_action('fish','swim','water')=='swim'
    assert resolve_action('kingfisher','fly','air')=='fly'
    for a in [('fish','walk','ground'),('elephant','fly','air')]:
        try:resolve_action(*a)
        except ValueError:pass
        else:raise AssertionError(a)
    print('Species action contracts passed')
