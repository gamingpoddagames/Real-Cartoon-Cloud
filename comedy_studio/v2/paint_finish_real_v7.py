"""Real Look V7 post-process: restrained photographic lighting for original 2D art.

Material/light treatment is not a photo replacement. It preserves clean hand-
drawn silhouettes and uses cached deterministic spatial shading (no flicker).
"""
from functools import lru_cache
from math import sqrt
from random import Random
from PIL import Image,ImageChops,ImageEnhance

@lru_cache(maxsize=4)
def _lightmap(w,h):
    # Low-res physical light falloff, smooth upscale. Bright window-side key
    # and gentle ambient occlusion at the bottom of the cabin.
    sw,sh=96,54
    light=Image.new("RGB",(sw,sh))
    pixels=light.load()
    for y in range(sh):
        for x in range(sw):
            dx=(x/sw-.57)/.82
            dy=(y/sh-.39)/.8
            d=sqrt(dx*dx+dy*dy)
            vign=max(0,min(1,1-d))
            sun=max(0,min(1,.75-(x/sw-.82)**2*1.5-(y/sh-.19)**2*.6))
            r=int(max(0,min(255,228+18*vign+10*sun)))
            g=int(max(0,min(255,225+15*vign+8*sun)))
            b=int(max(0,min(255,222+12*vign+5*sun)))
            pixels[x,y]=(r,g,b)
    return light.resize((w,h),Image.Resampling.BICUBIC)

@lru_cache(maxsize=4)
def _grain(w,h):
    # One deterministic fixed seed per dimensions avoids flickering noise.
    r=Random(1479)
    tile=Image.new("L",(128,128))
    tile.putdata([max(0,min(255,127+r.randint(-17,17))) for _ in range(128*128)])
    tiled=Image.new("L",(w,h))
    for yy in range(0,h,128):
        for xx in range(0,w,128):
            tiled.paste(tile,(xx,yy))
    return Image.merge("RGB",(tiled,tiled,tiled))

def finish(image,t=0):
    if image.mode!="RGB": image=image.convert("RGB")
    w,h=image.size
    light=ImageChops.multiply(image,_lightmap(w,h))
    image=Image.blend(image,light,.19)
    image=ImageEnhance.Color(image).enhance(1.055)
    image=ImageEnhance.Contrast(image).enhance(1.035)
    # The blend is extremely restrained; avoids coarse faux-film grit.
    grain=ImageChops.overlay(image,_grain(w,h))
    image=Image.blend(image,grain,.036)
    return image
