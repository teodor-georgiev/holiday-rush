"""Rolling bookings forecasts and daily perishable component policy benchmark."""
from pathlib import Path
from collections import Counter,defaultdict
from datetime import date,timedelta
from decimal import Decimal
import csv,math,json,time,hashlib
import numpy as np
from optimizer import SNAP,load
from scenarios import load_receipts
from procurement import bootstrap
HORIZONS=(1,3,7,14,28,51)
END=date(2027,1,31)
def correction(scores,alpha=.2):
 n=len(scores); k=math.ceil((n+1)*(1-alpha))
 return None if k>n else max(0.,float(np.sort(scores)[k-1]))
def interval(hist,origin,h):
 x=bootstrap(hist[max(0,origin-7):origin],1024,h,1000+origin*100+h)
 return np.quantile(x,[.1,.5,.9],axis=0)
def calibrate(hist,origin,h):
 scores=[];origins=[]
 for o in range(7,origin-h+1):
  lo,mid,hi=interval(hist,o,h); y=hist[o:o+h].sum(axis=0)
  scale=np.maximum(1,mid)
  scores.append(float(np.max(np.maximum(lo-y,y-hi)/scale)));origins.append(o)
 q=correction(scores)
 return {'origins':origins,'scoreCount':len(scores),'q':q}
def calibrated(raw,q):
 lo,mid,hi=raw
 if q is None:return None
 scale=np.maximum(1,mid)
 return np.array([np.maximum(0,lo-q*scale),mid,hi+q*scale])
def diagnostic(hist,h,origin=15):
 if origin+h>len(hist):return None
 raw=interval(hist,origin,h);c=calibrate(hist,origin,h);adj=calibrated(raw,c['q']);y=hist[origin:origin+h].sum(axis=0)
 def metric(a):
  if a is None:return None
  lo,_,hi=a
  return {'coverage':float(np.mean((lo<=y)&(y<=hi))),'width':float(np.mean(hi-lo)),'winkler':float(np.mean(hi-lo+10*np.maximum(lo-y,0)+10*np.maximum(y-hi,0)))}
 return {'calibrationOrigins':c['scoreCount'],'raw':metric(raw),'adjusted':metric(adj),'actualTotal':int(y.sum())}
def simulate(demand,arrivals,opening,cost,target,expected,ordering,lead=7,trace=False):
 # Stock axis is the first day the lot fails the strict 21-day rule.
 n,T,P=demand.shape; B=opening.shape[1]
 stock=np.broadcast_to(opening,(n,P,B)).copy()
 new=np.zeros((n,T,P),dtype=np.int64);back=np.zeros((n,P),dtype=np.int64)
 bought=np.zeros((n,P),dtype=np.int64);used=bought.copy();waste=bought.copy()
 ontime=np.zeros(n);backdays=np.zeros(n);hold=np.zeros(n);daily=[]
 for t in range(T):
  day_waste=stock[:,:,t].copy() if trace else None
  waste+=stock[:,:,t];stock[:,:,t]=0
  day_order=np.zeros_like(back) if trace else None
  # external receipts have conservative 53-day remaining life (32-day usable window)
  stock[:,:,min(B-1,t+32)]+=arrivals[:,t,:]
  stock[:,:,min(B-1,t+39)]+=new[:,t,:]
  if ordering and t%7==0 and t+lead<T:
   stop=min(T,t+lead+7)
   # Count stock surviving through protection period; do not observe future demand/receipt draws.
   position=stock[:,:,stop:].sum(axis=2)+new[:,t+1:stop,:].sum(axis=1)
   need=np.maximum(0,np.ceil(target[t]+back-position-expected[t]).astype(np.int64))
   new[:,t+lead,:]+=need;bought+=need
   if trace:day_order=need
  old=back.copy();back+=demand[:,t,:];before=back.copy()
  for e in range(t+1,B):
   take=np.minimum(stock[:,:,e],back);stock[:,:,e]-=take;back-=take
  served=before-back;used+=served
  ontime+=np.maximum(0,served-old).sum(axis=1)
  backdays+=back.sum(axis=1)
  hold+=stock.sum(axis=2)@cost*.002
  daily.append({'day':t,'meanBacklog':float(back.sum(axis=1).mean()),'meanPurchaseReceipts':float(new[:,t,:].sum(axis=1).mean())})
  if trace:
   avg=lambda x:float(x.sum(axis=1).mean())
   stock_total=stock.sum(axis=2)
   daily[-1].update({'meanDemand':avg(demand[:,t,:]),'meanServed':avg(served),'meanOnTime':avg(np.maximum(0,served-old)),'meanExternalReceipts':avg(arrivals[:,t,:]),'meanPurchaseOrders':avg(day_order),'meanEligibleInventory':avg(stock_total),'meanUnusableUnits':avg(day_waste),'purchaseCost':float((day_order@cost).mean()),'holdingCost':float((stock_total@cost*.002).mean()),'unusableCost':float((day_waste@cost*.2).mean()),'backlogCost':float(back.sum(axis=1).mean()*.1),'terminalCost':float((back@cost*5).mean()) if t==T-1 else 0.})
 assert np.array_equal(opening.sum(axis=1)+arrivals.sum(axis=1)+new.sum(axis=1),stock.sum(axis=2)+used+waste)
 assert np.array_equal(demand.sum(axis=1),used+back)
 assert np.all(stock>=0) and np.all(back>=0)
 assert np.array_equal(bought,new.sum(axis=1))
 spend=bought@cost; terminal=back@cost
 proxy=spend+hold+.2*(waste@cost)+.1*backdays+5*terminal
 total=demand.sum(axis=(1,2))
 return {'proxyCost':float(proxy.mean()),'purchaseSpend':float(spend.mean()),'purchasedUnits':float(bought.sum(axis=1).mean()),'onTimeRate':float(ontime.sum()/max(1,total.sum())),'terminalBacklog':float(back.sum(axis=1).mean()),'backlogUnitDays':float(backdays.mean()),'wasteUnits':float(waste.sum(axis=1).mean()),'daily':daily}
