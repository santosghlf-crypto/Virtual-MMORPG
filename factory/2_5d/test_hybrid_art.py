import unittest,numpy as np
from hybrid_art import fit
class RegistrationTests(unittest.TestCase):
 def test_registration(self):
  pairs=[{'art':[x,y],'reference':[1.1*x+.02*y+3,-.01*x+1.08*y+4]} for x,y in [(0,0),(100,0),(0,100),(100,100),(50,10),(10,50),(80,90),(90,20)]]
  a,report=fit(pairs,12);self.assertLess(report['max_holdout'],1e-8)
  pairs[2]['reference'][0]+=70
  with self.assertRaisesRegex(ValueError,'mismatch'):fit(pairs,12)
 def test_degenerate(self):
  with self.assertRaisesRegex(ValueError,'degenerate'):fit([{'art':[x,x],'reference':[x,x]} for x in range(8)],12)
if __name__=='__main__':unittest.main()
