import json,unittest
from supply_research_visuals import ROOT,build
class SupplyResearchTests(unittest.TestCase):
    def test_artifact_exact_parity(self):
        self.assertEqual(build(),json.loads((ROOT/"frontend/data/supply-research.json").read_text()))
    def test_frozen_policy_selection(self):
        d=build()
        h=next(x for x in d["horizons"] if x["days"]==14)
        self.assertEqual(h["targets"]["0.98"],"scale0.5")
        p=next(x for x in h["policies"] if x["id"]==h["targets"]["0.98"])
        self.assertAlmostEqual(p["spend"],705.25)
        self.assertGreaterEqual(p["onTimeReservationRate"],.98)
    def test_unknown_arrivals_not_counted_as_supported(self):
        d=build()
        self.assertEqual(d["arrivals"]["unsupported7"],18)
        self.assertLessEqual(d["arrivals"]["expectedArrivingShipments7"],d["arrivals"]["shipments"]-d["arrivals"]["unsupported7"])
if __name__=="__main__":unittest.main()
