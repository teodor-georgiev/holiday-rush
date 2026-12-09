// Official SCO version probe from SCO Workbench iris/sco-preflight.ts.
// No browser-provided endpoints or credentials; never expose upstream bodies.
export async function checkScoHealth(env=process.env, request=fetch) {
  const base=env.SCO_BASE_URL;
  const username=env.SCO_USERNAME;
  const password=env.SCO_PASSWORD;
  const namespace=env.SCO_NAMESPACE||"SC";
  const fail=(reason)=>({connected:false,source:"snapshot",reason});
  if(!base||!username||!password)return fail("not-configured");
  let endpoint;
  try {
    const u=new URL(base);
    if(u.username||u.password||u.search||u.hash||!["https:","http:"].includes(u.protocol))return fail("invalid-config");
    if(u.protocol==="http:"&&!["127.0.0.1","localhost","[::1]"].includes(u.hostname))return fail("invalid-config");
    endpoint=u.origin+u.pathname.replace(/\/+$/,"")+"/api/"+encodeURIComponent(namespace)+"/scdata/v1/backend-version";
  }catch{return fail("invalid-config")}
  try {
    const r=await request(endpoint,{method:"GET",headers:{Accept:"text/plain",Authorization:"Basic "+Buffer.from(username+":"+password).toString("base64")},redirect:"error",cache:"no-store",signal:AbortSignal.timeout(5000)});
    if(r.status===401||r.status===403)return fail("unauthenticated");
    if(r.status===404)return fail("api-not-found");
    if(!r.ok)return fail("upstream-error");
    const version=(await r.text()).trim();
    if(!/^\d+\.\d+\.\d+$/.test(version))return fail("invalid-version");
    const v=version.split(".").map(Number);
    if(v[0]<1||(v[0]===1&&(v[1]<7||(v[1]===7&&v[2]<3))))return fail("unsupported-version");
    return {connected:true,source:"snapshot",version,reason:"version-verified"};
  }catch{return fail("unreachable")}
}
