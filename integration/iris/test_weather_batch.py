import unittest,tempfile,csv
from pathlib import Path
from datetime import datetime,timezone,timedelta
from weather_batch import prepare,write_batch,FIELDS
class WeatherTests(unittest.TestCase):
 def setUp(self):
  self.now=datetime(2026,12,9,21,tzinfo=timezone.utc)
  self.f={"source":"US National Weather Service","location":"Harrisburg, PA","issued":self.now.isoformat(),"hours":[{"time":(self.now+timedelta(hours=i)).isoformat(),"humidity":rh} for i,rh in enumerate([79,80,92])]}
 def test_boundary_and_csv(self):
  rows,r=prepare(self.f,self.now);self.assertEqual((r["rows"],r["highHours"],r["peakHumidity"]),(3,2,92));self.assertEqual([x[5] for x in rows],[0,1,1])
  with tempfile.TemporaryDirectory() as d:
   p=Path(d)/"forecast.csv";write_batch(p,rows)
   with p.open() as f:self.assertEqual(next(csv.reader(f)),FIELDS)
 def test_idempotent(self):
  rows,_=prepare(self.f,self.now);self.f["hours"]+=self.f["hours"];self.assertEqual(prepare(self.f,self.now)[0],rows)
 def test_conflict(self):
  self.f["hours"].append({**self.f["hours"][0],"humidity":90})
  with self.assertRaises(ValueError):prepare(self.f,self.now)
 def test_stale(self):
  with self.assertRaises(ValueError):prepare(self.f,self.now+timedelta(hours=13))
 def test_invalid(self):
  self.f["hours"][0]["humidity"]=True
  with self.assertRaises(ValueError):prepare(self.f,self.now)
 def test_wrong_source(self):
  self.f["source"]="fixture"
  with self.assertRaises(ValueError):prepare(self.f,self.now)
 def test_no_current_hours(self):
  self.f["hours"]=[]
  with self.assertRaises(ValueError):prepare(self.f,self.now)
if __name__=="__main__":unittest.main()
