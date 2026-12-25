import json,unittest
from pathlib import Path
import design
from prepare import compile_blueprint
class Nexus(unittest.TestCase):
 def test_districts(self):
  for sector,inner,n in [('port',False,42),('market',True,43),('corp',False,44),('industry',True,50)]:
   with self.subTest(sector=sector):
    r=compile_blueprint(json.loads((Path(__file__).parent/(sector+'.json')).read_text()))
    self.assertEqual(r['indoor'],inner);self.assertEqual(len(r['props']),n);self.assertTrue(all(w['reached'] for w in r['waypoints']));self.assertLess(len(r['obstacles']),256)
if __name__=='__main__':unittest.main()
