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
    """V8 editor shots grounded to the physically modelled 2D bus.

    The old V7 1.14x cut barely showed people's expressions. These are true
    close-ups on their faces, hands and the seat, NOT a zoom into the driver.
    All frames are 16:9 and keep environmental context at important beats.
    """
    if t < 4.4:
        return 1.0,640,360,"exterior-arrival"
    if t < 5.12:
        return 1.0,640,360,"interior-establish"
    if t < 5.96:
        return 1.30,565,429,"two-shot"
    if t < 7.23:
        return 1.94,350,465,"woman-reply"
    if t < 7.86:
        return 1.88,425,525,"bag-reveal"
    if t < 8.43:
        return 1.96,786,475,"man-question"
    return 1.90,382,469,"woman-reaction"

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
