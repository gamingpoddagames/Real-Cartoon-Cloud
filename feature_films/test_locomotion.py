"""Run python3 -m unittest test_locomotion from feature_films."""
import unittest
from math import hypot
from locomotion import BUILDS, footfall, joint, pose, walk

class MotionTest(unittest.TestCase):
    def test_world_foot_stays_fixed_on_support(self):
        for name,build in BUILDS.items():
            for direction in (-1,1):
                for scale in (.7,1,1.5):
                    for leg in (0,1):
                        previous=None
                        for frame in range(301):
                            distance=build.stride*frame/100
                            x,h,contact=pose(name,distance,1).feet[leg]
                            world=direction*(distance+x)*scale
                            self.assertGreaterEqual(h,0)
                            if contact:
                                self.assertEqual(h,0)
                                if previous is not None:
                                    self.assertAlmostEqual(previous,world)
                            previous=world if contact else None

    def test_air_and_landing(self):
        for name,b in BUILDS.items():
            self.assertGreater(footfall(b.stride*(1+b.stance)/2,b.stride,b.stance,b.lift)[1],0)
            self.assertEqual(pose(name,0,1).feet,pose(name,b.stride,1).feet)
        self.assertTrue(all(h>0 for _,h,_ in pose('rabbit',65,1).feet))

    def test_idle_and_depth(self):
        for name in BUILDS:
            self.assertEqual(pose(name,0),pose(name,70))
        self.assertEqual(walk(3,0),(0,0))
        self.assertEqual(walk(2,95,depth=True)[0],0)

    def test_world_speed(self):
        for v in (15,70,170):
            for scale in (.8,1.5):
                x0,_=walk(0,v/scale)
                dx,dy=walk(.1,v/scale)
                self.assertEqual(dy,0)
                self.assertAlmostEqual(x0*scale,v*.1+dx*scale)

    def test_joint_lengths(self):
        x,y=joint((1,3),(1,51),32)
        self.assertAlmostEqual(hypot(x-1,y-3),32)
        self.assertAlmostEqual(hypot(x-1,y-51),32)
        self.assertEqual(joint((0,0),(0,80),30),(0,40))

if __name__=='__main__':
    unittest.main()
