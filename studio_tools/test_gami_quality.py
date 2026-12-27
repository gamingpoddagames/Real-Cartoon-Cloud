import unittest
from gami_quality import Supervisor
class QualityTests(unittest.TestCase):
    def test_scene(self):
        s=Supervisor()
        s.scene({'cast':['farmer'],'rows':[{}],'gami_routes':[{'role':'missing','line':2}],'comedy':[{'action':'fall'}]})
        self.assertEqual(set(s.errors),{'missing_actor','missing_cue','paused_action'})
    def test_pose(self):
        s=Supervisor()
        arm={'root':(0,0),'joint':(0,38),'end':(0,76)}
        leg={'root':(0,0),'joint':(0,40),'end':(0,78),'foot':(0,88),'planted':True}
        p=dict(head=(0,0),neck=(0,10),shoulder=(0,20),hip=(0,40),scale=1,body_width=1,yaw=90,gami_yaw=0,arms=[arm,arm],legs=[leg,leg],x=0,y=0,motion='walk')
        s.pose('farmer',p,0,1)
        self.assertIn('orientation_mismatch',s.errors)
        p['x']=10;p['legs']=[dict(leg,foot=(10,88))]*2
        s.pose('farmer',p,.04,1)
        self.assertIn('foot_slide',s.errors)
    def test_placement(self):
        from gami_animals import reserve,layout,box,BOUNDS,overlaps
        from gami_life import layout as life
        sc={'env':'mud_house','cast':['farmer','mother'],'positions':[550,730]}
        occupied=reserve(sc)
        animals=layout(sc,occupied)
        extras=life(sc,occupied)
        self.assertIn('cow',[a[0] for a in animals])
        self.assertIn('goat',[a[0] for a in animals])
        self.assertIn('dog',[a[0] for a in animals])
        self.assertGreaterEqual(len(extras),2)
        self.assertTrue(all(not overlaps(a,b) for i,a in enumerate(occupied) for b in occupied[i+1:]))
    def test_reserve_route(self):
        from gami_animals import reserve,layout
        sc={'env':'field','cast':['farmer'],'positions':[550],
            'gami_routes':[{'from':[850,625],'to':[1130,625]}]}
        self.assertNotIn('cow',[a[0] for a in layout(sc,reserve(sc))])


class FieldContactTests(unittest.TestCase):
    def test_hand_contact(self):
        import sys
        from pathlib import Path
        from unittest.mock import patch
        source=Path(__file__).resolve().parents[2]/"cartoon"/"forest2d"
        with patch.object(sys,"path",[str(source),*sys.path]):
            self.check_rig()

    def check_rig(self):
        from motion import pose
        from gami_art import field_pose,hoe
        from gami_world import bund_y
        for yaw in (0,90,180,270):
            for frame in range(168):
                t=frame/24
                p=pose(550,625,yaw,yaw,t)
                p=field_pose(p,True,t,[])
                hoe(p)
                x,y,dx,dy,_=p['hoe']
                self.assertAlmostEqual(dx*dx+dy*dy,1.)
                if t<2.5:self.assertAlmostEqual(p['y'],bund_y(550))
                if t>4:self.assertEqual(len(p['hand_poses']),2)
                for index in p['hand_poses']:
                    hx,hy=p['arms'][index]['end']
                    self.assertAlmostEqual((hx-x)*dy-(hy-y)*dx,0.)
                    self.assertTrue(0<=(x-hx)*dx+(y-hy)*dy<=148)
if __name__=='__main__':unittest.main()
