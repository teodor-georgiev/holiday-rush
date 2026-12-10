"""Shared-component dated FEFO basket simulation. Scenario replay, not historical validation."""
from pathlib import Path
from collections import defaultdict
from datetime import timedelta,date
from decimal import Decimal
import csv,json,time,hashlib
import numpy as np
from optimizer import SNAP,load
from procurement import choose
from probabilistic_supply import run as arrival_pilot
ROOT=Path(__file__).resolve().parents[1]
def run(root):
    t0=time.perf_counter(); prior=arrival_pilot(root)
    def rows(n):
        with (root/(n+".csv")).open(encoding="utf-8-sig",newline="") as f:return list(csv.DictReader(f))
    products=rows("products"); prods=sorted(r["ID"] for r in products if r["Type"]=="Product");parts=sorted(r["ID"] for r in products if r["Type"]=="Part")
    names={r["ID"]:r["Name"] for r in products}; pi={p:i for i,p in enumerate(prods)}; ci={p:i for i,p in enumerate(parts)}
    bom=np.zeros((len(prods),len(parts)),int)
    for r in rows("BOM"):bom[pi[r["ProductId"]],ci[r["ItemId"]]]+=int(Decimal(r["Quantity"]))
    dates={r["ID"]:date.fromisoformat(r["PlacedDate"][:10]) for r in rows("salesOrders") if r["PlacedDate"][:10]<=str(SNAP)}
    first=min(dates.values());hist=np.zeros(((SNAP-first).days+1,len(prods)),int)
    for r in rows("salesOrderLines"):
        if r["OrderId"] in dates and r["Status"]=="Active":hist[(dates[r["OrderId"]]-first).days,pi[r["ProductId"]]]+=int(Decimal(r["Quantity"]))
    lines,lots=load(root); maxh=28; bins=maxh+62
    opening=np.zeros((len(parts),bins),int); known=np.zeros((maxh+1,len(prods)),int)
    for l in lots:
        if l.part in ci:opening[ci[l.part],max(0,min(bins-1,(l.expiry-SNAP).days-21))]+=l.qty
    for l in lines:
        day=max(0,(l.day-SNAP).days)
        if day<=maxh:known[day,pi[l.product]]+=1
    current=prior["arrivals"]["records"];idx={x["id"]:i for i,x in enumerate(current)}
    quantities=np.zeros((len(current),len(parts)),int)
    for r in rows("supplyShipmentLines"):
        if r["ShipmentId"] in idx:quantities[idx[r["ShipmentId"]],ci[r["ProductId"]]]+=int(Decimal(r["Quantity"]))
    # CDF monotonicity via lower envelope; inconsistent or unsupported values are conservative.
    cdf=np.array([[x["p1"] or 0,x["p3"] or 0,x["p7"] or 0] for x in current])
    cdf=np.minimum.accumulate(cdf[:,::-1],axis=1)[:,::-1]
    costs=np.array([next(x["unitCost"] for x in prior["componentRisk"] if x["id"]==p) for p in parts])
    def draw(n,h,seed):
        rng=np.random.default_rng(seed); demand=np.broadcast_to(known[:h+1],(n,h+1,len(prods))).copy()
        demand[:,1:,:]+=hist[-7:][rng.integers(7,size=(n,h))]
        u=rng.random((n,len(current))); arrive=np.zeros((n,h+1,len(parts)),int)
        last=np.zeros_like(u,dtype=bool)
        for k,day in enumerate([1,3,7]):
            hit=u<cdf[:,k];arrive[:,day,:]=(hit&~last)@quantities;last=hit
        return demand,arrive
    def simulate(d,a,q):
        n,T,P=d.shape;stock=np.broadcast_to(opening,(n,*opening.shape)).copy()
        back=np.zeros((n,P),int);used=np.zeros((n,len(parts)),int);expired=np.zeros_like(used);served=np.zeros_like(back);daily_short=np.zeros_like(back);ever=np.zeros_like(back,dtype=bool);backdays=np.zeros(n); daily=[]
        for day in range(T):
            expired+=stock[:,:,day];stock[:,:,day]=0
            stock[:,:,min(bins-1,day+32)]+=a[:,day,:]
            if day==7:stock[:,:,min(bins-1,day+39)]+=q
            old=back.copy();back+=d[:,day,:]
            today=np.zeros_like(back)
            # Fixed rotating product priority, no look-ahead; reserve complete baskets only.
            for j in range(P):
                i=(j+day)%P;mask=bom[i]>0;avail=stock[:,mask,:].sum(axis=2)
                take=np.minimum(back[:,i],(avail//bom[i,mask]).min(axis=1))
                need=take[:,None]*bom[i][None,:];used+=need
                for e in range(day+1,bins):
                    consume=np.minimum(stock[:,:,e],need);stock[:,:,e]-=consume;need-=consume
                    if not need.any():break
                assert not need.any()
                back[:,i]-=take;today[:,i]=take
            served+=today; daily_short+=d[:,day,:]-np.maximum(0,today-old)
            ever|=back>0;backdays+=back.sum(axis=1)
            daily.append({"day":str(SNAP+timedelta(days=day)),"meanBacklog":float(back.sum(axis=1).mean())})
        received=a.sum(axis=1)+q
        assert np.array_equal(opening.sum(axis=1)+received,stock.sum(axis=2)+expired+used)
        assert np.array_equal(d.sum(axis=1),served+back) and (stock>=0).all()
        spend=float(q@costs)
        # Proxy deliberately explicit: purchase spend + $0.10 basket-day + $10 terminal unreserved basket.
        proxy=spend+float(.1*backdays.mean()+10*back.sum(axis=1).mean())
        return {"spend":spend,"proxyCost":proxy,"meanEndingBacklog":float(back.sum(axis=1).mean()),"onTimeReservationRate":float(1-daily_short.sum()/max(1,d.sum())),"meanBacklogBasketDays":float(backdays.mean()),"productRisk":[{"id":p,"name":names[p],"probAnyBacklog":float(ever[:,i].mean()),"meanEndingBacklog":float(back[:,i].mean()),"meanDemand":float(d[:,:,i].sum(axis=1).mean())} for i,p in enumerate(prods)],"daily":daily}
    horizons=[]
    for h in (7,14,28):
        train,a=draw(256,h,13110+h); ev,b=draw(512,h,13210+h)
        # Conservative horizon-end stock; use this only to propose candidate order quantities.
        short=np.maximum(train.sum(axis=1)@bom-opening[:,h+1:].sum(axis=1)-a.sum(axis=1),0)
        base=np.array([choose(short[:,i],costs[i]) for i in range(len(parts))])
        candidates={"noBuy":np.zeros(len(parts),int),"mean":np.ceil(short.mean(axis=0)).astype(int),"componentOpt":base}
        candidates.update({f"scale{x}":np.ceil(base*x).astype(int) for x in (.1,.25,.5,.75,1.25)})
        assert all((q>=0).all() for q in candidates.values())
        tr={k:simulate(train,a,q) for k,q in candidates.items()}; best=min(tr,key=lambda k:tr[k]["proxyCost"])
        targets={}
        for target in (.95,.98):
            feasible=[k for k in tr if tr[k]["onTimeReservationRate"]>=target]
            targets[str(target)]=min(feasible,key=lambda k:(tr[k]["spend"],tr[k]["proxyCost"])) if feasible else None
        scores={k:simulate(ev,b,q) for k,q in candidates.items()}
        horizons.append({"days":h,"selectedOnTraining":best,"serviceTargets":targets,"training":{k:{j:v[j] for j in ("spend","proxyCost","meanEndingBacklog","onTimeReservationRate")} for k,v in tr.items()},"evaluation":scores,"purchases":{k:[{"id":p,"name":names[p],"quantity":int(q[i]),"unitCost":float(costs[i])} for i,p in enumerate(parts) if q[i]>0] for k,q in candidates.items()}})
    return {"runId":"dated-basket-frontier-v2","snapshot":str(SNAP),"scenarioCounts":[256,512],"seeds":"train 13110+h, evaluation 13210+h","horizons":horizons,"sourceHashes":prior["sourceHashes"],"scope":"Conservative stress scenario: only modeled current shipped receipts by day 7, no pending unshipped PO or later arrivals. 22 historical booking days; recent 7 bootstrapped jointly; new bookings immediately request reservations. Complete-basket allocation with rotating product priority, FEFO, no lookahead, shared components; no assembly limit. Purchase at day 7 assumed available, no capacity or MOQ. Proxy $0.10 per backlog basket-day plus $10 terminal basket and purchase spend. Product probability is scenario frequency, not observed/calibrated stockout probability. No real purchase or realized savings.","runtimeSeconds":round(time.perf_counter()-t0,4)}
if __name__=="__main__":
    r=run(ROOT/"dataset");(ROOT/"frontend/data/dated-basket-frontier.json").write_text(json.dumps(r,indent=2)+"\n")
    print(json.dumps({"runtimeSeconds":r["runtimeSeconds"],"horizons":[{"days":x["days"],"selected":x["selectedOnTraining"],"targets":x["serviceTargets"],"evaluation":{k:{j:v[j] for j in ("spend","proxyCost","meanEndingBacklog","onTimeReservationRate")} for k,v in x["evaluation"].items()},"productRisk":x["evaluation"]["noBuy"]["productRisk"]} for x in r["horizons"]]},indent=2))
