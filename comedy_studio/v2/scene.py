"""Comedy Studio V2: original vector bus-comedy scene compositor and subtitle renderer."""
from io import BytesIO
from pathlib import Path
import json
import math

import cairosvg
from PIL import Image, ImageDraw, ImageFont
from backgrounds import background
from vehicles import bus
from characters import cast
from living_world import exterior_back, exterior_front, interior_back, interior_front, finish_grade

ROOT=Path(__file__).resolve().parent
DEFAULT_STORY=ROOT/"story.json"


def read_story(path=DEFAULT_STORY):
    with open(path,"r",encoding="utf-8") as f:
        data=json.load(f)
    assert data.get("title") and isinstance(data.get("dialogue"),list), "invalid story data"
    return data


def scene_svg(t):
    exterior = t < 4.4
    mode = "exterior" if exterior else "interior"
    # A slow camera push-in on the interior gives some depth without spurious rotations.
    if exterior:
        # Painterly perspective: distance and pedestrians behind bus; light foreground
        # detail in front. The bus remains the last principal actor on the street.
        parallax=2.2*math.sin(t*.53)
        art=(
            background(mode,t)
            +f'<g transform="translate({parallax:.2f} 0)">'+exterior_back(t)+'</g>'
            +cast(mode,t)
            +bus(t)
            +exterior_front(t)
        )
    else:
        # Human-sized bus vibration only: no full-body rotation or camera flipping.
        zoom=1+min(.032,max(0,(t-4.4)*.005))
        vibration=0.75*math.sin(t*6.7)+0.4*math.sin(t*11.2)
        tx=-640*(zoom-1)
        ty=-350*(zoom-1)+vibration
        art=background(mode,t)+interior_back(t)+cast(mode,t)+interior_front(t)
        art=f'<g transform="translate({tx:.2f},{ty:.2f}) scale({zoom:.5f})">{art}</g>'
    art+=finish_grade(t)
    return (
        '<svg xmlns="http://www.w3.org/2000/svg" width="1280" height="720" viewBox="0 0 1280 720">'
        +art+'</svg>'
    )


def sinhala_font(size):
    options=[
        "/usr/share/fonts/truetype/noto/NotoSansSinhala-Regular.ttf",
        "/usr/share/fonts/truetype/noto/NotoSansSinhalaUI-Regular.ttf",
        "C:/Windows/Fonts/iskpota.ttf",
        "C:/Windows/Fonts/Nirmala.ttf",
    ]
    for name in options:
        if Path(name).exists():
            try: return ImageFont.truetype(name,size)
            except OSError: pass
    return None


def draw_frame(t,width=1280,height=720,story=None):
    story=story or read_story()
    png=cairosvg.svg2png(bytestring=scene_svg(t).encode("utf-8"),output_width=width,output_height=height)
    img=Image.open(BytesIO(png)).convert("RGB")
    # Sinhala subtitle only if a Sinhala-capable font is installed: never output missing-glyph boxes.
    line=next((entry for entry in story["dialogue"] if entry["start"]<=t<entry["end"]),None)
    font=sinhala_font(max(20,round(31*width/1280)))
    if line and font:
        d=ImageDraw.Draw(img,"RGBA")
        bar_top=int(height*.89)
        d.rounded_rectangle((int(width*.06),bar_top,int(width*.94),int(height*.981)),
                            radius=15,fill=(15,32,33,216))
        label=str(line.get("speaker",""))
        speaker_font=sinhala_font(max(15,round(19*width/1280))) or font
        d.text((int(width*.092),bar_top+4),label,font=speaker_font,fill=(228,190,118,255))
        d.text((int(width*.092),bar_top+int(25*height/720)),str(line["text"]),
               font=font,fill=(255,252,241,255),stroke_width=1,stroke_fill=(22,34,30,255))
    return img


if __name__=="__main__":
    root=ROOT/"output"
    root.mkdir(parents=True,exist_ok=True)
    for time,name in [(3.6,"bus_street.png"),(6.4,"bus_interior.png")]:
        draw_frame(time).save(root/name)
        print(root/name)
