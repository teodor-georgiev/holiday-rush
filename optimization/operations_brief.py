"""Auditable operational briefing for the frozen contest snapshot."""
from pathlib import Path
from collections import Counter,defaultdict
from datetime import date,timedelta
from decimal import Decimal
import csv,json,hashlib
from optimizer import SNAP,load
def run(root):
 def rows(n):
  with (root/(n+'.csv')).open(encoding='utf-8-sig',newline='') as h:return list(csv.DictReader(h))
 dt=lambda s:date.fromisoformat(s[:10])
 qty=lambda s:int(Decimal(s))
 names={r['ID']:r['Name'] for r in rows('products')}
 suppliers={r['ID']:r['Name'] for r in rows('suppliers')}
 customers={r['ID']:r['Name'] for r in rows('customers')}
 lines,lots=load(root)
 orders={r['ID']:r for r in rows('salesOrders')}
 lineorder={r['ID']:r['OrderId'] for r in rows('salesOrderLines')}
 groups=defaultdict(list)
 for l in lines:groups[lineorder[l.id]].append(l)
 def group_metrics(ls):
  return {'baskets':len(ls),'cents':sum(l.cents for l in ls),'orders':len({lineorder[l.id] for l in ls})}
 overdue=[l for l in lines if l.day<SNAP]
 due=[l for l in lines if SNAP<=l.day<=SNAP+timedelta(days=7)]
 urgent=[]
 for oid,ls in groups.items():
  if ls[0].day<SNAP:urgent.append({'id':oid,'customer':customers[orders[oid]['CustomerId']],'requestedShip':str(ls[0].day),'lateDays':(SNAP-ls[0].day).days,'baskets':len(ls),'cents':sum(l.cents for l in ls)})
 urgent.sort(key=lambda r:(-r['lateDays'],-r['cents'],r['id']))
 supply=rows('supplyShipments')
 shipment_lines=defaultdict(list)
 for r in rows('supplyShipmentLines'):shipment_lines[r['ShipmentId']].append(r)
 delivered=[s for s in supply if s['Status']=='Delivered' and s['DeliveryDate'] and dt(s['DeliveryDate'])<=SNAP and s['CommittedDeliveryDate']]
 stats=[];week=defaultdict(Counter)
 for sid,name in suppliers.items():
  ss=[s for s in delivered if s['SupplierId']==sid]
  delays=[max(0,(dt(s['DeliveryDate'])-dt(s['CommittedDeliveryDate'])).days) for s in ss]
  late=[d for d in delays if d>0]
  stats.append({'id':sid,'name':name,'delivered':len(ss),'late':len(late),'onTimePct':round(100*(len(ss)-len(late))/len(ss),1) if ss else None,'avgLateDays':round(sum(late)/len(late),1) if late else 0})
 for s in delivered:
  d=dt(s['DeliveryDate']); w=d-timedelta(days=d.weekday());week[str(w)]['delivered']+=1;week[str(w)]['late']+=dt(s['DeliveryDate'])>dt(s['CommittedDeliveryDate'])
 stats.sort(key=lambda r:(r['onTimePct'] if r['onTimePct'] is not None else 101,r['id']))
 inbound=[s for s in supply if s['Status']=='Shipped' and s['DestinationId']=='LOC-WARE-001' and s['ShipDate'] and dt(s['ShipDate'])<=SNAP]
 stale=[s for s in inbound if s['ETA'] and dt(s['ETA'])<SNAP]
 late_commit=[s for s in inbound if s['CommittedDeliveryDate'] and dt(s['CommittedDeliveryDate'])<SNAP]
 late_risk=[s for s in inbound if s['ETA'] and s['CommittedDeliveryDate'] and dt(s['ETA'])>dt(s['CommittedDeliveryDate'])]
 def units(ss):return sum(qty(r['Quantity']) for s in ss for r in shipment_lines[s['ID']])
 watch=[]
 for s in stale:
  watch.append({'id':s['ID'],'supplier':suppliers[s['SupplierId']],'eta':s['ETA'][:10],'daysPastEta':(SNAP-dt(s['ETA'])).days,'units':units([s]),'parts':[names[r['ProductId']] for r in shipment_lines[s['ID']]]})
 watch.sort(key=lambda x:(-x['daysPastEta'],-x['units'],x['id']))
 expiry=Counter();expired=Counter();soon=Counter()
 for l in lots:
  if l.expiry<=SNAP:expired[l.part]+=l.qty
  elif l.expiry<=SNAP+timedelta(days=21):expiry[l.part]+=l.qty
  if SNAP<l.expiry<=SNAP+timedelta(days=7):soon[l.part]+=l.qty
 total=sum(l.qty for l in lots);risk=sum(expired.values())+sum(expiry.values())
 assert sum(r['delivered'] for r in stats)==len(delivered)
 assert sum(r['late'] for r in stats)==sum(r['late'] for r in week.values())
 assert len(overdue)+len(due)<=len(lines) and risk<=total
 return {'snapshot':str(SNAP),'outstanding':group_metrics(lines),'overdue':group_metrics(overdue),'dueSeven':group_metrics(due),'inbound':{'total':len(inbound),'units':units(inbound),'pastEta':len(stale),'pastEtaUnits':units(stale),'pastCommitment':len(late_commit),'etaAfterCommitment':len(late_risk)},'supplier':{'delivered':len(delivered),'late':sum(r['late'] for r in stats),'ranking':stats,'weekly':[{'week':w,**r,'onTime':round(100*(r['delivered']-r['late'])/r['delivered'],1)} for w,r in sorted(week.items())]},'inventory':{'total':total,'expired':sum(expired.values()),'expiring21':sum(expiry.values()),'expiring7':sum(soon.values()),'risk':risk,'riskPct':round(100*risk/total,1),'topRisk':[{'name':names[p],'units':n,'expired':expired[p],'expiring21':expiry[p]} for p,n in (expired+expiry).most_common(5)]},'urgentOrders':urgent[:6],'urgentReceipts':watch[:6],'sourceHashes':{p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted(root.glob('*.csv'))}}
if __name__=='__main__':
 root=Path(__file__).resolve().parents[1];r=run(root/'dataset');(root/'frontend/data/operations-brief.json').write_text(json.dumps(r,indent=2)+'\n',encoding='utf-8');print(json.dumps({k:v for k,v in r.items() if k not in ('sourceHashes','urgentOrders','urgentReceipts')},indent=2))
