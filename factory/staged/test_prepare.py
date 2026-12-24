import copy, json, unittest
from pathlib import Path
from prepare import compile_blueprint
BASE=json.loads(Path(__file__).with_name('lab.json').read_text())
class BlueprintTests(unittest.TestCase):
    def test_pilot(self):
        result=compile_blueprint(BASE);self.assertTrue(all(x['reached'] for x in result['waypoints']));self.assertGreater(result['reachable_cells'],3000)
    def test_three_campaign_sectors(self):
        for filename in ('entrance.json','lab_inked.json','heavy.json'):
            with self.subTest(sector=filename):
                blueprint=json.loads(Path(__file__).with_name(filename).read_text());r=compile_blueprint(blueprint)
                self.assertTrue(all(w['reached'] for w in r['waypoints']))
                self.assertLessEqual(len(r['obstacles']),256)
                self.assertEqual(r['art'],'inked')
    def test_studio_comparison(self):
        p=Path(__file__).with_name('studio')/'compare.json';b=json.loads(p.read_text());r=compile_blueprint(b)
        self.assertEqual(sum(x.get('variant')=='studio' for x in r['props']),3)
        self.assertEqual(len(r['props']),6)
        self.assertTrue(all(w['reached'] for w in r['waypoints']))
        b['art']='classic'
        with self.assertRaisesRegex(ValueError,'variant'):compile_blueprint(b)
    def test_refined_sectors(self):
        expected={'entrance':40,'lab_inked':37,'heavy':48}
        for sector,count in expected.items():
            p=Path(__file__).with_name(sector+'_refined.json');b=json.loads(p.read_text());r=compile_blueprint(b)
            self.assertEqual(len(r['props']),count);self.assertTrue(all(w['reached'] for w in r['waypoints']))
            self.assertTrue(any(x.get('rotation')==90 for x in r['props']))
            self.assertTrue(any(x.get('variant')=='studio' for x in r['props']))
    def test_desert_blueprints(self):
        for sector,indoor,count in [('exterior',False,31),('interior',True,32)]:
            with self.subTest(sector=sector):
                b=json.loads((Path(__file__).with_name('desert')/(sector+'.json')).read_text());r=compile_blueprint(b)
                self.assertEqual(r['indoor'],indoor);self.assertEqual(len(r['props']),count)
                self.assertEqual(len(r['waypoints']),5);self.assertTrue(all(w['reached'] for w in r['waypoints']))
                self.assertLessEqual(len(r['obstacles']),256)
    def test_invalid_rotation(self):
        b=copy.deepcopy(BASE);b['props'][0]['rotation']=45
        with self.assertRaisesRegex(ValueError,'right angle'):compile_blueprint(b)
    def test_invalid_art_profile(self):
        b=copy.deepcopy(BASE);b['art']='not-a-profile'
        with self.assertRaisesRegex(ValueError,'profile'):compile_blueprint(b)
    def test_invalid_door(self):
        b=copy.deepcopy(BASE);b['walls'][4]['doors'][0][1]=.1
        with self.assertRaisesRegex(ValueError,'door'):compile_blueprint(b)
    def test_blocked_spawn(self):
        b=copy.deepcopy(BASE);b['spawn']=[-8.9,-7.4]
        with self.assertRaisesRegex(ValueError,'blocked spawn'):compile_blueprint(b)
    def test_intersecting_props(self):
        b=copy.deepcopy(BASE);b['props'].append(copy.deepcopy(b['props'][0]))
        with self.assertRaisesRegex(ValueError,'intersects'):compile_blueprint(b)
    def test_disconnected_room(self):
        b=copy.deepcopy(BASE);b['walls'][4]['doors']=[];b['walls'][6]['doors']=[]
        with self.assertRaisesRegex(ValueError,'unreachable'):compile_blueprint(b)
    def test_invalid_lights(self):
        b=copy.deepcopy(BASE);b['lights'][0]['energy']=9
        with self.assertRaisesRegex(ValueError,'lighting'):compile_blueprint(b)
if __name__=='__main__':unittest.main()
