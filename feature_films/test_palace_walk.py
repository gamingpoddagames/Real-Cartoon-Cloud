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

    def test_court_legs_follow_planted_ankles(self):
        from palace_rig import court_leg
        for k in range(73):
            distance,_=approach(k/24)
            side=max(0,min(1,(70-k)/14))
            for near in (False,True):
                leg=court_leg(distance,near,side,0,0)
                dx,lift,_,supported=profile_foot(distance,near)
                self.assertAlmostEqual(leg.ankle[0],dx)
                self.assertAlmostEqual(leg.ankle[1]+lift,-17-(0 if near else 6*side))
                self.assertEqual(leg.support,supported)
                self.assertLessEqual(dist(leg.knee,leg.ankle),72.001)
                self.assertAlmostEqual(dist(leg.hip,leg.knee),dist(leg.knee,leg.ankle))
                self.assertLess(leg.hip[1],leg.knee[1])
                self.assertLess(leg.knee[1],leg.ankle[1])

    def test_sugar_reaches_lips(self):
        from palace_rig import arm_pose
        from math import sin,cos
        for mouth in ((38,-290),(46,-283),(50,-286)):
            pose=arm_pose(1,False,7.16,0,0,0,1,1,0,mouth)
            a=pose.hand_angle
            sugar=(pose.wrist[0]+29*cos(a)+3*sin(a),
                   pose.wrist[1]+29*sin(a)-3*cos(a))
            self.assertLess(dist(sugar,mouth),.001)
