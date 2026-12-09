"use client";
import {useState} from "react";
import result from "../data/inbound-scenarios.json";
const money=(n:number)=>new Intl.NumberFormat("en-US",{style:"currency",currency:"USD"}).format(n/100);
const label=(d:number|null)=>d===null?"No incoming stock":d===0?"ETA scenario":"ETA + "+d+" days";
export default function InboundScenarioPanel(){
 const [policy,setPolicy]=useState<"chronological"|"value">("chronological");
 const [life,setLife]=useState(60);
 const rows=result.scenarios.filter(s=>s.policy===policy&&(s.assumedShelfLifeDays===life||s.delayDays===null));
 return <section className="card risk-card" style={{marginTop:16}}><h2>Incoming shipment risk scenarios</h2><p>{result.shipments} in-transit shipments / {result.receiptUnits.toLocaleString()} component units. Simulated through Jan 31; not confirmed receipts.</p><div style={{display:"flex",gap:12,flexWrap:"wrap",margin:"12px 0"}}><label>Allocation priority <select value={policy} onChange={e=>setPolicy(e.target.value as "chronological"|"value")}><option value="chronological">Chronological</option><option value="value">Overdue then value</option></select></label><label>Assumed shelf life <select value={life} onChange={e=>setLife(Number(e.target.value))}><option value={60}>60 days</option><option value={30}>30 days</option></select></label></div><div className="table-scroll"><table><thead><tr><th>Receipt scenario</th><th>Reserved by horizon</th><th>By requested ship date</th><th>Unreserved</th><th>Gross value</th></tr></thead><tbody>{rows.map(s=><tr key={String(s.delayDays)}><td>{label(s.delayDays)}</td><td>{s.served} / {result.demandBaskets}</td><td>{((s.onTimeRate??0)*100).toFixed(1)}%</td><td>{s.remaining}</td><td>{money(s.grossValueCents)}</td></tr>)}</tbody></table></div><p>Receipt expiration is assumed relative to arrival, not a known manufacturing date. Later arrivals can therefore look fresher; this is not evidence that delay improves operations. On-time excludes already-overdue demand; values are reservations, not realized revenue. No unshipped purchases or additional forecast orders included.</p></section>
}
