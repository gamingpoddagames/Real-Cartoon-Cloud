"""Readable adult character design sheet with proper front, 3/4 and side poses.

Avoid stacking male/female expressions onto one cramped 1280x720 image.
Original fully editable SVG panels plus PNG exports.
"""
from illustrator import human,rect,line,defs,W,H
from html import escape

def make(kind="male"):
    if kind not in ("male","female"):raise ValueError("male/female only")
    top="#547fab" if kind=="male" else "#94465d"
    title="MALE PASSENGER" if kind=="male" else "FEMALE PASSENGER"
    q=[rect(0,0,W,H,"#fff8ec"),rect(20,22,1240,72,"#f0e8dc"),
       f'<text x="43" y="67" font-family="DejaVu Sans" font-size="31" fill="#2d3745" font-weight="bold">REAL CARTOON — {title}</text>',
       f'<text x="45" y="120" font-family="DejaVu Sans" font-size="18" fill="{top}">2D HUMAN ART • character turnaround • expressions • gestures</text>',
       '<path d="M680 146 V680" stroke="#d3c8b7" stroke-width="2"/>']
    for i,(x,view) in enumerate(zip((163,359,550),("front","threequarter","side"))):
        q.append(human(x,650,1.12,kind,view=view,t=.0))
        q.append(f'<text x="{x}" y="687" font-family="DejaVu Sans" font-size="18" fill="#4d5358" text-anchor="middle">{("Front","3/4 view","True side profile")[i]}</text>')
    q.append('<text x="710" y="169" font-family="DejaVu Sans" font-weight="bold" font-size="22" fill="#4b5564">Facial expressions</text>')
    expressions=("neutral","smile","surprised","talk","angry")
    names=("Neutral","Smile","Surprised","Talking","Concerned")
    for i,(expr,name) in enumerate(zip(expressions,names)):
        x=714+i*109
        q.append(f'<svg x="{x}" y="191" width="99" height="116" viewBox="-54 -355 108 124">{human(0,0,1,kind,expression=expr)}</svg>')
        q.append(f'<text x="{x+50}" y="325" font-family="DejaVu Sans" font-size="14" fill="#514e4b" text-anchor="middle">{escape(name)}</text>')
    q.append(line(710,351,1224,351,"#dad2c7",2))
    q.append('<text x="711" y="385" font-family="DejaVu Sans" font-weight="bold" font-size="22" fill="#4b5564">Full-body gestures</text>')
    poses=("stand","wave","talk","rail")
    labels=("Neutral","Wave","Explaining","Holding rail")
    for i,(pose,label) in enumerate(zip(poses,labels)):
        x=715+i*128
        q.append(f'<svg x="{x}" y="403" width="121" height="240" viewBox="-100 -375 200 380">{human(0,0,1,kind,pose=pose,t=.25)}</svg>')
        q.append(f'<text x="{x+60}" y="676" font-family="DejaVu Sans" font-size="13" fill="#514e4b" text-anchor="middle">{escape(label)}</text>')
    return '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1280 720" width="1280" height="720">'+defs()+''.join(q)+'</svg>'

if __name__=="__main__":
    import argparse
    from pathlib import Path
    from illustrator import render_png
    p=argparse.ArgumentParser()
    p.add_argument("kind",choices=["male","female"])
    p.add_argument("--output",required=True)
    p.add_argument("--svg",required=True)
    a=p.parse_args()
    svg=make(a.kind)
    dest=Path(a.svg);dest.parent.mkdir(parents=True,exist_ok=True)
    dest.write_text(svg,encoding="utf-8")
    render_png(svg,a.output)
    print("Produced",dest,a.output)
