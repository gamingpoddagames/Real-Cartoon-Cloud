"""V8 visual review: contact sheet from REAL rendered frames, no staged pictures.

The six chosen times span the camera grammar: rear-cabin wide, two-shot,
woman reply, bag insert, man's punchline and woman reaction.
"""
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont,ImageStat,ImageChops
from scene import draw_frame
from director_v4 import shot
import speech_sync

ROOT=Path(__file__).resolve().parent
OUT=ROOT/"output"/"v8_contact_sheet.png"

TIMES=(4.85,5.55,6.42,7.62,8.11,9.20)

def build_contact_sheet(path=OUT):
    cell_w,cell_h=640,360
    title_h=42
    canvas=Image.new("RGB",(cell_w*3,(cell_h+title_h)*2),(20,30,36))
    d=ImageDraw.Draw(canvas)
    try: font=ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",18)
    except OSError:font=ImageFont.load_default()
    checks=[]
    voice_manifest=ROOT/"output"/"voice_manifest.json"
    if voice_manifest.is_file():
        speech_sync.install(voice_manifest)
    for index,t in enumerate(TIMES):
        actual=speech_sync.actual_time(t)
        speech_sync.set_frame(actual)
        frame=draw_frame(t,cell_w,cell_h)
        stat=ImageStat.Stat(frame)
        # A blank output, missing fill or monochrome SVG cannot pass.
        if max(stat.stddev)<12:
            raise AssertionError(f"Blank-looking frame at {t}s")
        x=(index%3)*cell_w
        y=(index//3)*(cell_h+title_h)
        canvas.paste(frame,(x,y+title_h))
        label=f"{actual:.2f} s   |   {shot(t)[3]}"
        d.text((x+14,y+11),label,font=font,fill=(241,234,210))
        checks.append(frame)
    for i in range(1,len(checks)):
        diff=ImageChops.difference(checks[i-1],checks[i])
        if diff.getbbox() is None:
            raise AssertionError(f"Unchanged frame {i}")
    path=Path(path)
    path.parent.mkdir(parents=True,exist_ok=True)
    canvas.save(path)
    print(f"V8 visual review sheet: {path}")
    return path

if __name__=="__main__":
    build_contact_sheet()
