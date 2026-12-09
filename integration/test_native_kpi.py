import unittest
from native_kpi import definitions,baseline,validate_schema,check_values,REQUIRED
class KPI(unittest.TestCase):
 def test_baseline(self):
  b=baseline();self.assertEqual(b["sourceRows"],1777);self.assertEqual(b["eligible"],1667);self.assertEqual(round(b["rate"],1),59.6);self.assertEqual(len(b["suppliers"]),6)
 def test_definition(self):
  c,k=definitions();self.assertEqual(k["deepseeKpiSpec"]["cube"],c["cubeName"]);self.assertEqual(k["deepseeKpiSpec"]["kpiMeasure"],c["measures"][0]["name"]);self.assertNotEqual(k["deepseeKpiSpec"]["kpiConditions"],k["deepseeKpiSpec"]["baseConditions"])
 def test_schema(self):
  with self.assertRaises(ValueError):validate_schema({"className":"SC.Data.SupplyShipment","properties":[]})
  validate_schema({"className":"SC.Data.SupplyShipment","properties":[{"name":k,"type":"%TimeStamp" if "Time" in k else "%String"} for k in REQUIRED]})
 def test_parity(self):
  check_values({"values":[{"value":59.6}]},baseline())
  with self.assertRaises(ValueError):check_values({"values":[{"value":0.596}]},baseline())
if __name__=="__main__":unittest.main()
