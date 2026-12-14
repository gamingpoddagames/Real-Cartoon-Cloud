"""Offline audio+visual regression: no cloud, paid token or speech download."""
import array
import math
import tempfile
import unittest
from pathlib import Path

from scene import read_story, scene_svg
import speech_sync
from voice_pipeline import SAMPLE_RATE,assemble,pcm_envelope

class SinhalaVoicedComedyTests(unittest.TestCase):
    def tearDown(self):
        speech_sync.clear()

    def make_pcm(self,seconds,freq=180):
        n=round(seconds*SAMPLE_RATE)
        return array.array("h",(
            round(5400*math.sin(2*math.pi*freq*i/SAMPLE_RATE) *
                  (0.5+.5*math.sin(2*math.pi*3*i/SAMPLE_RATE)**2))
            for i in range(n)))

    def test_voice_assembly_and_true_performance_timing(self):
        story=read_story()
        durations=(2.12,2.35,2.20,2.65)
        with tempfile.TemporaryDirectory() as d:
            items=[]
            for i,(line,duration) in enumerate(zip(story["dialogue"],durations)):
                items.append({
                  "source":line,
                  "voice":"si-LK-ThiliniNeural" if line["speaker"]=="කාන්තාව"
                          else "si-LK-SameeraNeural",
                  "pcm":self.make_pcm(duration,freq=180+i*30)})
            manifest=assemble(story,items,Path(d))
            self.assertGreater(manifest["duration_seconds"],15)
            self.assertEqual(len(manifest["segments"]),4)
            self.assertEqual(manifest["is_human_recording"],False)
            self.assertGreater((Path(d)/"sinhala_dialogue.wav").stat().st_size,50000)
            speech_sync.install(manifest)
            self.assertEqual(speech_sync.visual_time(0),0.)
            for item in manifest["segments"]:
                midpoint=(item["actual_start"]+item["actual_end"])/2
                mapped=speech_sync.visual_time(midpoint)
                intended=(item["canonical_start"]+item["canonical_end"])/2
                self.assertAlmostEqual(mapped,intended,places=3)
                speech_sync.set_frame(midpoint)
                key="woman" if item["speaker"]=="කාන්තාව" else "man"
                self.assertGreater(speech_sync.voice_level(key),0.)
                self.assertEqual(speech_sync.voice_level("woman" if key=="man" else "man"),0.)
                self.assertTrue(len(item["lip_levels"])>25)
                self.assertTrue(all(0<=v<=1 for v in item["lip_levels"]))
            speech_sync.set_frame(0)
            self.assertEqual(speech_sync.voice_level("woman"),0.)
            self.assertGreater(speech_sync.visual_time(manifest["duration_seconds"]),9.9)

    def test_no_silent_fallback_and_cast_has_moving_mouth(self):
        from human_life_v8 import performance
        story=read_story()
        with tempfile.TemporaryDirectory() as d:
            items=[{"source":line,"voice":"test-neural",
                    "pcm":self.make_pcm(1.7,200+i*50)}
                    for i,line in enumerate(story["dialogue"])]
            manifest=assemble(story,items,Path(d))
            speech_sync.install(manifest)
            s=manifest["segments"][0]
            speech_sync.set_frame(s["actual_start"]+.17)
            self.assertGreater(performance(4.8,"man")["voice"],0)
            self.assertEqual(performance(4.8,"woman")["voice"],0)
            self.assertIn("v9-ink-human-man",scene_svg(4.8 if False else 5.4))

    def test_invalid_empty_lip_data_rejected(self):
        with self.assertRaises(RuntimeError):
            pcm_envelope(array.array("h"))
        with self.assertRaises(RuntimeError):
            pcm_envelope(array.array("h",[0]*SAMPLE_RATE))

if __name__=="__main__":
    unittest.main()
