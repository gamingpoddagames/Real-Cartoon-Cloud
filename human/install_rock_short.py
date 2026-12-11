"""Short traditional heavy-rock adaptation, based on existing sourced story."""
import pathlib,sys,json
root=pathlib.Path(sys.argv[1]);p=root/'daily_stories.json';bank=json.loads(p.read_text())
source=next(s for s in bank if s['id']=='andare-heavy-rock')
def r(n,en,si,act='talk'):return dict(n=n,en=en,si=si,act=act,laugh=[])
def sc(env,cast,positions,rows,targets,gestures,**kw):
 return dict(env=env,cast=cast,positions=positions,rows=rows,dialogue_targets=targets,gestures=gestures,sugar_directed=True,speaker_acting_v2=True,**kw)
story=dict(id='andare-rock-short-acting',title='අන්දරේ ගල උස්සපු හැටි',genre='andare folklore',category='andare',country='Sri Lanka',story_type='traditional_folktale',sources=source['sources'],dialogue_style='native-sinhala-v3',scenes=[
sc('field',['farmer','son'],[410,550],[r('farmer','Rock problem','පුතේ, මේ ගල අයින් නොකර කුඹුර වපුරන්න බැහැනේ.','point'),r('son','Ask king','තාත්තේ, රජතුමාගෙන් උදව් ඉල්ලමු.'),r('farmer','I will go','හොඳයි පුතේ. මම රජ වාසලට යන්නම්.')],{'Rock problem':'son','Ask king':'farmer','I will go':'son'},{'Rock problem':'point_down'},visual={'rock':True},ambient_extras=False),
dict(env='road_side',cast=['farmer'],positions=[960],facing={'farmer':'right'},rows=[],speaker_acting_v2=True,ambient_extras=True,sugar_directed=True,travel_shot=True,silent_seconds=6,travel_paths={'farmer':{'start':[210,625],'end':[960,625]}}),
sc('court',['farmer','king','andare'],[280,950,570],[r('farmer','Royal request','මහරජතුමනි, මගේ කුඹුරේ ලොකු ගලක් තියෙනවා. කාටවත් ඒක උස්සන්න බැහැ.'),r('king','Who can help','මේ ගල ගෙනියන්න පුළුවන් කාටද?'),r('andare','I can carry','මහරජතුමනි, මට පුළුවන්! මාසයක් රජ බොජුන් දෙන්න.'),r('king','Agreed','හොඳයි අන්දරේ. මාසයක් දෙන්නම්.')],{'Royal request':'king','Who can help':'andare','I can carry':'king','Agreed':'andare'},{'I can carry':'chest','Agreed':'open'},ambient_extras=False),
sc('court',['andare','wife'],[520,880],[r('narrator','Month passes','අන්දරේ මාසයක් රජ වාසලේ රස බොජුන් කෑවා.'),r('wife','Ready yet','ඒයි, ගල ගෙනියන්න සූදානම්ද?'),r('andare','Full stomach','හාමිනේ, බඩ පිරුණාම හොඳ උපායක් හිතන්න පුළුවන්!')],{'Ready yet':'andare','Full stomach':'wife'},{'Full stomach':'chest'},visual={'meal':True},ambient_extras=False),
dict(env='road_front',cast=['andare','king'],positions=[510,770],facing={'andare':'front','king':'front'},rows=[],speaker_acting_v2=True,ambient_extras=True,sugar_directed=True,travel_shot=True,silent_seconds=5,travel_paths={'andare':{'start':[510,440],'end':[510,640]},'king':{'start':[770,440],'end':[770,640]}}),
sc('field',['andare','king','farmer'],[530,990,250],[r('king','Show strength','හරි අන්දරේ, දැන් ගල ගෙනියන්න.'),r('andare','Put on back','මහරජතුමනි, මේ ගල මගේ පිට උඩින් තියන්නකෝ.','bend'),r('farmer','Nobody can lift','ඒත් කාටවත් ඒක උස්සන්න බැහැනේ!'),r('andare','Carry not lift','මම කිව්වේ ගල ගෙනියන්නම් කියලා මිසක් උස්සන්නම් කියලා නෙවෙයි!'),r('king','Tricked again','අන්දරේ, ඔබ ආයෙත් මාව රැවැට්ටුවා නේද!')],{'Show strength':'andare','Put on back':'king','Nobody can lift':'andare','Carry not lift':'king','Tricked again':'andare'},{'Put on back':'point_down','Carry not lift':'open'},visual={'rock':True},ambient_extras=False)
])
assert all(row['n']=='narrator' or row['n'] in sc['cast'] for sc in story['scenes'] for row in sc['rows'])
bank=[s for s in bank if s['id']!=story['id']]+[story];p.write_text(json.dumps(bank,ensure_ascii=False,indent=2))
print('Installed six-shot short folk-tale adaptation')
