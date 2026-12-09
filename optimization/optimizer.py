"""Snapshot-only basket reservation optimization; no forecast arrival assumptions."""
from collections import defaultdict, Counter
from dataclasses import dataclass
from datetime import date,timedelta
from decimal import Decimal
from pathlib import Path
import csv, hashlib, json, time, sys
from scipy.optimize import milp, Bounds, LinearConstraint
from scipy.sparse import coo_matrix, vstack, csr_matrix
import numpy as np
SNAP=date(2026,12,11)
@dataclass(frozen=True)
class Line:
 id:str
 product:str
 day:date
 cents:int
 needs:dict
@dataclass(frozen=True)
class Lot:
 id:str
 part:str
 qty:int
 expiry:date
def remaining(ordered, shipped):return max(0,ordered-shipped)
def cutoff(l):return max(SNAP,l.day)+timedelta(days=21)
def allocate(lines,lots):
 stock=defaultdict(list)
 for l in sorted(lots,key=lambda x:(x.expiry,x.id)):
  if l.qty>0:stock[l.part].append([l.expiry,l.qty])
 selected=[]
 for line in lines:
  t=cutoff(line)
  if any(sum(q for e,q in stock[p] if e>t)<n for p,n in line.needs.items()):continue
  for p,n in line.needs.items():
   for lot in stock[p]:
    if lot[0]>t:
     take=min(n,lot[1]);lot[1]-=take;n-=take
     if not n:break
   assert n==0
  selected.append(line.id)
 return selected
def optimize(lines,lots,min_overdue=0):
 if not lines:return [],{'status':0,'gap':0}
 # For each part, feasible lot assignments exist iff every nested expiry suffix
 # has sufficient stock. Replaying earliest due dates using FEFO verifies this.
 parts=defaultdict(list); stock=defaultdict(list)
 for i,l in enumerate(lines):
  for p,n in l.needs.items():parts[p].append((i,cutoff(l),n))
 for l in lots:stock[l.part].append(l)
 rr=[];cc=[];vv=[];upper=[]
 for p,entries in parts.items():
  for t in sorted({e[1] for e in entries}):
   j=len(upper);upper.append(sum(l.qty for l in stock[p] if l.expiry>t))
   for i,d,n in entries:
    if d>=t:rr.append(j);cc.append(i);vv.append(n)
 a=coo_matrix((np.array(vv,dtype=float),(np.array(rr,dtype=np.int32),np.array(cc,dtype=np.int32))),shape=(len(upper),len(lines))).tocsc()
 overdue=np.array([l.day<SNAP for l in lines],float)
 lower=np.zeros(len(upper))
 if min_overdue:
  a=vstack([a,csr_matrix(overdue.reshape(1,-1))],format='csc')
  lower=np.r_[lower,min_overdue];upper=np.r_[upper,len(lines)]
 r=milp(-np.array([l.cents for l in lines],float),integrality=np.ones(len(lines)),bounds=Bounds(0,1),constraints=LinearConstraint(a,lower,np.array(upper)),options={'time_limit':30,'mip_rel_gap':0})
 if r.x is None or r.status!=0:raise RuntimeError(str(r.message))
 primary=r
 # Lexicographic objective: preserve optimal gross cents, then favor overdue reservations.
 cents=np.array([l.cents for l in lines],float)
 best=round(-r.fun)
 overdue=np.array([l.day<SNAP for l in lines],float)
 a2=vstack([a,csr_matrix(cents.reshape(1,-1))],format='csc')
 r=milp(-overdue,integrality=np.ones(len(lines)),bounds=Bounds(0,1),constraints=LinearConstraint(a2,np.r_[lower,best],np.r_[upper,best]),options={'time_limit':30,'mip_rel_gap':0})
 if r.x is None or r.status!=0:raise RuntimeError(str(r.message))
 assert round(cents @ (r.x>0.5))==best
 chosen=[l for l,x in zip(lines,r.x) if x>0.5]
 ids=allocate(sorted(chosen,key=lambda l:(l.day,l.id)),lots)
 assert len(ids)==len(chosen),'FEFO feasibility replay failed'
 return ids,{'status':int(r.status),'message':str(r.message),'gap':float(r.mip_gap),'constraints':len(upper)+1,'variables':len(lines),'primaryGap':float(primary.mip_gap),'objective':'Maximum gross value, then maximum overdue baskets at fixed gross value'}
