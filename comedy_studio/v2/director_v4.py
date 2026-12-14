"""Comedy V4 shot director: 2D camera framing, no 3D, no AI images.
Cut on narrative beats rather than leaving the same static wide shot throughout.
"""
from math import sin

def clamp(v):
    return max(0.,min(1.,v))

def ease(v):
    v=clamp(v)
    return v*v*(3-2*v)

def shot(t):
    # (scale, focus x, focus y, shot name)
    if t < 4.4:
        # Follow the bus arriving. Last 0.8 second: push towards its front door.
        a=ease((t-3.55)/.85)
        zoom=1+.105*a
        fx=640-48*a
        fy=360+44*a
        return zoom,fx,fy,"exterior-arrival"
    if t < 5.95:
        return 1.12,640,397,"two-shot"
    if t < 7.23:
        return 1.37,369,422,"woman-reply"
    if t < 8.43:
        return 1.44,557,518,"bag-reveal"
    return 1.34,375,435,"woman-reaction"

def transform(t):
    zoom,focus_x,focus_y,_=shot(t)
    if t>=4.4:
        # Camera is steadier than the bus; mild, non-rotating vehicle sway.
        shake=0.5*sin(t*4.7)
    else:
        shake=0
    dx=640-zoom*focus_x+shake
    dy=360-zoom*focus_y+shake*.6
    return f"translate({dx:.3f} {dy:.3f}) scale({zoom:.5f})"
