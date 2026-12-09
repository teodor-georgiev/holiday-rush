"""Display-only telemetry for the frozen conformal-multiperiod-v1 simulation."""
import json, hashlib
from pathlib import Path
from datetime import timedelta
import numpy as np
from optimizer import SNAP
from procurement import bootstrap
FLOW=('meanDemand','meanServed','meanOnTime','meanExternalReceipts','meanPurchaseOrders','meanPurchaseReceipts','meanUnusableUnits','purchaseCost','holdingCost','unusableCost','backlogCost','terminalCost')
COST=('purchaseCost','holdingCost','unusableCost','backlogCost','terminalCost')
LEVEL=('meanBacklog','meanEligibleInventory')
def day(t):return str(SNAP+timedelta(days=t))
def bins(T,weekly):
 return [(0,1)]+[(s,min(T,s+(7 if weekly else 1))) for s in range(1,T,7 if weekly else 1)]
def period_label(start,stop):return {'start':day(start),'end':day(stop-1),'label':day(start)[5:] if stop-start==1 else day(start)[5:]+'–'+day(stop-1)[5:]}
def quant(a):
 lo,med,hi=np.quantile(a,[.1,.5,.9])
 return {'p10':float(lo),'p50':float(med),'p90':float(hi)}
def forecast_periods(bookings,known,prods,weekly):
 n,D,P=bookings.shape
 result=[]
 for s,e in bins(D+1,weekly):
  if s==0:continue
  totals=bookings[:,s-1:e-1,:].sum(axis=1)
  due=known[s:e].sum(axis=0)
  values={p:{**quant(totals[:,i]),'knownDue':int(due[i])} for i,p in enumerate(prods)}
  values['all']={**quant(totals.sum(axis=1)),'knownDue':int(due.sum())}
  result.append({**period_label(s,e),'values':values})
 return result
def operation_periods(daily,weekly):
 result=[]
 for s,e in bins(len(daily),weekly):
  d=daily[s:e]
  row={**period_label(s,e),**{k:sum(r[k] for r in d) for k in FLOW},**{k:d[-1][k] for k in LEVEL}}
  row['proxyCost']=sum(row[k] for k in COST)
  result.append(row)
 return result
def make_visuals(hist,prods,names,known,bookings,forecast,results,opening):
 T=len(known); assert bookings.shape[1]==T-1
 horizons=[]
 for f in forecast:
  h=f['days'];samples=bootstrap(hist[-7:],1024,h,1000+len(hist)*100+h)
  products={x['id']:{k:x[k] for k in ('p10','p50','p90','lower','upper')} for x in f['products']}
  vals=list(products.values())
  allv=quant(samples.sum(axis=1))
  allv['lower']=None if any(x['lower'] is None for x in vals) else sum(x['lower'] for x in vals)
  allv['upper']=None if any(x['upper'] is None for x in vals) else sum(x['upper'] for x in vals)
  products['all']=allv
  horizons.append({'days':h,'end':f['end'],'calibrationOrigins':f['calibration']['scoreCount'],'values':products})
 policies={}
 for key,v in results.items():
  daily=operation_periods(v['daily'],False);weekly=operation_periods(v['daily'],True)
  breakdown={k:sum(r[k] for r in daily) for k in COST}
  assert np.isclose(sum(breakdown.values()),v['proxyCost'],atol=1e-8)
  for k in FLOW:assert np.isclose(sum(r[k] for r in daily),sum(r[k] for r in weekly),atol=1e-8)
  assert np.isclose(sum(r['meanPurchaseOrders'] for r in daily),v['purchasedUnits'])
  assert np.isclose(sum(r['meanPurchaseReceipts'] for r in daily),v['purchasedUnits'])
  assert np.isclose(daily[-1]['meanBacklog'],v['terminalBacklog'])
  assert np.isclose(sum(r['meanUnusableUnits'] for r in daily),v['wasteUnits'])
  policies[key]={'daily':daily,'weekly':weekly,'costBreakdown':breakdown,'proxyCost':v['proxyCost'],'onTimeRate':v['onTimeRate'],'purchaseSpend':v['purchaseSpend'],'terminalBacklog':v['terminalBacklog']}
 return {'snapshot':str(SNAP),'end':day(T-1),'evaluationPaths':int(bookings.shape[0]),'products':[{'id':'all','name':'All basket products'}]+[{'id':p,'name':names[p]} for p in prods],'dailyForecast':forecast_periods(bookings,known,prods,False),'weeklyForecast':forecast_periods(bookings,known,prods,True),'cumulativeForecast':horizons,'openingBacklogBaskets':int(known[0].sum()),'openingComponentUnits':int(opening.sum()),'policies':policies,'notes':'New bookings are not future deliveries. Period intervals are raw quantiles from joint evaluation paths; cumulative horizons show the original bootstrap and available conformal correction. Aggregate adjusted bounds are sums of simultaneous product bounds, not independently calibrated total-demand quantiles. Weekly flow quantities and cost sum; inventory and backlog are end-of-period balances. December 11 is the opening/overdue processing day. All values are scenario means except explicitly labeled quantiles and known order counts.'}
def generate(root):
 from multiperiod import run
 r=run(root/'dataset',trace=True)
 previous=json.loads((root/'frontend/data/multiperiod.json').read_text(encoding='utf-8'))
 for section in ('training','stress','forecast','selected'):assert r[section]==previous[section],section
 for key,v in previous['evaluation'].items():
  for k,x in v.items():
   if k=='daily':
    for old,new in zip(x,r['evaluation'][key][k]):
     assert all(new[a]==b for a,b in old.items())
   else:assert x==r['evaluation'][key][k],(key,k,x,r['evaluation'][key][k])
 assert previous['sourceHashes']==r['sourceHashes']
 result=r['planning']
 result.update({'runId':'future-plan-visuals-v1','sourceRunId':r['runId'],'selected':r['selected'],'sourceHashes':r['sourceHashes'],'scope':r['scope'],'runtimeSeconds':r['runtimeSeconds']})
 out=root/'frontend/data/future-plan.json'
 out.write_text(json.dumps(result,separators=(',',':'))+'\n',encoding='utf-8')
 print('verified frozen benchmark parity; artifact',out,'bytes',out.stat().st_size,'sha256',hashlib.sha256(out.read_bytes()).hexdigest())
 print('forecast periods',len(result['dailyForecast']),len(result['weeklyForecast']),'operations',len(result['policies'][r['selected']]['daily']),len(result['policies'][r['selected']]['weekly']))
 print('selected',r['selected'],'cost',result['policies'][r['selected']]['costBreakdown'])
 print('first week',result['weeklyForecast'][0]['values']['all'])
 return result
if __name__=='__main__':generate(Path(__file__).resolve().parents[1])
