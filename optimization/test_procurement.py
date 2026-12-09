import unittest
import numpy as np
from procurement import choose, objective, bootstrap
class ProcurementTests(unittest.TestCase):
 def test_optimum(self):
  d=np.array([0,2,5,8,10]); c=2.0
  q=choose(d,c)
  self.assertAlmostEqual(objective(q,d,c),min(objective(i,d,c) for i in range(11)))
 def test_no_demand(self): self.assertEqual(choose(np.zeros(10),5),0)
 def test_bootstrap(self):
  a=np.array([[1,2],[4,8]])
  z=bootstrap(a,30,7,9)
  self.assertEqual(z.shape,(30,2))
  self.assertTrue(np.all(z[:,1]==2*z[:,0]))
  self.assertTrue(np.array_equal(z,bootstrap(a,30,7,9)))
if __name__=='__main__':unittest.main()
