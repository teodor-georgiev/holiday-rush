import {KpiRestClient} from '/app/backend/dist/iris/kpi-rest-client.js';
import {ScbiKpiValueClient} from '/app/backend/dist/iris/kpi-value-client.js';
import assert from 'node:assert/strict';
const env=process.env;
const config={host:env.SCO_HOST,port:Number(env.SCO_WEB_PORT),namespace:env.SCO_NAMESPACE,user:env.SCO_USER,password:env.SCO_PASSWORD,timeoutMs:15000,retries:1};
assert(['127.0.0.1','localhost'].includes(config.host)&&config.namespace==='SC'&&config.port===52773);
const defs=new KpiRestClient(config), values=new ScbiKpiValueClient(config);
let s='';for await(const c of process.stdin)s+=c;const cases=JSON.parse(s);
for(const c of cases){
 const d=c.definition;
 assert(['HolidayRushStockRiskV1','HolidayRushStaleInboundV1'].includes(d.name));
 let saved=await defs.get(d.name);
 if(!saved){await defs.create(d);saved=await defs.get(d.name);}
 assert(saved?.name===d.name&&saved.deepseeKpiSpec?.cube===d.deepseeKpiSpec.cube);
 const v=await values.values(d.name);assert(v.status===200);const row=v.body.values?.[0];
 console.log(JSON.stringify({name:d.name,response:v.body,expected:c.expected}));
 assert(row?.details?.rawValue===c.expected[0]&&row?.details?.baseValue===c.expected[1],'Raw counts differ from source');
 const expanded=await values.values(d.name,c.dimension);assert(expanded.status===200);
 const actual=expanded.body.values;assert(actual.length===Object.keys(c.groups).length);
 assert(actual.every(x=>c.groups[x.label]&&x.details.rawValue===c.groups[x.label][0]&&x.details.baseValue===c.groups[x.label][1]),'Dimension counts differ');
 console.log(JSON.stringify({name:d.name,verified:true,groups:actual.length,percent:100*c.expected[0]/c.expected[1],breakdown:actual}));
}
