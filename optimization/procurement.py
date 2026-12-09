"""Seven-day component procurement decision under explicit scenario assumptions."""
from collections import Counter,defaultdict
from pathlib import Path
from datetime import date,timedelta
from decimal import Decimal
import csv,json,hashlib,time
import numpy as np
from optimizer import SNAP,load
from scenarios import load_receipts
H=7
END=SNAP+timedelta(days=H)
def bootstrap(a,n,h,seed):
 return a[np.random.default_rng(seed).integers(len(a),size=(n,h))].sum(axis=1)
def objective(q,d,c,penalty=3):
 return float(c*q+np.mean(penalty*c*np.maximum(d-q,0)+.2*c*np.maximum(q-d,0)))
def choose(d,c,penalty=3):
 # convex piecewise linear objective, optimum at a demand breakpoint
 return int(min(np.unique(np.r_[0,d]),key=lambda q:(objective(q,d,c,penalty),q)))
def run(root):
 t=time.perf_counter()
 def rows(n):
  with (root/(n+'.csv')).open(encoding='utf-8-sig',newline='') as h:return list(csv.DictReader(h))
 prods=sorted(r['ID'] for r in rows('products') if r['Type']=='Product')
 parts=sorted(r['ID'] for r in rows('products') if r['Type']=='Part')
 pi={p:i for i,p in enumerate(prods)}; ci={p:i for i,p in enumerate(parts)}
 names={r['ID']:r['Name'] for r in rows('products')}
 orders={r['ID']:date.fromisoformat(r['PlacedDate'][:10]) for r in rows('salesOrders') if r['PlacedDate'][:10]<=str(SNAP)}
 start=min(orders.values()); dates=[start+timedelta(days=i) for i in range((SNAP-start).days+1)]
 hist=np.zeros((len(dates),len(prods)),dtype=int)
 for r in rows('salesOrderLines'):
  if r['OrderId'] in orders and r['Status']=='Active':
   hist[(orders[r['OrderId']]-start).days,pi[r['ProductId']]]+=int(Decimal(r['Quantity']))
 # Predeclared last-seven-day estimator; diagnostic on final 7, no tuning.
 train=hist[:-7]; observed=hist[-7:].sum(axis=0)
 diagnostic={}
 for name,a in [('recent7',train[-7:]),('expanding',train)]:
  pred=a.mean(axis=0)*7
  diagnostic[name]={'maePerProduct':float(np.mean(np.abs(pred-observed))),'predictedTotal':float(pred.sum()),'actualTotal':int(observed.sum())}
 bom=np.zeros((len(prods),len(parts)),int)
 for r in rows('BOM'):bom[pi[r['ProductId']],ci[r['ItemId']]]+=int(Decimal(r['Quantity']))
 lines,lots=load(root);known=np.zeros(len(prods),int)
 for l in lines:
  if l.day<=END:known[pi[l.product]]+=1
 stock=np.zeros(len(parts),int)
 for l in lots:
  if l.expiry>END+timedelta(days=21) and l.part in ci:stock[ci[l.part]]+=l.qty
 receipts,_=load_receipts(root);incoming=np.zeros(len(parts),int)
 for r in receipts:
  if max(SNAP+timedelta(days=1),r.eta)<=END:incoming[ci[r.part]]+=r.qty
 # Outstanding unshipped PO balances, only those requested by horizon end.
 pos={r['ID']:r for r in rows('purchaseOrders') if r['PlacedDate'][:10]<=str(SNAP)}
 shipids={r['ID'] for r in rows('supplyShipments') if r['ShipDate'] and r['ShipDate'][:10]<=str(SNAP) and r['Status'] in ('Shipped','Delivered')}
 shipped=Counter()
 for r in rows('supplyShipmentLines'):
  if r['ShipmentId'] in shipids:shipped[r['OrderLineId']]+=int(Decimal(r['Quantity']))
 pending=np.zeros(len(parts),int);costs=defaultdict(list)
 for r in rows('purchaseOrderLines'):
  if r['OrderId'] not in pos or r['Status']!='Active':continue
  q=int(Decimal(r['Quantity']));part=r['ProductId'];po=pos[r['OrderId']]
  if q and po['Status']=='Closed':costs[part].append(float(Decimal(r['Value'])/q))
  if po['Status'] in ('Open','PartialShip') and po['RequestedDeliveryDate'][:10]<=str(END):
   pending[ci[part]]+=max(0,q-shipped[r['ID']])
 c=np.array([np.median(costs[p]) for p in parts]);assert np.isfinite(c).all() and (c>0).all()
 def simulate(n,seed):
  booking=bootstrap(hist[-7:],n,H,seed)
  # Common disruption state; assumed equiprobable no/half/all receipt.
  fraction=np.random.default_rng(seed+1).choice([0,.5,1.],size=n)
  supply=stock+np.floor(fraction[:,None]*(incoming+pending)).astype(int)
  return booking,np.maximum((booking+known)@bom-supply,0)
 booking,d=simulate(1024,20261209);eval_booking,e=simulate(2048,20261210)
 q=np.array([choose(d[:,i],c[i]) for i in range(len(parts))])
 mean=np.ceil(d.mean(axis=0)).astype(int)
 def score(q,penalty=3):
  return {'quantity':int(q.sum()),'purchaseCost':float(q@c),'expectedProxyCost':float(sum(objective(q[i],e[:,i],c[i],penalty) for i in range(len(parts)))),'meanShortageUnits':float(np.maximum(e-q,0).sum(axis=1).mean()),'meanExcessUnits':float(np.maximum(q-e,0).sum(axis=1).mean())}
 quant=lambda a,z:float(np.quantile(a,z))
 forecast=[{'product':p,'name':names[p],'knownDue':int(known[i]),'p10':quant(booking[:,i],.1),'p50':quant(booking[:,i],.5),'p90':quant(booking[:,i],.9)} for i,p in enumerate(prods)]
 recommendations=[{'part':p,'name':names[p],'eligibleStock':int(stock[i]),'inTransit':int(incoming[i]),'unshippedPO':int(pending[i]),'medianUnitCost':float(c[i]),'quantity':int(q[i])} for i,p in enumerate(parts)]
 return {'runId':'procurement-scenario-v1','snapshot':str(SNAP),'end':str(END),'scope':'Seven-day new bookings, not delivery forecast. Existing due orders plus immediate reservation of all new bookings. Aggregate component pool, not dated basket fulfillment. Assumed equiprobable 0/50/100% of in-transit and due PO balances, fresh incoming stock, purchase availability by horizon; no MOQ or supplier capacity. Shortage penalty 3x and excess 0.2x historical median unit cost. No actual purchase or realized savings.','trainingDays':7,'historicalDiagnostic':diagnostic,'scenarioCounts':[1024,2048],'seeds':[20261209,20261210],'forecast':forecast,'totalForecast':{str(z):quant(booking.sum(axis=1),z) for z in [.1,.5,.9]},'knownDue':int(known.sum()),'recommendations':recommendations,'sensitivity':[{'shortagePenalty':penalty,'noBuy':score(np.zeros_like(q),penalty),'optimal':score(np.array([choose(d[:,i],c[i],penalty) for i in range(len(parts))]),penalty)} for penalty in [3,5,10]],'noBuy':score(np.zeros_like(q)),'meanShortfall':score(mean),'optimal':score(q),'sourceHashes':{p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted(root.glob('*.csv'))},'runtimeSeconds':round(time.perf_counter()-t,4)}
if __name__=='__main__':
 root=Path(__file__).resolve().parents[1]
 r=run(root/'dataset');(root/'frontend/data/procurement.json').write_text(json.dumps(r,indent=2)+'\n',encoding='utf-8')
 print(json.dumps({k:v for k,v in r.items() if k not in ('sourceHashes','forecast','recommendations')},indent=2))
