import unittest
from math import dist
from palace_rig import profile_arm,profile_foot,approach

class SideWalk(unittest.TestCase):
    def test_no_slide(self):
        contacts=[None,None]
        steps=0
        for k in range(73):
            distance,weight=approach(k/24)
            supported=0
            for near in (False,True):
                dx,h,pitch,on=profile_foot(distance,near)
                self.assertGreaterEqual(h,0)
                if on:
                    supported+=1
                    self.assertEqual(h,0)
                    if contacts[near] is not None:
                        self.assertAlmostEqual(contacts[near],distance+dx)
                    elif k: steps+=1
                contacts[near]=distance+dx if on else None
                arm=profile_arm(near,distance/160,weight,1,k/24)
                self.assertAlmostEqual(dist(arm.shoulder,arm.elbow),64)
                self.assertAlmostEqual(dist(arm.elbow,arm.wrist),64)
            self.assertGreaterEqual(supported,1)
        self.assertEqual(steps,4)
        self.assertEqual(approach(3),(320.,0.))

    def test_arm_counter_swing(self):
        for distance in (0,80):
            for near in (True,False):
                arm=profile_arm(near,distance/160,1,1,0)
                dx=profile_foot(distance,near)[0]
                self.assertLess(dx*(arm.wrist[0]-arm.shoulder[0]),0)
