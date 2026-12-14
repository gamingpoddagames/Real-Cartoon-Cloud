"""Offline regression for real moving-footage-only mode (no network in tests)."""
import json
from pathlib import Path
import sys
import tempfile
import unittest
sys.path.insert(0,str(Path(__file__).resolve().parent))
import render_live as live

class RealFootagePipelineTests(unittest.TestCase):
    def test_valid_licensing_and_clear_story_disclosure(self):
        d=json.loads(live.MANIFEST.read_text(encoding="utf-8"))
        self.assertTrue(d["editing"]["use_genuine_motion_video_only"])
        self.assertTrue(d["editing"]["never_show_drawings"])
        self.assertFalse(d["editing"]["publish"])
        for s in d["sources"]:
            self.assertTrue(s["source_page"].startswith("https://"))
            self.assertIn(s["license"],live.LICENSES)
            self.assertTrue(s["attribution"])
            self.assertIn("country",s)
        self.assertIn("not depict",d["disclaimer"])

    def test_live_cut_length_and_actor_illustration_disclosure(self):
        data={
          "duration_seconds":19.25,
          "segments":[
             {"speaker":"මගියා","text":"පළමු දෙබස","actual_start":4.6,"actual_end":6.3},
             {"speaker":"කාන්තාව","text":"දෙවන දෙබස","actual_start":6.65,"actual_end":9.15},
             {"speaker":"මගියා","text":"තෙවන දෙබස","actual_start":9.50,"actual_end":12.0},
             {"speaker":"කාන්තාව","text":"හතරවන දෙබස","actual_start":12.35,"actual_end":18.8},
          ]
        }
        cuts=live.timeline(data)
        self.assertAlmostEqual(sum(s["to"]-s["from"] for s in cuts),19.25,places=5)
        self.assertEqual(cuts[0]["role"],"exterior")
        self.assertEqual([x["role"] for x in cuts if x["purpose"]=="Sinhala narrated scene"],
                         ["passengers","women","passengers","women"])
        self.assertFalse(any(x["to"]<=x["from"] for x in cuts))

    def test_no_silent_invalid_source_accepted(self):
        with tempfile.TemporaryDirectory() as d:
            invalid=Path(d)/"fake.mp4"
            invalid.write_bytes(b"<html>not a real video</html>")
            with self.assertRaises(Exception):
                live.probe(invalid)

    def test_ass_sinhala_captions_are_escaped(self):
        with tempfile.TemporaryDirectory() as d:
            dest=Path(d)/"sinhala.ass"
            live.captions([{"speaker":"කාන්තාව","text":"කොහොමද {බෑගය}?",
                            "actual_start":5.,"actual_end":7.}],dest)
            content=dest.read_text(encoding="utf-8")
            self.assertIn("Noto Sans Sinhala",content)
            self.assertIn("කොහොමද බෑගය?",content)
            self.assertIn("0:00:05.00",content)

if __name__=="__main__":
    unittest.main()
