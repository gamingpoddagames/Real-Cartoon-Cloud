import unittest
from gami_katha import SAMPLE,SCHOOL_GARDEN,compile_gami,analyze_gami
from world_director import direct

class GamiTests(unittest.TestCase):
    def test_sample(self):
        story=compile_gami(SCHOOL_GARDEN)
        self.assertEqual(story['series_profile'],'gami')
        self.assertEqual([s['gami_location'] for s in story['scenes']],['field','mud_house','road_front','market','tea_shop','forest','school'])
        field,home,road,market,shop,forest,school=story['scenes']
        self.assertTrue(field['working_start'])
        self.assertEqual([r['role'] for r in field['gami_routes']],['villager'])
        self.assertEqual(shop['seated'],['farmer','villager'])
        self.assertGreater(road['gami_routes'][0]['to'][1],road['gami_routes'][0]['from'][1])
        self.assertLess(school['gami_routes'][0]['to'][1],school['gami_routes'][0]['from'][1])
        self.assertEqual(len(direct(story,'andare')),7)
    def test_purse_story(self):
        scenes=compile_gami(SAMPLE)['scenes']
        self.assertEqual([s['wallet'] for s in scenes if s['wallet']],['find','return','gift'])
        self.assertEqual(sum(len(s['rows']) for s in scenes),27)
        self.assertTrue(all(s['full_episode'] for s in scenes))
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
    def test_locations(self):
        story=analyze_gami("""දර්ශනය 1: කුඹුර
කථකයා: ගොවියා වැඩ කරද්දී අසල්වැසියා ආවා.
ගොවියා: ආයුබෝවන්.
දර්ශනය 2: පාසල
කථකයා: ගැමියා ඈතට ඇවිදගෙන ගියා.
දර්ශනය 3: තේ කඩේ
ගැමියා: තේ බොමු.
දර්ශනය 4: කැලෑව
ගොවියා: බලන්න.""")
        field,school,shop,forest=story['scenes']
        self.assertEqual(field['gami_routes'][0]['role'],'villager')
        self.assertEqual(school['gami_routes'][0]['to'],[640,442])
        self.assertEqual(shop['seated'],['villager'])
        self.assertEqual(forest['gami_location'],'forest')
    def test_unknown_asset(self):
        with self.assertRaises(ValueError):
            analyze_gami("දර්ශනය 1: කුඹුර\nඅමුත්තා: හලෝ\nදර්ශනය 2: ගෙදර\nගොවියා: හලෝ")
if __name__=='__main__':unittest.main()
