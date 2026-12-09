"use client";
import {Button} from "./ui/button";
import {Input} from "./ui/input";
import {useMemo,useState,useRef,useCallback} from "react";
import {AgGridReact} from "ag-grid-react";
import {AllCommunityModule,ModuleRegistry,themeQuartz,type ColDef,type GridApi} from "ag-grid-community";
ModuleRegistry.registerModules([AllCommunityModule]);
const theme=themeQuartz.withParams({backgroundColor:"#131c31",foregroundColor:"#e4e9f4",headerBackgroundColor:"#18243c",borderColor:"#293650",accentColor:"#8b7cf6",fontSize:12});
type Row=Record<string,string|number>;
export default function EnterpriseGrid({title,columns,rows}:{title:string;columns:string[];rows:(string|number)[][]}){
 const [query,setQuery]=useState("");const [page,setPage]=useState(0);const [count,setCount]=useState(rows.length);const api=useRef<GridApi<Row>|null>(null);
 const rowData=useMemo(()=>rows.map(r=>Object.fromEntries(r.map((v,i)=>["c"+i,v]))),[rows]);
 const colDefs=useMemo<ColDef<Row>[]>(()=>columns.map((c,i)=>({headerName:c,field:"c"+i,sortable:true,filter:true,resizable:true,minWidth:135,flex:1,comparator:(a,b)=>{if(typeof a==="number"&&typeof b==="number")return a-b;const as=String(a??""),bs=String(b??"");if(/^\$?[\d,.]+$/.test(as)&&/^\$?[\d,.]+$/.test(bs))return Number(as.replace(/[$,]/g,""))-Number(bs.replace(/[$,]/g,""));return as.localeCompare(bs,undefined,{numeric:true})}})),[columns]);
 const sync=useCallback(()=>{const a=api.current;if(a){setPage(a.paginationGetCurrentPage());setCount(a.getDisplayedRowCount())}},[]);
 return <><div className="enterprise-toolbar"><div className="w-full max-w-sm"><Input aria-label="Filter records" placeholder="Search any column…" value={query} onChange={e=>{setQuery(e.target.value);api.current?.paginationGoToFirstPage()}}/></div><Button variant="outline" size="sm" onClick={()=>api.current?.exportDataAsCsv({fileName:title.toLowerCase().replace(/ /g,"-")+".csv",processCellCallback:({value})=>typeof value==="string"&&/^[=+\-@\t\r]/.test(value)?"'"+value:value})}>Export CSV</Button></div><div style={{height:Math.min(456,Math.max(108,Math.min(25,Math.max(1,count))*30+45)),width:"100%"}}><AgGridReact<Row> theme={theme} rowData={rowData} columnDefs={colDefs} quickFilterText={query} pagination paginationPageSize={25} suppressPaginationPanel rowHeight={30} headerHeight={36} onGridReady={e=>{api.current=e.api;sync()}} onPaginationChanged={sync} onModelUpdated={sync} overlayNoRowsTemplate="No rows"/></div>{count===0&&<p>No matching records.</p>}<div className="enterprise-toolbar"><small>{count?page*25+1:0}–{Math.min((page+1)*25,count)} of {count.toLocaleString("en-US")}</small><div style={{display:"flex",gap:8}}><Button variant="outline" size="sm" disabled={!page} onClick={()=>api.current?.paginationGoToPreviousPage()}>Previous</Button><Button variant="outline" size="sm" disabled={(page+1)*25>=count} onClick={()=>api.current?.paginationGoToNextPage()}>Next</Button></div></div></>;
}
