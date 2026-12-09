"""Prepare loss-audited SCO CSVs from immutable organizer files.
Reference schema: SCO Workbench 2e003fbb2f98327d1b5c00f7d922e74fb4e9c4a8,
backend/test/unit/helpers/fake-sc-data-iris.ts (measured schema fixture).
Live metadata verification still required before import.
"""
import argparse,csv,hashlib,json
from pathlib import Path
TABLES={
 'BOM':('BOM',{'bomid':'uid','Parent Item Id':'parentItemId','Unit of Measure':'unitOfMeasure','Is Alternate':'isAlternate'},'uid productId itemId parentItemId quantity unitOfMeasure isAlternate substituteFor'),
 'carriers':('Carrier',{},'uid name type status'),
 'customers':('Customer',{'PrimaryLocation':'primaryLocationId'},'uid name type status primaryLocationId'),
 'suppliers':('Supplier',{'PrimaryLocation':'primaryLocationId'},'uid name type status primaryLocationId'),
 'locations':('Location',{'State':'stateProvince','Zip':'postalCode'},'uid name type status street city stateProvince country postalCode coordinates'),
 'products':('Product',{'Brand':'productBrand','Category':'productCategory','Family':'productFamily'},'uid name type productBrand productCategory productFamily'),
 'demandPlan':('DemandPlan',{'Product':'productId','Location':'locationId','PeriodLength':'timeFrameDays'},'uid productId locationId startDate timeFrameDays quantity quantityUom'),
 'inventoryThresholds':('InventoryThreshold',{'LocationId':'siteLocationId','UpperThreshold':'quantityUpperThreshold','LowerThreshold':'quantityLowerThreshold'},'uid siteLocationId productId quantityUpperThreshold quantityLowerThreshold'),
 'productInventory':('ProductInventory',{'LocationId':'siteLocationId','UoM':'quantityUom'},'uid productId siteLocationId quantity quantityUom expirationDate'),
}
for kind in ('sales','purchase'):
 k=kind[0].upper()+kind[1:]
 cols='uid '+('customerId' if kind=='sales' else 'supplierId')+' orderStatus orderPlacedDate shipToLocationId orderValue orderCurrency requestedShipDate requestedDeliveryDate'
 if kind=='sales':cols+=' committedShipDate committedDeliveryDate'
 TABLES[kind+'Orders']=(k+'Order',{'Status':'orderStatus','PlacedDate':'orderPlacedDate','ShipTo':'shipToLocationId','ValueCurrency':'orderCurrency','RequestShipDate':'requestedShipDate'},cols)
 TABLES[kind+'OrderLines']=(k+'OrderLine',{'OrderId':kind+'OrderId','UoM':'unitOfMeasure','Currency':'valueCurrency'},'uid '+kind+'OrderId lineNumber productId quantity unitOfMeasure status value valueCurrency')
for kind,order,partner in [('sales','sales','customerId'),('supply','purchase','supplierId')]:
 k=kind[0].upper()+kind[1:]
 TABLES[kind+'Shipments']=(k+'Shipment',{'OriginId':'originLocationId','DestinationId':'destinationLocationId','ShipDate':'actualShipDate','ETA':'estimatedTimeOfArrival','DeliveryDate':'actualTimeOfArrival','RequestedDeliveryDate':'requestedTimeOfArrival','CommittedDeliveryDate':'committedTimeOfArrival'},'uid '+partner+' status carrierId originLocationId destinationLocationId actualShipDate estimatedTimeOfArrival actualTimeOfArrival requestedTimeOfArrival committedTimeOfArrival')
 TABLES[kind+'ShipmentLines']=(k+'ShipmentLine',{'ShipmentId':kind+'ShipmentId','OrderLineId':order+'OrderLineId','OrderId':order+'OrderId','OrderLineNumber':order+'OrderLineNumber','Quantity':'quantityShipped','UoM':'unitOfMeasure'},'uid '+kind+'ShipmentId lineNumber '+order+'OrderLineId '+order+'OrderId '+order+'OrderLineNumber productId quantityShipped unitOfMeasure')
