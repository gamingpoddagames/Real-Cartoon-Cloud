"""V19 geometry/rig, all-live-world original 2D animation regression gates."""
import math
import unittest
import xml.etree.ElementTree as ET
from illustrator import human,ASSETS
from motion_v19 import knee_ik,gait,actor
from cinema_v19 import exterior,interior,render_scene

class V19Tests(unittest.TestCase):
    def test_knee_has_real_joint_lengths(self):
        cases=[((-20,-140),(-30,-6)),((17,-137),(39,-12)),
               ((-12,-144),(10,-12)),((15,-142),(-17,-10))]
        for hip,foot in cases:
            knee=knee_ik(hip,foot)
            self.assertAlmostEqual(math.dist(hip,knee),70,delta=1.2)
            self.assertAlmostEqual(math.dist(knee,foot),70,delta=1.2)
            self.assertLess(knee[1],-10)
    def test_stance_feet_planted_and_swing_has_clear_lift(self):
        x,y,phase=gait(0.25,speed=1.,phase=0)
        self.assertAlmostEqual(y,0.,places=4)
        x,y,phase=gait(.78,speed=1.,phase=0)
        self.assertLess(y,-10)
    def test_v19_human_is_active_in_normal_engine(self):
        walk=human(255,650,1.,"male","walk",view="threequarter",t=.2)
        still=human(255,650,1.,"male","walk",view="threequarter",t=.4)
        self.assertIn("v19-human-male-walk",walk)
        self.assertNotEqual(walk,still)
        self.assertIn("v19-human-female-sit",human(330,650,1.,"female","sit"))
        self.assertIn("v19-human-male-hold_rail",human(330,650,1.,"male","hold_rail"))
    def test_all_frames_are_editable_original_2d_svg(self):
        for t in (.0,1.65,2.65,3.4,5.3):
            s=render_scene(t)
            ET.fromstring(s)
            self.assertNotIn("<image",s)
            self.assertNotIn("base64",s)
            self.assertIn('viewBox="0 0 1280 720"',s)
            self.assertIn("v19-human",s)
    def test_interiors_keep_driver_at_front_and_actual_seats(self):
        s=interior(1.0)
        self.assertIn('id="v19-right-hand-drive-cabin"',s)
        self.assertIn("v19-human-female-sit",s)
        self.assertIn("v19-human-male-hold_rail",s)
        # Every row has four upholstered seatback groups.
        self.assertGreaterEqual(s.count("Q0 "),8)
        self.assertIn("M975 410",s)
        self.assertNotEqual(interior(.5),interior(1.3))
    def test_nonrepeated_street_movements(self):
        self.assertNotEqual(exterior(0),exterior(.5))
        self.assertNotEqual(exterior(.5),exterior(1.0))

if __name__=="__main__":unittest.main()
