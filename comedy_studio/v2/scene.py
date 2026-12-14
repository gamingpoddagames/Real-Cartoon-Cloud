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
from director_v4 import transform
from living_world import exterior_back, exterior_front, interior_back, interior_front, finish_grade

ROOT=Path(__file__).resolve().parent
DEFAULT_STORY=ROOT/"story.json"


def read_story(path=DEFAULT_STORY):
    with open(path,"r",encoding="utf-8") as f:
        data=json.load(f)
    assert data.get("title") and isinstance(data.get("dialogue"),list), "invalid story data"
    return data


def scene_svg(t):
    """A staged 2D camera: outside for bus arrival; inside for the story.

    V3 rebuild is isolated: the older V2 helper modules remain in the repo,
    so existing Andare/Jungle and former previews are not touched.
    """
    from cinematic_v3 import defs, street, hero_bus, interior, shading
    if t < 4.4:
        world = street(t) + hero_bus(t)
    else:
        world = interior(t)
    return (
        '<svg xmlns="http://www.w3.org/2000/svg" width="1280" height="720"'
        ' viewBox="0 0 1280 720">'
        + defs() + '<g transform="' + transform(t) + '">' + world + '</g>' + shading() + '</svg>'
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
    # Large, legible captions with shot-safe margins and dialogue word wrapping.
    subtitle_size=max(23,round(40*width/1280))
    font=sinhala_font(subtitle_size)
    if line and font:
        d=ImageDraw.Draw(img,"RGBA")
        text=str(line["text"])
        max_text_width=int(width*.82)
        words=text.split()
        rows=[]
        current=""
        for word in words:
            candidate=(current+" "+word).strip()
            if current and d.textbbox((0,0),candidate,font=font)[2]>max_text_width:
                rows.append(current)
                current=word
            else:
                current=candidate
        if current:
            rows.append(current)
        # Keep captions inside a strict two-row bottom-safe region.
        while (len(rows)>2 or any(d.textbbox((0,0),r,font=font)[2]>max_text_width for r in rows)) and subtitle_size>18:
            subtitle_size-=1
            font=sinhala_font(subtitle_size) or font
            rows=[]
            current=""
            for word in words:
                candidate=(current+" "+word).strip()
                if current and d.textbbox((0,0),candidate,font=font)[2]>max_text_width:
                    rows.append(current)
                    current=word
                else:
                    current=candidate
            if current:
                rows.append(current)
        bar_top=int(height*.79)
        bar_bottom=int(height*.977)
        d.rounded_rectangle((int(width*.064),bar_top,int(width*.937),bar_bottom),
                            radius=max(9,round(width*.012)),fill=(11,28,34,228))
        speaker_font=sinhala_font(max(17,round(25*width/1280))) or font
        sx=int(width*.087)
        d.text((sx,bar_top+int(height*.012)),str(line.get("speaker","")),
               font=speaker_font,fill=(238,194,111,255))
        first_y=bar_top+int(height*.053)
        spacing=max(20,round(subtitle_size*1.15))
        for i,row_text in enumerate(rows[:2]):
            d.text((sx+1,first_y+i*spacing+2),row_text,font=font,
                   fill=(14,24,27,255),stroke_width=2,stroke_fill=(14,24,27,255))
            d.text((sx,first_y+i*spacing),row_text,font=font,
                   fill=(255,253,242,255),stroke_width=1,stroke_fill=(27,43,44,255))
    return img


if __name__=="__main__":
    root=ROOT/"output"
    root.mkdir(parents=True,exist_ok=True)
    for time,name in [(3.6,"bus_street.png"),(6.4,"bus_interior.png")]:
        draw_frame(time).save(root/name)
        print(root/name)
