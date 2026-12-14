"""Regression gates for original 2D Real Look V8 acting and framing."""
import unittest
from human_life_v8 import performance
from human_real_v7 import actor
from director_v4 import shot
from scene import scene_svg


class HumanLifeV8Tests(unittest.TestCase):
    def test_performance_all_frames_is_real_and_bounded(self):
        for tick in range(101):
            t=tick/10
            for who in ("woman","man"):
                state=performance(t,who)
                for field in ("voice","gesture","look","nod"):
                    self.assertIsInstance(state[field],(int,float))
                    self.assertLess(abs(state[field]),20)
                self.assertGreaterEqual(state["voice"],0)
                self.assertLessEqual(state["voice"],1.01)
        self.assertEqual(performance(5.2,"woman")["voice"],0)
        self.assertGreater(performance(6.33,"woman")["voice"],0)

    def test_closeups_are_large_and_story_specific(self):
        self.assertEqual(shot(4.85)[3],"interior-establish")
        self.assertEqual(shot(5.5)[3],"two-shot")
        self.assertEqual(shot(6.43)[3],"woman-reply")
        self.assertGreater(shot(6.43)[0],1.8)
        self.assertEqual(shot(7.6)[3],"bag-reveal")
        self.assertEqual(shot(8.12)[3],"man-question")
        self.assertGreater(shot(8.12)[0],1.8)
        self.assertEqual(shot(9.2)[3],"woman-reaction")

    def test_rendered_human_face_and_clothes_present(self):
        s=scene_svg(6.4)
        self.assertIn("v8-human-face-detail",s)
        self.assertIn("v8-human-clothing-detail",s)
        self.assertIn("v7-human-woman",s)
        self.assertIn("v7-human-man",s)
        self.assertIn("v8faceShade",s)

    def test_aisle_man_holds_real_pole_and_woman_reacts(self):
        man_scene=scene_svg(8.12)
        reaction_scene=scene_svg(9.2)
        self.assertIn("v8-grip-rail",man_scene)
        self.assertIn("v5-grasp-bag",reaction_scene)
        self.assertGreater(performance(9.2,"woman")["react"],.5)
        self.assertEqual(performance(6.3,"woman")["react"],0)

    def test_hand_reach_is_smooth_and_world_anchored(self):
        start=actor(274,730,1.12,"woman",True,8.59,seed=11,
                    target_hand=(390,500),reach_progress=.02)
        full=actor(274,730,1.12,"woman",True,9.15,seed=11,
                   target_hand=(390,500),reach_progress=1)
        self.assertIn("v5-grasp-bag",start)
        self.assertIn("v5-grasp-bag",full)
        self.assertNotEqual(start,full)
        self.assertIn("v8-human-face-detail",full)


if __name__=="__main__":
    unittest.main()
