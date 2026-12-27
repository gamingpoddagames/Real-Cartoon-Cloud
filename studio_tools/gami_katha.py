"""Gami Katha profile. Uses the original human renderer, not a new renderer."""
from script_to_scene import compile_script, ENV, HUMANS
RURAL_ROLES={'farmer','mother','elderwoman','villager','son','girl'}
RURAL_ENVS={'field','market','mud_house','hut_inside','road_side','road_front','well','poor'}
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
        for e in source.get('routes',[]):
            role=src['characters'][e['character']]
            if role not in sc['cast'] or not 0<=int(e['line'])<len(sc['rows']):raise ValueError('Invalid rural route')
            if e.get('action','walk') not in ('walk','run'):raise ValueError('Invalid route action')
            for point in (e['from'],e['to']):
                if len(point)!=2 or not 80<=point[0]<=1200 or not 420<=point[1]<=680:raise ValueError('Route outside rural stage')
            sc['gami_routes'].append(dict(role=role,line=int(e['line']),action=e.get('action','walk'),**{'from':e['from'],'to':e['to']}))
        sc['comedy']=[dict(role=src['characters'][e['character']],line=int(e['line']),action=e['action']) for e in source.get('comedy',[]) if e['action'] in ('startle','laugh')]
    return story
SAMPLE={'kind':'gami','id':'gami-shared-harvest','title':'බෙදාගත් අස්වැන්න','english_title':'THE SHARED HARVEST','characters':{'ගොවියා':'farmer','ගෙවිලිය':'mother','ගැමියා':'villager'},'scenes':[
{'env':'field','cast':['ගොවියා','ගැමියා'],'lines':[{'speaker':'narrator','text':'ගොවියා කුඹුරට ඇවිදගෙන ආවා.'},{'speaker':'ගොවියා','text':'අද අපේ අස්වැන්න හරිම සරුයි.'},{'speaker':'ගැමියා','text':'මගේ කුඹුරේ නම් අස්වැන්න අඩුයි.'}],'moves':[{'character':'ගොවියා','line':0,'from':410,'to':550,'action':'walk'}],'routes':[{'character':'ගොවියා','line':0,'from':[410,625],'to':[550,625],'action':'walk'}]},
{'env':'mud_house','cast':['ගොවියා','ගෙවිලිය'],'lines':[{'speaker':'narrator','text':'ගොවියා ගෙදර ගියා.'},{'speaker':'ගොවියා','text':'අපේ අස්වැන්නෙන් කොටසක් අසල්වැසියාට දෙමු.'},{'speaker':'ගෙවිලිය','text':'ඒක හොඳ අදහසක්.'}],'moves':[{'character':'ගොවියා','line':0,'from':480,'to':550,'action':'walk'}],'routes':[{'character':'ගොවියා','line':0,'from':[480,625],'to':[550,625],'action':'walk'}]},
{'env':'road_side','cast':['ගොවියා','ගැමියා'],'lines':[{'speaker':'narrator','text':'ළමයි මිදුලේ සෙල්ලම් කරද්දී ගොවියා පාර දිගේ ආවා.'},{'speaker':'ගැමියා','text':'ආ ගොවි මහත්තයෝ, කොහෙද යන්නේ?'},{'speaker':'ගොවියා','text':'ගෙදර යන ගමන් මාමේ. මේ අස්වැන්නෙන් කොටසක් ඔයාට ගෙනාවා.'},{'speaker':'ගැමියා','text':'බොහොම ස්තුතියි යාළුවා.'}],'moves':[{'character':'ගොවියා','line':0,'from':410,'to':550,'action':'walk'}],'routes':[{'character':'ගොවියා','line':0,'from':[410,625],'to':[550,625],'action':'walk'}]}]}

def analyze_gami(text,ident='gami-custom',title='ගැමි කතාව'):
    import sinhala_script as parser
    old_assets=parser.ASSETS.copy();old_places=parser.PLACES[:]
    old_env=ENV['andare'].copy();old_roles=HUMANS.copy()
    try:
        parser.ASSETS.clear()
        parser.ASSETS.update({'ගොවියා':'farmer','ගෙවිලිය':'mother','ගැමියා':'villager','ආච්චි':'elderwoman','පුතා':'son','දුව':'girl'})
        parser.PLACES[:]=[('කුඹුර','field'),('කුඹු','field'),('පොළ','market'),('කඩමණ්ඩිය','market'),('ගෙදර ඇතුළ','hut_inside'),('ගෙදර','mud_house'),('ළිඳ','well'),('පාර','road_side')]
        ENV['andare'].update(RURAL_ENVS);HUMANS.update(RURAL_ROLES)
        story=parser.analyze(text,'andare',ident,title)
    finally:
        parser.ASSETS.clear();parser.ASSETS.update(old_assets)
        parser.PLACES[:]=old_places
        ENV['andare'].clear();ENV['andare'].update(old_env)
        HUMANS.clear();HUMANS.update(old_roles)
    if any(not set(sc['cast'])<=RURAL_ROLES for sc in story['scenes']):raise ValueError('Unsupported rural cast')
    story.update(category='rasakatha',genre='village folklore',series_profile='gami',story_type='original_folktale')
    return story

