"""Shared direction hooks for explicitly authored action scenes."""
import pathlib,sys
root=pathlib.Path(sys.argv[1]);p=root/'daily_comedy.py';s=p.read_text()
# Integrate only explicit authored direction, preserving other story choreography.
old=" ps=people(sc,t,cues)"
assert old in s
s=s.replace(old,old+"\n if sc.get('v5_directed'):\n  import sugar_scene_direction\n  sugar_scene_direction.direct(dict(sc,sugar_directed=True),ps,t,cues)",1)
old=" if cta_time is not None:cta.draw(s,*cta_time)"
assert old in s
s=s.replace(old," if sc.get('v5_directed'):\n  import sugar_scene_direction\n  s=sugar_scene_direction.camera(s,dict(sc,sugar_directed=True),ps,t,cues)\n"+old,1)
compile(s,str(p),'exec');p.write_text(s)
