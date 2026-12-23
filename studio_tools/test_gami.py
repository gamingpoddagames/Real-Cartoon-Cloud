import unittest
from gami_katha import SAMPLE,compile_gami,analyze_gami
from world_director import direct

class GamiTests(unittest.TestCase):
    def test_sample(self):
        story=compile_gami(SAMPLE)
        self.assertEqual(story['series_profile'],'gami')
        self.assertEqual([s['env'] for s in story['scenes']],['field','mud_house','road_side'])
        self.assertTrue(all('farmer' in s['cast'] for s in story['scenes']))
        self.assertEqual(len(direct(story,'andare')),3)
    def test_sinhala(self):
        story=analyze_gami("""දර්ශනය 1: කුඹුර
කථකයා: ගොවියා කුඹුරට ඇවිදගෙන ආවා.
ගොවියා: අද හොඳ දවසක්.
දර්ශනය 2: ගෙදර
කථකයා: ගොවියා ගෙදර දොර අරිනවා.
ගොවියා: මම ආවා.
ගෙවිලිය: එන්න.""")
        self.assertEqual(story['scenes'][1]['door_action']['role'],'farmer')
        self.assertEqual(story['scenes'][1]['door_action']['action'],'open')
        self.assertIn('farmer',story['scenes'][0]['motion'])
    def test_unknown_asset(self):
        with self.assertRaises(ValueError):
            analyze_gami("දර්ශනය 1: කුඹුර\nඅමුත්තා: හලෝ\nදර්ශනය 2: ගෙදර\nගොවියා: හලෝ")
if __name__=='__main__':unittest.main()
