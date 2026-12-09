import { ChangeDetectionStrategy, Component, computed, DestroyRef, inject, signal, OnInit } from '@angular/core';
import { CurrencyPipe, DecimalPipe } from '@angular/common';
import { FormsModule } from '@angular/forms';
import { takeUntilDestroyed } from '@angular/core/rxjs-interop';
import { forkJoin, timeout } from 'rxjs';
import { KpiApiService } from '../services/kpi.service';
import { operations, recovery, plan } from './snapshot-data';

type Policy = keyof typeof plan.policies;
type Product = keyof typeof plan.weeklyForecast[number]['values'];
type NativeState = 'checking'|'unavailable'|'mismatch'|'matched';
export const KPI_NAME = 'HolidayRushSupplierOnTimeV1';
export interface NativeKpiResponse { kpiName:string; expandDimension?:string; values:{label:string;value:number;details?:{rawValue:number;baseValue:number}}[] }
export function nativeParity(total:NativeKpiResponse, bySupplier:NativeKpiResponse):boolean {
 const matches=(v:NativeKpiResponse['values'][number]|undefined,delivered:number,late:number)=>!!v&&Number.isInteger(v.details?.rawValue)&&Number.isInteger(v.details?.baseValue)&&v.details?.rawValue===delivered-late&&v.details?.baseValue===delivered;
 if(total?.kpiName!==KPI_NAME||bySupplier?.kpiName!==KPI_NAME||bySupplier.expandDimension!=='supplier'||!Array.isArray(total.values)||!Array.isArray(bySupplier.values)||total.values.length!==1||!matches(total.values[0],operations.supplier.delivered,operations.supplier.late))return false;
 if(bySupplier.values.length!==operations.supplier.ranking.length||new Set(bySupplier.values.map(x=>x.label)).size!==bySupplier.values.length)return false;
 return operations.supplier.ranking.every(s=>matches(bySupplier.values.find(x=>x.label===s.id),s.delivered,s.late));
}
@Component({
 selector:'app-holiday-rush',
 standalone:true,
 imports:[FormsModule,DecimalPipe,CurrencyPipe],
 changeDetection:ChangeDetectionStrategy.OnPush,
 templateUrl:'./holiday-rush.html',
 styleUrl:'./holiday-rush.css',
})
export class HolidayRushComponent implements OnInit {
 private readonly service=inject(KpiApiService);
 private readonly destroy=inject(DestroyRef);
 readonly ops=operations;
 readonly recovery=recovery;
 readonly plan=plan;
 readonly nativeState=signal<NativeState>('checking');
 readonly nativeValue=signal<number|null>(null);
 readonly queue=signal<'orders'|'receipts'>('orders');
 readonly view=signal<'overview'|'recovery'|'planning'>('overview');
 readonly delay=signal(7);
 readonly hold=signal(true);
 readonly budget=signal(100000);
 readonly policy=signal<Policy>('conformal');
 readonly period=signal<'daily'|'weekly'>('weekly');
 readonly days=signal(51);
 readonly product=signal<Product>('all');
 readonly policies=[{id:'noBuy',label:'No replenishment'},{id:'mean',label:'Rolling mean'},{id:'conformal',label:'Conformal buffer'}] as const;
 readonly scenario=computed(()=>recovery.scenarios.find(s=>s.delay===this.delay()&&s.hold===this.hold()&&s.budgetCents===this.budget())!);
 readonly baseline=computed(()=>recovery.scenarios.find(s=>s.delay===this.delay()&&s.hold===this.hold()&&s.budgetCents===0)!);
 readonly horizon=computed(()=>plan.cumulativeForecast.find(f=>f.days===this.days())!);
 readonly demand=computed(()=>this.horizon().values[this.product()]);
 readonly demandRows=computed(()=>(this.period()==='daily'?plan.dailyForecast:plan.weeklyForecast).filter(r=>r.end<=this.horizon().end).map(r=>({...r,...r.values[this.product()]})));
 readonly operationRows=computed(()=>plan.policies[this.policy()][this.period()].filter(r=>r.end<=this.horizon().end));
 readonly cost=computed(()=>this.operationRows().reduce((s,r)=>s+r.proxyCost,0));
 readonly purchaseCost=computed(()=>this.operationRows().reduce((s,r)=>s+r.purchaseCost,0));
 readonly serviceRate=computed(()=>{const rows=this.operationRows();const d=rows.reduce((s,r)=>s+r.meanDemand,0);return d?100*rows.reduce((s,r)=>s+r.meanOnTime,0)/d:0});
 readonly endingBacklog=computed(()=>this.operationRows().at(-1)?.meanBacklog??0);
 readonly maxDemand=computed(()=>Math.max(1,...this.demandRows().map(r=>r.p90)));
 readonly snapshotRate=(operations.supplier.delivered-operations.supplier.late)*100/operations.supplier.delivered;
 ngOnInit(){this.refreshNative();}
 refreshNative(){
  this.nativeState.set('checking');this.nativeValue.set(null);
  forkJoin([this.service.getKpiData(KPI_NAME),this.service.getKpiData(KPI_NAME,'supplier')]).pipe(timeout(12000),takeUntilDestroyed(this.destroy)).subscribe({
   next:([total,breakdown])=>{if(nativeParity(total,breakdown)){this.nativeValue.set(100*total.values[0].details.rawValue/total.values[0].details.baseValue);this.nativeState.set('matched')}else this.nativeState.set('mismatch')},
   error:()=>this.nativeState.set('unavailable')
  });
 }
}
