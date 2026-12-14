"""Regression checks for V9's true hand-inked 2D cast and animation."""
import unittest
from human_drawn_v9 import defs, actor
from scene import scene_svg

class HandDrawnV9Tests(unittest.TestCase):
    def test_ink_only_no_3d_materials(self):
        self.assertNotIn("linearGradient",defs())
        self.assertNotIn("radialGradient",defs())
        a=actor(275,730,1.12,"woman",True,6.4,voice=.6,seed=11)
        self.assertIn("v9-ink-human-woman",a)
        self.assertIn("v9-ink-face",a)
        self.assertNotIn("h7femaleSkin",a)
        self.assertNotIn("filter=",a)

    def test_neck_and_head_share_one_rig(self):
        a=actor(275,730,1.12,"woman",True,6.4)
        # Crown near -302, body starts near -221, face isn't
        # wrongly translated -223 again as in the abandoned sample.
        self.assertIn("0 -224",a)
        self.assertIn("M-29 -274",a)
        self.assertIn("M-13 -221",a)
        self.assertNotIn("translate(0 -223)",a)

    def test_bent_hand_and_foot_contacts(self):
        w=actor(274,730,1.12,"woman",True,9.2,
                target_hand=(390,520),reach_progress=1.,seed=11)
        m=actor(855,697,1.05,"man",False,8.0,
                grip_target=(740,389),seed=15)
        self.assertIn("v5-grasp-bag",w)
        self.assertIn("v8-grip-rail",m)
        self.assertIn("stroke-width",m)
        self.assertNotEqual(w,actor(274,730,1.12,"woman",True,6.4,seed=11))

    def test_live_renderer_uses_v9_only(self):
        for t in (5.5,6.4,7.6,8.1,9.3):
            svg=scene_svg(t)
            self.assertIn("v9-ink-human-woman",svg)
            self.assertIn("v9-ink-human-man",svg)
            self.assertNotIn('id="v7-human-woman"',svg)
            self.assertNotIn('id="v7-human-man"',svg)
        self.assertNotEqual(scene_svg(6.4),scene_svg(6.46))

if __name__=="__main__":
    unittest.main()
