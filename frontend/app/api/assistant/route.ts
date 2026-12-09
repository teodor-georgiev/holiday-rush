import {authorizedRemoteModel,remoteAnalysis} from "../../../lib/remote-model.mjs";
import {spawn} from "node:child_process";
import {mkdtemp,rm} from "node:fs/promises";
import {tmpdir} from "node:os";
import {join} from "node:path";
import {createInterface} from "node:readline";
import analytics from "../../../data/analytics.json";
import summary from "../../../data/summary.json";
import optimization from "../../../data/optimization.json";
export const runtime="nodejs";
export const maxDuration=60;
type Event={type:"progress"|"answer"|"error";text:string};
const modules:Record<string,{stats:{label:string;value:string|number}[];chart:{name:string;value:number}[];chartTitle:string;description:string;rows:unknown[][]}>=analytics;
const rules:[RegExp,string][]=[[/product sales|best.sell|top product|popular product|revenue|sales performance/i,"Product Sales"],[/sales order|customer order|order backlog/i,"Sales Orders"],[/outbound|shipment tracking/i,"Outbound Shipments"],[/fulfill/i,"Fulfillment Analysis"],[/purchase order|procurement|purchas/i,"Purchase Orders"],[/purchasing analysis|purchase line|spend/i,"Purchasing Analysis"],[/inbound|incoming deliver/i,"Inbound Shipments"],[/receipt|replenish/i,"Expected Receipts"],[/customer|retailer/i,"Customers"],[/supplier|vendor/i,"Supplier Scorecards"],[/carrier/i,"Carriers"],[/location|network/i,"Locations"],[/demand|forecast/i,"Demand Plan Details"]];
function localModel(req:Request){return process.env.HOLIDAY_MUSE_LOCAL==="1"&&!process.env.VERCEL&&!!process.env.HOLIDAY_MUSE_ENTRY&&["localhost","127.0.0.1","[::1]"].includes(new URL(req.url).hostname);}
let modelBusy=false;
async function muse(facts:string,emit:(e:Event)=>void,signal:AbortSignal){
 if(modelBusy)throw Error("Local model already busy");
 modelBusy=true;let dir:string|undefined;
 try{
 dir=await mkdtemp(join(tmpdir(),"holiday-muse-"));
 const prompt="You are a warehouse analyst. Explain the verified aggregate results below clearly and give practical recommendations. Do not call tools, read files, or run commands. Do not invent facts or imply actions were executed. Use only these results.\n"+facts;
 const child=spawn(process.execPath,[process.env.HOLIDAY_MUSE_ENTRY!,"-p",prompt,"-m","meta/muse-ember","--output-format","json","--max-turns","2","--no-session","--no-skills","--skip-onboarding","--no-auto-update","--permission-mode","plan"],{cwd:dir,shell:false,windowsHide:true,stdio:["ignore","pipe","ignore"]});
 const stop=()=>child.kill();signal.addEventListener("abort",stop,{once:true});const timer=setTimeout(stop,40000);
 let answer="",failed=false;
 const done=new Promise<number|null>((resolve)=>{child.once("error",()=>{failed=true;resolve(null)});child.once("close",resolve)});
 const lines=createInterface({input:child.stdout});
 try{for await(const line of lines){if(signal.aborted)break;try{const x=JSON.parse(line);if(x.type==="event"){const kind=x.event?.type;if(kind==="model_request_start")emit({type:"progress",text:"Muse Ember: generating analysis"});if(kind==="tool_running"){failed=true;stop();break;}}else if(x.type==="result"&&x.subtype==="success"&&typeof x.finalText==="string")answer=x.finalText.slice(0,10000);}catch{}}const code=await done;if(code!==0||failed||!answer)throw Error("Model unavailable");return answer;}finally{clearTimeout(timer);signal.removeEventListener("abort",stop);lines.close();}
 }finally{if(dir)await rm(dir,{recursive:true,force:true}).catch(()=>{});modelBusy=false;}
}
export async function GET(req:Request){const remote=authorizedRemoteModel(req.headers.get("authorization"));return Response.json({mode:localModel(req)?"muse-local":remote?"remote-model":"verified-tools",model:localModel(req)?"meta/muse-ember":remote?process.env.HOLIDAY_MODEL_NAME:null,tools:["query analytics","inventory risk","allocation results","demand plan","dataset summary"],snapshot:summary.snapshot});}
export async function POST(req:Request){
 if(Number(req.headers.get("content-length")||0)>4096)return Response.json({error:"Request too large"},{status:413});
 let input:unknown;try{const raw=await req.text();if(raw.length>4096)return Response.json({error:"Request too large"},{status:413});input=JSON.parse(raw);}catch{return Response.json({error:"Invalid request"},{status:400});}
 const q=(input as {question?:unknown})?.question;if(typeof q!=="string"||!q.trim()||q.length>500)return Response.json({error:"Enter a question of 1–500 characters"},{status:400});
 const encoder=new TextEncoder();const stream=new ReadableStream({async start(controller){
 const emit=(e:Event)=>{if(!req.signal.aborted)try{controller.enqueue(encoder.encode(JSON.stringify(e)+"\n"));}catch{}};
 try{
 emit({type:"progress",text:"Selecting warehouse data tools"});
 const matches=[...new Set(rules.filter(([pattern])=>pattern.test(q)).map(([,name])=>name))].slice(0,5);
 const facts:string[]=[];
 if(/inventor|lot|expir|stock/i.test(q)){emit({type:"progress",text:"Running inventory and expiry analysis"});facts.push("Inventory: "+summary.inventoryUnits.toLocaleString("en-US")+" on-hand units; "+summary.riskUnits.toLocaleString("en-US")+" expired or within 21 days; "+summary.lots+" lots. Highest-risk example lots: "+summary.riskLots.slice(0,5).map(x=>x.product+" ("+x.quantity+" units, "+x.expires+")").join("; ")+". Source: productInventory.csv.");}
 if(/optim|allocat|reservation|solver/i.test(q)){emit({type:"progress",text:"Reading verified allocation solver results"});facts.push("Verified stored solver run "+optimization.runId+": optimized allocation "+optimization.optimized.baskets+" of "+optimization.demand.baskets+" outstanding baskets; gross reservation value $"+(optimization.optimized.grossValueCents/100).toFixed(2)+". Chronological baseline "+optimization.chronological.baskets+" baskets; service-protected "+optimization.serviceProtected.baskets+" baskets. This reads existing results, not a new solver execution or realized revenue.");}
 for(const name of matches){emit({type:"progress",text:"Running "+name+" analytics"});const m=modules[name];facts.push(name+": "+m.stats.map(s=>s.label+": "+s.value).join("; ")+". "+m.chartTitle+": "+m.chart.slice(0,5).map(x=>x.name+" "+x.value.toLocaleString("en-US")).join("; ")+". "+m.description);}
 if(!facts.length&&/overview|summary|dataset|how many records|priorit|risk/i.test(q)){emit({type:"progress",text:"Running dataset overview"});facts.push("Contest snapshot "+summary.snapshot+": "+summary.rows+" records, "+summary.orders+" customer orders, "+summary.lateOpenOrders+" late open orders, "+summary.riskUnits+" expiration-risk units, "+summary.onTimeRate+"% supplier on-time rate.");}
 if(!facts.length){emit({type:"answer",text:"I can run read-only supply chain tools for sales, products, shipments, procurement, inventory, suppliers, carriers, locations, demand plans and verified allocation results. Ask about one of these areas. No new optimization or purchasing action was executed."});return;}
 emit({type:"progress",text:"Validated "+facts.length+" tool result(s) against the contest snapshot"});
 let answer=facts.join("\n\n");
 if(localModel(req)){emit({type:"progress",text:"Starting CommandCode · Muse Ember"});try{const generated=await muse(answer,emit,req.signal);answer=generated+"\n\nVerified source results:\n"+answer;}catch{emit({type:"progress",text:"Muse unavailable; returning verified tool results"});}}
 else if(authorizedRemoteModel(req.headers.get("authorization"))){emit({type:"progress",text:"Starting authorized remote model analysis"});try{const generated=await remoteAnalysis(answer,process.env,fetch,req.signal);answer=generated+"\n\nVerified source results:\n"+answer;}catch{emit({type:"progress",text:"Remote model unavailable; returning verified tool results"});}}
 emit({type:"answer",text:answer});
 }catch{emit({type:"error",text:"Analysis could not complete. Please retry."});}finally{try{controller.close()}catch{}}
 }});
 return new Response(stream,{headers:{"Content-Type":"application/x-ndjson; charset=utf-8","Cache-Control":"no-store","X-Content-Type-Options":"nosniff"}});
}
