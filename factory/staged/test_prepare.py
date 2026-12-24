import copy, json, unittest
from pathlib import Path
from prepare import compile_blueprint
BASE=json.loads(Path(__file__).with_name('lab.json').read_text())
class BlueprintTests(unittest.TestCase):
    def test_pilot(self):
        result=compile_blueprint(BASE);self.assertTrue(all(x['reached'] for x in result['waypoints']));self.assertGreater(result['reachable_cells'],3000)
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
