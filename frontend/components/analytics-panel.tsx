"use client";
import EnterpriseGrid from "./enterprise-grid";
import EnterpriseChart from "./enterprise-chart";
import {Card,CardHeader,CardTitle,CardDescription,CardContent} from "./ui/card";
import analytics from "../data/analytics.json";
type Module={title:string;description:string;columns:string[];rows:(string|number)[][];stats:{label:string;value:string|number}[];chart:{name:string;value:number}[];chartTitle:string};
const modules:Record<string,Module>=analytics;
export const analyticsPages=Object.keys(modules);
export default function AnalyticsPanel({page}:{page:string}){
 const m=modules[page];
 return <div className="analytics-compact"><div className="analytics-metrics">{m.stats.map(s=><Card className="gap-1 py-3" key={s.label}><CardHeader className="gap-2 px-4"><CardDescription>{s.label}</CardDescription><CardTitle className="text-xl tabular-nums break-words">{typeof s.value==="number"?s.value.toLocaleString("en-US"):s.value}</CardTitle></CardHeader></Card>)}</div>
 <Card className="analytics-chart-card gap-2 py-3"><CardHeader className="px-4"><CardTitle><h2>{m.chartTitle}</h2></CardTitle><CardDescription>{m.description}</CardDescription></CardHeader><CardContent className="px-4"><EnterpriseChart data={m.chart} title={m.chartTitle}/></CardContent></Card>
 <Card className="analytics-record-card gap-2 py-3"><CardHeader className="px-4"><CardTitle><h2>{m.title} records</h2></CardTitle><CardDescription>{m.rows.length.toLocaleString()} source records · searchable and paginated</CardDescription></CardHeader><CardContent className="px-4"><EnterpriseGrid title={m.title} columns={m.columns} rows={m.rows}/></CardContent></Card></div>
}
