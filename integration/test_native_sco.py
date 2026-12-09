import unittest
from datetime import datetime,timezone,timedelta
from native_sco import manifest,validate_preview,reconcile,humidity_candidate,local_url
class NativeTests(unittest.TestCase):
 def setUp(self):
  self.now=datetime(2026,12,9,20,tzinfo=timezone.utc)
  self.forecast={"source":"US National Weather Service","location":"Harrisburg, PA","issued":self.now.isoformat(),"hours":[{"time":self.now.isoformat(),"humidity":85}]}
 def test_source_manifest(self):self.assertEqual(sum(v["rows"] for v in manifest().values()),30938)
 def test_preview_fails_closed(self):
  with self.assertRaises(ValueError):validate_preview({"verified":False},{})
 def test_reconcile(self):
  expected={"x.csv":{"rows":10}}; report={"ok":True,"tables":[{"file":"x.csv","ok":True,"rows":7,"skippedRows":3}]}
  self.assertEqual(reconcile(report,expected),[])
  report["tables"][0]["ignoredHeaders"]=["DeliveryDate"];self.assertTrue(reconcile(report,expected))
 def test_orphans_and_skips(self):
  expected={"x.csv":{"rows":10}};self.assertTrue(reconcile({"ok":True,"tables":[{"file":"x.csv","ok":True,"rows":10,"orphanRows":1}]},expected))
  self.assertTrue(reconcile({"ok":True,"tables":[{"file":"x.csv","ok":True,"skipped":True}]},expected))
 def test_humidity_threshold_and_uid(self):
  a=humidity_candidate(self.forecast,self.now);self.assertEqual(a["uid"],humidity_candidate(self.forecast,self.now+timedelta(minutes=30))["uid"])
  self.forecast["hours"][0]["humidity"]=79;self.assertIsNone(humidity_candidate(self.forecast,self.now))
 def test_stale_and_wrong_source(self):
  with self.assertRaises(ValueError):humidity_candidate(self.forecast,self.now+timedelta(days=1))
  self.forecast["source"]="mock"
  with self.assertRaises(ValueError):humidity_candidate(self.forecast,self.now)
 def test_loopback_only(self):
  self.assertEqual(local_url({"URL":"http://127.0.0.1:3000/"},"URL"),"http://127.0.0.1:3000")
  with self.assertRaises(ValueError):local_url({"URL":"http://external.example"},"URL")
if __name__=="__main__":unittest.main()
