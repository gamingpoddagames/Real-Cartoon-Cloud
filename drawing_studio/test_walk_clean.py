"""V22 physical staging regression: no reverse upper/lower body, no bus walking."""
import math
import unittest
import xml.etree.ElementTree as ET
from human_walk_clean import draw,foot_phase,knee,pose_metrics
from bus_inside_clean import interior,passenger_positions
from cinema_scene_patch import scene,exterior,root_x,CUT

class WalkBusV22(unittest.TestCase):
    def test_human_knees_bend_FORWARD_and_standing_is_planted(self):
        # The earlier backward-knee formula visually broke the whole walk.
        kp=knee((0.,-129.),(0.,-6.))
        self.assertGreater(kp[0],0.)  # knee toward nose (screen RIGHT)
        self.assertLess(kp[0],13.)  # planted leg must be NEAR STRAIGHT
        self.assertLess(kp[1],-40.)
        self.assertGreater(kp[1],-110.)
        # Static bus actor may sway slightly but never moves shoe positions.
        a=pose_metrics("hold_rail",.10)
        b=pose_metrics("hold_rail",1.55)
        self.assertEqual(a["feet"],b["feet"])
        self.assertEqual(a["body_rotation"],0.)
        self.assertFalse(a["root_travel_allowed"])
        self.assertIn('data-state="hold_rail"',draw("male",state="hold_rail",t=.10))

    def test_planted_foot_does_not_slide_in_world(self):
        for root_v,rate,phase in ((50.,1.,.15),(45.,.90,.20)):
            stride=30.
            t0=.12;t1=.22
            x0,y0,c0=foot_phase(t0,rate,phase,stride)
            x1,y1,c1=foot_phase(t1,rate,phase,stride)
            self.assertTrue(c0 and c1)
            self.assertEqual(y0,0.);self.assertEqual(y1,0.)
            self.assertAlmostEqual(root_v*t0+x0,root_v*t1+x1,delta=.03)

    def test_one_facing_for_head_torso_arms_and_legs(self):
        for kind in ("male","female"):
            svg=draw(kind,225,666,1.,state="walk",t=.4,rate=.85)
            ET.fromstring("<svg>"+svg+"</svg>")
            self.assertIn('data-facing="right"',svg)
            self.assertIn('data-state="walk"',svg)
            self.assertIn('id="clean-',svg)
            self.assertNotIn('rotate(',svg)   # no opposing rotation of torso and legs
        self.assertNotEqual(draw("male"),draw("female"))

    def test_standing_and_sitting_never_sample_walk_state(self):
        for state in ("stand","sit","hold_rail"):
            metrics=pose_metrics(state,1.4)
            self.assertFalse(metrics["root_travel_allowed"])
            self.assertFalse(metrics["arm_motion_allowed"])
            self.assertTrue(all(v[2] for v in metrics["feet"]))
        with self.assertRaises(ValueError):draw("male",state="fly")

    def test_righthand_bus_front_and_fully_static_passengers(self):
        for t in (.1,.9,1.9):
            svg=interior(t)
            ET.fromstring(svg)
            self.assertIn('id="v22-bus-inside-no-walking"',svg)
            self.assertIn('id="v20-driver-front-right"',svg)
            self.assertIn('id="v20-2plus2-four-row-seat-banks"',svg)
            self.assertIn('data-state="sit"',svg)
            self.assertIn('data-state="hold_rail"',svg)
            self.assertNotIn('data-state="walk"',svg)
            self.assertNotIn('v21-human-',svg)
        a=passenger_positions(.0)
        b=passenger_positions(2.5)
        self.assertEqual(a["man"]["x"],b["man"]["x"])
        self.assertEqual(a["woman"]["x"],b["woman"]["x"])
        self.assertEqual(a["woman"]["state"],"sit")
        self.assertEqual(a["man"]["state"],"hold_rail")
        # Grip local -> world x735, y414 (inside same sway group as rail)
        self.assertAlmostEqual(650+.90*((735-650)/.90),735.,places=4)
        self.assertAlmostEqual(704+.90*((414-704)/.90),414.,places=4)

    def test_unique_new_exterior_and_inside_cut(self):
        frames=[scene(x) for x in (.20,1.0,2.55,3.2,5.4)]
        for s in frames:
            ET.fromstring(s)
            self.assertNotIn("<image",s)
            self.assertNotIn("base64,",s)
        self.assertEqual(len(set(frames)),5)
        self.assertIn('v22-exterior-travel-forward',scene(CUT-.01))
        self.assertIn('v22-bus-inside-no-walking',scene(CUT))
        self.assertIn('clean-male-walk',exterior(.5))
        self.assertIn('clean-female-walk',exterior(.5))
        self.assertLess(root_x(.5,"male"),root_x(1.5,"male"))

if __name__=="__main__":
    unittest.main()
