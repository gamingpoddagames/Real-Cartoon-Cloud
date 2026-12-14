"""Tests for reusable 2D character, place, vehicle and animal drawing engine."""
import unittest
import xml.etree.ElementTree as ET

from illustrator import ASSETS, human, scene, tree, bus, house, dog, shop

class DrawingStudioTests(unittest.TestCase):
    def test_all_live_world_subjects_available(self):
        for name in ("human","bus","tree","house","dog","tuk","streetlamp","cloud","plant","bench","shop"):
            self.assertIn(name,ASSETS)
    def test_clean_editable_svg_all_scenes(self):
        for mode in ("street","village","character_sheet"):
            result=scene(.3,mode=mode)
            self.assertIn('xmlns="http://www.w3.org/2000/svg"',result)
            ET.fromstring(result)
            self.assertNotIn("<image ",result)  # No cheap single-sprite video.
            self.assertNotIn("base64,",result)
    def test_human_character_views_are_distinct(self):
        for kind in ("male","female"):
            frontal=human(240,580,1,kind,view="front",expression="smile")
            side=human(240,580,1,kind,view="side",expression="neutral")
            self.assertNotEqual(frontal,side)
            self.assertIn('id="human-',side)
            self.assertIn('id="side-profile-human-',side)
            ET.fromstring('<svg xmlns="http://www.w3.org/2000/svg">'+side+'</svg>')
        a=human(240,580,1,"male",pose="walk",t=.1)
        b=human(240,580,1,"male",pose="walk",t=.5)
        self.assertNotEqual(a,b)
    def test_people_correct_separate_from_transport_and_environment(self):
        self.assertIn('id="bus"',bus(820,560,1))
        self.assertIn('id="tree"',tree(820,560,1))
        self.assertIn('id="house"',house(820,560,1))
        self.assertIn('id="dog"',dog(820,560,1))
        self.assertIn('id="shop"',shop(820,560,1))
    def test_separate_character_sheets_have_correct_views(self):
        from character_layout import make
        for kind in ("male","female"):
            svg=make(kind)
            ET.fromstring(svg)
            self.assertIn("True side profile",svg)
            self.assertIn('id="side-profile-human-',svg)
            self.assertIn("Facial expressions",svg)
            self.assertIn("Full-body gestures",svg)

    def test_png_render_optional(self):
        import tempfile
        from pathlib import Path
        from illustrator import render_png
        with tempfile.TemporaryDirectory() as tmp:
            out=Path(tmp)/"drawing.png"
            render_png(scene(mode="street"),out)
            self.assertGreater(out.stat().st_size,10000)

if __name__=="__main__":
    unittest.main()
