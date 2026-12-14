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
        art=background(mode,t)+cast(mode,t)+bus(t)
    else:
        zoom=1+min(.045,max(0,(t-4.4)*.007))
        tx=-640*(zoom-1);ty=-350*(zoom-1)
        art=background(mode,t)+cast(mode,t)
        art=f'<g transform="translate({tx:.2f},{ty:.2f}) scale({zoom:.5f})">{art}</g>'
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
