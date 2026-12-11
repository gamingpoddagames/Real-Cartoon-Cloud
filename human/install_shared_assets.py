"""Shared production installer for the approved procedural assets.
Keep authored road and water geometry: never replace a walking lane with water.
"""
import pathlib,sys,shutil
root=pathlib.Path(sys.argv[1]);cloud=pathlib.Path(__file__).resolve().parents[1]
for name in ('living_environment.py','village_scene.py','stream_scene.py'):
 shutil.copy2(cloud/'landscape'/name,root/name)
for name in ('human_walk_v2.py','palace_acting_preview.py','sugar_scene_direction.py'):
 shutil.copy2(cloud/'human'/name,root/name)
shutil.copy2(cloud/'jungle'/'jungle_preview.py',root/'jungle_preview.py')
p=root/'village_vector.py';s=p.read_text()
# Only environments with matching stage geometry may use the new raster.
# Stream art is opt-in for water-only establishing shots, not ground actors.
marker='\n_original_render=render'
if marker in s:s=s[:s.index(marker)]
s+="""
_original_render=render
def render(c,kind,variant,period,t,weather):
 if kind in ('field','terraced_paddy') and period=='day' and weather=='clear':
  from living_environment import paint
  paint(c,kind,variant,t)
 else:
  _original_render(c,kind,variant,period,t,weather)
"""
compile(s,str(p),'exec');p.write_text(s)
# Preserve old road path geometry while providing actual new art in explicitly
# authored establishing shots. No actor placement on unregistered terrain.
p=root/'daily_comedy.py';s=p.read_text()
old=" ps=people(sc,t,cues)"
assert old in s
# New art is used on safe no-actor landscape shots when explicitly authored.
s=s.replace(old," if sc.get('living_establishing') and not sc['cast']:\n  from living_environment import paint\n  paint(c,sc['living_establishing'],0,t)\n"+old,1)
compile(s,str(p),'exec');p.write_text(s)
print('Shared asset library installed; water and road geometry protected')
