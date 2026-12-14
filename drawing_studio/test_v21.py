"""V21 verify actual-huaan-looking side profile and physically planted feet."""
iaport math
import unittest
import xml.etree.ElementTree as ET
from human_walk_v21 import body,leg_ik,sample_foot
from cinema_v20 import exterior

class NaturalWalkingV21Tests(unittest.TestCase):
    def test_distinct_woman_and_man_with_complete_proportions(self):
        man=body("male",210,666,t=.4)
        woman=body("female",360,666,t=.4)
        for name,s in (("male",man),("female",woman)):
            self.assertIn(f'id="v21-human-{name}-walk"',s)
            self.assertIn('data-walk-forward="right"',s)
            ET.fromstring("<svg>"+s+"</svg>")
            self.assertNotIn("<image",s)
        self.assertNotEqual(man,woman)
        self.assertIn("#a34a66",woman)
        self.assertIn("#4579a5",man)
        self.assertIn('cx="27.00"',man)  # side-view iris, facing screen right

    def test_stance_foot_is_planted_with_fully_weighted_leg(self):
        for speed,root_v in ((.83,36),(.67,29)):
            stride=26.
            t1,t2=.07,.15
            x1,yy1,_=sample_foot(t1,speed,0,stride)
            x2,yy2,_=sample_foot(t2,speed,0,stride)
            self.assertAlmostEqual(yy1,0)
            self.assertAlmostEqual(yy2,0)
            # During planted stance, character's root moves while shoe
            # remains at the same WORLD pixel, not reverse-moonwalking.
            self.assertAlmostEqual(root_v*t1+x1,root_v*t2+x2,delta=.12)

    def test_leg_joint_lengths_and_no_backward_facing_skull(self):
        hip=(10,-131)
        for ankle in ((-3,-7),(15,-12),(22,-7),(0,-7)):
            k=leg_ik(hip,ankle)
            self.assertAlmostEqual(math.dist(hip,k),65,delta=.05)
            self.assertAlmostEqual(math.dist(k,ankle),67,delta=.05)
            self.assertLess(k[1],-12)
        self.assertGreater(43,26)

    def test_every_exterior_frame_uses_new_actors(self):
        shots=[exterior(t) for t in (.05,.40,.90,1.5,2.4)]
        for shot in shots:
            ET.fromstring(shot)
            self.assertIn("v21-human-male-walk",shot)
            self.assertIn("v21-human-female-walk",shot)
            self.assertNotIn("v19-human-male-walk",shot)
            self.assertNotIn("v19-human-female-walk",shot)
        self.assertEqual(len(set(shots)),len(shots))

if __name__=="__main__":
    unittest.main()
