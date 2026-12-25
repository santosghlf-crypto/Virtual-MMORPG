import json,unittest
from pathlib import Path
import design_city
from prepare import compile_blueprint
class City(unittest.TestCase):
 def test_open_redesign(self):
  for sector,count in [('port',49),('market',47),('corp',44),('industry',44)]:
   with self.subTest(sector=sector):
    r=compile_blueprint(json.loads((Path(__file__).parent/(sector+'.json')).read_text()))
    self.assertFalse(r['indoor']);self.assertEqual(r['walls'],[]);self.assertEqual(r['segments'],[]);self.assertEqual(r['doorframes'],[]);self.assertEqual(len(r['props']),count);self.assertEqual(len(r['obstacles']),count);self.assertEqual(len(r['waypoints']),6);self.assertTrue(all(w['reached'] for w in r['waypoints']))
if __name__=='__main__':unittest.main()
