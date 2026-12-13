"""Review the existing cast, not replacement characters. 2D vector only."""
import math,subprocess,shutil
from pathlib import Path
import cairo
from motion import pose,ease
from stage import reach,VIEWS
import heritage_routes
import heritage_people
import body_repair_2d as repair
import imageio_ffmpeg
repair.install()
OUT=Path('body_review');OUT.mkdir(exist_ok=True)
FPS=24
roles=['andare','farmer','wife','villager','king']
def actor(role,t,x,y,view,action):
 yaw=VIEWS[view];p=pose(x,y,yaw,yaw,t)
 if action=='walk':
  target=(x+180*(1 if view=='right' else -1),y)
  p=heritage_routes.at(t,(x,y),[(0,2.5,'walk',target)],view)
 p.update(view=p.get('view',view),head_view=p.get('view',view),royal=role=='king',design_role=role,face_time=t,appearance={},mouth=.2+.16*math.sin(t*11),happy=.55,body_width=1,scale=1)
 if action in ('raise','belly','head'):
  u=ease(t,0,.6)*(1-ease(t,2.1,2.6))
  sx,sy=p['shoulder'];hx,hy=p['head'];sg=-1 if view=='left' else 1;i=0 if sg<0 else 1
  target=(hx+sg*43,hy-14) if action=='raise' else (sx+sg*10+7*math.cos(t*7),sy+42+4*math.sin(t*7)) if action=='belly' else (hx+sg*22,hy-5)
  reach(p,i,target,u);p['hand_poses']={i:'open'}
 p=repair.safe_pose(p)
 return p
def draw(t,still=False):
 s=cairo.ImageSurface(cairo.FORMAT_RGB24,1280,720);c=cairo.Context(s)
 c.set_source_rgb(.91,.88,.81);c.paint()
 c.set_source_rgb(.77,.73,.63);c.rectangle(0,620,1280,100);c.fill()
 shot=min(3,int(t/2.8));u=t-shot*2.8
 action=['walk','raise','belly','head'][shot]
 # Front and both profiles; same five existing characters in every panel.
 for j,role in enumerate(roles):
  view=['right','left','front','right','front'][j] if shot else 'right'
  x=132+j*253-(90 if shot==0 else 0)
  p=actor(role,u,x,620,view,action)
  c.save();c.translate(p['x'],p['y']);c.scale(2.05,2.05);c.translate(-p['x'],-p['y'])
  heritage_people.draw(c,p,role);c.restore()
  c.set_source_rgb(.22,.20,.16);c.select_font_face('Sans',cairo.FONT_SLANT_NORMAL,cairo.FONT_WEIGHT_BOLD);c.set_font_size(21)
  c.move_to(85+j*253,675);c.show_text(role.capitalize())
 c.set_source_rgb(.20,.19,.15);c.set_font_size(27);c.move_to(28,45);c.show_text(['Walking / same original cast','Raise arm / clear face','Belly gesture / natural elbow','Head gesture / collision-safe'][shot])
 s.flush();return s
ff=shutil.which('ffmpeg') or imageio_ffmpeg.get_ffmpeg_exe()
dst=OUT/'Original-2D-Cast-Body-Review.mp4'
proc=subprocess.Popen([ff,'-v','error','-y','-f','rawvideo','-pixel_format','bgr0','-video_size','1280x720','-framerate',str(FPS),'-i','-','-vf','setsar=1,setdar=16/9','-c:v','libx264','-preset','fast','-crf','20','-pix_fmt','yuv420p','-movflags','+faststart',str(dst)],stdin=subprocess.PIPE)
for j in range(round(11.2*FPS)):
 s=draw(j/FPS);data=bytes(s.get_data());assert proc.stdin.write(data)==len(data)
proc.stdin.close();assert proc.wait()==0
for i in range(4):draw(i*2.8+1.35).write_to_png(str(OUT/f'pose_{i}.png'))
subprocess.run([ff,'-v','error','-xerror','-i',str(dst),'-f','null','-'],check=True)
print('Original 2D cast review verified',dst.stat().st_size)
