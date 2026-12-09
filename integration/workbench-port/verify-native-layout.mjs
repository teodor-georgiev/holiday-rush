import assert from 'node:assert/strict';
let input='';for await(const chunk of process.stdin)input+=chunk;
const config=JSON.parse(input);assert.equal(config.tiles.length,12);
const base='http://127.0.0.1:3037';
const bootstrap=await fetch(base+'/config.json');assert(bootstrap.ok);const {apiToken}=await bootstrap.json();assert(apiToken);
const headers={Authorization:'Bearer '+apiToken,'Content-Type':'application/json'};
async function req(path,method='GET',body){const r=await fetch(base+path,{method,headers,body:body===undefined?undefined:JSON.stringify(body),signal:AbortSignal.timeout(20000)});assert(r.ok,path+' HTTP '+r.status);return r.json();}
const before=await req('/api/dashboard/layout');
assert(before.config?.tiles?.length===0 || JSON.stringify(before.config)===JSON.stringify(config),'Refusing to overwrite an existing different layout');
const charts=[];
const expected={'HolidayRushSupplierOnTimeV1':59.628074385,'HolidayRushStockRiskV1':56.7342384532,'HolidayRushStaleInboundV1':43.6363636364,'HolidayRushHumidityRiskV1':56.5217391304};
for(const tile of config.tiles.filter(t=>t.kind==='chart')){
 const d=await req('/api/dashboard/chart-data','POST',tile.selection);
 assert(Array.isArray(d.series)&&d.series.length>0&&d.series.every(s=>Array.isArray(s.data)&&s.data.length>0),tile.id+' missing chart data');
 const v=d.series[0].data;
 if(tile.selection.expandDimension){assert.equal(d.categories.length,tile.selection.expandDimension==='product'?16:6);assert(v.every(Number.isFinite));}
 else{assert.equal(v.length,1);assert(Number.isFinite(v[0])&&Math.abs(v[0]-expected[tile.selection.kpi])<=1,tile.id+' KPI differs');}
 charts.push({id:tile.id,values:v,categoryCount:d.categories.length,unit:d.meta?.unit});
}
const tables=config.tiles.filter(t=>t.kind==='table').map(t=>t.selection.table);
const counts=await req('/api/data-browser/counts','POST',{classNames:tables});
console.log(JSON.stringify({counts,charts}));
const expectedCounts={'SC.Data.SupplyShipment':1777,'SC.Data.ProductInventory':120,'SC.Data.SalesOrder':3620,'SC.Data.PurchaseOrder':1510,'SC.Data.HolidayRushWeatherReading':23};
for(const t of tables){const c=counts.counts[t];assert(c?.ok!==false&&c?.total===expectedCounts[t],t+' count differs: '+JSON.stringify(c));}
await req('/api/dashboard/layout','PUT',{config});
const after=await req('/api/dashboard/layout');assert.equal(after.config.tiles.length,12);
assert.deepEqual(after.config.tiles.map(t=>t.id),config.tiles.map(t=>t.id));
console.log(JSON.stringify({status:'verified',layoutTiles:12,chartQueries:charts.length,tableCounts:tables.length,canaryOnly:true}));