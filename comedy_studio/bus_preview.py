"""Original procedural 2D bus comedy environment preview, no external imagery."""
from PIL import Image, ImageDraw
import math, subprocess, os
W,H=1280,720
def frame(t):
 im=Image.new('RGB',(W,H),'#d9e6e8'); d=ImageDraw.Draw(im)
 def rect(b,c):d.rectangle(b,fill=c)
 def poly(p,c):d.polygon(p,fill=c)
 def line(p,c,w=3):d.line(p,fill=c,width=w)
 def oval(b,c):d.ellipse(b,fill=c)
 for y in range(360):rect((0,y,W,y),(155+y//5,194+y//9,215+y//12))
 rect((0,360,W,720),'#777b78')
 for x in range(0,W,180):
  rect((x,245,x+150,370),'#c5b49a');poly([(x-8,245),(x+75,195),(x+158,245)],'#91604a')
  for q in (20,90):rect((x+q,270,x+q+36,320),'#637778')
 if t<4:
  x=int(-850+min(t/3,1)*1030); y=300
  d.rounded_rectangle((x,y,x+900,y+260),35,fill='#a43e36',outline='#423d38',width=4)
  rect((x+10,y+115,x+890,y+155),'#e4d6b7')
  for i in range(7):
   a=x+25+i*118;d.rounded_rectangle((a,y+20,a+104,y+110),8,fill='#56777f',outline='#d2d5cc',width=4)
   line([(a+10,y+95),(a+80,y+25)],'#91aeb1',3)
  for a in (x+155,x+745):
   oval((a-52,y+210,a+52,y+314),'#252b2e');oval((a-25,y+237,a+25,y+287),'#a4a7a5')
 else:
  rect((0,0,W,H),'#d3c9b5')
  poly([(0,720),(390,350),(890,350),(1280,720)],'#777d7c')
  for x in (30,930):
   for y in (100,260):
    d.rounded_rectangle((x,y,x+320,y+130),12,fill='#779ba6',outline='#eee4d2',width=8)
    line([(x+15,y+115),(x+135,y+12)],'#b3cbd0',5)
  for x in (80,880):
   d.rounded_rectangle((x,400,x+320,565),22,fill='#596e68',outline='#384d49',width=5)
   rect((x+20,560,x+35,680),'#515655');rect((x+285,560,x+300,680),'#515655')
  def person(x,y,shirt,hair,phase):
   oval((x-43,y-185,x+43,y-99),'#b98462');d.arc((x-46,y-190,x+46,y-96),180,355,fill=hair,width=19)
   for a in (-15,15):oval((x+a-3,y-151,x+a+3,y-145),'#302822')
   d.arc((x-13,y-137,x+13,y-119),0,180,fill='#693d35',width=3)
   d.rounded_rectangle((x-48,y-103,x+48,y+10),18,fill=shirt)
   line([(x-40,y-82),(x-62,y-25),(x-25,y-5)],'#b98462',17)
   line([(x+40,y-82),(x+62,y-35+phase),(x+80,y-20+phase)],'#b98462',17)
   for a in (-23,23):line([(x+a,y),(x+a,y+65),(x+a+12,y+110)],'#42494e',24)
  person(285,490,'#786a86','#352c28',0)
  person(650,490,'#476c81','#282724',int(12*math.sin(t*3)))
  bx=400+int(100*min(max(t-7,0),1));by=470+int(120*min(max(t-7,0),1))
  d.rounded_rectangle((bx,by,bx+100,by+70),12,fill='#72543d',outline='#453a30',width=4)
  d.arc((bx+25,by-25,bx+75,by+20),180,360,fill='#453a30',width=6)
 return im
if __name__=='__main__':
 os.makedirs('out',exist_ok=True)
 p=subprocess.Popen(['ffmpeg','-y','-f','rawvideo','-pix_fmt','rgb24','-s','1280x720','-r','30','-i','-','-vf','scale=3840:2160:flags=lanczos','-c:v','libx264','-preset','fast','-pix_fmt','yuv420p','out/bus-preview.mp4'],stdin=subprocess.PIPE)
 for i in range(300):p.stdin.write(frame(i/30).tobytes())
 p.stdin.close()
 if p.wait():raise SystemExit('render failed')
