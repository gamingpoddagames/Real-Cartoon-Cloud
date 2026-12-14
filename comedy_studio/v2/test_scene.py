"""Fast offline checks for the 2D drawing composition, no network or upload."""
import unittest
import tempfile
import wave
from pathlib import Path
from soundscape import write_ambience
from PIL import ImageChops
from scene import scene_svg, read_story, draw_frame
from director_v4 import shot


class ComedyV2Tests(unittest.TestCase):
    def test_story_has_valid_timing(self):
        data=read_story()
        last_start=-1
        for line in data["dialogue"]:
            self.assertTrue(line["start"]<line["end"])
            self.assertGreater(line["start"],last_start)
            self.assertLessEqual(line["end"],data["duration_seconds"])
            self.assertTrue(line["speaker"])
            self.assertTrue(line["text"])
            last_start=line["start"]

    def test_svg_original_scenes(self):
        for t in (0.0,3.6,6.4):
            svg=scene_svg(t)
            self.assertTrue(svg.startswith("<svg"))
            self.assertTrue(svg.endswith("</svg>"))
            self.assertIn("<path",svg)
            self.assertGreater(len(svg),3000)

    def test_rendered_stills_are_nonblank_and_different(self):
        ext=draw_frame(3.6,480,270)
        inside=draw_frame(6.4,480,270)
        self.assertEqual(ext.size,(480,270))
        self.assertEqual(inside.size,(480,270))
        self.assertIsNotNone(ImageChops.difference(ext,inside).getbbox())
        for im in (ext,inside):
            self.assertGreater(len(im.resize((120,68)).getcolors(8192) or []),50)


    def test_living_street_is_animated_without_repeat_frames(self):
        a=scene_svg(.5)
        b=scene_svg(1.3)
        self.assertNotEqual(a,b)
        self.assertIn("v5-exterior",a)
        self.assertIn("v5-exterior-bus",a)
        self.assertIn("v5shell",a)
        wide=scene_svg(4.9)
        self.assertIn("v5-interior-real-layout",wide)
        self.assertIn("v5-driver-front-right",wide)
        self.assertIn("v5-front-left-entry",wide)
        self.assertIn("v5-aisle",wide)
        self.assertIn("v6-rearward-cabin-fittings",wide)
        self.assertEqual(wide.count("id=\"v5-driver-front-right\""),1)
        self.assertIn("v5-standing-aisle-passenger",wide)
        self.assertEqual(wide.count("id=\"v5-row-2-left\""),2)
        self.assertEqual(wide.count("id=\"v5-row-2-right\""),2)
        for row in range(3):
            self.assertIn(f"v5-row-{row}-left",wide)
            self.assertIn(f"v5-row-{row}-right",wide)
        inside=scene_svg(6.2)
        self.assertIn("v5-bus-side-dialogue",inside)
        self.assertIn("v5-dialogue-aisle",inside)
        self.assertIn("v3-story-bag",inside)
        self.assertIn("v5dialogueglass",inside)
        self.assertIn("v6-dialogue-fittings",inside)
        self.assertNotIn("v5-driver-front-right",inside)

    def test_v4_camera_cuts_match_story_beats(self):
        self.assertEqual(shot(0.3)[3],"exterior-arrival")
        self.assertEqual(shot(4.9)[3],"interior-establish")
        self.assertEqual(shot(5.3)[3],"two-shot")
        self.assertEqual(shot(6.4)[3],"woman-reply")
        self.assertEqual(shot(7.7)[3],"bag-reveal")
        self.assertEqual(shot(9.0)[3],"woman-reaction")

    def test_reach_and_bag_retrieval_animate(self):
        from real_bus_v5 import dialogue_bus
        a=dialogue_bus(6.1)
        b=dialogue_bus(7.75)
        c=dialogue_bus(9.2)
        self.assertNotEqual(a,b)
        self.assertNotEqual(b,c)
        self.assertNotIn("v5-grasp-bag",a)
        self.assertIn("v5-grasp-bag",c)
        self.assertIn("v3-story-bag",a)
        self.assertIn("v3-story-bag",c)

    def test_original_ambient_sound_is_valid_pcm(self):
        with tempfile.TemporaryDirectory() as folder:
            path=write_ambience(Path(folder)/"ambience.wav",seconds=1.0)
            with wave.open(str(path),"rb") as f:
                self.assertEqual(f.getnchannels(),1)
                self.assertEqual(f.getframerate(),16000)
                self.assertEqual(f.getnframes(),16000)
                samples=f.readframes(16000)
                self.assertNotEqual(samples,bytes(len(samples)))



if __name__=="__main__":
    unittest.main()