def prepare(source,dest):
 assert {p.stem for p in source.glob('*.csv')}==set(TABLES)
 dest.mkdir(parents=True,exist_ok=False)
 report=[];records={}
 for name,(table,aliases,columns) in sorted(TABLES.items()):
  p=source/(name+'.csv');allowed={x.lower():x for x in columns.split()};mapped={};extras=[]
  with p.open(encoding='utf-8-sig',newline='') as h:
   reader=csv.DictReader(h);rows=list(reader)
   for field in reader.fieldnames:
    key=aliases.get(field,'uid' if field.lower()=='id' else field).lower()
    if key in allowed:mapped[field]=allowed[key]
    else:extras.append(field)
  assert len(set(mapped.values()))==len(mapped) and set(mapped.values())==set(allowed.values()),(name,mapped)
  data=[{v:r[k] for k,v in mapped.items()} for r in rows]
  assert all(r['uid'] for r in data) and len({r['uid'] for r in data})==len(rows)
  q=dest/(table+'.csv')
  with q.open('w',encoding='utf-8',newline='') as h:
   w=csv.DictWriter(h,fieldnames=columns.split());w.writeheader();w.writerows(data)
  with q.open(encoding='utf-8',newline='') as h:assert list(csv.DictReader(h))==data
  records[table]=data
  report.append({'source':p.name,'target':q.name,'rows':len(data),'sourceSha256':hashlib.sha256(p.read_bytes()).hexdigest(),'stagedSha256':hashlib.sha256(q.read_bytes()).hexdigest(),'mapping':mapped,'unmappedSourceColumns':extras})
 # Check known references against supplied source IDs, not against live IRIS.
 parent={'productId':'Product','itemId':'Product','parentItemId':'Product','substituteFor':'Product','siteLocationId':'Location','locationId':'Location','primaryLocationId':'Location','shipToLocationId':'Location','originLocationId':'Location','destinationLocationId':'Location','carrierId':'Carrier','customerId':'Customer','supplierId':'Supplier','salesOrderId':'SalesOrder','purchaseOrderId':'PurchaseOrder','salesOrderLineId':'SalesOrderLine','purchaseOrderLineId':'PurchaseOrderLine','salesShipmentId':'SalesShipment','supplyShipmentId':'SupplyShipment'}
 ids={t:{r['uid'] for r in a} for t,a in records.items()}
 orphan=[]
 for t,a in records.items():
  for col,target in parent.items():
   count=sum(bool(r.get(col)) and r[col] not in ids[target] for r in a)
   if count:orphan.append({'table':t,'column':col,'target':target,'count':count})
 (dest/'intro.txt').write_text('Holiday Rush official snapshot 2026-12-11. Columns mapped to Workbench reference schema; live metadata and load counts must be verified.',encoding='utf-8')
 result={'status':'staged-not-imported','referenceCommit':'2e003fbb2f98327d1b5c00f7d922e74fb4e9c4a8','tables':report,'totalRows':sum(r['rows'] for r in report),'knownForeignKeyOrphans':orphan,'note':'Source columns outside the reference fixture remain in original CSVs; re-evaluate them against live metadata. No native import performed.'}
 return result
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('source',type=Path);p.add_argument('destination',type=Path);p.add_argument('--receipt',type=Path,required=True);a=p.parse_args()
 r=prepare(a.source,a.destination);a.receipt.write_text(json.dumps(r,indent=2)+'\n',encoding='utf-8');print(json.dumps({'status':r['status'],'tables':len(r['tables']),'rows':r['totalRows'],'orphans':r['knownForeignKeyOrphans'],'extras':{x['source']:x['unmappedSourceColumns'] for x in r['tables'] if x['unmappedSourceColumns']}}))