def load(root):
 def rows(n):
  with (root/(n+'.csv')).open(encoding='utf-8-sig',newline='') as h:return list(csv.DictReader(h))
 def integer(s):
  n=Decimal(s);assert n==int(n) and n>=0;return int(n)
 bom=defaultdict(Counter)
 for r in rows('BOM'):
  assert r['Is Alternate']=='NO' and not r['Parent Item Id']
  bom[r['ProductId']][r['ItemId']]+=integer(r['Quantity'])
 orders={r['ID']:r for r in rows('salesOrders') if r['PlacedDate'][:10]<=SNAP.isoformat() and r['Status'] in ('Open','PartialShip')}
 shipment={r['ID'] for r in rows('salesShipments') if r['ShipDate'] and r['ShipDate'][:10]<=SNAP.isoformat() and r['Status'] in ('Shipped','Delivered')}
 shipped=Counter()
 for r in rows('salesShipmentLines'):
  if r['ShipmentId'] in shipment:shipped[r['OrderLineId']]+=integer(r['Quantity'])
 lines=[]
 for r in rows('salesOrderLines'):
  if r['OrderId'] not in orders or r['Status']!='Active':continue
  q=integer(r['Quantity']);left=remaining(q,shipped[r['ID']])
  if not left:continue
  assert q==1 and r['Currency']=='USD' and r['ProductId'] in bom
  day=date.fromisoformat(orders[r['OrderId']]['RequestShipDate'][:10])
  lines.append(Line(r['ID'],r['ProductId'],day,int(Decimal(r['Value'])*100),dict(bom[r['ProductId']])))
 assert len({l.id for l in lines})==len(lines)
 lots=[Lot(r['id'],r['ProductId'],integer(r['Quantity']),date.fromisoformat(r['ExpirationDate'][:10])) for r in rows('productInventory') if r['LocationId']=='LOC-WARE-001']
 assert len({l.id for l in lots})==len(lots)
 return lines,lots
def run(root):
 started=time.perf_counter();lines,lots=load(root);byid={l.id:l for l in lines}
 def score(ids):
  assert len(ids)==len(set(ids))
  return {'baskets':len(ids),'grossValueCents':sum(byid[i].cents for i in ids),'fillRate':len(ids)/len(lines) if lines else 0,'overdueBaskets':sum(byid[i].day<SNAP for i in ids)}
 base=allocate(sorted(lines,key=lambda l:(l.day,l.id)),lots)
 value=allocate(sorted(lines,key=lambda l:(-l.cents,l.day,l.id)),lots)
 ids,solver=optimize(lines,lots)
 assert score(ids)['grossValueCents']>=max(score(base)['grossValueCents'],score(value)['grossValueCents'])
 protected,protected_solver=optimize(lines,lots,score(base)['overdueBaskets'])
 assert score(protected)['overdueBaskets']>=score(base)['overdueBaskets']
 assert score(protected)['grossValueCents']>=score(base)['grossValueCents']
 picked=set(ids)
 short=Counter()
 for l in lines:
  if l.id not in picked:short.update(l.needs)
 return {'runId':'snapshot-stock-v1','snapshot':str(SNAP),'scope':'Existing warehouse stock only; open/partial order lines; no future arrivals or demand; reservation value, not profit or delivered service','sourceHashes':{p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted(root.glob('*.csv'))},'demand':score([l.id for l in lines]),'chronological':score(base),'valueGreedy':score(value),'optimized':score(ids),'serviceProtected':score(protected),'serviceSolver':protected_solver,'solver':solver,'unreservedComponentDemand':dict(short.most_common()),'selectedLineIds':sorted(ids),'serviceSelectedLineIds':sorted(protected),'runtimeSeconds':round(time.perf_counter()-started,4)}
if __name__=='__main__':
 root=Path(__file__).resolve().parents[1]
 out=root/'frontend/data/optimization.json'
 result=run(root/'dataset')
 out.write_text(json.dumps(result,indent=2)+'\n',encoding='utf-8')
 print(json.dumps({k:v for k,v in result.items() if k not in ('selectedLineIds','sourceHashes')},indent=2))
