"use client";
import {useEffect,useRef} from "react";
import * as echarts from "echarts/core";
import {BarChart,PieChart} from "echarts/charts";
import {GridComponent,TooltipComponent,DataZoomComponent} from "echarts/components";
import {CanvasRenderer} from "echarts/renderers";
echarts.use([BarChart,PieChart,GridComponent,TooltipComponent,DataZoomComponent,CanvasRenderer]);
export default function EnterpriseChart({data,title}:{data:{name:string;value:number}[];title:string}){
 const composition=/status|location types/i.test(title);
 const ref=useRef<HTMLDivElement>(null);
 useEffect(()=>{if(!ref.current)return;const chart=echarts.init(ref.current,undefined,{renderer:"canvas"});const observer=new ResizeObserver(()=>chart.resize());observer.observe(ref.current);chart.setOption(composition?{animation:false,tooltip:{trigger:"item"},color:["#9c8bff","#34d399","#60a5fa","#fbbf24","#fb7185","#94a3b8"],series:[{type:"pie",radius:["48%","72%"],data,label:{color:"#c5cee0",formatter:"{b}: {d}%"}}]}:{animation:false,grid:{left:12,right:25,top:8,bottom:24,containLabel:true},tooltip:{trigger:"axis",axisPointer:{type:"shadow"}},xAxis:{type:"value",axisLabel:{color:"#a1aec4"},splitLine:{lineStyle:{color:"#29344d"}}},yAxis:{type:"category",inverse:true,data:data.map(v=>v.name),axisLabel:{color:"#a1aec4",width:140,overflow:"truncate"}},series:[{type:"bar",data:data.map(v=>v.value),itemStyle:{color:"#8b7cf6",borderRadius:[0,5,5,0]},barMaxWidth:24}],dataZoom:data.length>15?[{type:"slider",yAxisIndex:0,startValue:0,endValue:14,right:2,width:14}]:[]});return()=>{observer.disconnect();chart.dispose()}},[data,composition]);
 return <div ref={ref} role="img" aria-label={title} data-chart-kind={composition?"composition":"ranking"} style={{width:"100%",height:composition?188:Math.max(120,Math.min(330,data.length*24+40))}}/>;
}
