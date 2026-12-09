import csv,json
from pathlib import Path
from collections import Counter,defaultdict
from decimal import Decimal
ROOT=Path(__file__).resolve().parents[1]
def read(n):
    with (ROOT/'dataset'/f'{n}.csv').open(encoding='utf-8-sig',newline='') as f:return list(csv.DictReader(f))
D={f.stem:read(f.stem) for f in (ROOT/'dataset').glob('*.csv')}
assert sum(map(len,D.values()))==30938
N={k:{r['ID']:r['Name'] for r in D[k]} for k in ('products','customers','suppliers','locations','carriers')}
def name(k,i):return N[k].get(i,i)
def sumfield(rows,key):return float(sum((Decimal(r[key] or '0') for r in rows),Decimal(0)))
def count(rows,key):return Counter(r[key] or 'Unknown' for r in rows)
def series(c):return [{'name':k,'value':v} for k,v in sorted(c.items(),key=lambda x:-x[1])]
def totals(rows,key,field,kind):
    c=defaultdict(float)
    for r in rows:c[name(kind,r[key])]+=float(r[field] or 0)
    return series(c)
def stat(label,value):return {'label':label,'value':value}
def money(n):return f'${n:,.2f}'
def module(title,desc,cols,rows,stats,chart,chartTitle):
    return dict(title=title,description=desc,columns=cols,rows=rows,stats=stats,chart=chart,chartTitle=chartTitle)
M={}
for prefix,title,owner,kind in [('sales','Sales Orders','CustomerId','customers'),('purchase','Purchase Orders','SupplierId','suppliers')]:
    rows=D[prefix+'Orders'];lines=D[prefix+'OrderLines']; parents={r['ID']:r for r in rows}
    M[title]=module(title,'Order-header values from official CSV; not realized revenue or paid invoices.',['Order ID','Partner','Status','Placed','Requested delivery','Order value'],[[r['ID'],name(kind,r[owner]),r['Status'],r['PlacedDate'],r['RequestedDeliveryDate'],money(float(r['OrderValue'] or 0))] for r in rows],[stat('Orders',len(rows)),stat('Open orders',sum(r['Status']=='Open' for r in rows)),stat('Order value (USD)',money(sumfield(rows,'OrderValue')))],series(count(rows,'Status')),'Order status')
    lt='Product Sales' if prefix=='sales' else 'Purchasing Analysis'
    M[lt]=module(lt,'Line quantities and recorded order-line values; not actual fulfilled quantities or realized revenue.',['Order line','Product','Partner','Units','Line value'],[[r['ID'],name('products',r['ProductId']),name(kind,parents.get(r['OrderId'],{}).get(owner,'')),r['Quantity'],money(float(r['Value'] or 0))] for r in lines],[stat('Order lines',len(lines)),stat('Ordered units',sumfield(lines,'Quantity')),stat('Line value (USD)',money(sumfield(lines,'Value')))],totals(lines,'ProductId','Quantity','products'),'Ordered units by product')
for prefix,title,owner,kind in [('sales','Outbound Shipments','CustomerId','customers'),('supply','Inbound Shipments','SupplierId','suppliers')]:
    rows=D[prefix+'Shipments'];lines=D[prefix+'ShipmentLines'];parents={r['ID']:r for r in rows}
    delivered=[r for r in rows if r['Status']=='Delivered' and r['DeliveryDate'] and r['CommittedDeliveryDate']]
    timely=sum(r['DeliveryDate']<=r['CommittedDeliveryDate'] for r in delivered)
    M[title]=module(title,'Shipment status and dates from contest snapshot. On-time rate uses delivered shipments with both dates.',['Shipment ID','Partner','Carrier','Status','ETA','Delivered','Committed delivery'],[[r['ID'],name(kind,r[owner]),name('carriers',r['CarrierID']),r['Status'],r['ETA'],r['DeliveryDate'],r['CommittedDeliveryDate']] for r in rows],[stat('Shipments',len(rows)),stat('In transit',sum(r['Status']=='Shipped' for r in rows)),stat('On-time delivered',f'{100*timely/len(delivered):.1f}%')],series(count(rows,'Status')),'Shipment status')
    lt='Fulfillment Analysis' if prefix=='sales' else 'Expected Receipts'
    incoming=[r for r in lines if parents.get(r['ShipmentId'],{}).get('Status')=='Shipped']
    M[lt]=module(lt,'All shipment lines; status and ETA joined to shipment headers. In-transit units are not confirmed receipts.',['Shipment line','Product','Units','Shipment status','ETA'],[[r['ID'],name('products',r['ProductId']),r['Quantity'],parents.get(r['ShipmentId'],{}).get('Status','Unknown'),parents.get(r['ShipmentId'],{}).get('ETA','')] for r in lines],[stat('Shipment lines',len(lines)),stat('Recorded units',sumfield(lines,'Quantity')),stat('In-transit units',sumfield(incoming,'Quantity'))],totals(incoming if prefix=='supply' else lines,'ProductId','Quantity','products'),'In-transit units by product' if prefix=='supply' else 'Shipment units by product')
