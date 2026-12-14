"""Fast offline checks for the 2D drawing composition, no network or upload."""
import unittest
from PIL import ImageChops
from scene import scene_svg, read_story, draw_frame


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


if __name__=="__main__":
    unittest.main()
