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
    return story
SAMPLE={'kind':'gami','id':'gami-shared-harvest','title':'බෙදාගත් අස්වැන්න','english_title':'THE SHARED HARVEST','characters':{'ගොවියා':'farmer','ගෙවිලිය':'mother','ගැමියා':'villager'},'scenes':[
{'env':'field','cast':['ගොවියා','ගැමියා'],'lines':[{'speaker':'narrator','text':'උදෑසන ගොවියා කුඹුරට ඇවිදගෙන ආවා.'},{'speaker':'ගොවියා','text':'අද අපේ අස්වැන්න හරිම සරුයි.'},{'speaker':'ගැමියා','text':'මගේ කුඹුරේ නම් අස්වැන්න අඩුයි.'}],'moves':[{'character':'ගොවියා','line':0,'from':300,'to':550,'action':'walk'}]},
{'env':'mud_house','cast':['ගොවියා','ගෙවිලිය'],'lines':[{'speaker':'narrator','text':'ගොවියා ගෙදර ගියා.'},{'speaker':'ගොවියා','text':'අපේ අස්වැන්නෙන් කොටසක් අසල්වැසියාට දෙමු.'},{'speaker':'ගෙවිලිය','text':'ඒක හොඳ අදහසක්.'}]},
{'env':'road_side','cast':['ගොවියා','ගැමියා'],'lines':[{'speaker':'narrator','text':'දෙදෙනා නැවත පාරේදී හමු වුණා.'},{'speaker':'ගොවියා','text':'අපි එකිනෙකාට උදව් කරමු.'},{'speaker':'ගැමියා','text':'බොහොම ස්තුතියි යාළුවා.'}]}]}
