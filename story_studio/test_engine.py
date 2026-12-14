"""Automated Story-to-Cartoon library and Sinhala scene-selection tests."""
import json
import tempfile
import unittest
import xml.etree.ElementTree as ET
from pathlib import Path

from engine import (
    read_catalog,select_role,select_world,parse_script,plan,svg_scene,
    audited_images,render,load_story,action_from
)

ROOT=Path(__file__).resolve().parent

class StoryStudioTests(unittest.TestCase):
    def test_catalog_covers_all_video_genres(self):
        data=read_catalog()
        self.assertGreaterEqual(len(data["character_assets"]),12)
        self.assertGreaterEqual(len(data["background_assets"]),10)
        for role in ("young_man","young_woman","school_boy","school_girl",
                     "driver","conductor","king","andare","dog"):
            self.assertIn(role,data["character_assets"])

    def test_sinhala_script_selects_scenes_from_cues(self):
        src=(ROOT/"stories"/"bus_comedy_original.txt").read_text(encoding="utf-8")
        story=parse_script(src)
        self.assertEqual([s["location"] for s in story["scenes"]],
                         ["bus_stop","bus_inside"])
        result=plan(story)
        self.assertIn("young_man",result["scenes"][0]["cast"])
        self.assertIn("young_woman",result["scenes"][1]["cast"])
        self.assertEqual(result["scenes"][1]["poses"]["young_woman"],"sit")
        self.assertEqual(result["scenes"][1]["poses"]["young_man"],"hold_rail")
        self.assertNotIn("walk",result["scenes"][1]["poses"].values())

    def test_village_school_home_get_distinct_envs(self):
        scenes=load_story(ROOT/"stories"/"village_school_original.txt")["scenes"]
        self.assertEqual([s["location"] for s in scenes],
                         ["village","school","home"])
        svg=[svg_scene(s) for s in plan({"title":"village","scenes":scenes})["scenes"]]
        for frame in svg:
            ET.fromstring(frame)
        self.assertEqual(len(set(svg)),3)

    def test_narration_never_masquerades_as_a_character(self):
        story=parse_script("දර්ශනය: ගම්මානය\nසුළඟ හමයි\nආච්චි: කොහොමද?")
        self.assertIsNone(story["scenes"][0]["dialogue"][0]["speaker"])
        self.assertEqual(story["scenes"][0]["dialogue"][1]["speaker"],"elder_woman")

    def test_inside_bus_walk_is_suppressed(self):
        story=parse_script("දර්ශනය: බස් එක ඇතුළේ\n[තරුණ මගියා ඇවිදිනවා]\nමගියා: ආයුබෝවන්.")
        result=plan(story)
        self.assertEqual(result["scenes"][0]["location"],"bus_inside")
        self.assertNotIn("walk",result["scenes"][0]["poses"].values())

    def test_approved_art_gate_does_not_claim_quality_with_placeholder(self):
        story=parse_script("දර්ශනය: පාසල\nපාසල් ළමයා: ආයුබෝවන්")
        result=plan(story)
        audit=audited_images(result)
        self.assertFalse(audit["publish_ready"])
        self.assertFalse(audit["human_motion_verified"])
        self.assertFalse(audit["sinhala_voice_verified"])
        self.assertTrue(audit["missing_approved_art"])

    def test_render_actual_new_still_storyboard_metadata(self):
        with tempfile.TemporaryDirectory() as tmp:
            created=render(ROOT/"stories"/"bus_comedy_original.txt",tmp,
                           make_video=False)
            out=Path(tmp)
            self.assertGreater((out/"scene_01.png").stat().st_size,10000)
            self.assertGreater((out/"scene_02.png").stat().st_size,10000)
            self.assertGreater((out/"scene_01.svg").stat().st_size,10000)
            ET.fromstring((out/"scene_02.svg").read_text())
            self.assertFalse(json.loads((out/"asset_audit.json").read_text())["publish_ready"])
            self.assertEqual(len(json.loads((out/"storyboard.json").read_text())["scenes"]),2)
            self.assertGreater(len(json.loads((out/"dialogue_timing.json").read_text())),2)

if __name__=="__main__":
    unittest.main()
