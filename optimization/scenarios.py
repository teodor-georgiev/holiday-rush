"""Scenario replay, not an observed forecast or a guarantee of arrivals."""
from collections import Counter,defaultdict
from dataclasses import dataclass
from datetime import date,timedelta
from pathlib import Path
import csv,json,time,hashlib
from optimizer import Line,Lot,SNAP,load
END=date(2027,1,31)
@dataclass(frozen=True)
class Receipt:
 id:str
 part:str
 qty:int
 eta:date
def load_receipts(root):
 def rows(n):
  with (root/(n+'.csv')).open(encoding='utf-8-sig',newline='') as h:return list(csv.DictReader(h))
 ship={r['ID']:r for r in rows('supplyShipments') if r['Status']=='Shipped' and r['DestinationId']=='LOC-WARE-001' and r['ShipDate'] and r['ShipDate'][:10]<=str(SNAP)}
 result=[]
 for r in rows('supplyShipmentLines'):
  if r['ShipmentId'] not in ship:continue
  q=float(r['Quantity']);assert q>=0 and q.is_integer()
  result.append(Receipt(r['ID'],r['ProductId'],int(q),date.fromisoformat(ship[r['ShipmentId']]['ETA'][:10])))
 assert len({r.id for r in result})==len(result)
 return result,len(ship)
def replay(lines,lots,receipts,delay,life,policy):
 assert delay>=0 and life>=0 and policy in ('chronological','value')
 assert len({l.id for l in lines})==len(lines)
 stock=defaultdict(list); opening=Counter();received=Counter();consumed=Counter()
 for l in lots:
  assert l.qty>=0
  stock[l.part].append([l.expiry,l.id,l.qty]);opening[l.part]+=l.qty
 arrivals=defaultdict(list);due=defaultdict(list)
 for r in receipts:
  # stale ETA is not evidence that goods arrived; earliest tomorrow
  day=max(SNAP+timedelta(days=1),r.eta)+timedelta(days=delay)
  arrivals[day].append(r)
 for l in lines:
  assert l.day<=END
  due[max(SNAP,l.day)].append(l)
 served={};backlog=[];daily=[];value=0
 day=SNAP
 while day<=END:
  for r in arrivals[day]:
   stock[r.part].append([day+timedelta(days=life),r.id,r.qty]);received[r.part]+=r.qty
  for ls in stock.values():ls.sort(key=lambda x:(x[0],x[1]))
  backlog.extend(due[day]); backlog.sort(key=(lambda l:(l.day,l.id)) if policy=='chronological' else (lambda l:(l.day>=SNAP,-l.cents,l.day,l.id)))
  pending=[];cut=day+timedelta(days=21); today=0
  for l in backlog:
   if any(sum(q for e,_,q in stock[p] if e>cut)<n for p,n in l.needs.items()):
    pending.append(l);continue
   for p,n in l.needs.items():
    consumed[p]+=n
    for lot in stock[p]:
     if lot[0]>cut:
      take=min(n,lot[2]);lot[2]-=take;n-=take
      if not n:break
    assert n==0
   assert l.id not in served;served[l.id]=day;value+=l.cents;today+=1
  backlog=pending
  daily.append({'date':str(day),'served':today,'backlog':len(backlog),'incomingUnits':sum(r.qty for r in arrivals[day])})
  day+=timedelta(days=1)
 for p,ls in stock.items():
  assert all(q>=0 for _,_,q in ls)
  assert opening[p]+received[p]==consumed[p]+sum(q for _,_,q in ls)
 ontime=sum(l.id in served and served[l.id]<=l.day for l in lines)
 overdue=sum(l.day<SNAP and l.id in served for l in lines)
 eligible=sum(l.day>=SNAP for l in lines)
 return {'served':len(served),'onTime':ontime,'onTimeEligible':eligible,'onTimeRate':ontime/eligible if eligible else None,'lateServed':len(served)-ontime,'overdueServed':overdue,'remaining':len(lines)-len(served),'grossValueCents':value,'receivedUnits':sum(received.values()),'daily':daily}
def run(root):
 t=time.perf_counter();lines,lots=load(root);receipts,shipments=load_receipts(root)
 scenarios=[]
 for delay,life in [(None,60),(0,60),(3,60),(7,60),(0,30),(7,30)]:
  for policy in ('chronological','value'):
   r=replay(lines,lots,[] if delay is None else receipts,delay or 0,life,policy)
   scenarios.append({'delayDays':delay,'assumedShelfLifeDays':life,'policy':policy,**r})
 return {'runId':'inbound-scenarios-v1','snapshot':str(SNAP),'end':str(END),'shipments':shipments,'receiptLines':len(receipts),'receiptUnits':sum(r.qty for r in receipts),'demandBaskets':len(lines),'scope':'Scenario only. No new purchase orders or unshipped PO balances. Assumed ETA delays and receipt shelf life. No actual future outcome or delivered-service claim.','sourceHashes':{p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted(root.glob('*.csv'))},'scenarios':scenarios,'runtimeSeconds':round(time.perf_counter()-t,4)}
if __name__=='__main__':
 root=Path(__file__).resolve().parents[1]
 r=run(root/'dataset');(root/'frontend/data/inbound-scenarios.json').write_text(json.dumps(r,indent=2)+'\n',encoding='utf-8')
 print(json.dumps({**{k:v for k,v in r.items() if k not in ('scenarios','sourceHashes')},'scenarios':[{k:v for k,v in s.items() if k!='daily'} for s in r['scenarios']]},indent=2))
