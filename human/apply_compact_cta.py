"""Compact CTA in the upper-right safe area, away from central acting and subtitles."""
import pathlib,sys
p=pathlib.Path(sys.argv[1])/'cartoon_cta.py'
s=p.read_text()
old=" c=cairo.Context(surface);c.set_source_surface(cairo_frame(i,round(p*120)),430,520);c.paint();surface.flush()"
new=""" c=cairo.Context(surface)
 # Original 420x112 artwork canvas at 48% size; visible button <=144x40.
 # Keep the click animation and audio timeline intact.
 c.translate(1058,18);c.scale(.48,.48)
 c.set_source_surface(cairo_frame(i,round(p*120)),0,0)
 c.paint_with_alpha(.92);surface.flush()"""
assert old in s
s=s.replace(old,new,1)
compile(s,str(p),'exec');p.write_text(s)
print('CTA moved from central action area to compact upper-right safe area')
