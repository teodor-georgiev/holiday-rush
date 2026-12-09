import {timingSafeEqual} from "node:crypto";
// Production adapter is off by default. A verified service bearer is required;
// the demo's browser role/sessionStorage never authorizes model use.
export function remoteModelEnabled(env=process.env){
 if(env.HOLIDAY_REMOTE_MODEL_ENABLED!=="1"||!env.HOLIDAY_MODEL_URL||!env.HOLIDAY_MODEL_KEY||!env.HOLIDAY_MODEL_NAME||!env.HOLIDAY_MODEL_ACCESS_TOKEN||env.HOLIDAY_MODEL_ACCESS_TOKEN.length<32)return false;
 try{const u=new URL(env.HOLIDAY_MODEL_URL);return u.protocol==="https:"&&!u.username&&!u.password&&!u.search&&!u.hash;}catch{return false;}
}
export function authorizedRemoteModel(authorization,env=process.env){
 if(!remoteModelEnabled(env)||typeof authorization!=="string"||!authorization.startsWith("Bearer "))return false;
 const a=Buffer.from(authorization.slice(7)),b=Buffer.from(env.HOLIDAY_MODEL_ACCESS_TOKEN);
 return a.length===b.length&&timingSafeEqual(a,b);
}
export async function remoteAnalysis(facts,env=process.env,request=fetch,signal){
 if(!remoteModelEnabled(env)||typeof facts!=="string"||!facts.length||facts.length>16000)throw Error("Model unavailable");
 const timeout=AbortSignal.timeout(25000);
 const r=await request(env.HOLIDAY_MODEL_URL,{method:"POST",headers:{Authorization:"Bearer "+env.HOLIDAY_MODEL_KEY,"Content-Type":"application/json",Accept:"application/json"},redirect:"error",cache:"no-store",signal:signal?AbortSignal.any([signal,timeout]):timeout,body:JSON.stringify({model:env.HOLIDAY_MODEL_NAME,messages:[{role:"system",content:"Analyze verified warehouse facts. Do not invent data or claim to execute operational actions. No tools are available. Explain limitations and recommend safe read-only next steps."},{role:"user",content:facts}],max_tokens:700,temperature:0.2})});
 if(!r.ok)throw Error("Model unavailable");const data=await r.json();const answer=data?.choices?.[0]?.message?.content;
 if(typeof answer!=="string"||!answer.trim()||answer.length>10000)throw Error("Invalid model result");return answer;
}
