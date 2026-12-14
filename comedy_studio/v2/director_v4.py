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
    # Spatially consistent 2D edit: wide right-hand-driver view only once,
    # then cut to the cross-aisle two-shot. No artificial zoom into the driver.
    if t < 4.4:
        return 1.0, 640, 360, "exterior-arrival"
    if t < 5.12:
        return 1.0, 640, 360, "interior-establish"
    if t < 5.95:
        return 1.04, 640, 362, "two-shot"
    if t < 7.23:
        return 1.14, 550, 402, "woman-reply"
    if t < 8.43:
        return 1.12, 565, 469, "bag-reveal"
    return 1.14, 552, 412, "woman-reaction"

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