for title,kind,source,key in [('Customers','customers','salesOrders','CustomerId'),('Supplier Scorecards','suppliers','purchaseOrders','SupplierId')]:
    orders=D[source]; rr=D[kind]; result=[]
    for r in rr:
        o=[x for x in orders if x[key]==r['ID']]
        result.append([r['Name'],r['Type'],r['Status'],len(o),sum(x['Status']=='Open' for x in o),money(sumfield(o,'OrderValue'))])
    M[title]=module(title,'Partner order activity; recorded order values are not settled cash.',['Partner','Type','Status','Orders','Open orders','Order value'],result,[stat('Partners',len(rr)),stat('Orders',len(orders)),stat('Order value (USD)',money(sumfield(orders,'OrderValue')))],series({r[0]:r[3] for r in result}),'Orders by partner')
allship=D['salesShipments']+D['supplyShipments']; result=[]
for r in D['carriers']:
    a=[x for x in allship if x['CarrierID']==r['ID']]
    dd=[x for x in a if x['Status']=='Delivered' and x['DeliveryDate'] and x['CommittedDeliveryDate']]
    rate=f"{100*sum(x['DeliveryDate']<=x['CommittedDeliveryDate'] for x in dd)/len(dd):.1f}%" if dd else 'N/A'
    result.append([r['Name'],r['Type'],len(a),len(dd),rate])
M['Carriers']=module('Carriers','Combined inbound and outbound performance, by committed delivery date.',['Carrier','Type','Shipments','Delivered with dates','On-time'],result,[stat('Carriers',len(result)),stat('Shipments',len(allship)),stat('Delivered',sum(x['Status']=='Delivered' for x in allship))],series({r[0]:r[2] for r in result}),'Shipments by carrier')
rr=D['locations']
M['Locations']=module('Locations','Official supply-chain network locations; coordinates are supplied by the organizer.',['Location','Type','City','State','Country','Coordinates'],[[r[k] for k in ('Name','Type','City','State','Country','Coordinates')] for r in rr],[stat('Locations',len(rr)),stat('Location types',len(count(rr,'Type'))),stat('Active',sum(r['Status']=='Active' for r in rr))],series(count(rr,'Type')),'Location types')
rr=D['demandPlan']
M['Demand Plan Details']=module('Demand Plan Details','Organizer-provided plan, not a trained forecast.',['Product','Location','Start date','Period length (days)','Planned units'],[[name('products',r['Product']),name('locations',r['Location']),r['StartDate'],r['PeriodLength'],r['Quantity']] for r in rr],[stat('Plan rows',len(rr)),stat('Planned units',sumfield(rr,'Quantity')),stat('Products',len(count(rr,'Product')))],totals(rr,'Product','Quantity','products'),'Planned units by product')
assert sum(len(v['rows']) for v in M.values())==30731
for v in M.values():
    assert all(len(r)==len(v['columns']) for r in v['rows'])
(ROOT/'frontend'/'data'/'analytics.json').write_text(json.dumps(M,ensure_ascii=False,separators=(',',':')),encoding='utf-8')
print('verified',len(M),'modules',sum(len(v['rows']) for v in M.values()),'rows')

# Dataset coverage catalog
catalog=[]
for filename in sorted(D):
    rows=D[filename]
    fields=list(rows[0]) if rows else []
    dates=[]
    for key in fields:
        if 'date' in key.lower() or key=='ETA':
            values=[r[key][:10] for r in rows if r[key]]
            if values:dates.append({'field':key,'from':min(values),'to':max(values),'populated':len(values)})
    catalog.append({'file':filename+'.csv','rows':len(rows),'columns':len(fields),'dates':dates})
assert len(catalog)==17 and sum(x['rows'] for x in catalog)==30938
(ROOT/'frontend'/'data'/'catalog.json').write_text(json.dumps(catalog),encoding='utf-8')

# Shipment network
partner_names={r['PrimaryLocation']:r['Name'] for key in ('customers','suppliers') for r in D[key]}
locations=[]
by_type=Counter()
for r in D['locations']:
    kind=r['Type']
    locations.append(dict(id=r['ID'],name=partner_names.get(r['ID'],r['Name']),type=kind,city=r['City'],state=r['State'],y=by_type[kind]))
    by_type[kind]+=1
routes=Counter((r['OriginId'],r['DestinationId']) for key in ('salesShipments','supplyShipments') for r in D[key])
ids={r['id'] for r in locations}
assert all(a in ids and b in ids for a,b in routes)
assert sum(routes.values())==5981
(ROOT/'frontend'/'data'/'network.json').write_text(json.dumps(dict(locations=locations,routes=[dict({'from':a,'to':b},count=c) for (a,b),c in routes.items()],total=sum(routes.values()))),encoding='utf-8')
