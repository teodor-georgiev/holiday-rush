import json,unittest
from calibration_economics import ROOT,run
class CalibrationEconomicsTests(unittest.TestCase):
 def test_reproducibility_and_support(self):
  r=run();old=json.loads((ROOT/"frontend/data/calibration-economics.json").read_text())
  r.pop("runtimeSeconds");old.pop("runtimeSeconds");self.assertEqual(r,old)
  self.assertEqual(len(r["arrival"]["current"]),110)
  self.assertEqual(sum(x["horizons"]["7"] is None for x in r["arrival"]["current"]),18)
  for x in r["arrival"]["current"]:
   vals=[v["p"] for v in x["horizons"].values() if v is not None]
   self.assertEqual(vals,sorted(vals))
   self.assertTrue(all(0<=v<=1 for v in vals))
 def test_default_price_parity(self):
  r=run();old=json.loads((ROOT/"frontend/data/dated-basket-frontier.json").read_text())
  for h,prior in zip(r["economics"]["horizons"],old["horizons"]):
   for p in h["policies"]:
    v=p["evaluation"]
    self.assertAlmostEqual(v["spend"]+10*v["ending"]+.1*v["basketDays"],prior["evaluation"][p["id"]]["proxyCost"])
if __name__=="__main__":unittest.main()
