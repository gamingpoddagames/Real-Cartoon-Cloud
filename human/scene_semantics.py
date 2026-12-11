"""Shared scene semantics: reject unsupported action/actor combinations.
This is a planning guard, not a substitute for visual verification.
"""
SPECIES = {
    'hare': {'hop','rest','eat','drink','sniff','hide'},
    'rabbit': {'hop','rest','eat','drink','sniff','hide'},
    'deer': {'walk','run','leap','graze','drink','rest'},
    'elephant': {'walk','run','swim','drink','eat','reach','rest','bathe'},
    'monkey': {'walk','climb','leap','eat','drink','rest'},
    'kingfisher': {'fly','perch','dive','eat','rest'},
    'bird': {'fly','perch','hop','eat','rest'},
    'fish': {'swim','eat','rest'},
    'dog': {'walk','run','sniff','eat','drink','rest'},
    'cat': {'walk','run','leap','climb','eat','drink','rest'},
}
def action_for(species, action):
    if species in ('hare','rabbit') and action in ('walk','run'):
        return 'hop'
    if species=='fish' and action in ('walk','run'):
        return 'swim'
    return action
def validate_action(species, action, medium):
    action=action_for(species,action)
    if species in SPECIES and action not in SPECIES[species]:
        raise ValueError(f'{species}: unsupported {action}')
    if species=='fish' and medium!='water':
        raise ValueError('Fish must be in water')
    if action=='swim' and medium!='water':
        raise ValueError('Swimming requires water')
    if action in ('walk','run','hop','graze') and medium=='water':
        raise ValueError('Ground locomotion requires a ground surface')
    return action
def speech_mouth(role,t,cues):
    active=next((q for q in cues if q.get('speaker')==role and q['start']<=t<q['end'] and q.get('kind')!='laugh'),None)
    if not active:return 0.
    values=active.get('mouth') or [0.]
    return float(values[min(len(values)-1,max(0,int((t-active['start'])*30)))])
def selftest():
    assert validate_action('hare','walk','ground')=='hop'
    assert validate_action('fish','walk','water')=='swim'
    assert validate_action('kingfisher','fly','air')=='fly'
    for species,action,medium in [('fish','swim','ground'),('hare','fly','air'),('deer','run','water')]:
        try:validate_action(species,action,medium)
        except ValueError:pass
        else:raise AssertionError((species,action,medium))
    assert speech_mouth('king',.5,[dict(speaker='andare',start=0,end=1,mouth=[.5])])==0
if __name__=='__main__':selftest()
