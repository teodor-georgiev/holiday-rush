"""Retrospective rolling-origin diagnostic of conditional arrival probabilities."""
from pathlib import Path
from datetime import date,timedelta
from collections import defaultdict
import csv,json,hashlib,time,math
from optimizer import SNAP
ROOT=Path(__file__).resolve().parents[1]
def run(root):
    t0=time.perf_counter(); source=root/"supplyShipments.csv"
    with source.open(encoding="utf-8-sig",newline="") as f:raw=list(csv.DictReader(f))
    shipments=[]
    for r in raw:
        if r["DestinationId"]!="LOC-WARE-001" or not r["ShipDate"] or r["Status"] not in ("Shipped","Delivered"):continue
        s=date.fromisoformat(r["ShipDate"][:10]); a=date.fromisoformat(r["DeliveryDate"][:10]) if r["DeliveryDate"] else None
        if s<=SNAP:shipments.append((r["ID"],r["SupplierId"],s,a))
    assert len({x[0] for x in shipments})==len(shipments)
    result=[]
    for horizon in (1,3,7):
        predictions=defaultdict(list); total=0; covered=0; ids=set(); origins=[]
        for off in range(14,6,-1):
            o=SNAP-timedelta(days=off)
            assert o+timedelta(days=horizon)<=SNAP
            origins.append(str(o))
            for sid,sup,s,a in shipments:
                if s>o or (a and a<=o):continue
                total+=1
                age=(o-s).days; mature=[]
                for _,ts,st,at in shipments:
                    if st+timedelta(days=age+horizon)>o:continue
                    lag=(at-st).days if at and at<=o else 10**6
                    if lag>age:mature.append((ts,st,int(lag<=age+horizon)))
                if not mature:continue
                pooled=sum(x[2] for x in mature)/len(mature)
                local=[x[2] for x in mature if x[0]==sup]
                shrink=(sum(local)+20*pooled)/(len(local)+20)
                recent=[x[2] for x in mature if x[1]>=o-timedelta(days=age+horizon+6)]
                rec=sum(recent)/len(recent) if len(recent)>=20 else pooled
                y=int(a is not None and a<=o+timedelta(days=horizon))
                for k,v in (("pooled",pooled),("supplierShrinkage",shrink),("recentPooled",rec)):predictions[k].append((y,v))
                covered+=1;ids.add(sid)
        def score(xs):
            if not xs:return None
            brier=sum((y-p)**2 for y,p in xs)/len(xs)
            log=-sum(y*math.log(min(1-1e-6,max(1e-6,p)))+(1-y)*math.log(1-min(1-1e-6,max(1e-6,p))) for y,p in xs)/len(xs)
            return {"brier":brier,"logLoss":log,"meanPrediction":sum(p for _,p in xs)/len(xs),"observedRate":sum(y for y,_ in xs)/len(xs)}
        result.append({"horizon":horizon,"origins":origins,"eligibleRows":total,"supportedRows":covered,"distinctSupportedShipments":len(ids),"metrics":{k:score(v) for k,v in predictions.items()}})
    return {"runId":"conditional-arrival-rolling-diagnostic-v1","snapshot":str(SNAP),"results":result,"sourceHash":hashlib.sha256(source.read_bytes()).hexdigest(),"scope":"Exploratory chronological diagnostic, repeated shipment-date rows, outcomes mature by snapshot. Fixed supplier shrinkage and 7-day recent-cohort baseline. Snapshot statuses and retrospective timestamps; no historical ETA versions. Not an untouched independent holdout; no promotion.","runtimeSeconds":round(time.perf_counter()-t0,4)}
if __name__=="__main__":
    r=run(ROOT/"dataset");(ROOT/"frontend/data/arrival-rolling-diagnostic.json").write_text(json.dumps(r,indent=2)+"\n");print(json.dumps(r,indent=2))
