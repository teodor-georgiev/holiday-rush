"""Compact, deterministic dashboard evidence; no new model fitting."""
from pathlib import Path
import csv,json
ROOT=Path(__file__).resolve().parents[1]
def build(root=ROOT):
    data=root/"frontend/data"
    arr=json.loads((data/"probabilistic-supply-pilot.json").read_text())
    risk=json.loads((data/"dated-basket-frontier.json").read_text())
    with (root/"dataset/suppliers.csv").open(encoding="utf-8-sig",newline="") as f: suppliers={r["ID"]:r["Name"] for r in csv.DictReader(f)}
    groups=[]
    for sid in sorted({x["supplier"] for x in arr["arrivals"]["records"]}):
        xs=[x for x in arr["arrivals"]["records"] if x["supplier"]==sid]
        supported=[x for x in xs if x["p7"] is not None]
        groups.append({"id":sid,"name":suppliers[sid],"shipments":len(xs),"unsupported":len(xs)-len(supported),"expectedWithin7":sum(x["p7"] for x in supported),"units":sum(x["units"] for x in xs)})
    out={"snapshot":risk["snapshot"],"paths":risk["scenarioCounts"][1],"validation":arr["validation"],"arrivals":{k:v for k,v in arr["arrivals"].items() if k!="records"},"suppliers":groups,"horizons":[{"days":h["days"],"selectedOnTraining":h["selectedOnTraining"],"targets":h["serviceTargets"],"productRisk":h["evaluation"]["noBuy"]["productRisk"],"policies":[{"id":k,**{j:v[j] for j in ("spend","proxyCost","meanEndingBacklog","onTimeReservationRate")},"purchases":h["purchases"][k]} for k,v in h["evaluation"].items()]} for h in risk["horizons"]],"scope":risk["scope"],"sourceRuns":[arr["runId"],risk["runId"]]}
    diag=json.loads((data/"arrival-rolling-diagnostic.json").read_text())
    out["arrivalDiagnostic"]=[{"days":x["horizon"],"supportedRows":x["supportedRows"],"eligibleRows":x["eligibleRows"],"metrics":x["metrics"]} for x in diag["results"]]
    assert sum(x["shipments"] for x in groups)==out["arrivals"]["shipments"]
    assert sum(x["unsupported"] for x in groups)==out["arrivals"]["unsupported7"]
    return out
if __name__=="__main__":
    (ROOT/"frontend/data/supply-research.json").write_text(json.dumps(build(),indent=2)+"\n")
