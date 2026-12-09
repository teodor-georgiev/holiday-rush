import unittest
import numpy as np
from planning_visuals import bins,forecast_periods,operation_periods,FLOW,LEVEL
class TestVisuals(unittest.TestCase):
 def test_bins(self):
  self.assertEqual(bins(52,True),[(0,1),(1,8),(8,15),(15,22),(22,29),(29,36),(36,43),(43,50),(50,52)])
 def test_joint_quantiles(self):
  b=np.array([[[0,10],[0,10]],[[10,0],[10,0]]])
  result=forecast_periods(b,np.zeros((3,2),int),['a','b'],True)
  self.assertEqual(result[0]['values']['all']['p10'],20)
  self.assertEqual(result[0]['values']['all']['p90'],20)
 def test_weekly_stock_not_summed(self):
  d=[{**{k:1. for k in FLOW},**{k:float(i) for k in LEVEL}} for i in range(3)]
  r=operation_periods(d,True)
  self.assertEqual(r[1]['meanDemand'],2)
  self.assertEqual(r[1]['meanBacklog'],2)
  self.assertEqual(r[1]['proxyCost'],10)
if __name__=='__main__':unittest.main()
