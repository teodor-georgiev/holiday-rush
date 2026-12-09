"use client";
import {useState} from "react";
import data from "../data/multiperiod.json";
const money=(n:number)=>new Intl.NumberFormat("en-US",{style:"currency",currency:"USD",maximumFractionDigits:0}).format(n);
const pct=(n:number)=>(n*100).toFixed(1)+"%";
const fmt=(n:number)=>Math.round(n).toLocaleString("en-US");
export default function MultiperiodPanel({forecastOnly=false}:{forecastOnly?:boolean}){
 const [days,setDays]=useState(7);
 const f=data.forecast.find(x=>x.days===days)!;
 const rows=Object.entries(data.evaluation);
 const selected=rows.find(([k])=>k===data.selected)![1];
 const mean=data.evaluation.mean;
 return <section className="card risk-card" style={{marginTop:16}}>
 <h2>{forecastOnly?"Multi-horizon forecast and conformal intervals":"Rolling replenishment benchmark"}</h2>
 <p>Official December 11 snapshot · cumulative new bookings through January 31. Conformal intervals target nominal 80% coverage, not guaranteed coverage.</p>
 <label>Forecast horizon <select value={days} onChange={e=>setDays(Number(e.target.value))}>{data.forecast.map(x=><option key={x.days} value={x.days}>{x.days} day{x.days===1?"":"s"}</option>)}</select></label>
 <p>{f.calibration.q===null?"Insufficient mature calibration origins; raw bootstrap intervals only.":f.calibration.scoreCount+" matured rolling calibration origins; temporal dependence and short history limit reliability."}</p>
 <div className="table-scroll"><table><thead><tr><th>Product</th><th>P50</th><th>Raw P10–P90</th><th>Conformal lower–upper</th></tr></thead><tbody>{f.products.map(x=><tr key={x.id}><td>{x.name}</td><td>{fmt(x.p50)}</td><td>{fmt(x.p10)}–{fmt(x.p90)}</td><td>{x.lower===null||x.upper===null?"Unavailable":fmt(x.lower)+"–"+fmt(x.upper)}</td></tr>)}</tbody></table></div>
 {f.diagnostic&&<p>Historical diagnostic: raw coverage {pct(f.diagnostic.raw!.coverage)}; adjusted {f.diagnostic.adjusted?pct(f.diagnostic.adjusted.coverage):"unavailable"}. Only eight products at one retrospective origin, not independent validation.</p>}
 {!forecastOnly&&<><h2>Policy evaluation · {data.scenarioCounts[1]} separate simulated paths</h2><p>Selected on training paths: {data.selected}. Weekly review, 7-day purchase lead time, expiration-aware component FEFO and backlog carryover.</p><div className="action"><span>Selected expected proxy cost</span><strong>{money(selected.proxyCost)}</strong></div><div className="action"><span>Cost change vs rolling mean</span><strong>{pct(selected.proxyCost/mean.proxyCost-1)}</strong></div><div className="table-scroll"><table><thead><tr><th>Policy</th><th>Proxy cost</th><th>Purchase spend</th><th>Component on-time</th><th>Terminal backlog</th></tr></thead><tbody>{rows.map(([k,v])=><tr key={k}><td>{k}</td><td>{money(v.proxyCost)}</td><td>{money(v.purchaseSpend)}</td><td>{pct(v.onTimeRate)}</td><td>{fmt(v.terminalBacklog)}</td></tr>)}</tbody></table></div>
 <h2>Demand sensitivity</h2><div className="table-scroll"><table><thead><tr><th>Demand multiplier</th><th>Policy</th><th>Proxy cost</th><th>On-time components</th></tr></thead><tbody>{Object.entries(data.stress).flatMap(([factor,policies])=>Object.entries(policies).map(([k,v])=><tr key={factor+k}><td>{factor}x</td><td>{k}</td><td>{money(v.proxyCost)}</td><td>{pct(v.onTimeRate)}</td></tr>))}</tbody></table></div><p>{data.scope}</p></>}
 </section>
}
