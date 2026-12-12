"""Review authored action evidence before rendering; dialogue is not physical action."""
import json,sys,pathlib
def review(story):
    scenes=story['scenes']
    issues=[]
    physical=0
    for i,s in enumerate(scenes,1):
        blocks=s.get('blocking',{})
        routes=s.get('travel_paths',{})
        actions=s.get('physical_actions',[])
        if blocks or routes or actions: physical+=1
        rows=s.get('rows',[])
        if len(s.get('cast',[]))==2 and len(s.get('positions',[]))==2 and abs(s['positions'][0]-s['positions'][1])>330:
            issues.append({'scene':i,'issue':'review excessive dialogue spacing'})
        for r in rows:
            if 'ගහක් වැටිලා' in r.get('si','') and not s.get('visual',{}).get('fallen_tree'):
                issues.append({'scene':i,'issue':'fallen tree mentioned but not visually authored'})
    if physical<max(1,len(scenes)//2):
        issues.append({'issue':'insufficient physical action','physical_scenes':physical,'total_scenes':len(scenes)})
    return {'story_id':story['id'],'status':'needs_revision' if issues else 'plan_checks_passed','issues':issues,'limitations':'Authored plan checks only; action execution, visual quality and pronunciation need independent verification.'}
if __name__=='__main__':
    s=json.loads(pathlib.Path(sys.argv[1]).read_text())
    print(json.dumps(review(s),ensure_ascii=False,indent=2))
