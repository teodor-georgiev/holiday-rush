"use client";
import summary from "../data/summary.json";
import {useNativeSupplierKpi,verifiedNativeKpi} from "../lib/use-native-supplier-kpi";
import {useQuery} from "@tanstack/react-query";
import {Card,CardHeader,CardTitle,CardDescription,CardContent} from "./ui/card";
import {Badge} from "./ui/badge";
import {Button} from "./ui/button";
import {Database,RefreshCw,ShieldCheck} from "lucide-react";
type Health={connected:boolean;source:"snapshot"|"native";reason:string;version?:string};
type Agent={mode:string;model:string|null};
async function get<T>(url:string,signal:AbortSignal):Promise<T>{const r=await fetch(url,{signal,cache:"no-store"});if(!r.ok)throw Error("unavailable");return r.json();}
export default function IntegrationStatus(){
 const sco=useQuery({queryKey:["integration","sco"],queryFn:({signal})=>get<Health>("/api/sco/health",signal),refetchInterval:60000});
 const kpi=useNativeSupplierKpi();
 const live=verifiedNativeKpi(kpi.data,kpi.isError,summary.supplierStats.map(x=>x.id));
 const agent=useQuery({queryKey:["integration","assistant"],queryFn:({signal})=>get<Agent>("/api/assistant",signal),refetchInterval:60000});
 return <Card className="mt-4 gap-3 py-4"><CardHeader className="px-4"><CardTitle><h2><ShieldCheck size={18}/> Integration & source status</h2></CardTitle><CardDescription>Verified connection states, independent of dashboard data provenance.</CardDescription></CardHeader><CardContent className="grid gap-3 px-4 sm:grid-cols-2"><div className="grid gap-2 rounded-lg border border-border p-3"><div className="flex items-center justify-between gap-2"><span className="flex items-center gap-2"><Database size={16}/> InterSystems SCO</span><Badge variant="outline">{sco.isPending?"Checking":sco.data?.connected?"Version verified":sco.isError?"Unreachable":"Not connected"}</Badge></div><p className="text-xs text-muted-foreground">{sco.data?.connected?"Backend "+sco.data.version+(live?" responds; native supplier KPI is verified. Other dashboard analytics remain snapshot based.":" responds; native imported-data parity is not established."):"Native database not verified. Dashboard remains on the official CSV snapshot."}</p><small>{sco.data?.reason||"No verified response"}</small><div className="text-xs">{live?<>Native supplier on-time KPI: <strong>{live.rate.toFixed(1)}%</strong> (read from SCO)</>:<>Supplier KPI source: contest snapshot · {kpi.isError?"unavailable":kpi.data?.source==="native"?"freshness or identity check failed":kpi.data?.reason||"checking"}</>}</div></div><div className="grid gap-2 rounded-lg border border-border p-3"><div className="flex items-center justify-between gap-2"><span>Assistant runtime</span><Badge variant="outline">{agent.isPending?"Checking":agent.data?.mode==="muse-local"?"Muse Ember · private":agent.isError?"Unreachable":"Read-only tools"}</Badge></div><p className="text-xs text-muted-foreground">{agent.data?.mode==="muse-local"?"Private local model available; no warehouse mutations.":"Public demo uses deterministic warehouse analysis, not a connected language model."}</p></div><Button variant="outline" size="sm" className="w-fit" onClick={()=>{void sco.refetch();void kpi.refetch();void agent.refetch()}} disabled={sco.isFetching||kpi.isFetching||agent.isFetching}><RefreshCw data-icon="inline-start"/> Refresh connections</Button></CardContent></Card>
}
