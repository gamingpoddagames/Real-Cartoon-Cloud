"""Check every view and animated state before expensive speech/video rendering."""
import json,os
from pathlib import Path
import cairo,numpy as np
from animal_rigs import draw_animal
names=['elephant','hare','lion','monkey','deer','boar','snake','parrot','tiger','bear','crocodile','peacock']
names=os.environ.get('ANIMAL_REVIEW_SET',','.join(names)).split(',')
views=['right','left','front','rear']
out=Path('rig_preflight');out.mkdir(exist_ok=True)
report={}
for name in names:
 report[name]={}
 for view in views:
  frames=[]
  for t,v,m in [(0,0,0),(.26,65,0),(.61,65,0),(1.35,0,.8)]:
   s=cairo.ImageSurface(cairo.FORMAT_ARGB32,640,480)
   c=cairo.Context(s)
   c.save()
   scale=1.10 if name in ('hare','deer') else 1.30
   draw_animal(c,name,320,260 if name=='parrot' else 410,t,scale,v,m,view)
   c.restore()
   s.flush()
   a=np.frombuffer(bytes(s.get_data()),dtype=np.uint8).reshape(480,s.get_stride()//4,4)[:,:640,3]
   yy,xx=np.where(a>24)
   assert len(xx)>500,(name,view,'empty')
   assert min(xx)>2 and max(xx)<637 and min(yy)>2 and max(yy)<477,(name,view,'clipped',int(min(xx)),int(min(yy)),int(max(xx)),int(max(yy)))
   frames.append(bytes(s.get_data()))
   if t==0:s.write_to_png(str(out/f'{name}_{view}.png'))
  assert len(set(frames))>1,(name,view,'frozen')
  report[name][view]='drawn, framed, changing'
(out/'preflight.json').write_text(json.dumps(report,indent=2))
print('Preflight:',len(names)*len(views),'views; human visual review still required.')
