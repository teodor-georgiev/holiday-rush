import unittest
from basket_recovery import solve,REVIEW
from optimizer import Line,Lot
from datetime import timedelta
class BasketRecovery(unittest.TestCase):
 def test_budget_and_complete_bom(self):
  lines=[Line('a','P',REVIEW,100,{'X':1,'Y':1}),Line('b','P',REVIEW,90,{'X':1,'Y':1})]
  lots=[Lot('x','X',2,REVIEW+timedelta(days=60))]
  self.assertEqual(solve(lines,lots,{'X':10,'Y':20},0)['baskets'],0)
  r=solve(lines,lots,{'X':10,'Y':20},20)
  self.assertEqual((r['baskets'],r['purchaseCents'],r['netProxyCents']),(1,20,80))
  self.assertEqual(solve(lines,lots,{'X':10,'Y':20},40)['netProxyCents'],150)
 def test_expiry_boundary(self):
  lines=[Line('a','P',REVIEW,100,{'X':1})]
  self.assertEqual(solve(lines,[Lot('x','X',1,REVIEW+timedelta(days=21))],{'X':20},0)['baskets'],0)
if __name__=='__main__':unittest.main()
