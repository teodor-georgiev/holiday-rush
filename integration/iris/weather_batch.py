"""Acquire the public forecast and stage a validated CSV batch for the native SCO adapter.
No credential handling, database writes, or issue creation. Explicit --output path.
"""
import argparse,csv,hashlib,json,math,os,pathlib,tempfile
from datetime import datetime,timezone,timedelta
from urllib.request import urlopen
URL="https://holiday-rush-iota.vercel.app/api/weather"
FIELDS=["uid","warehouseId","issuedAt","forecastAt","relativeHumidity","highFlag","dataSource"]
def aware(value):
    dt=datetime.fromisoformat(value.replace("Z","+00:00"))
    if dt.tzinfo is None:raise ValueError("Timezone required")
    return dt.astimezone(timezone.utc)
def prepare(forecast,now):
    if forecast.get("source")!="US National Weather Service" or forecast.get("location")!="Harrisburg, PA":raise ValueError("Unexpected source/location")
    issued=aware(forecast["issued"]);now=now.astimezone(timezone.utc)
    if not timedelta(minutes=-10)<=now-issued<=timedelta(hours=12):raise ValueError("Forecast not fresh")
    rows={}
    for h in forecast["hours"]:
        t=aware(h["time"]);rh=h["humidity"]
        if type(rh) is not int or not 0<=rh<=100:raise ValueError("Invalid RH")
        if not now-timedelta(hours=1)<=t<=now+timedelta(hours=24):continue
        uid="HR-WX-"+hashlib.sha256((issued.isoformat()+"|"+t.isoformat()).encode()).hexdigest()[:32]
        row=[uid,"LOC-WARE-001",issued.isoformat(),t.isoformat(),rh,int(rh>=80),"US National Weather Service"]
        if uid in rows and rows[uid]!=row:raise ValueError("Conflicting duplicate forecast")
        rows[uid]=row
    if not rows:raise ValueError("No current hourly records")
    result=sorted(rows.values(),key=lambda x:x[3])
    return result,{"source":forecast["source"],"location":forecast["location"],"issuedAt":issued.isoformat(),"observedAt":now.isoformat(),"rows":len(result),"highHours":sum(r[5] for r in result),"peakHumidity":max(r[4] for r in result),"uidList":[r[0] for r in result]}
def write_batch(path,rows):
    path=pathlib.Path(path);path.parent.mkdir(parents=True,exist_ok=True)
    fd,tmp=tempfile.mkstemp(prefix=".forecast-",suffix=".tmp",dir=path.parent)
    try:
        with os.fdopen(fd,"w",newline="",encoding="utf-8") as f:
            w=csv.writer(f,lineterminator="\n");w.writerow(FIELDS);w.writerows(rows);f.flush();os.fsync(f.fileno())
        os.replace(tmp,path)
    finally:
        if os.path.exists(tmp):os.unlink(tmp)
def main():
    p=argparse.ArgumentParser();p.add_argument("--output",type=pathlib.Path,required=True);a=p.parse_args()
    with urlopen(URL,timeout=20) as r:
        if r.geturl()!=URL:raise ValueError("Unexpected forecast redirect")
        forecast=json.load(r)
    rows,receipt=prepare(forecast,datetime.now(timezone.utc));write_batch(a.output,rows);print(json.dumps(receipt))
if __name__=="__main__":main()
