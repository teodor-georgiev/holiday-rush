"""Candidate native DeepSee cube + supplier KPI; require live parity before success.
Source field names come from official SCO Workbench process/sample-process.ts.
The calculated ObjectScript expression is a draft until compiled and compared to CSV.
"""
import argparse, base64, csv, json, os, pathlib, urllib.parse, urllib.error
from collections import defaultdict
from native_sco import ROOT, local_url, request, manifest, reconcile
CUBE="HolidayRushSupplierDeliveryV1"
KPI="HolidayRushSupplierOnTimeV1"
SNAP="2026-12-11"
REQUIRED={"uid","supplierId","status","deliveredDateTime","committedTimeOfArrival"}
# Match the dashboard's *calendar-date* rather than time-of-day comparison.
# Timestamp property format and ObjectScript evaluation are live acceptance gates.
D='$piece(%source.deliveredDateTime," ",1)'
C='$piece(%source.committedTimeOfArrival," ",1)'
ELIGIBLE=f'($zconvert(%source.status,"U")="DELIVERED")&({D}\'="")&({C}\'="")&(\'({D}]"{SNAP}"))'
OUTCOME=f'$select(\'({ELIGIBLE}):"EXCLUDED",{D}]{C}:"LATE",1:"ON_TIME")'
def level(dim,name,number,**kwargs):
 return {"name":dim,"type":"data","hasAll":True,"hierarchies":[{"name":"H1","levels":[{"name":name,"factNumber":number,**kwargs}]}]}
def definitions():
 cube={"cubeName":CUBE,"sourceClass":"SC.Data.SupplyShipment","displayName":"Holiday Rush supplier delivery","description":"Calendar-date delivery reliability through the official December 11 snapshot.","dimensions":[level("SupplierD","Supplier",2,sourceProperty="supplierId"),level("EligibleD","Eligible",3,sourceExpression=f'$select({ELIGIBLE}:"YES",1:"NO")'),level("OutcomeD","Outcome",4,sourceExpression=OUTCOME)],"measures":[{"name":"ShipmentCount","sourceExpression":"1","factName":"MxShipmentCount","aggregate":"SUM","type":"integer","factNumber":5}]}
 kpi={"name":KPI,"label":"Supplier on-time delivery","description":"Eligible delivered shipments arriving on or before their committed calendar date.","type":"DeepSee","baseObject":"SupplyShipment","status":"Active","deepseeKpiSpec":{"namespace":"SC","cube":CUBE,"kpiMeasure":"ShipmentCount","valueType":"percentage","kpiConditions":["[OutcomeD].[H1].[Outcome].&[ON_TIME]"],"baseConditions":["[EligibleD].[H1].[Eligible].&[YES]"],"kpiDimensions":[{"name":"supplier","label":"Supplier","cubeDimension":"[SupplierD].[H1].[Supplier]"}]}}
 return cube,kpi
def baseline():
 groups=defaultdict(lambda:[0,0]);total=0
 with (ROOT/'dataset/supplyShipments.csv').open(encoding='utf-8-sig',newline='') as f:
  for row in csv.DictReader(f):
   total+=1
   d=row["DeliveryDate"][:10];c=row["CommittedDeliveryDate"][:10]
   if row["Status"].lower()=="delivered" and d and c and d<=SNAP:
    g=groups[row["SupplierId"]];g[0]+=1;g[1]+=d<=c
 n=sum(g[0] for g in groups.values());on=sum(g[1] for g in groups.values())
 return {"sourceRows":total,"eligible":n,"onTime":on,"rate":100*on/n,"suppliers":{k:100*v[1]/v[0] for k,v in sorted(groups.items())}}
