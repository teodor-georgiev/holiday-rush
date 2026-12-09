import { TestBed } from '@angular/core/testing';
import { of, throwError } from 'rxjs';
import { HolidayRushComponent, nativeParity, KPI_NAME, type NativeKpiResponse } from './holiday-rush';
import { KpiApiService } from '../services/kpi.service';
import { operations } from './snapshot-data';
const total:NativeKpiResponse={kpiName:KPI_NAME,values:[{label:'kpi',value:60,details:{rawValue:994,baseValue:1667}}]};
const by:NativeKpiResponse={kpiName:KPI_NAME,expandDimension:'supplier',values:operations.supplier.ranking.map(x=>({label:x.id,value:Math.ceil(x.onTimePct),details:{rawValue:x.delivered-x.late,baseValue:x.delivered}}))};
describe('Holiday Rush Workbench port',()=>{
 it('requires exact aggregate and supplier numerator/denominator parity',()=>{expect(nativeParity(total,by)).toBe(true);expect(nativeParity(total,{...by,values:[{...by.values[0],label:'wrong'},...by.values.slice(1)]})).toBe(false);expect(nativeParity({...total,values:[{label:'kpi',value:60}]},by)).toBe(false);expect(nativeParity({...total,kpiName:'wrong'},by)).toBe(false);expect(nativeParity(total,{...by,values:[{...by.values[0],details:{rawValue:1,baseValue:1}},...by.values.slice(1)]})).toBe(false)});
 it('renders operations, controls recovery and recomputes daily/weekly planning',async()=>{
  await TestBed.configureTestingModule({imports:[HolidayRushComponent],providers:[{provide:KpiApiService,useValue:{getKpiData:(k:string,dim?:string)=>{expect(k).toBe(KPI_NAME);return of(dim?by:total)}}}]}).compileComponents();
  const f=TestBed.createComponent(HolidayRushComponent);f.detectChanges();const c=f.componentInstance;expect(c.nativeState()).toBe('matched');expect(c.nativeValue()).toBeCloseTo(59.628074385,8);expect(f.nativeElement.textContent).toContain('Overdue customer orders');expect(f.nativeElement.textContent).toContain('94');
  c.view.set('recovery');f.detectChanges();expect(c.scenario().baskets).toBe(288);expect(c.scenario().purchaseCents).toBe(60300);c.budget.set(0);f.detectChanges();expect(c.scenario().baskets).toBe(181);
  c.view.set('planning');f.detectChanges();expect(c.demandRows().length).toBe(8);c.days.set(7);c.period.set('daily');f.detectChanges();expect(c.demandRows().length).toBe(7);expect(c.operationRows().length).toBe(8);
 });
 it('fails closed without native backend',async()=>{await TestBed.configureTestingModule({imports:[HolidayRushComponent],providers:[{provide:KpiApiService,useValue:{getKpiData:()=>throwError(()=>new Error('not available'))}}]}).compileComponents();const f=TestBed.createComponent(HolidayRushComponent);f.detectChanges();expect(f.componentInstance.nativeState()).toBe('unavailable');expect(f.nativeElement.textContent).toContain('displaying snapshot KPI only')});
});
