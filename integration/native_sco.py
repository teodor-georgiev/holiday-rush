"""Native SCO orchestration. Private loopback only; default is read-only/dry run."""
import argparse, csv, hashlib, json, os, pathlib, urllib.request, urllib.error, urllib.parse
from datetime import datetime, timezone, timedelta
ROOT=pathlib.Path(__file__).resolve().parents[1]
FOLDER="CrunchCo-Holiday-Rush"
def manifest(root=ROOT/'dataset'):
    files={}
    for f in sorted(root.glob('*.csv')):
        with f.open(encoding='utf-8-sig',newline='') as h:
            rows=sum(1 for _ in csv.DictReader(h))
        files[f.name]={"rows":rows,"sha256":hashlib.sha256(f.read_bytes()).hexdigest()}
    if len(files)!=17 or sum(v["rows"] for v in files.values())!=30938:
        raise ValueError("Unexpected contest dataset")
    return files

def validate_preview(preview, expected):
    if preview.get("verified") is not True or preview.get("schema")!="SC_Data":
        raise ValueError("Native schema not verified")
    tables=preview.get("tables",[])
    if len(tables)!=len(expected) or {t["file"] for t in tables}!=set(expected):
        raise ValueError("Incomplete import preview")
    if any(t.get("willLoad") is not True for t in tables):
        raise ValueError("One or more CSV files have no native target")
    if len({t["table"] for t in tables})!=len(tables):
        raise ValueError("Duplicate target tables")
    return tables

def reconcile(report, expected):
    errors=[]
    if not report.get("ok") or report.get("aborted"):errors.append("Import failed or aborted")
    tables=report.get("tables",[])
    if len(tables)!=len(expected) or {t.get("file") for t in tables}!=set(expected):
        errors.append("File coverage mismatch")
    for t in tables:
        name=t.get("file")
        if name not in expected:continue
        if not t.get("ok") or t.get("skipped"):errors.append(f"{name}: skipped or failed");continue
        if t.get("rows",0)+t.get("skippedRows",0)!=expected[name]["rows"]:errors.append(f"{name}: row count mismatch")
        if t.get("orphanRows",0):errors.append(f"{name}: orphan rows")
        if t.get("ignoredHeaders"):errors.append(f"{name}: ignored columns {t['ignoredHeaders']}")
    return errors

def local_url(env,key):
    u=urllib.parse.urlsplit(env[key])
    if u.scheme!="http" or u.hostname not in ("localhost","127.0.0.1","::1") or u.username or u.password or u.query or u.fragment:
        raise ValueError(f"{key} must point to the private loopback service")
    return env[key].rstrip("/")

def request(url,headers,method="GET",body=None,timeout=30):
    h={"Accept":"application/json",**headers}
    if body is not None:h["Content-Type"]="application/json"
    req=urllib.request.Request(url,headers=h,method=method,data=None if body is None else json.dumps(body).encode())
    class NoRedirect(urllib.request.HTTPRedirectHandler):
        def redirect_request(self,*a,**kw):return None
    with urllib.request.build_opener(NoRedirect()).open(req,timeout=timeout) as r:
        raw=r.read()
        return json.loads(raw) if raw else None

def import_dataset(apply=False):
    expected=manifest()
    base=local_url(os.environ,"WORKBENCH_URL")
    headers={"Authorization":"Bearer "+os.environ["WORKBENCH_API_TOKEN"]}
    preview=request(base+"/api/sample-data/tables?"+urllib.parse.urlencode({"folder":FOLDER}),headers)
    validate_preview(preview,expected)
    result={"preview":preview,"manifest":expected,"applied":False}
    if apply:
        # Official loader skips existing UIDs. Do not retry POST automatically.
        report=request(base+"/api/sample-data/load",headers,"POST",{"folder":FOLDER},timeout=600)
        result.update(applied=True,report=report,errors=reconcile(report,expected))
    return result

