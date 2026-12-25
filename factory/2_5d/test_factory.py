import copy,json,unittest
from pathlib import Path
from compile_blueprint import compile_blueprint
B=json.loads((Path(__file__).parent/'examples/c07_access.json').read_text())
class Tests(unittest.TestCase):
 def test_valid(self):
  c=compile_blueprint(B);self.assertGreater(c['nav']['reachable'],3000);self.assertEqual(len(c['nav']['waypoints']),5);self.assertEqual(c['nav']['dimensions'],[89,65])
 def test_collision(self):
  a=copy.deepcopy(B);a['spawn']=a['props'][1]['at']
  with self.assertRaisesRegex(ValueError,'blocked spawn'):compile_blueprint(a)
 def test_intersection(self):
  a=copy.deepcopy(B);a['props'][2]['at']=a['props'][1]['at']
  with self.assertRaisesRegex(ValueError,'overlap'):compile_blueprint(a)
 def test_unreachable(self):
  a=copy.deepcopy(B);a['walk']['waypoints'].append(a['props'][1]['at'])
  with self.assertRaisesRegex(ValueError,'unreachable'):compile_blueprint(a)
 def test_generation_deterministic(self):
  self.assertEqual(compile_blueprint(B),compile_blueprint(B))
 def test_requests(self):
  from generate_blueprint import generate
  for kind in ('access','laboratory','warehouse'):
   r={'schema':1,'id':kind,'title':kind.title(),'archetype':kind,'size':[26,18],'mood':'emergency','density':'detailed','seed':101}
   a=generate(r);c=compile_blueprint(a);self.assertEqual(a,generate(r));self.assertGreater(c['nav']['reachable'],3000)
 def test_request_bad_values(self):
  from generate_blueprint import generate
  with self.assertRaisesRegex(ValueError,'request id'):generate({'schema':1,'id':'../x','title':'test'})
if __name__=='__main__':unittest.main()
