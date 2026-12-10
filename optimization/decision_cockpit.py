"""Rebuild compact decision data from the frozen planning outputs, without retraining."""
import json
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
DATA=ROOT/"frontend"/"data"
def read(name): return json.loads((DATA/(name+".json")).read_text())
def build():
    f,m,r,o=map(read,("future-plan","multiperiod","basket-recovery","operations-brief"))
    d={"snapshot":f["snapshot"],"paths":f["evaluationPaths"],"forecast":[{"date":x["label"],**x["values"]["all"]} for x in f["dailyForecast"][:7]],"week":f["weeklyForecast"][0]["values"]["all"],"policies":[{"id":k,**{a:b for a,b in v.items() if a!="daily"}} for k,v in m["evaluation"].items()],"demand":r["demand"],"review":r["review"],"scenarios":[{k:x[k] for k in ("delay","hold","budgetCents","baskets","purchaseCents","purchaseLines")} for x in r["scenarios"]],"sourceRunIds":[f["sourceRunId"],r["runId"]]}
    assert d["demand"]==o["overdue"]["baskets"]+o["dueSeven"]["baskets"]
    assert len(d["forecast"])==7 and len(d["policies"])==3
    assert len(d["scenarios"])==len({(x["delay"],x["hold"],x["budgetCents"]) for x in d["scenarios"]})==18
    assert all(0<=x["baskets"]<=d["demand"] and 0<=x["purchaseCents"]<=x["budgetCents"] for x in d["scenarios"])
    return d
if __name__=="__main__":
    (DATA/"decision-cockpit.json").write_text(json.dumps(build(),indent=2)+"\n")
