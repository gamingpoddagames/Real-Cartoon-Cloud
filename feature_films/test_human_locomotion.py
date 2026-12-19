import unittest, math
from human_locomotion import human_pose

class HumanMovementTests(unittest.TestCase):
    def test_support(self):
        for distance in range(164):
            p=human_pose(distance)
            self.assertTrue(any(l['planted'] for l in p['legs']))
    def test_arm_lengths(self):
        for distance in range(164):
            for target in (None,(42,-110),(20,-170)):
                for arm in human_pose(distance,reach_target=target)['arms']:
                    self.assertAlmostEqual(math.dist(arm['root'],arm['joint']),32)
                    self.assertAlmostEqual(math.dist(arm['joint'],arm['end']),32)
    def test_idle(self):
        self.assertTrue(all(l['planted'] for l in human_pose(0,0)['legs']))
if __name__=='__main__': unittest.main()
