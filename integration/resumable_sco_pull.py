"""Resumable downloader for the two pinned official SCO CE images.
Uses ordinary registry Bearer authentication, follows signed HTTPS blob redirects
without forwarding credentials, and verifies all content digests before docker load.
No daemon changes, no mirror, no rate-limit bypass.
"""
import argparse, concurrent.futures, hashlib, json, os, pathlib, re, subprocess, tarfile, io, time
import urllib.request as U, urllib.error as E, urllib.parse as P
BASE="https://containers.intersystems.com"
IMAGES=[
 ("intersystems/supplychainorchestrator-community","2026.1-1.7.3","sha256:6ff41ba17da63807b29f680dda4e1141ec0862ccd3ba14bde7c702115693906a"),
 ("intersystems/webgateway","2026.1","sha256:965fa98c329e7a952660ffb30e806807f68a75d41aa1cf5f4536137363c904a1")]
ROOT=pathlib.Path.home()/"holiday-rush"/"registry-cache"
class NoRedirect(U.HTTPRedirectHandler):
 def redirect_request(self,*a,**k):return None
def opener():return U.build_opener(NoRedirect())
def log(*a):print(time.strftime("%Y-%m-%d %H:%M:%S"),*a,flush=True)
def digest(b):return "sha256:"+hashlib.sha256(b).hexdigest()
def file_digest(p):
 h=hashlib.sha256()
 with p.open("rb") as f:
  for b in iter(lambda:f.read(1024*1024),b""):h.update(b)
 return "sha256:"+h.hexdigest()
def token(repo):
 path=BASE+"/v2/"+repo+"/manifests/"+next(x[2] for x in IMAGES if x[0]==repo)
 try:
  with opener().open(path,timeout=15):raise ValueError("Unexpected unauthenticated manifest response")
 except E.HTTPError as e:
  if e.code!=401:raise
  challenge=e.headers.get("WWW-Authenticate","")
  if not challenge.startswith("Bearer "):raise ValueError("Unexpected auth challenge")
  p=dict(re.findall(r'(\w+)="([^"]*)"',challenge))
 realm=p["realm"];u=P.urlsplit(realm)
 if u.scheme!="https" or u.hostname!="containers.intersystems.com":raise ValueError("Invalid token realm")
 with opener().open(realm+"?"+P.urlencode({k:p[k] for k in ("service","scope") if k in p}),timeout=20) as r:
  return json.load(r)["token"]
def manifest(repo,sha):
 headers={"Authorization":"Bearer "+token(repo),"Accept":"application/vnd.docker.distribution.manifest.v2+json"}
 with opener().open(U.Request(BASE+"/v2/"+repo+"/manifests/"+sha,headers=headers),timeout=30) as r:b=r.read(2*1024*1024)
 if digest(b)!=sha:raise ValueError("Manifest hash mismatch")
 m=json.loads(b)
 if m.get("schemaVersion")!=2 or not m.get("layers") or not m.get("config"):raise ValueError("Invalid manifest")
 return m
def open_blob(repo,sha,offset,size):
 url=BASE+"/v2/"+repo+"/blobs/"+sha
 auth=token(repo)
 for i in range(5):
  u=P.urlsplit(url)
  if u.scheme!="https" or u.username or u.password:raise ValueError("Non-HTTPS redirect")
  headers={"Range":f"bytes={offset}-{size-1}"}
  if u.hostname=="containers.intersystems.com":headers["Authorization"]="Bearer "+auth
  try:return opener().open(U.Request(url,headers=headers),timeout=45)
  except E.HTTPError as e:
   if e.code not in (301,302,303,307,308):raise
   url=P.urljoin(url,e.headers["Location"])
 raise ValueError("Too many redirects")
