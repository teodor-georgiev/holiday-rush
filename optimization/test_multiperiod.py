import unittest
import numpy as np
from multiperiod import correction, calibrate, simulate
class TestMulti(unittest.TestCase):
 def test_rank(self):
  self.assertIsNone(correction([1,2,3],.2))
  self.assertEqual(correction([1,2,3,4],.2),4)
 def test_maturity(self):
  a=np.arange(22*2).reshape(22,2)
  x=calibrate(a,15,3)
  self.assertEqual(x,calibrate(np.concatenate([a[:15],a[15:]+9999]),15,3))
  self.assertLessEqual(max(x['origins'])+3,15)
 def test_receipt_lead_and_backlog(self):
  demand=np.array([[[1],[0],[0]]])
  arrivals=np.zeros((1,3,1),int)
  arrivals[0,2,0]=1
  opening=np.zeros((1,65),int)
  r=simulate(demand,arrivals,opening,np.array([1.]),np.zeros((3,1)),np.zeros((3,1)),False,lead=2)
  self.assertEqual(r['onTimeRate'],0)
  self.assertEqual(r['terminalBacklog'],0)
  self.assertEqual(r['backlogUnitDays'],2)
 def test_expiry(self):
  d=np.array([[[0],[1]]])
  opening=np.zeros((1,65),int);opening[0,0]=1
  r=simulate(d,np.zeros_like(d),opening,np.array([1.]),np.zeros((2,1)),np.zeros((2,1)),False)
  self.assertEqual(r['wasteUnits'],1)
  self.assertEqual(r['terminalBacklog'],1)
if __name__=='__main__':unittest.main()
