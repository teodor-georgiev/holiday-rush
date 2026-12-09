"use client";
import {useQuery} from "@tanstack/react-query";
export type NativeSupplierKpi={source:"snapshot"|"native";reason:string;rate?:number;suppliers?:{id:string;rate:number}[];observedAt?:string};
export function useNativeSupplierKpi(){
 return useQuery<NativeSupplierKpi>({queryKey:["integration","native-kpi"],queryFn:async({signal})=>{const r=await fetch("/api/sco/kpi",{signal,cache:"no-store"});if(!r.ok)throw Error("Native KPI unavailable");return r.json()},refetchInterval:60000,staleTime:30000});
}
export function verifiedNativeKpi(kpi:NativeSupplierKpi|undefined,failed:boolean,expectedIds:string[]){
 if(failed||kpi?.source!=="native"||!Number.isFinite(kpi.rate)||kpi.rate!<0||kpi.rate!>100||!kpi.observedAt||!Array.isArray(kpi.suppliers))return null;
 const age=Date.now()-Date.parse(kpi.observedAt);if(!Number.isFinite(age)||age< -30000||age>120000)return null;
 const rates=new Map(kpi.suppliers.map(x=>[x.id,x.rate]));
 if(rates.size!==kpi.suppliers.length||rates.size!==expectedIds.length||!expectedIds.every(id=>Number.isFinite(rates.get(id))&&rates.get(id)!>=0&&rates.get(id)!<=100))return null;
 return {rate:kpi.rate!,rates,observedAt:kpi.observedAt};
}