def fetch_blob(repo,desc):
 sha=desc["digest"];size=desc["size"]
 if not re.fullmatch(r"sha256:[0-9a-f]{64}",sha) or not isinstance(size,int) or size<0:raise ValueError("Invalid blob descriptor")
 final=ROOT/sha.split(":")[1];part=final.with_suffix(".part")
 if final.exists():
  if final.stat().st_size==size and file_digest(final)==sha:return final
  raise ValueError("Cached complete blob failed verification")
 failures=0
 while True:
  offset=part.stat().st_size if part.exists() else 0
  if offset>size:raise ValueError("Partial blob larger than declared")
  if offset==size:
   if file_digest(part)!=sha:
    raise ValueError("Completed blob failed digest; preserve for diagnosis")
   part.replace(final);log("verified",sha[:19],size);return final
  before=offset
  try:
   with open_blob(repo,sha,offset,size) as r:
    if r.status==206:
     cr=r.headers.get("Content-Range","")
     match=re.fullmatch(r"bytes (\d+)-(\d+)/(\d+)",cr)
     if not match or int(match[1])!=offset or int(match[3])!=size or int(match[2])>=size:raise ValueError("Invalid Content-Range")
    elif r.status!=200 or offset:raise ValueError("Server did not honor resume")
    with part.open("ab") as f:
     last=offset
     while offset<size:
      b=r.read(min(256*1024,size-offset))
      if not b:break
      f.write(b);offset+=len(b)
      if offset-last>=8*1024*1024:
       f.flush();log("progress",sha[:19],offset,size,round(offset*100/size,2));last=offset
     f.flush();os.fsync(f.fileno())
   if offset==before:raise IOError("No progress")
   failures=0
  except (E.HTTPError,E.URLError,TimeoutError,OSError) as e:
   # Never print exception URLs, because signed redirects carry temporary credentials.
   failures=0 if part.exists() and part.stat().st_size>before else failures+1
   log("retry",sha[:19],type(e).__name__,getattr(e,"code",""),"no-progress attempts",failures)
   if failures>=8:raise RuntimeError("Blob retry limit reached") from None
   time.sleep(min(60,2**min(failures+1,5)))
def load_image(repo,tag,m,paths):
 full=BASE.split("//")[1]+"/"+repo+":"+tag
 cfg=m["config"]["digest"].split(":")[1]+".json"
 layers=[x["digest"].split(":")[1]+".tar.gz" for x in m["layers"]]
 entry=[{"Config":cfg,"RepoTags":[full],"Layers":layers}]
 cmd=subprocess.Popen(["docker","load"],stdin=subprocess.PIPE)
 try:
  with tarfile.open(fileobj=cmd.stdin,mode="w|") as t:
   t.add(paths[m["config"]["digest"]],arcname=cfg,recursive=False)
   added=set()
   for x,n in zip(m["layers"],layers):
    if n not in added:t.add(paths[x["digest"]],arcname=n,recursive=False);added.add(n)
   b=json.dumps(entry).encode();i=tarfile.TarInfo("manifest.json");i.size=len(b);t.addfile(i,io.BytesIO(b))
  cmd.stdin.close()
  if cmd.wait()!=0:raise RuntimeError("docker load failed")
 except BaseException:
  cmd.stdin.close();cmd.wait();raise
 actual=subprocess.check_output(["docker","image","inspect",full,"--format","{{.Id}}"],text=True).strip()
 if actual!=m["config"]["digest"]:raise ValueError("Loaded image ID mismatch")
 log("image verified",full,actual)
def main():
 ap=argparse.ArgumentParser();ap.add_argument("--probe",action="store_true");args=ap.parse_args()
 ROOT.mkdir(parents=True,exist_ok=True)
 os.chmod(ROOT,0o700)
 for repo,tag,sha in IMAGES:
  m=manifest(repo,sha)
  config=m["config"];descs=[config]+m["layers"]
  log("manifest verified",repo,sha,"compressed bytes",sum(x["size"] for x in descs))
  if args.probe:
   p=fetch_blob(repo,min(descs,key=lambda x:x["size"]));log("official blob probe passed",p.name,p.stat().st_size);continue
  name=BASE.split("//")[1]+"/"+repo+":"+tag
  existing=subprocess.run(["docker","image","inspect",name,"--format","{{.Id}}"],capture_output=True,text=True)
  if existing.returncode==0 and existing.stdout.strip()==config["digest"]:log("already loaded",name);continue
  unique={x["digest"]:x for x in descs}
  # At most two independent layer streams, no concurrent ranges on a layer.
  with concurrent.futures.ThreadPoolExecutor(max_workers=2) as pool:
   futures={pool.submit(fetch_blob,repo,d):k for k,d in unique.items()}
   paths={futures[f]:f.result() for f in concurrent.futures.as_completed(futures)}
  load_image(repo,tag,m,paths)
 log("SCO_DOWNLOAD_COMPLETE" if not args.probe else "SCO_PROBE_COMPLETE")
if __name__=="__main__":
 try:main()
 except Exception as e:
  log("FAILED",type(e).__name__,str(e) if isinstance(e,(ValueError,RuntimeError)) else "see HTTP status/retry log");raise SystemExit(1)
