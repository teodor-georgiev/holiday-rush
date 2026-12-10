"""Fixed Bayesian smoothing diagnostic and price sensitivity of frozen scenario paths."""
from pathlib import Path
from datetime import date,timedelta
from collections import defaultdict
from functools import lru_cache
import csv,json,hashlib,time,math
from scipy.stats import beta
from optimizer import SNAP
ROOT=Path(__file__).resolve().parents[1]
def run(root=ROOT):
    t0=time.perf_counter(); source=root/"dataset/supplyShipments.csv"; data=root/"frontend/data"
    with source.open(encoding="utf-8-sig",newline="") as f:raw=list(csv.DictReader(f))
    shipments=[]
    for r in raw:
        if r["DestinationId"]!="LOC-WARE-001" or not r["ShipDate"] or r["Status"] not in ("Shipped","Delivered"):continue
        s=date.fromisoformat(r["ShipDate"][:10]); a=date.fromisoformat(r["DeliveryDate"][:10]) if r["DeliveryDate"] else None
        if s<=SNAP:shipments.append((r["ID"],r["SupplierId"],s,a))
    assert len({x[0] for x in shipments})==len(shipments)
    @lru_cache(None)
    def cohort(o,age,h):
        n=k=0; local=defaultdict(lambda:[0,0])
        for _,sup,s,a in shipments:
            if s+timedelta(days=age+h)>o:continue
            lag=(a-s).days if a and a<=o else 10**6
            if lag<=age:continue
            y=int(lag<=age+h);n+=1;k+=y;local[sup][0]+=1;local[sup][1]+=y
        return n,k,local
    def prediction(o,age,h,sup):
        n,k,local=cohort(o,age,h)
        if not n:return None
        p=k/n;ln,lk=local.get(sup,(0,0))
        return {"pooled":p,"supplierShrinkage":(lk+20*p)/(ln+20),"laplace":(k+1)/(n+2),"jeffreys":(k+.5)/(n+1),"n":n,"k":k}
    def score(xs):
        n=len(xs);p=lambda z:min(1-1e-6,max(1e-6,z))
        return {"brier":sum((y-v)**2 for y,v in xs)/n,"logLoss":-sum(y*math.log(p(v))+(1-y)*math.log(1-p(v)) for y,v in xs)/n,"meanPrediction":sum(v for y,v in xs)/n,"observedRate":sum(y for y,v in xs)/n}
    results=[]
    for h in (1,3,7):
        preds=defaultdict(list);eligible=0
        for off in range(14,6,-1):
            o=SNAP-timedelta(days=off)
            for _,sup,s,a in shipments:
                if s>o or (a and a<=o):continue
                eligible+=1;v=prediction(o,(o-s).days,h,sup)
                if v is None:continue
                y=int(a is not None and a<=o+timedelta(days=h))
                for k in ("pooled","supplierShrinkage","laplace","jeffreys"):preds[k].append((y,v[k]))
        results.append({"days":h,"eligibleRows":eligible,"supportedRows":len(preds["pooled"]),"metrics":{k:score(v) for k,v in preds.items()}})
    prior=json.loads((data/"arrival-rolling-diagnostic.json").read_text())
    for new,old in zip(results,prior["results"]):
        assert new["supportedRows"]==old["supportedRows"]
        for m in ("pooled","supplierShrinkage"):
            assert abs(new["metrics"][m]["brier"]-old["metrics"][m]["brier"])<1e-12
    current=[]
    for sid,sup,s,a in shipments:
        if a and a<=SNAP:continue
        age=(SNAP-s).days;rec={"id":sid,"supplier":sup,"ageDays":age,"horizons":{}}
        for h in (1,3,7):
            v=prediction(SNAP,age,h,sup)
            if v is None:rec["horizons"][str(h)]=None;continue
            n,k=v["n"],v["k"]
            lo,hi=beta.ppf([.05,.95],k+1,n-k+1)
            rec["horizons"][str(h)]={"p":v["laplace"],"lower":float(lo),"upper":float(hi),"support":n,"raw":v["pooled"]}
        # Conservative monotone envelope only among supported horizons.
        prev=1.
        for h in (7,3,1):
            x=rec["horizons"][str(h)]
            if x is not None:x["p"]=min(prev,x["p"]);prev=x["p"]
        current.append(rec)
    assert len(current)==110
    groups=[]
    for sup in sorted({x["supplier"] for x in current}):
        rows=[x for x in current if x["supplier"]==sup]
        vals=[x["horizons"]["7"] for x in rows if x["horizons"]["7"] is not None]
        groups.append({"supplier":sup,"shipments":len(rows),"supported":len(vals),"expected7":sum(x["p"] for x in vals),"rawExpected7":sum(x["raw"] for x in vals),"minSupport":min((x["support"] for x in vals),default=0)})
    frontier=json.loads((data/"dated-basket-frontier.json").read_text())
    def breakdown(v):
        # Original proxy = spend + .1*backlog basket-days + 10*ending backlog.
        days=(v["proxyCost"]-v["spend"]-10*v["meanEndingBacklog"])/.1
        assert days>=-1e-7
        return {"spend":v["spend"],"ending":v["meanEndingBacklog"],"basketDays":max(0,days),"service":v["onTimeReservationRate"]}
    econ=[]
    for h in frontier["horizons"]:
        train={k:breakdown(v) for k,v in h["training"].items()};ev={k:breakdown(v) for k,v in h["evaluation"].items()}
        for k,v in ev.items():assert abs(v["basketDays"]-h["evaluation"][k]["meanBacklogBasketDays"])<1e-7
        econ.append({"days":h["days"],"policies":[{"id":k,"train":v,"evaluation":ev[k],"purchases":h["purchases"][k]} for k,v in train.items()]})
    return {"runId":"arrival-calibration-economics-v1","snapshot":str(SNAP),"arrival":{"diagnostic":results,"current":current,"groups":groups,"method":"Fixed Beta(1,1) smoothing, 90% posterior intervals for historical rate, not future predictive guarantees. Retrospective rolling diagnostic; prior origins already exposed. No independent operational validation or promotion."},"economics":{"horizons":econ,"defaultTerminalPenalty":10,"defaultBasketDayPenalty":.1,"scope":"Reprices frozen scenario results; no actual stockout penalties or SLA available. Observed historical median unit purchase costs; all penalty values and targets are hypothetical."},"sourceHashes":{"supplyShipments.csv":hashlib.sha256(source.read_bytes()).hexdigest(),"dated-basket-frontier.json":hashlib.sha256((data/"dated-basket-frontier.json").read_bytes()).hexdigest(),"arrival-rolling-diagnostic.json":hashlib.sha256((data/"arrival-rolling-diagnostic.json").read_bytes()).hexdigest()},"runtimeSeconds":round(time.perf_counter()-t0,4)}
if __name__=="__main__":
    r=run();(ROOT/"frontend/data/calibration-economics.json").write_text(json.dumps(r,indent=2)+"\n")
    print(json.dumps({"runtime":r["runtimeSeconds"],"diagnostic":r["arrival"]["diagnostic"],"groups":r["arrival"]["groups"]},indent=2))
