"""Generate a YouTube thumbnail using the very same jungle world and animal rigs."""
import os
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
from jungle_animals import jungle_world
from animal_rigs import draw_animal
from rabbit_rig import rabbit
def make_thumbnail(root,story):
 root=Path(root)
 s,c=jungle_world(4,2.8)
 # Composition: lead characters are large and separated, not an unrelated AI image.
 draw_animal(c,'elephant',1030,640,2.8,1.54,0,0,'left')
 draw_animal(c,'deer',650,635,2.8,1.85,0,0,'left')
 rabbit(c,280,644,2.8,1.8,0,0,'right',q=0)
 draw_animal(c,'parrot',460,280,2.8,1.65,60,0,'right')
 s.flush();s.write_to_png(str(root/'thumbnail_source.png'))
 im=Image.open(root/'thumbnail_source.png').convert('RGB')
 # Use English display title, matching the user's channel thumbnail style.
 d=ImageDraw.Draw(im,'RGBA')
 for y in range(190):
  d.line((0,y,1280,y),fill=(10,26,16,int(195*(1-y/190)**1.2)))
 font=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',71)
 d.text((640,77),'THE LOST DEER',font=font,anchor='mm',fill='#FFE47B',stroke_width=4,stroke_fill='#192c24')
 sub=ImageFont.truetype(os.environ['CARTOON_SINHALA_FONT'],35,layout_engine=ImageFont.Layout.RAQM)
 d.text((640,145),story['title'],font=sub,anchor='mm',fill='#ffffff',stroke_width=2,stroke_fill='#233b2b',language='si')
 im.save(root/'thumbnail.jpg',quality=94,optimize=True)
 assert (root/'thumbnail.jpg').stat().st_size<2000000
