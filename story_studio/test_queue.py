"""Story queue selects arbitrary stories safely and without repeating episodes."""
import unittest
import tempfile
from pathlib import Path
from run_queue import discover,resolve_story,run,STORIES
class QueueTests(unittest.TestCase):
    def test_any_original_story_is_discovered(self):
        paths=discover()
        names={p.name for p in paths}
        self.assertIn("bus_comedy_original.txt",names)
        self.assertIn("village_school_original.txt",names)
    def test_prevent_traversal_or_unrelated_project_scripts(self):
        with self.assertRaises(ValueError):
            resolve_story("../drawing_studio/illustrator.py")
        with self.assertRaises(ValueError):
            resolve_story("/etc/passwd")
    def test_deduplicate_by_content_hash_and_publish_disabled(self):
        a=resolve_story("bus_comedy_original.txt")
        with tempfile.TemporaryDirectory() as tmp:
            results=run([a,a],tmp,video=False)
            self.assertEqual(results["processed"],1)
            self.assertFalse(results["social_publication"])
            self.assertEqual(results["outputs"][1]["status"],"duplicate-skipped")
            self.assertFalse(results["outputs"][0]["publish_ready"])

if __name__=="__main__": unittest.main()
