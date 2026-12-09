import unittest
from datetime import date,timedelta
from optimizer import Line,Lot,SNAP
from scenarios import Receipt,replay
class Scenarios(unittest.TestCase):
 def test_no_early_receipt_and_backlog(self):
  l=Line('a','P',SNAP,100,{'X':1})
  r=Receipt('r','X',1,SNAP+timedelta(days=2))
  s=replay([l],[],[r],0,60,'chronological')
  self.assertEqual((s['served'],s['onTime'],s['lateServed']),(1,0,1))
 def test_short_life(self):
  l=Line('a','P',SNAP,100,{'X':1})
  r=Receipt('r','X',1,SNAP+timedelta(days=1))
  self.assertEqual(replay([l],[],[r],0,21,'chronological')['served'],0)
 def test_initial_and_inbound_conserve(self):
  a=[Line(str(i),'P',SNAP,100,{'X':1}) for i in range(3)]
  l=Lot('l','X',1,SNAP+timedelta(days=90))
  r=Receipt('r','X',1,SNAP+timedelta(days=1))
  s=replay(a,[l],[r],0,60,'chronological')
  self.assertEqual((s['served'],s['onTime'],s['remaining']),(2,1,1))
 def test_overdue_never_on_time(self):
  l=Line('a','P',SNAP-timedelta(days=1),100,{'X':1})
  s=replay([l],[Lot('l','X',1,SNAP+timedelta(days=90))],[],0,60,'chronological')
  self.assertEqual((s['served'],s['overdueServed'],s['onTime']),(1,1,0))
if __name__=='__main__':unittest.main()
