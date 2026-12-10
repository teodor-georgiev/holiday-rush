"""Fixed chronological shipment benchmark and conservative seven-day component decision pilot."""
from pathlib import Path
from collections import defaultdict, Counter
from datetime import date,timedelta
from decimal import Decimal
import csv,json,hashlib,time
import numpy as np
from optimizer import SNAP,load
from procurement import bootstrap,choose,objective
ROOT=Path(__file__).resolve().parents[1]
def day(x): return date.fromisoformat(x[:10]) if x else None
def run(root):
    started=time.perf_counter()
    tables={}
    def rows(name):
        if name not in tables:
            with (root/(name+".csv")).open(encoding="utf-8-sig",newline="") as f: tables[name]=list(csv.DictReader(f))
        return tables[name]
    shipments=[]
    for r in rows("supplyShipments"):
        s=day(r["ShipDate"]); a=day(r["DeliveryDate"])
        if r["DestinationId"]!="LOC-WARE-001" or not s or s>SNAP or r["Status"] not in ("Shipped","Delivered"):continue
        if a and a<s:raise ValueError("negative transit")
        shipments.append((r["ID"],r["SupplierId"],s,a))
    assert len({x[0] for x in shipments})==len(shipments)
    def prob(supplier,elapsed,h,origin,shrink=True):
        # Only cohorts mature for the full horizon at the prediction origin.
        mature=[(sup,(a-s).days if a and a<=origin else 10**6) for _,sup,s,a in shipments if s+timedelta(days=elapsed+h)<=origin]
        at_risk=[(sup,t) for sup,t in mature if t>elapsed] if elapsed>=0 else mature
        if not at_risk:return None,0,0
        # elapsed=-1 is not used; at ship date include same-day delivery using separate benchmark.
        p=sum(t<=elapsed+h for _,t in at_risk)/len(at_risk)
        local=[t for sup,t in at_risk if sup==supplier]
        v=(sum(t<=elapsed+h for t in local)+20*p)/(len(local)+20) if shrink else p
        return float(v),len(at_risk),len(local)
    cutoff=date(2026,12,4); start=date(2026,12,5); end=date(2026,12,8)
    train=[(sup,int(a is not None and a<=s+timedelta(days=3))) for _,sup,s,a in shipments if s+timedelta(days=3)<=cutoff]
    test=[(sup,int(a is not None and a<=s+timedelta(days=3))) for _,sup,s,a in shipments if start<=s<=end]
    assert train and test
    p=np.mean([y for _,y in train]); local=defaultdict(list)
    for sup,y in train:local[sup].append(y)
    y=np.array([y for _,y in test]); pooled=np.full(len(y),p); shrunk=np.array([(sum(local[sup])+20*p)/(len(local[sup])+20) for sup,_ in test])
    def metrics(v):
        z=np.clip(v,1e-6,1-1e-6)
        return {"brier":float(np.mean((v-y)**2)),"logLoss":float(-np.mean(y*np.log(z)+(1-y)*np.log(1-z)))}
    validation={"target":"delivered within 3 calendar days of shipment","trainMatureBy":str(cutoff),"testShipDates":[str(start),str(end)],"trainRows":len(train),"testRows":len(test),"positiveRate":float(y.mean()),"pooled":metrics(pooled),"supplierShrinkage":metrics(shrunk)}
    # Fixed model comparison; held-out result reported, not used to tune shrinkage.
    # Supplier-specific candidate used in scenario analysis, not promoted as a champion.
    current={}
    for sid,sup,s,a in shipments:
        if a and a<=SNAP:continue
        elapsed=(SNAP-s).days
        probs=[prob(sup,elapsed,h,SNAP) for h in (1,3,7)]
        current[sid]={"supplier":sup,"elapsedDays":elapsed,"p1":probs[0][0],"p3":probs[1][0],"p7":probs[2][0],"riskSet7":probs[2][1],"supplierRiskSet7":probs[2][2]}
    products=rows("products"); prods=sorted(r["ID"] for r in products if r["Type"]=="Product");parts=sorted(r["ID"] for r in products if r["Type"]=="Part")
    names={r["ID"]:r["Name"] for r in products}; pi={p:i for i,p in enumerate(prods)}; ci={p:i for i,p in enumerate(parts)}
    bom=np.zeros((len(prods),len(parts)),int)
    for r in rows("BOM"):
        assert r["Is Alternate"]=="NO" and not r["Parent Item Id"]
        bom[pi[r["ProductId"]],ci[r["ItemId"]]]+=int(Decimal(r["Quantity"]))
    orders={r["ID"]:day(r["PlacedDate"]) for r in rows("salesOrders") if day(r["PlacedDate"])<=SNAP}
    first=min(orders.values()); hist=np.zeros(((SNAP-first).days+1,len(prods)),int)
    for r in rows("salesOrderLines"):
        if r["OrderId"] in orders and r["Status"]=="Active":hist[(orders[r["OrderId"]]-first).days,pi[r["ProductId"]]]+=int(Decimal(r["Quantity"]))
    lines,lots=load(root); review=SNAP+timedelta(days=7)
    known=np.zeros(len(prods),int); stock=np.zeros(len(parts),int)
    for l in lines:
        if l.day<=review:known[pi[l.product]]+=1
    for l in lots:
        if l.part in ci and l.expiry>review+timedelta(days=21):stock[ci[l.part]]+=l.qty
    incoming={sid:np.zeros(len(parts),int) for sid in current}
    for r in rows("supplyShipmentLines"):
        if r["ShipmentId"] in incoming:incoming[r["ShipmentId"]][ci[r["ProductId"]]]+=int(Decimal(r["Quantity"]))
    sids=sorted(current); quantities=np.array([incoming[sid] for sid in sids]); p7=np.array([current[sid]["p7"] or 0 for sid in sids])
    # Whole shipment co-arrival, with independent shipment draws and no unshipped PO balances.
    def draws(n,seed):
        book=bootstrap(hist[-7:],n,7,seed)+known
        receive=(np.random.default_rng(seed+1).random((n,len(sids)))<p7)@quantities
        supply=stock+receive
        return book,supply,np.maximum(book@bom-supply,0)
    train_book,train_supply,short=draws(512,20261211)
    book,supply,e=draws(1024,20261212)
    cost_samples=defaultdict(list)
    pos={r["ID"] for r in rows("purchaseOrders") if day(r["PlacedDate"])<=SNAP and r["Status"]=="Closed"}
    for r in rows("purchaseOrderLines"):
        q=int(Decimal(r["Quantity"]))
        if q and r["OrderId"] in pos and r["Status"]=="Active":cost_samples[r["ProductId"]].append(float(Decimal(r["Value"])/q))
    cost=np.array([np.median(cost_samples[p]) for p in parts]);assert np.isfinite(cost).all() and (cost>0).all()
    q=np.array([choose(short[:,i],cost[i]) for i in range(len(parts))]); mean=np.ceil(short.mean(axis=0)).astype(int)
    def score(q):
        return {"spend":float(q@cost),"proxyCost":float(sum(objective(q[i],e[:,i],cost[i]) for i in range(len(parts)))),"meanShortageUnits":float(np.maximum(e-q,0).sum(axis=1).mean()),"meanExcessUnits":float(np.maximum(q-e,0).sum(axis=1).mean())}
    # Standalone product capacity: assumes exclusive access to shared components; not additive.
    product_risk=[]
    for i,p in enumerate(prods):
        mask=bom[i]>0;assert mask.any()
        cap=(supply[:,mask]//bom[i,mask]).min(axis=1)
        gap=np.maximum(book[:,i]-cap,0)
        product_risk.append({"id":p,"name":names[p],"knownDue":int(known[i]),"medianDemand":float(np.median(book[:,i])),"standaloneCapacityShortfallRate":float(np.mean(gap>0)),"meanStandaloneGap":float(gap.mean())})
    part_risk=[{"id":p,"name":names[p],"eligibleStock":int(stock[i]),"shortageProbability":float(np.mean(e[:,i]>0)),"meanShortage":float(e[:,i].mean()),"recommendedQuantity":int(q[i]),"unitCost":float(cost[i])} for i,p in enumerate(parts)]
    assert int(known.sum())==288 and (q>=0).all()
    return {"runId":"probabilistic-supply-pilot-v1","snapshot":str(SNAP),"review":str(review),"validation":validation,"arrivals":{"shipments":len(current),"unsupported7":sum(x["p7"] is None for x in current.values()),"expectedArrivingShipments7":float(p7.sum()),"records":[{"id":sid,**current[sid],"units":int(incoming[sid].sum())} for sid in sids]},"productRisk":product_risk,"componentRisk":part_risk,"purchasing":{"noBuy":score(np.zeros_like(q)),"meanShortfall":score(mean),"optimized":score(q)},"scenarioCounts":[512,1024],"seeds":[20261211,20261212],"sourceHashes":{p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted(root.glob("*.csv"))},"scope":"Retrospective shipment date labels; ETA revision history unknown. Current arrival estimates condition on no delivery by snapshot and mature historical cohorts; unsupported elapsed time conservatively receives zero. Independent shipment arrivals, correlated lines within shipment; no pending unshipped POs, fresh receipts assumed, conservative review-day opening expiry. Product risk is standalone capacity, ignores competition for shared components and is not calibrated historical stockout probability. Purchasing objective uses assumed 3x shortage and 0.2x excess penalties; purchases available at review, no capacity or MOQ. Simulation, not observed savings or orders.","runtimeSeconds":round(time.perf_counter()-started,4)}
if __name__=="__main__":
    r=run(ROOT/"dataset"); (ROOT/"frontend/data/probabilistic-supply-pilot.json").write_text(json.dumps(r,indent=2)+"\n")
    print(json.dumps({k:v for k,v in r.items() if k not in ("sourceHashes","arrivals","componentRisk")},indent=2))