def run(root,trace=False):
 start_time=time.perf_counter()
 def rows(n):
  with (root/(n+'.csv')).open(encoding='utf-8-sig',newline='') as h:return list(csv.DictReader(h))
 prods=sorted(r['ID'] for r in rows('products') if r['Type']=='Product')
 parts=sorted(r['ID'] for r in rows('products') if r['Type']=='Part')
 pi={p:i for i,p in enumerate(prods)};ci={p:i for i,p in enumerate(parts)}
 names={r['ID']:r['Name'] for r in rows('products')}
 orders={r['ID']:date.fromisoformat(r['PlacedDate'][:10]) for r in rows('salesOrders') if r['PlacedDate'][:10]<=str(SNAP)}
 first=min(orders.values());hist=np.zeros(((SNAP-first).days+1,len(prods)),int)
 for r in rows('salesOrderLines'):
  if r['OrderId'] in orders and r['Status']=='Active':
   hist[(orders[r['OrderId']]-first).days,pi[r['ProductId']]]+=int(Decimal(r['Quantity']))
 bom=np.zeros((len(prods),len(parts)),int)
 for r in rows('BOM'):bom[pi[r['ProductId']],ci[r['ItemId']]]+=int(Decimal(r['Quantity']))
 forecast=[]
 for h in HORIZONS:
  raw=interval(hist,len(hist),h);cal=calibrate(hist,len(hist),h);adj=calibrated(raw,cal['q'])
  forecast.append({'days':h,'end':str(SNAP+timedelta(days=h)),'calibration':cal,'diagnostic':diagnostic(hist,h),'products':[{'id':p,'name':names[p],'p10':float(raw[0,i]),'p50':float(raw[1,i]),'p90':float(raw[2,i]),'lower':None if adj is None else float(adj[0,i]),'upper':None if adj is None else float(adj[2,i])} for i,p in enumerate(prods)]})
 T=(END-SNAP).days+1;P=len(parts);B=T+61
 lines,lots=load(root);known=np.zeros((T,len(prods)),int)
 for l in lines:known[max(0,(l.day-SNAP).days),pi[l.product]]+=1
 known_baskets=known.copy()
 known=known@bom
 opening=np.zeros((P,B),int)
 for l in lots:
  if l.part in ci:opening[ci[l.part],max(0,min(B-1,(l.expiry-SNAP).days-21))]+=l.qty
 receipts,_=load_receipts(root)
 events=[(max(1,(r.eta-SNAP).days),ci[r.part],r.qty) for r in receipts]
 pos={r['ID']:r for r in rows('purchaseOrders') if r['PlacedDate'][:10]<=str(SNAP)}
 shipids={r['ID'] for r in rows('supplyShipments') if r['ShipDate'] and r['ShipDate'][:10]<=str(SNAP) and r['Status'] in ('Shipped','Delivered')}
 shipped=Counter()
 for r in rows('supplyShipmentLines'):
  if r['ShipmentId'] in shipids:shipped[r['OrderLineId']]+=int(Decimal(r['Quantity']))
 prices=defaultdict(list);pending=0
 for r in rows('purchaseOrderLines'):
  if r['OrderId'] not in pos or r['Status']!='Active':continue
  q=int(Decimal(r['Quantity']));po=pos[r['OrderId']];p=r['ProductId']
  if q and po['Status']=='Closed':prices[p].append(float(Decimal(r['Value'])/q))
  if po['Status'] in ('Open','PartialShip'):
   qty=max(0,q-shipped[r['ID']]);day=max(1,(date.fromisoformat(po['RequestedDeliveryDate'][:10])-SNAP).days)
   if qty and day<T:events.append((day,ci[p],qty));pending+=qty
 cost=np.array([np.median(prices[p]) for p in parts]);assert np.isfinite(cost).all()
 def draws(n,seed,stress=1):
  rng=np.random.default_rng(seed)
  # Joint daily product vectors, no test path observation by decisions.
  d=np.zeros((n,T,P),int)
  bookings=np.rint(hist[-7:][rng.integers(7,size=(n,T-1))]*stress).astype(int)
  d[:,1:,:]=bookings@bom
  d+=known
  a=np.zeros_like(d)
  # Common per-scenario disruption; cancellation and delay are assumptions.
  mode=rng.integers(3,size=n)
  for day,p,qty in events:
   for m,delay,fraction in [(0,0,1),(1,3,.5),(2,7,0)]:
    if day+delay<T:a[mode==m,day+delay,p]+=int(qty*fraction)
  return d,a,bookings
 train,train_a,_=draws(128,612091)
 ev,ev_a,eval_bookings=draws(256,612092)
 expected=np.zeros((T,P))
 targets={x:np.zeros((T,P)) for x in ('mean','q50','q80','q90','q95','conformal')}
 upper7=np.array([x['upper'] for x in forecast[2]['products']],float)
 for t in range(T):
  stop=min(T,t+14);block=train[:,t:stop,:].sum(axis=1)
  expected[t]=train_a[:,t+1:stop,:].sum(axis=1).mean(axis=0)
  targets['mean'][t]=block.mean(axis=0)
  for q in (50,80,90,95):targets['q'+str(q)][t]=np.quantile(block,q/100,axis=0)
  # Conservative upper booking target; this is a heuristic, not joint coverage.
  targets['conformal'][t]=known[t:stop].sum(axis=0)+(upper7@bom)*max(0,stop-max(t,1))/7
 policies=['noBuy','mean','q50','q80','q90','q95','conformal']
 def evaluate(d,a,key,telemetry=False):return simulate(d,a,opening,cost,targets.get(key,targets['mean']),expected,key!='noBuy',trace=telemetry)
 train_scores={k:evaluate(train,train_a,k) for k in policies}
 selected=min(policies,key=lambda k:train_scores[k]['proxyCost'])
 # Frozen selection before evaluation; no retuning on held-out synthetic draws.
 results={k:evaluate(ev,ev_a,k,trace) for k in dict.fromkeys(['noBuy','mean','conformal',selected])}
 stress={}
 for factor in (.5,1.5):
  d,a,_=draws(128,612093,stress=factor)
  stress[str(factor)]={k:evaluate(d,a,k) for k in dict.fromkeys(['mean',selected])}
 compact=lambda d:{k:v for k,v in d.items() if k!='daily'}
 result={'runId':'conformal-multiperiod-v1','snapshot':str(SNAP),'end':str(END),'historyDays':len(hist),'nominalCoverage':.8,'forecast':forecast,'selected':selected,'training':{k:compact(v) for k,v in train_scores.items()},'evaluation':results,'stress':{s:{k:compact(v) for k,v in x.items()} for s,x in stress.items()},'knownBaskets':len(lines),'pendingPOUnits':pending,'scenarioCounts':[128,256],'seeds':[612091,612092,612093],'scope':'Booking forecast, not deliveries. Chronological rolling conformal adjustment uses max normalized score across products per origin; temporal dependence and reused history prevent coverage guarantee. 14/28/51-day bands uncalibrated. Component-only simulation; new bookings immediately consume components; no assembly constraint or actual orders. 7-day lead, weekly review, 60-day new purchase life, conservative 53-day external life. Disruption assumes 100% on ETA, 50% +3d, or no receipt, equiprobable. Cost = purchases + 0.2% value/day holding + 20% value of stock becoming unusable under the 21-day rule (not measured spoilage) + $0.10 per backlog unit-day + 5x terminal backlog value. No supplier capacity or MOQs.','sourceHashes':{p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted(root.glob('*.csv'))},'runtimeSeconds':round(time.perf_counter()-start_time,3)}
 if trace:
  from planning_visuals import make_visuals
  result['planning']=make_visuals(hist,prods,names,known_baskets,eval_bookings,forecast,results,opening)
 return result
if __name__=='__main__':
 root=Path(__file__).resolve().parents[1]
 r=run(root/'dataset');(root/'frontend/data/multiperiod.json').write_text(json.dumps(r,indent=2)+'\n',encoding='utf-8')
 print(json.dumps({**{k:v for k,v in r.items() if k not in ('forecast','evaluation','sourceHashes')},'forecast':[{k:v for k,v in f.items() if k!='products'} for f in r['forecast']],'evaluation':{k:{a:b for a,b in v.items() if a!='daily'} for k,v in r['evaluation'].items()}},indent=2))
