"""Gami Katha profile. Uses the original human renderer, not a new renderer."""
from script_to_scene import compile_script, ENV, HUMANS
RURAL_ROLES={'farmer','mother','elderwoman','villager','son','girl'}
RURAL_ENVS={'field','market','mud_house','hut_inside','road_side','road_front','well','poor','school','tea_shop','forest'}
def compile_gami(src):
    if src['kind']!='gami':raise ValueError('Expected gami story')
    if not set(src['characters'].values())<=RURAL_ROLES:raise ValueError('Unsupported rural character')
    if not all(s['env'] in RURAL_ENVS for s in src['scenes']):raise ValueError('Unsupported rural environment')
    old_env=ENV['andare'].copy();old_roles=HUMANS.copy()
    try:
        ENV['andare'].update(RURAL_ENVS);HUMANS.update(RURAL_ROLES)
        story=compile_script(dict(src,kind='andare'))
    finally:
        ENV['andare'].clear();ENV['andare'].update(old_env)
        HUMANS.clear();HUMANS.update(old_roles)
    story.update(category='rasakatha',genre='village folklore',series_profile='gami',story_type='original_folktale')
    for sc,source in zip(story['scenes'],src['scenes']):
        sc['gami_routes']=[]
        if 'working_start' in source:sc['working_start']=bool(source['working_start'])
        for e in source.get('routes',[]):
            role=src['characters'][e['character']]
            if role not in sc['cast'] or not 0<=int(e['line'])<len(sc['rows']):raise ValueError('Invalid rural route')
            if e.get('action','walk') not in ('walk','run'):raise ValueError('Invalid route action')
            for point in (e['from'],e['to']):
                if len(point)!=2 or not 80<=point[0]<=1200 or not 420<=point[1]<=680:raise ValueError('Route outside rural stage')
            sc['gami_routes'].append(dict(role=role,line=int(e['line']),action=e.get('action','walk'),**{'from':e['from'],'to':e['to']}))
        sc['comedy']=[dict(role=src['characters'][e['character']],line=int(e['line']),action=e['action']) for e in source.get('comedy',[]) if e['action'] in ('startle','laugh')]
    return stage(story)
# Keep the legacy sound/lighting environment separate from the painted location.
LOCATIONS={'tea_shop':'hut_inside','school':'road_side','forest':'road_front'}
def stage(story):
    for sc in story['scenes']:
        place=sc['env']
        sc['gami_location']=place
        sc['env']=LOCATIONS.get(place,place)
        routes=sc.setdefault('gami_routes',[])
        if place!='field' and not sc.get('door_action'):
            for line,row in enumerate(sc['rows']):
                if row['n']!='narrator':continue
                text=row['si']
                forward=any(k in text for k in ('කැමරාව දෙසට','ඉදිරියට','ළඟට','අප දෙසට'))
                away=any(k in text for k in ('ඈතට','දුරට','කැමරාවෙන් ඈත','පිටුපා'))
                matches=[role for name,role in (('ගොවියා','farmer'),('ගැමියා','villager'),('ගෙවිලිය','mother'),('පුතා','son'),('දුව','girl'),('ආච්චි','elderwoman')) if name in text and role in sc['cast']]
                if not (forward or away) or len(matches)!=1 or not any(w in text for w in ('ඇවිද','යනවා','ගියා','ආවා')):continue
                role=matches[0]
                if any(r['role']==role and r['line']==line for r in routes):continue
                x=640+round((sc['cast'].index(role)-(len(sc['cast'])-1)/2)*180)
                routes.append({'role':role,'line':line,'action':'walk','from':[x,660 if away else 442],'to':[x,442 if away else 660]})
                sc['motion'].pop(role,None)
        if place=='field':
            sc.setdefault('working_start',not any(r['role']=='farmer' for r in routes) and 'farmer' not in sc['motion'])
            if sc['working_start'] and 'villager' in sc['cast'] and not routes:
                sc['motion'].pop('villager',None)
                routes.append(dict(role='villager',line=0,action='walk',**{'from':[985,625],'to':[740,625]}))
        if place=='tea_shop':
            sc['seated']=[n for n in sc['cast'] if n not in sc['motion'] and not any(r['role']==n for r in routes)]
    return story

def shot(place,cast,*lines,walk=None):
    scene=dict(env=place,cast=cast,lines=[dict(speaker=n,text=text) for n,text in lines])
    if walk:
        name,a,b=walk
        scene['routes']=[{'character':name,'line':0,'from':a,'to':b}]
    return scene

