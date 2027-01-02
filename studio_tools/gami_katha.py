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
        if src['id']=='gami-lost-purse':
            sc['full_episode']=True
            sc['wallet']=source.get('wallet')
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
    if story['id']=='gami-lost-purse':story['thumbnail_scene']=5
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
SCHOOL_GARDEN=dict(kind='gami',id='gami-school-garden',title='පාසලට පුංචි වත්තක්',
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

# The two original episodes are kept separately so the garden story is reusable.
N='narrator'
def wallet_scene(action,*args,**kwargs):
    return dict(shot(*args,**kwargs),wallet=action)

WALLET=dict(kind='gami',id='gami-lost-purse',title='පසුම්බියේ රහස',
    english_title='THE SECRET IN THE PURSE',
    characters={F:'farmer',V:'villager',M:'mother','දුව':'girl'},
    scenes=[
    shot('field',[F,V],
        (N,'සෙනසුරාදා උදේ, සිරිපාල නියර දිගේ බණ්ඩා ළඟට ආවා.'),
        (V,'බණ්ඩයියේ, පොළට යමුද? අද නම් වඩේ කන්නම ඕනෑ.'),
        (F,'උඹ යමන්කෝ. මං මේ ලියැද්ද ඉවර කරලා එන්නම්.')),
    shot('road_front',[V],
        (N,'උණු උණු වඩේ ගැන හිත හිතා සිරිපාල ගම මැදින් පොළට ආවා.'),
        (V,'එකක් මටයි, එකක් බණ්ඩයියටයි. තව එකක් මටමයි!'),
        walk=(V,[640,434],[640,634])),
    wallet_scene('find','market',[V],
        (N,'වඩේ කඩේ ළඟ බංකුව උඩ රතු පාට පසුම්බියක් තිබුණා.'),
        (V,'හානේ! මේක කාගෙද? කවුරුත් නැද්ද?'),
        (N,'සිරිපාල පසුම්බිය අතට ගත්තා. ඇතුළෙන් පුංචි කොළ කෑල්ලක් එළියට පෙනුණා.')),
    shot('tea_shop',[V,F],
        (V,'බණ්ඩයියේ, පසුම්බිය මගේ කියලා දෙන්නෙක් ආවොත් මං මොකද කරන්නේ?'),
        (F,'ඇතුළේ කීයක් තියෙනවද කියලා අහපන්කෝ.'),
        (V,'මගේ සාක්කුවේ කීයක් තියෙනවද කියලා මමවත් දන්නෙ නෑනේ!'),
        (F,'එහෙනම් අර කොළ කෑල්ල ගැන අහමු. ඒකේ තියෙන දේ අයිතිකාරයා දන්නවා ඇති.')),
    shot('road_side',[M,F],
        (N,'ඒ වෙලාවේ කමලා කලබලෙන් කඩමණ්ඩිය පැත්තට ආවා.'),
        (M,'අනේ බණ්ඩයියේ, මගේ පසුම්බිය වැටිලා. දුවගේ පොත් ගන්න සල්ලිත් ඒකේ.'),
        (F,'කමලා, පොඩ්ඩක් එන්නකෝ. සිරිපාලට දෙයක් හම්බවෙලා තියෙනවා.'),
        walk=(M,[260,625],[550,625])),
    wallet_scene('return','market',[V,M],
        (V,'කමලක්කේ, සල්ලි ඇරෙන්න තව මොනවද ඒකේ තිබුණේ?'),
        (M,'දුව ඇඳපු චිත්‍රයක්. කහ පාට හඳක් යට අපි දෙන්නා අත් අල්ලගෙන ඉන්නවා.'),
        (N,'සිරිපාල කොළය දිග ඇරියා. කහ හඳ යට අම්මයි දුවයි හිනා වෙවී හිටියා.'),
        (V,'මේ තියෙන්නේ අක්කගේ පසුම්බිය. මෙන්න ගන්න.'),
        (M,'අනේ මල්ලියේ, බොහොම පින්. මේ චිත්‍රේ නැති වුණා නම් දුවට හරි දුක හිතෙයි.')),
    shot('mud_house',[M,'දුව'],
        (N,'හවස කමලා ගෙදර ඇවිත් වෙච්ච දේ දුවට කිව්වා.'),
        ('දුව','අම්මේ, මට අර චිත්‍රේ ආපහු දෙන්නකෝ.'),
        (M,'ඇයි දුවේ? හඳ තව ලොකු කරන්නද?'),
        ('දුව','නෑ අම්මේ. අපි දෙන්නා ළඟින් සිරිපාල මාමවත් අඳින්න!')),
    wallet_scene('gift','tea_shop',[V,F],
        (N,'පහුවදා සිරිපාලට අලුත් චිත්‍රයක් ලැබුණා.'),
        (F,'ඔය හඳ යට තුන්වෙනියට ඉන්නේ උඹ නේද?'),
        (V,'ඔව් අයියේ. බලන්නකෝ, මගේ අතේ වඩේ තුනකුත් ඇඳලා!'))])
SAMPLE=WALLET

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

