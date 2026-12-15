"""Real spatial and continuity gates for corrected Sinhala bus comedy shots."""
import unittest
import xml.etree.ElementTree as ET
from pathlib import Path

from engine import load_story,plan,svg_scene
from staging import (
    stage_positions,rail_hand_local,RAIL_X,RAIL_HAND_Y,
    SIDEWALK_FOOT_Y,ROAD_START_Y,BUS_INTERIOR_FOOT_Y,
)

SRC=Path(__file__).resolve().parent/"stories"/"bus_bag_comedy_episode_01.txt"

class SpatialContinuityTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.plan=plan(load_story(SRC))

    def test_both_pedestrians_wait_on_sidewalk_not_on_centerline(self):
        for shot in (self.plan["scenes"][0],self.plan["scenes"][-1]):
            self.assertEqual(shot["location"],"bus_stop")
            positions=stage_positions(shot)
            for a in positions:
                self.assertEqual(a.feet_y,SIDEWALK_FOOT_Y)
                self.assertLess(a.feet_y,ROAD_START_Y-8)
                self.assertLess(a.x,550)  # LEFT of bus; not on roof
                self.assertGreater(a.x,90)
            xml=svg_scene(shot)
            ET.fromstring(xml)
            self.assertIn('data-grip-y',svg_scene(self.plan["scenes"][1]))
            self.assertNotIn('story-connected-pole-actor',xml)

    def test_exterior_human_height_matches_bus_and_door(self):
        import re
        for shot in (self.plan["scenes"][0], self.plan["scenes"][-1]):
            root=ET.fromstring(svg_scene(shot))
            groups=list(root.iter("{http://www.w3.org/2000/svg}g"))
            bus=next(g for g in groups if g.get("id")=="bus")
            def scale(group):
                return float(re.search(r"scale\(([-.0-9]+)\)",group.get("transform","")).group(1))
            bus_scale=scale(bus)
            # Exterior cast is script-specific: opening has two people,
            # closing punchline has only the young man. Count both SVG rigs.
            people=[g for g in groups if g.get("id","").startswith(("human-","v19-human-"))]
            expected=stage_positions(shot)
            self.assertEqual(len(expected),2 if shot is self.plan["scenes"][0] else 1)
            self.assertEqual(len(people),len(expected))
            for person,actor in zip(people,expected):
                xy=re.search(r"translate\(([-.0-9]+)\s+([-.0-9]+)\)",person.get("transform",""))
                self.assertIsNotNone(xy)
                self.assertAlmostEqual(float(xy.group(1)),actor.x,places=2)
                self.assertAlmostEqual(float(xy.group(2)),actor.feet_y,places=2)
            for person in people:
                # Stand art is ~340 px tall before scaling; vehicle is
                # ~347 px tall including wheels, door opening ~193 px.
                adult_height=340*scale(person)
                bus_height=347*bus_scale
                door_height=193*bus_scale
                self.assertGreaterEqual(adult_height/bus_height,.43)
                self.assertLessEqual(adult_height/bus_height,.60)
                self.assertLess(adult_height,door_height)
                self.assertGreater(adult_height/door_height,.78)
                # Check framing as well as ratio, not merely passing a tiny
                # bus and tiny people: vehicle fills the right half.
                self.assertGreaterEqual(bus_height,285)
                self.assertGreaterEqual(adult_height,145)
                self.assertLessEqual(adult_height,170)
                bus_x=float(re.search(r"translate\(([-.0-9]+)",bus.get("transform","")).group(1))
                self.assertLess(bus_x+381*bus_scale,1280)
                self.assertGreater(bus_x-373*bus_scale,550)

    def test_seated_woman_stays_seated_across_consecutive_shots(self):
        a,b=self.plan["scenes"][1:3]
        self.assertEqual(a["location"],"bus_inside")
        self.assertEqual(b["location"],"bus_inside")
        self.assertEqual(a["poses"]["young_woman"],"sit")
        self.assertEqual(b["poses"]["young_woman"],"sit")
        self.assertEqual(a["poses"]["young_man"],"hold_rail")
        self.assertEqual(b["poses"]["young_man"],"hold_rail")
        self.assertEqual(b["expressions"].get("young_woman"),"react")

    def test_visible_pole_is_connected_at_exact_hand_coordinate(self):
        for shot in self.plan["scenes"][1:3]:
            actors=stage_positions(shot)
            standing=next(a for a in actors if a.role=="young_man")
            self.assertEqual(standing.feet_y,BUS_INTERIOR_FOOT_Y)
            self.assertGreaterEqual(standing.x,610)
            self.assertLessEqual(standing.x,690)
            local_x,local_y=rail_hand_local(standing,.93)
            self.assertAlmostEqual(standing.x+.93*local_x,RAIL_X,places=5)
            self.assertAlmostEqual(standing.feet_y+.93*local_y,RAIL_HAND_Y,places=5)
            svg=svg_scene(shot)
            self.assertIn('id="bus-vertical-handrail"',svg)
            self.assertIn('id="story-connected-pole-actor"',svg)
            self.assertIn('id="clean-male-hold_rail"',svg)
            self.assertIn('data-grip-world-x="743"',svg)
            self.assertNotIn('data-state="walk"',svg)
            ET.fromstring(svg)

    def test_story_references_actual_bag_and_it_is_drawn(self):
        for shot in self.plan["scenes"][1:3]:
            self.assertIn("handbag",shot["props"])
            self.assertIn('id="story-prop-handbag"',svg_scene(shot))
        self.assertNotIn("handbag",self.plan["scenes"][0]["props"])

    def test_approved_art_publication_stays_disabled(self):
        from engine import audited_images
        state=audited_images(self.plan)
        self.assertFalse(state["publish_ready"])
        self.assertFalse(state["auto_publish_enabled"])

if __name__=="__main__":
    unittest.main()
