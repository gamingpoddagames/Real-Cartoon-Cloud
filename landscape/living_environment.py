"""Procedural environment adapter: cached drawings and masked living motion."""
import functools, numpy as np, cv2, math, cairo
import village_scene, stream_scene

SUPPORTED={'field','terraced_paddy','road_front','road_side','jungle','riverbank'}
@functools.lru_cache(maxsize=3)
def prepare(kind,variant):
    is_water=kind in ('jungle','riverbank')
    seed=(42 if is_water else 181)+int(variant)*101
    im=(stream_scene if is_water else village_scene).draw(seed)
    src=cv2.resize(np.asarray(im.convert('RGB'))[:,:,::-1],(1280,720),interpolation=cv2.INTER_AREA)
    y,x=np.mgrid[:720,:1280].astype('float32')
    b,g,r=src.astype('float32').transpose(2,0,1)
    veg=np.clip((g-r-12)/35,0,1)*np.clip((g-b-13)/35,0,1)
    u=np.clip((y/720-490/1080)/(590/1080),0,1)
    cx=(810+390*u+115*np.sin(u*5))*1280/1920
    half=(12+365*u**1.65)*1280/1920
    water=cv2.GaussianBlur(((np.abs(x-cx)<half)*(y>=490/1080*720)*np.clip((b-r-3)/14,0,1)*np.clip((g-r-5)/18,0,1)).astype('float32'),(0,0),1.1) if is_water else np.zeros_like(x)
    veg=cv2.GaussianBlur(veg.astype('float32'),(0,0),1.5)*np.where(y<330,np.clip((350-y)/130,0,1),.35*np.clip((y-330)/390,0,1))*(1-water)
    return src,x,y,veg,water,u

def frame(kind,variant,t):
    src,x,y,veg,water,u=prepare(kind,variant)
    dx=veg*(2.6*np.sin(x*.018+y*.014-t*2.2)+.8*np.sin(y*.05-t*3.7))+water*1.5*np.sin(x*.05+y*.06-t*4)
    dy=veg*.8*np.sin(x*.023-t*2)+water*(2+4*u)*np.sin(y*.15-x*.018-t*5)
    f=cv2.remap(src,(x+dx).astype('float32'),(y+dy).astype('float32'),cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT_101)
    sheen=water*(3*np.sin(y*.18+x*.018-t*6)+2*np.sin(y*.45-x*.02-t*8))
    return np.clip(f.astype('float32')+sheen[...,None],0,255).astype('uint8')

def paint(c,kind,variant,t):
    f=frame(kind,variant,t)
    buf=np.ascontiguousarray(cv2.cvtColor(f,cv2.COLOR_BGR2BGRA))
    surface=cairo.ImageSurface.create_for_data(buf,cairo.FORMAT_RGB24,1280,720)
    c.save();c.set_source_surface(surface);c.paint();c.restore()
