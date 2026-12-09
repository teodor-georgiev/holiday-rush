"""Fixed review-date basket-level purchase decisions, not a live ordering system."""
from collections import Counter,defaultdict
from dataclasses import replace
from datetime import timedelta
from decimal import Decimal
from pathlib import Path
import csv,json,hashlib,time
import numpy as np
from scipy.optimize import milp,Bounds,LinearConstraint
from optimizer import SNAP,Line,Lot,load,allocate
from scenarios import load_receipts
REVIEW=SNAP+timedelta(days=7)
def solve(lines,lots,cost,budget):
 parts=sorted({p for l in lines for p in l.needs}); N=len(lines); P=len(parts)
 if not N:return {'baskets':0,'valueCents':0,'purchaseCents':0,'netProxyCents':0,'purchases':{},'ids':[],'gap':0}
 stock=Counter()
 for l in lots:
  if l.expiry>REVIEW+timedelta(days=21):stock[l.part]+=l.qty
 a=np.zeros((P+1,N+P));upper=[];cap=[]
 for i,p in enumerate(parts):
  for j,l in enumerate(lines):a[i,j]=l.needs.get(p,0)
  a[i,N+i]=-1;upper.append(stock[p]);cap.append(int(a[i,:N].sum()))
 a[-1,N:]=[cost[p] for p in parts];upper.append(budget)
 c=np.r_[-np.array([l.cents for l in lines]),[cost[p] for p in parts]]
 r=milp(c,integrality=np.ones(N+P),bounds=Bounds(0,np.r_[np.ones(N),cap]),constraints=LinearConstraint(a,-np.inf,np.array(upper)),options={'time_limit':15,'mip_rel_gap':0})
 if r.status!=0 or r.x is None:raise RuntimeError(str(r.message))
 chosen=[l for j,l in enumerate(lines) if r.x[j]>.5]
 purchases={p:int(round(x)) for p,x in zip(parts,r.x[N:]) if x>.5}
 spend=sum(cost[p]*q for p,q in purchases.items());assert spend<=budget
 # Independent basket replay at the fixed review date; not on-time service.
 fresh=[Lot('purchase-'+p,p,q,REVIEW+timedelta(days=60)) for p,q in purchases.items()]
 ids=allocate([replace(l,day=REVIEW) for l in chosen],lots+fresh)
 assert len(ids)==len(chosen)
 value=sum(l.cents for l in chosen);assert round(-r.fun)==value-spend
 return {'baskets':len(chosen),'valueCents':value,'purchaseCents':spend,'netProxyCents':value-spend,'purchases':purchases,'ids':ids,'gap':float(r.mip_gap)}
def run(root):
 t=time.perf_counter()
 def rows(n):
  with (root/(n+'.csv')).open(encoding='utf-8-sig',newline='') as h:return list(csv.DictReader(h))
 lines,lots=load(root);lines=[l for l in lines if l.day<=REVIEW]
 names={r['ID']:r['Name'] for r in rows('products')}
 pos={r['ID']:r for r in rows('purchaseOrders') if r['PlacedDate'][:10]<=str(SNAP) and r['Status']=='Closed'}
 prices=defaultdict(list)
 for r in rows('purchaseOrderLines'):
  if r['OrderId'] in pos and r['Status']=='Active' and Decimal(r['Quantity'])>0:prices[r['ProductId']].append(float(Decimal(r['Value'])*100/Decimal(r['Quantity'])))
 cost={p:int(round(np.median(v))) for p,v in prices.items()};assert all(x>0 for x in cost.values())
 receipts,_=load_receipts(root)
 hold=next(p for p in sorted({p for l in lines for p in l.needs}) if 'candy cane' in names[p].lower())
 results=[]
 for delay in (0,3,7):
  for held in (False,True):
   opening=[l for l in lots if not held or l.part!=hold]
   incoming=[]
   for r in receipts:
    eta=max(SNAP+timedelta(days=1),r.eta)
    if eta+timedelta(days=delay)<=REVIEW:incoming.append(Lot('receipt-'+r.id,r.part,r.qty,eta+timedelta(days=60)))
   stock=opening+incoming
   baseline=None
   for budget in (0,100000,500000):
    m=solve(lines,stock,cost,budget)
    if budget==0:baseline=m['netProxyCents']
    assert m['netProxyCents']>=baseline
    m.pop('ids')
    m.update({'delay':delay,'hold':held,'budgetCents':budget,'incomingUnits':sum(l.qty for l in incoming),'purchaseLines':[{'part':p,'name':names[p],'quantity':q,'unitCents':cost[p]} for p,q in m['purchases'].items()]})
    results.append(m)
 return {'runId':'basket-recovery-v1','review':str(REVIEW),'snapshot':str(SNAP),'demand':len(lines),'heldPart':names[hold],'scenarios':results,'runtimeSeconds':round(time.perf_counter()-t,3),'scope':'Fixed December 18 reservation decision for already-booked outstanding lines due by that date. Hypothetical receipts by review day, 60-day life from original ETA; optional quality hold on opening candy cane stock only. New purchases assumed available at review, fresh, unlimited supplier capacity, historical median unit prices. Maximizes gross reservation value minus incremental component spend, not profit or delivered service. No purchases made.','sourceHashes':{p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted(root.glob('*.csv'))}}
if __name__=='__main__':
 root=Path(__file__).resolve().parents[1];r=run(root/'dataset');(root/'frontend/data/basket-recovery.json').write_text(json.dumps(r,indent=2)+'\n',encoding='utf-8');print(json.dumps({k:v for k,v in r.items() if k not in ('sourceHashes','scenarios')}));print(json.dumps([{k:v for k,v in s.items() if k not in ('purchaseLines','purchases')} for s in r['scenarios']]))
