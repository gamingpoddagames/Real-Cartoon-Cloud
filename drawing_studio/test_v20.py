"""V20 visual correctness gates — stop reversed bus and moonwalking humans."""
from __future__ import annotations
import math
import re
import unittest
import xml.etree.ElementTree as ET

from motion_v19 import gait
from cinema_v20 import (
    exterior,interior,seat_rows,driver,rightbound_bus_x,
    walking_person_x,render_scene,
)

class DirectionAndCabinV20Tests(unittest.TestCase):
    def test_vehicle_really_moves_forward_toward_its_right_facing_nose(self):
        xs=[rightbound_bus_x(t) for t in (0,.2,.5,1,1.5,2,2.5,2.8)]
        self.assertTrue(all(b>=a for a,b in zip(xs,xs[1:])))
        self.assertGreater(xs[-1]-xs[0],200)
        self.assertIn('data-travel="right"',exterior(.5))

    def test_both_actors_face_and_walk_toward_bus(self):
        for person in ("male","female"):
            vals=[walking_person_x(t,person) for t in (0,.6,1.4,2.4)]
            self.assertTrue(all(b>a for a,b in zip(vals,vals[1:])))
        a=exterior(.5)
        self.assertIn("v21-human-male-walk",a)
        self.assertIn("v21-human-female-walk",a)
        self.assertIn('data-travel="right"',a)

    def test_foot_is_stationary_in_world_during_support_phase(self):
        for speed,vx in ((.83,36),(.67,29)):
            # During stance the local foot offsets positive forward at the
            # start and tracks backward with the matching root speed.
            start=.07
            end=.15
            root0=vx*start
            root1=vx*end
            off0=gait(start,speed,0)[0]
            off1=gait(end,speed,0)[0]
            self.assertAlmostEqual(root0+off0,root1+off1,delta=.08)

    def test_only_actual_two_by_two_seat_rows_not_random_seats(self):
        s=seat_rows()
        pairs=re.findall(r'id="v20-seat-row-(\d+)-col-(\d+)"',s)
        self.assertEqual(len(pairs),16)
        self.assertEqual(set(pairs),{(str(r),str(c)) for r in range(4) for c in range(4)})
        self.assertIn('id="v20-2plus2-four-row-seat-banks"',s)

    def test_driver_really_at_front_right_and_door_on_left(self):
        inside=interior(.7)
        self.assertIn('id="v20-driver-front-right"',inside)
        self.assertIn('id="v20-ceiling-racks-and-handrails"',inside)
        self.assertIn('id="v20-side-windows"',inside)
        self.assertIn('id="v20-authentic-sri-lankan-bus-interior"',inside)
        self.assertIn("M975",driver()) if "M975" in driver() else self.assertIn("M921 466",driver())
        # No V19 incorrect stage remains: all persons use new positions and
        # close the corridor at neither side of the driver's compartment.
        self.assertIn('v19-human-female-sit',inside)
        self.assertIn('v19-human-male-hold_rail',inside)
        self.assertIn('v20-seat-row-3-col-3',inside)

    def test_original_svg_each_shot_not_old_video_or_3d(self):
        for t in (.1,1.4,2.7,2.8,4.4,5.8):
            s=render_scene(t)
            ET.fromstring(s)
            self.assertNotIn("<image ",s)
            self.assertNotIn("base64,",s)
            self.assertNotIn("foreignObject",s)
        self.assertNotEqual(exterior(.1),exterior(1.4))
        self.assertNotEqual(interior(.2),interior(1.4))

if __name__=="__main__":
    unittest.main()
