"""Dialogue-only adaptation of the existing Andare sugar folktale.
This episode uses the production live cast, real speech cues and a physical sugar prop.
"""
import json,pathlib,sys
root=pathlib.Path(sys.argv[1])
def row(n,key,si,act='talk',pause=0):
 return dict(n=n,en=key,si=si,act=act,laugh=[],action_pause=pause)
def scene(env,cast,positions,facing,rows,**extra):
 return dict(env=env,cast=cast,positions=positions,facing=facing,rows=rows,speaker_acting_v2=True,ambient_extras=False,**extra)
story=dict(id='andare-sugar-acting',title='අන්දරේ සීනි කෑ හැටි',genre='andare folklore',category='andare',country='Sri Lanka',story_type='traditional_folktale',adaptation_source='Existing forest2d/andare_sugar.py traditional story adaptation',dialogue_style='native-sinhala-v3',scenes=[
 scene('court',['andare','king'],[470,980],{'andare':'right','king':'left'},[
 row('king','Welcome Andare','අන්දරේ, මෙහාට එන්න. අද මොකද මේ තරම් පරක්කු?'),
 row('andare','Greetings','අවසර මහරජතුමනි! මම උදේම ආවා. ඒත් මේ පැදුර උඩ තියෙන සුදු පාට දේ දැකලා නැවතුණා.'),
 row('andare','What is on the mat','මහරජතුමනි, මේ පැදුර උඩ වේළෙන්න දාලා තියෙන්නේ මොනවාද?','point'),
 row('king','It is white sand','ඕවා සුදු වැලි, අන්දරේ. ඒවා අල්ලන්න එපා.'),
 row('andare','White sand','සුදු වැලි! එහෙමද මහරජතුමනි? මම නිකමට වගේ ඇහුවේ.','surprised')
 ],sugar_stage='full',blocking={'andare':{'from':[160,625],'cue':'Welcome Andare','kind':'walk'}}),
 scene('hut_inside',['andare','son','wife'],[450,680,930],{'andare':'right','son':'left','wife':'left'},[
 row('wife','You are home','ඒයි, අද මොකද මේ ගෙදර ආපු ගමන් හිනා වෙන්නේ?'),
 row('andare','The secret','හාමිනේ, රජතුමා සීනි ටිකක් වේළෙන්න දාලා. මම ඇහුවම කියනවා ඒ සුදු වැලි කියලා!'),
 row('wife','Leave it alone','අනේ, රජතුමාගේ දේවල්වලට අත තියන්න එපා.'),
 row('andare','Call the boy','පුතේ, මෙහාට එන්නකෝ. හෙට රජ වාසලට ඇවිත් අම්මා මැරුණා කියලා අඬන්න ඕනෑ.'),
 row('son','Mother is here','ඒත් තාත්තේ, අම්මා මේ හොඳට ඉන්නේ!','surprised'),
 row('andare','Just pretend','ඒක රඟපෑමක් විතරයි පුතේ. මම කියන විදිහට කරන්න.'),
 row('wife','What a trick','අනේ අන්දරේ! ඔයාගේ උපායවල් නම්!')
 ]),
 scene('court',['andare','son','king'],[470,770,980],{'andare':'right','son':'left','king':'left'},[
 row('king','Morning court','අන්දරේ, අදත් උදේම ඇවිත් නේද? අලුත් විහිළු කතාවක්වත් තියෙනවද?'),
 row('andare','Not yet','තවම නම් නැහැ මහරජතුමනි.'),
 row('son','Mother has died','අනේ තාත්තේ! අම්මා මැරුණා!','cry'),
 row('king','What happened','මොකක්! මේ ඇත්තද පුතේ?','surprised'),
 row('son','What shall we do','අනේ තාත්තේ, දැන් අපි මොකද කරන්නේ?','cry'),
 row('andare','Pretend sorrow','අනේ මගේ පුතේ! අපට මේ මොකද වුණේ!','cry')
 ],sugar_stage='full',blocking={'son':{'from':[770,735],'cue':'Morning court','kind':'walk'}}),
 scene('court',['andare','son','king'],[470,770,980],{'andare':'right','son':'left','king':'left'},[
 row('andare','Eat the sand','මගේ කටෙත් පස්! උඹේ කටෙත් පස්! කාපන් පුතේ!','sad',5.4),
 row('son','Sweet sand','තාත්තේ, මේ වැලි හරිම පැණි රසයි!',pause=3.8),
 row('andare','Keep eating','කාපන් පුතේ! අනේ අපට වුණු දුකක්!',pause=3.5),
 row('king','Stop eating','අන්දරේ! ඔය මොනවද කරන්නේ? නවත්වන්න!','surprised')
 ],sugar_stage='eat'),
 scene('court',['andare','son','king'],[470,770,980],{'andare':'right','son':'left','king':'left'},[
 row('king','You knew','අන්දරේ, මේ සීනි බව මුල ඉඳන්ම දැනගෙන හිටියා නේද?'),
 row('andare','Your own words','මහරජතුමනි, ඔබ වහන්සේම නේද මේ සුදු වැලි කියලා කිව්වේ?'),
 row('son','More sand','තාත්තේ, අපි ඉතිරි වැලි ටිකත් ගෙදර ගෙනියමුද?'),
 row('king','Caught me','අන්දරේ, ඔබ ආයෙත් මාව රැවැට්ටුවා නේද! ඉතිරි ටිකත් ගෙදර ගෙනියන්න.'),
 row('andare','Thank you','බොහොම ස්තුතියි මහරජතුමනි!')
 ],sugar_stage='empty')
])
assert all(r['n']!='narrator' for sc in story['scenes'] for r in sc['rows'])
bank=root/'daily_stories.json';stories=json.loads(bank.read_text(encoding='utf-8'))
stories=[s for s in stories if s['id']!=story['id']]+[story]
bank.write_text(json.dumps(stories,ensure_ascii=False,indent=2),encoding='utf-8')
# Add actual acting pauses to the spoken cue timeline, not extra narrator lines.
p=root/'sinhala_dub.py';t=p.read_text()
old="   clips.append(pcm);cursor=end+(.60 if os.environ.get('CARTOON_SINHALA_SPEECH_STYLE')=='natural_review' else .42)"
assert old in t
t=t.replace(old,old+"\n   cursor+=float(getattr(a,'ACTION_PAUSES',{}).get(words,0))",1)
compile(t,str(p),'exec');p.write_text(t)
p=root/'daily_comedy.py';t=p.read_text()
old=" a.OUT=OUT;a.STORY="
assert old in t
t=t.replace(old," a.ACTION_PAUSES={r['en']:r.get('action_pause',0) for sc in story['scenes'] for r in sc['rows']}\n"+old,1)
old=" if sc['env'] in city.KINDS:\n  pass # depth compositor draws the world with the actors together"
assert old in t
t=t.replace(old," if sc.get('sugar_stage'):\n  c.set_source_surface(a.COURT,0,0);c.paint()\n elif sc['env'] in city.KINDS:\n  pass # depth compositor draws the world with the actors together",1)
old=" ps=people(sc,t,cues)\n spectators="
assert old in t
t=t.replace(old," ps=people(sc,t,cues)\n sugar_hands=[]\n if sc.get('sugar_stage'):\n  import sugar_choreography\n  sugar_hands=sugar_choreography.apply(c,sc,ps,t,cues,a.mat,world_point)\n spectators=",1)
old=" if sc['env'] in fairy_world.KINDS:fairy_world.ambient"
assert old in t
t=t.replace(old," for hx,hy,quantity in sugar_hands:\n  for k in range(quantity):ell(c,hx+(k%3-1)*2,hy-3-k//3,1.8,1.2,'#FFF8DF')\n"+old,1)
compile(t,str(p),'exec');p.write_text(t)
print('Sugar script installed: dialogue only, five scenes, physical eating pauses')
