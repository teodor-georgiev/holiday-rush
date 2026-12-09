import {checkScoHealth} from "./sco-health.mjs";
const fail=reason=>({source:"snapshot",reason});
export async function readNativeSupplierKpi(env=process.env,request=fetch){
 if(env.SCO_NATIVE_VERIFIED!=="1")return fail("import-parity-not-verified");
 const health=await checkScoHealth(env,request);if(!health.connected)return fail(health.reason);
 const u=new URL(env.SCO_BASE_URL),namespace=encodeURIComponent(env.SCO_NAMESPACE||"SC");
 const path=u.origin+u.pathname.replace(/\/+$/,"")+"/api/"+namespace+"/scbi/v1/kpi/values/HolidayRushSupplierOnTimeV1";
 try{
  const get=async(url)=>{const r=await request(url,{headers:{Accept:"application/json",Authorization:"Basic "+Buffer.from(env.SCO_USERNAME+":"+env.SCO_PASSWORD).toString("base64")},redirect:"error",cache:"no-store",signal:AbortSignal.timeout(5000)});if(!r.ok)throw Error("upstream");return r.json();};
  const [scalar,detail]=await Promise.all([get(path),get(path+"?expandDimension=supplier")]);
  const valid=v=>typeof v==="number"&&Number.isFinite(v)&&v>=0&&v<=100;
  const rows=detail?.values,rate=scalar?.values?.[0]?.value;
  if(scalar?.values?.length!==1||!valid(rate)||!Array.isArray(rows)||!rows.length||rows.length>100||rows.some(r=>typeof r.label!=="string"||!/^SUP-[0-9]{4}$/.test(r.label)||!valid(r.value))||new Set(rows.map(r=>r.label)).size!==rows.length)return fail("invalid-kpi-response");
  return {source:"native",reason:"native-kpi-verified",rate,suppliers:rows.map(r=>({id:r.label,rate:r.value})),observedAt:new Date().toISOString()};
 }catch{return fail("kpi-unavailable");}
}
