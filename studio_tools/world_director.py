"""Shared world planning for original human and animal scene schemas."""
def direct(story,kind):
    report=[]
    previous=None
    for i,sc in enumerate(story['scenes']):
        text=' '.join(r['si'] for r in sc['rows'])
        if kind=='andare':
            names=sc['cast']; n=len(names)
            if not sc.get('motion') and not sc.get('door_action'):
                gap=220 if sc['env']=='court' else 170
                sc['positions']=[round(640+(j-(n-1)/2)*gap) for j in range(n)]
            if any(w in text for w in ('රජ සභ','ඇමති','සභික','ජනතාව','ගැමියෝ')):
                sc['audience']='stay' if previous==sc['env'] else 'arrive'
            if sc.get('door_action'):
                sc['facing']={sc['door_action']['role']:'right'}
        else:
            actors=sc['actors']
            if not sc.get('motion'):
                ground=[a for a in actors if a[1]!='parrot']
                for j,a in enumerate(ground):a[2]=round(640+(j-(len(ground)-1)/2)*220)
        required=[]
        for word,asset in [('පාර','path'),('ගෙදර','house'),('මාලිග','palace'),('දොර','door'),('ගංග','river'),('ගුහ','cave'),('ඇමති','minister'),('ආරක්ෂක','guard')]:
            if word in text:required.append(asset)
        supported={'road_side':{'path'},'mud_house':{'house'},'hut_inside':{'house'},'court':{'palace'},'ridge':{'path'},'burrow':{'cave'}}.get(sc['env'],set()).copy()
        if sc.get('door_action'):supported.add('door')
        report.append(dict(scene=i+1,environment=sc['env'],requested=required,planned=[x for x in required if x in supported],unresolved=[x for x in required if x not in supported]))
        previous=sc['env']
    return report
