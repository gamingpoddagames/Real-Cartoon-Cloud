"""Offline artwork backends. No paid API. Requires user-installed model for AI."""
import argparse,json,time,subprocess,urllib.request,urllib.parse,struct
from pathlib import Path
SCENES={
 'tea_shop':'Sri Lankan open tea shop with kettle, snack jars and timber counter',
 'forest':'Sri Lankan forest interior with vines and a rocky brook',
 'school':'Sri Lankan village school with courtyard and gate',
 'field':'flooded Sri Lankan rice paddies, raised curved earthen bunds, rice seedlings, coconut palms, banana groves, forested hills',
 'mud_house':'traditional Sri Lankan clay house with thatched roof, veranda, swept earthen courtyard, clay pots, tropical garden',
 'poor':'small weathered wattle and daub cottage, humble swept yard, woven fence, banana plants',
 'road_side':'winding rural Sri Lankan dirt road, distant clay houses, lush tropical trees and roadside grasses',
 'road_front':'wide village footpath, shaded trees, distant cottages, open foreground',
 'well':'traditional circular stone village well with wooden pulley, rope, water pots, shaded clearing',
 'market':'rural open air market, wooden stalls, woven baskets of vegetables and fruit, tropical trees',
 'hut_inside':'interior of traditional Sri Lankan clay cottage, timber rafters, woven mats, clay pots, open doorway'
}
STYLE='Hand painted 2D animated film background, detailed organic foliage, natural atmospheric perspective, warm daylight, coherent landscape composition, eye level camera, open lower foreground for animated characters, no people, no text, no watermark'
def request(base,path,payload=None):
    req=urllib.request.Request(base+path,data=None if payload is None else json.dumps(payload).encode(),headers={'Content-Type':'application/json'})
    with urllib.request.urlopen(req,timeout=60) as r:return r.read()
def graph(scene,checkpoint,seed,low_vram=False):
    def node(cls,**inputs):return {'class_type':cls,'inputs':inputs}
    return {'1':node('CheckpointLoaderSimple',ckpt_name=checkpoint),
      '2':node('CLIPTextEncode',clip=['1',1],text=STYLE+', '+SCENES[scene]),
      '3':node('CLIPTextEncode',clip=['1',1],text='people, characters, letters, watermark, flat geometric shapes, floating trees, distorted buildings'),
      '4':node('EmptyLatentImage',width=512 if low_vram else 1280,height=288 if low_vram else 720,batch_size=1),
      '5':node('KSampler',model=['1',0],positive=['2',0],negative=['3',0],latent_image=['4',0],seed=seed,steps=20 if low_vram else 28,cfg=6.5,sampler_name='dpmpp_2m',scheduler='karras',denoise=1.0),
      '6':node('VAEDecodeTiled',samples=['5',0],vae=['1',2],tile_size=256,overlap=64) if low_vram else node('VAEDecode',samples=['5',0],vae=['1',2]),
      '7':node('SaveImage',images=['6',0],filename_prefix='gami/'+scene)}
def validate(data):
    if data[:8]!=b'\x89PNG\r\n\x1a\n' or len(data)<33:raise ValueError('Invalid PNG')
    if struct.unpack('>II',data[16:24])!=(1280,720):raise ValueError('Wrong artwork dimensions')
def comfy(base,scene,checkpoint,seed,low_vram=False):
    prompt=graph(scene,checkpoint,seed,low_vram)
    if low_vram:
        prompt['8']={'class_type':'ImageScale','inputs':{'image':['6',0],'upscale_method':'lanczos','width':1280,'height':720,'crop':'disabled'}}
        prompt['7']['inputs']['images']=['8',0]
    pid=json.loads(request(base,'/prompt',{'prompt':prompt}))['prompt_id']
    deadline=time.monotonic()+1800
    while time.monotonic()<deadline:
        record=json.loads(request(base,'/history/'+pid)).get(pid)
        if record:
            if record.get('status',{}).get('status_str')=='error':raise RuntimeError(str(record['status']))
            images=record.get('outputs',{}).get('7',{}).get('images',[])
            if images:return request(base,'/view?'+urllib.parse.urlencode(images[0]))
        time.sleep(2)
    raise TimeoutError(scene)
def main():
    p=argparse.ArgumentParser();p.add_argument('--backend',choices=['comfy','inkscape'],required=True);p.add_argument('--output',type=Path,required=True);p.add_argument('--svg-dir',type=Path);p.add_argument('--server',default='http://127.0.0.1:8188');p.add_argument('--checkpoint');p.add_argument('--seed',type=int,default=1927);p.add_argument('--scenes',nargs='+',choices=list(SCENES),default=list(SCENES));p.add_argument('--low-vram',action='store_true');a=p.parse_args()
    if a.backend=='comfy' and not a.checkpoint:p.error('--checkpoint is required')
    if a.backend=='inkscape' and not a.svg_dir:p.error('--svg-dir is required')
    a.output.mkdir(parents=True,exist_ok=True)
    for i,scene in enumerate(a.scenes):
        target=a.output/(scene+'.png');tmp=a.output/(scene+'.tmp.png')
        try:
            if a.backend=='comfy':tmp.write_bytes(comfy(a.server.rstrip('/'),scene,a.checkpoint,a.seed+i,a.low_vram))
            else:subprocess.run(['inkscape',str(a.svg_dir/(scene+'.svg')),'--export-type=png','--export-width=1280','--export-height=720','--export-filename='+str(tmp)],check=True)
            validate(tmp.read_bytes());tmp.replace(target)
        finally:tmp.unlink(missing_ok=True)
    (a.output/'artwork_manifest.json').write_text(json.dumps({'backend':a.backend,'checkpoint':a.checkpoint,'seed':a.seed,'scenes':a.scenes},indent=2))
if __name__=='__main__':main()