def validate_schema(schema):
 if schema.get("className")!="SC.Data.SupplyShipment":raise ValueError("Unexpected source class")
 props={x["name"]:x["type"] for x in schema["properties"]}
 if not REQUIRED<=props.keys():raise ValueError("Native supplier properties absent")
 if any("timestamp" not in props[k].lower() and "datetime" not in props[k].lower() for k in ("deliveredDateTime","committedTimeOfArrival")):raise ValueError("Timestamp representation must be checked before compilation")
 return props
def check_values(body,expected):
 values=body.get("values")
 if not isinstance(values,list) or len(values)!=1 or not isinstance(values[0].get("value"),(int,float)):raise ValueError("Unexpected scalar KPI response")
 if abs(values[0]["value"]-expected["rate"])>0.11:raise ValueError("Native KPI differs from CSV baseline")
def main():
 ap=argparse.ArgumentParser();ap.add_argument("--apply",action="store_true");ap.add_argument("--receipt",type=pathlib.Path);a=ap.parse_args()
 cube,kpi=definitions();expected=baseline();out={"status":"draft","cube":cube,"kpi":kpi,"baseline":expected}
 if a.apply:
  receipt=json.loads(pathlib.Path(os.environ["SCO_IMPORT_RECEIPT"]).read_text())
  if not receipt.get("applied") or reconcile(receipt.get("report",{}),manifest()):raise ValueError("Import parity gate not passed")
  wb=local_url(os.environ,"WORKBENCH_URL");wh={"Authorization":"Bearer "+os.environ["WORKBENCH_API_TOKEN"]}
  schema=request(wb+"/api/cubes/source-properties?"+urllib.parse.urlencode({"class":cube["sourceClass"]}),wh)
  validate_schema(schema)
  # Never overwrite an existing cube blindly. A failed prior compile is left inspectable.
  try:existing=request(wb+"/api/cubes/"+CUBE,wh)
  except urllib.error.HTTPError as e:
   if e.code!=404:raise
   existing=None
  if existing is not None:raise ValueError("Cube already exists: inspect prior build before modifying")
  built=request(wb+"/api/cubes/build",wh,"POST",{"definition":cube},timeout=300)
  if built.get("state")!="built" or built.get("factCount")!=expected["sourceRows"]:raise ValueError("Cube build or fact count mismatch")
  base=local_url(os.environ,"SCO_BASE_URL")+"/api/"+urllib.parse.quote(os.environ.get("SCO_NAMESPACE","SC"),safe="")+"/scbi/v1"
  auth={"Authorization":"Basic "+base64.b64encode((os.environ["SCO_USERNAME"]+":"+os.environ["SCO_PASSWORD"]).encode()).decode()}
  kpi["deepseeKpiSpec"]["namespace"]=os.environ.get("SCO_NAMESPACE","SC")
  try:existing=request(base+"/kpi/definitions/"+KPI,auth)
  except urllib.error.HTTPError as e:
   if e.code!=404:raise
   existing=None
  if existing is not None:raise ValueError("KPI already exists: inspect instead of overwriting")
  request(base+"/kpi/definitions",auth,"POST",kpi)
  verified=request(base+"/kpi/definitions/"+KPI,auth)
  if verified.get("name")!=KPI:raise ValueError("KPI definition readback mismatch")
  values=request(base+"/kpi/values/"+KPI,auth)
  check_values(values,expected)
  breakdown=request(base+"/kpi/values/"+KPI+"?expandDimension=supplier",auth)
  actual={x["label"]:x["value"] for x in breakdown["values"]}
  if set(actual)!=set(expected["suppliers"]) or any(not isinstance(v,(int,float)) or abs(v-expected["suppliers"][k])>0.11 for k,v in actual.items()):raise ValueError("Supplier-level KPI parity failed; inspect native member labels and values")
  out.update(status="native-verified",build=built,values=values,breakdown=breakdown)
 if a.receipt:
  a.receipt.parent.mkdir(parents=True,exist_ok=True);a.receipt.write_text(json.dumps(out,indent=2))
 print(json.dumps(out,indent=2))
if __name__=="__main__":main()