F='ගොවියා'
V='ගැමියා'
M='ගෙවිලිය'
SAMPLE=dict(kind='gami',id='gami-school-garden',title='පාසලට පුංචි වත්තක්',
    english_title='A GARDEN FOR THE SCHOOL',characters={F:'farmer',V:'villager',M:'mother'},
    scenes=[
    shot('field',[F,V],('narrator','ගොවියා ලියැද්දේ වැඩ කරද්දී අසල්වැසියා නියර දිගේ ආවා.'),
         (V,'අයියේ, ඉස්කෝලේ වත්තට පැළ ටිකක් දෙමුද?'),(F,'හොඳයි මල්ලී, අපේ ගෙදර කෙසෙල් පැළ තියෙනවා.')),
    shot('mud_house',[F,M],('narrator','ගෙදර මිදුලේ කෙසෙල් පැළ ටික ලෑස්ති කරලා තිබුණා.'),
         (M,'මේ පුංචි පැළ ටික ගෙනියන්න.')),
    shot('road_front',[V],('narrator','ගැමියා ගමේ පාර දිගේ අපි ඉන්න පැත්තට ඇවිදගෙන ආවා.'),
         (V,'කඩමණ්ඩියටත් ගිහින් එන්න ඕනෑ.'),walk=(V,[630,425],[630,662])),
    shot('market',[V,F],('narrator','කඩමණ්ඩියේදී දෙන්නා ආයෙත් මුණගැහුණා.'),
         (V,'අපි තේ එකක් බීලා යමුද?')),
    shot('tea_shop',[F,V],('narrator','දෙන්නා තේ කඩේ වාඩි වුණා.'),
         (F,'වත්තට වතුර ගන්නෙ කොහෙන්ද මල්ලී?'),(V,'ඉස්කෝලෙ පිටිපස්සේ දොළක් තියෙනවානේ.')),
    shot('forest',[F,V],('narrator','කැලෑව මැදින් ගිය දෙන්නට දොළ පාර හමුවුණා.'),
         (F,'මේ දොළ පාරෙන් වත්තට වතුර ගන්න පුළුවන්.')),
    shot('school',[V],('narrator','ගැමියා පාසලේ ගේට්ටුව දිහාවට ඇවිදගෙන ගියා.'),
         (V,'හෙට උදේම අපි පැළ හිටවමු!'),walk=(V,[640,660],[640,448]))])

def analyze_gami(text,ident='gami-custom',title='ගැමි කතාව'):
    import sinhala_script as parser
    old_assets=parser.ASSETS.copy();old_places=parser.PLACES[:]
    old_env=ENV['andare'].copy();old_roles=HUMANS.copy()
    try:
        parser.ASSETS.clear()
        parser.ASSETS.update({'ගොවියා':'farmer','ගෙවිලිය':'mother','ගැමියා':'villager','ආච්චි':'elderwoman','පුතා':'son','දුව':'girl'})
        parser.PLACES[:]=[('තේ කඩ','tea_shop'),('තේකඩ','tea_shop'),('කඩේ ඇතු','tea_shop'),('පාස','school'),('ඉස්කෝ','school'),('ස්කෝල','school'),('කැල','forest'),('වනාන්තර','forest'),('දුප්පත් ගෙ','poor'),('පාර ඉදිරි','road_front'),('කුඹුර','field'),('කුඹු','field'),('පොළ','market'),('කඩමණ්ඩ','market'),('කඩේ','tea_shop'),('ගෙදර ඇතුළ','hut_inside'),('ගෙදර','mud_house'),('ළිඳ','well'),('පාර','road_side')]
        ENV['andare'].update(RURAL_ENVS);HUMANS.update(RURAL_ROLES)
        story=parser.analyze(text.replace('අසල්වැසියා','ගැමියා'),'andare',ident,title)
    finally:
        parser.ASSETS.clear();parser.ASSETS.update(old_assets)
        parser.PLACES[:]=old_places
        ENV['andare'].clear();ENV['andare'].update(old_env)
        HUMANS.clear();HUMANS.update(old_roles)
    if any(not set(sc['cast'])<=RURAL_ROLES for sc in story['scenes']):raise ValueError('Unsupported rural cast')
    story.update(category='rasakatha',genre='village folklore',series_profile='gami',story_type='original_folktale')
    return stage(story)

