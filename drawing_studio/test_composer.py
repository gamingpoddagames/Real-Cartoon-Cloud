"""Safety/validity checks for the artist's reusable JSON plugin interface."""
import tempfile
from pathlib import Path
import unittest
import xml.etree.ElementTree as ET

from composer import parse_spec,compose,render

class ComposerTests(unittest.TestCase):
    def test_illustrative_episodes_contain_real_scene_assets(self):
        base=Path(__file__).resolve().parent
        for file in ("bus_story.json","living_village.json"):
            spec=parse_spec(base/"scenes"/file)
            a=compose(spec,0)
            b=compose(spec,.5)
            self.assertIn('id="human-',a)
            self.assertNotEqual(a,b)
            ET.fromstring(a)
            with tempfile.TemporaryDirectory() as d:
                png=Path(d)/"preview.png"
                render(spec,png)
                self.assertGreater(png.stat().st_size,10000)
    def test_unknown_plugin_rejected(self):
        spec={"background":"plain","assets":[{"type":"fake_stuff","x":0,"y":0}]}
        with self.assertRaises(ValueError):compose(spec,0)
    def test_unreasonable_motion_rejected(self):
        for bad in ({"type":"bus","x":0,"y":0,"scale":0},
                    {"type":"human","x":0,"y":0,"animation":"teleport"},
                    {"type":"human","x":0,"y":0,"animation":"walk","speed":999}):
            spec={"background":"plain","assets":[bad]}
            with self.assertRaises(ValueError):compose(spec,.5)

if __name__=="__main__":
    unittest.main()
