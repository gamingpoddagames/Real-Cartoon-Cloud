"""Deterministic quality checks; visual approval remains manual."""
import math,json
from pathlib import Path
class Supervisor:
    def __init__(self):
        self.errors={};self.frames=0;self.previous={}
    def issue(self,code,detail):
        entry=self.errors.setdefault(code,{'count':0,'example':detail})
        entry['count']+=1
    def scene(self,sc):
        for route in sc.get('gami_routes',[]):
            if route['role'] not in sc['cast']:self.issue('missing_actor',route['role'])
            if not 0<=route['line']<len(sc['rows']):self.issue('missing_cue',route['line'])
        for event in sc.get('comedy',[]):
            if event['action'] in ('fall','roll'):self.issue('paused_action',event['action'])
    def pose(self,role,p,t,scene):
        self.frames+=1
        for name in ('head','neck','shoulder','hip'):
            if not all(math.isfinite(v) for v in p[name]):self.issue('invalid_joint',name)
        scale=p['scale'];width=p['body_width']
        if not 0<scale<4 or not 0<width<3:self.issue('invalid_scale',role)
        yaw=p.get('gami_yaw',p['yaw'])
        if abs((yaw-p['yaw']+180)%360-180)>23:self.issue('orientation_mismatch',role)
        for group,lengths in [('arms',(38,38)),('legs',(40,38))]:
            for i,limb in enumerate(p[group]):
                for a,b,target in [('root','joint',lengths[0]),('joint','end',lengths[1])]:
                    d=math.dist(limb[a],limb[b])
                    if abs(d-target)>3:self.issue('bone_length',{'role':role,'limb':group,'length':round(d,2)})
                if group=='legs':
                    x,y=limb['foot'];world=(p['x']+(x-p['x'])*scale*width,p['y']+(y-p['y'])*scale)
                    key=(scene,role,i);old=self.previous.get(key)
                    planted=limb.get('planted',False)
                    if old and planted and old[2] and 0<t-old[0]<.15 and p.get('motion') in ('walk','run','depth_walk'):
                        if math.dist(world,old[1])>4:self.issue('foot_slide',{'role':role,'scene':scene,'time':round(t,3),'limb':i,'pixels':round(math.dist(world,old[1]),2)})
                    self.previous[key]=(t,world,planted)
    def guidance(self):
        rules={
            'missing_actor':('Script Director','Resolve character registry and scene cast'),
            'missing_cue':('Script Director','Bind action to an existing dialogue cue'),
            'paused_action':('Acting Director','Remove fall or roll until gait is approved'),
            'invalid_joint':('Motion Director','Reject non-finite pose and inspect IK input'),
            'invalid_scale':('Design Director','Use identical valid scale for IK and painting'),
            'orientation_mismatch':('Design Director','Derive head and torso from skeleton yaw'),
            'bone_length':('Motion Director','Restore fixed-length IK; inspect model proportions'),
            'foot_slide':('Motion Director','Inspect planted world contact and scale consistency')}
        return [dict(issue=k,owner=rules[k][0],instruction=rules[k][1],count=v['count']) for k,v in self.errors.items()]
    def save(self):
        Path('feature_output').mkdir(exist_ok=True)
        Path('feature_output/gami_quality.json').write_text(json.dumps({'frames_checked':self.frames,'issues':self.errors,'numeric_status':'review_required' if self.errors else 'pass','visual_status':'unreviewed','correction_queue':self.guidance(),'release_approved':False},indent=2))
