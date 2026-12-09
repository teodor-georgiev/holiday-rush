import unittest
from datetime import date
from optimizer import Line, Lot, allocate, optimize, remaining
D=date.fromisoformat
class Test(unittest.TestCase):
 def test_boundary(self):
  a=Line('a','P',D('2026-12-11'),100,{'X':1})
  self.assertEqual(allocate([a],[Lot('x','X',1,D('2027-01-01'))]),[])
  self.assertEqual(allocate([a],[Lot('x','X',1,D('2027-01-02'))]),['a'])
 def test_bom(self):
  a=Line('a','P',D('2026-12-11'),100,{'X':2,'Y':1})
  self.assertEqual(allocate([a],[Lot('x','X',2,D('2027-03-01'))]),[])
 def test_exact(self):
  d=D('2026-12-11'); e=D('2027-03-01')
  a=[Line('a','P',d,100,{'X':2}),Line('b','Q',d,70,{'X':1}),Line('c','Q',d,70,{'X':1})]
  self.assertEqual(allocate(a,[Lot('x','X',2,e)]),['a'])
  self.assertEqual(set(optimize(a,[Lot('x','X',2,e)])[0]),{'b','c'})
 def test_later_expiry(self):
  a=[Line('early','P',D('2026-12-11'),100,{'X':1}),Line('late','P',D('2027-01-10'),100,{'X':1})]
  lots=[Lot('x','X',1,D('2027-01-03')),Lot('y','X',1,D('2027-03-01'))]
  self.assertEqual(set(optimize(a,lots)[0]),{'early','late'})
 def test_tie_overdue(self):
  a=[Line('future','P',D('2026-12-12'),100,{'X':1}),Line('overdue','P',D('2026-12-10'),100,{'X':1})]
  self.assertEqual(optimize(a,[Lot('x','X',1,D('2027-03-01'))])[0],['overdue'])
 def test_service_floor(self):
  a=[Line('future','P',D('2026-12-12'),200,{'X':1}),Line('overdue','P',D('2026-12-10'),100,{'X':1})]
  self.assertEqual(optimize(a,[Lot('x','X',1,D('2027-03-01'))],1)[0],['overdue'])
 def test_remaining(self):
  self.assertEqual(remaining(1,1),0)
  self.assertEqual(remaining(1,0),1)
  self.assertEqual(remaining(1,2),0)
if __name__=='__main__':unittest.main()