def humidity_candidate(forecast,now,threshold=80):
    if forecast.get("source")!="US National Weather Service" or forecast.get("location")!="Harrisburg, PA":
        raise ValueError("Unexpected weather provenance")
    issued=datetime.fromisoformat(forecast["issued"].replace("Z","+00:00"))
    if not timedelta(minutes=-10)<=now-issued<=timedelta(hours=12):
        raise ValueError("Forecast timestamp stale or in future")
    hours=[]
    for row in forecast["hours"]:
        t=datetime.fromisoformat(row["time"].replace("Z","+00:00"))
        rh=row["humidity"]
        if not isinstance(rh,(int,float)) or not 0<=rh<=100:raise ValueError("Invalid humidity")
        if now-timedelta(hours=1)<=t<=now+timedelta(hours=24):hours.append((t,rh))
    if not hours:raise ValueError("No current forecast hours")
    high=[(t,rh) for t,rh in hours if rh>=threshold]
    if not high:return None
    peak=max(rh for t,rh in high)
    # One issue per UTC date, preventing repeated refreshes from duplicating alerts.
    uid="HR-HUMIDITY-LOC-WARE-001-"+now.strftime("%Y%m%d")
    return {"uid":uid,"description":f"Outdoor humidity forecast reaches {peak:g}% RH; inspect moisture-sensitive stock. Threshold {threshold}% (demo policy).","impactedObjectType":"Location","impactedObjectId":"LOC-WARE-001","triggerType":"API","status":"open","severity":3,"urgency":3}

def native_issue(apply=False):
    import base64
    base=local_url(os.environ,"SCO_BASE_URL")+"/api/"+urllib.parse.quote(os.environ.get("SCO_NAMESPACE","SC"),safe="")+"/scdata/v1"
    auth={"Authorization":"Basic "+base64.b64encode((os.environ["SCO_USERNAME"]+":"+os.environ["SCO_PASSWORD"]).encode()).decode()}
    # Fixed public application URL; no arbitrary external fetch or client-controlled URL.
    forecast=request("https://holiday-rush-iota.vercel.app/api/weather",{},timeout=20)
    candidate=humidity_candidate(forecast,datetime.now(timezone.utc))
    if candidate is None:return {"status":"no-alert"}
    if not apply:return {"status":"dry-run","candidate":candidate}
    # Require a prior successful import reconciliation; no write on an unknown namespace.
    receipt=json.loads(pathlib.Path(os.environ["SCO_IMPORT_RECEIPT"]).read_text())
    if not receipt.get("applied") or reconcile(receipt.get("report",{}),manifest()):raise ValueError("Import parity gate not passed")
    url=base+"/issues/"+urllib.parse.quote(candidate["uid"],safe="")
    try:
        existing=request(url,auth)
        if existing.get("uid")!=candidate["uid"] or existing.get("impactedObjectId")!=candidate["impactedObjectId"]:raise ValueError("Issue identity mismatch")
        return {"status":"already-exists","uid":candidate["uid"]}
    except urllib.error.HTTPError as e:
        if e.code!=404:raise
    request(base+"/issues",auth,"POST",candidate)
    verified=request(url,auth)
    if verified.get("uid")!=candidate["uid"] or verified.get("impactedObjectId")!=candidate["impactedObjectId"]:raise ValueError("Issue readback mismatch")
    return {"status":"created-and-verified","uid":candidate["uid"]}

def main():
    parser=argparse.ArgumentParser()
    parser.add_argument("command",choices=["manifest","import","humidity"])
    parser.add_argument("--apply",action="store_true")
    parser.add_argument("--receipt",type=pathlib.Path)
    a=parser.parse_args()
    result=manifest() if a.command=="manifest" else import_dataset(a.apply) if a.command=="import" else native_issue(a.apply)
    if a.receipt:
        a.receipt.parent.mkdir(parents=True,exist_ok=True)
        a.receipt.write_text(json.dumps(result,indent=2))
    print(json.dumps(result,indent=2))
    if result.get("errors"):raise SystemExit(1)
if __name__=="__main__":main()
