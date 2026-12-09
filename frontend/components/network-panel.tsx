"use client";
import {useMemo,useState} from "react";
import {ReactFlow,Background,Controls,Position,MarkerType,type Node,type Edge} from "@xyflow/react";
import "@xyflow/react/dist/style.css";
import network from "../data/network.json";
export default function NetworkPanel(){
 const [selected,setSelected]=useState<string|null>(null);
 const {nodes,edges}=useMemo(()=>{const nodes:Node[]=network.locations.map(l=>({id:l.id,position:{x:l.type==="Warehouse"?360:l.type==="Supplier"?0:720,y:l.type==="Warehouse"?337:l.y*75},data:{label:l.name},sourcePosition:Position.Right,targetPosition:Position.Left,style:{background:"#18243c",color:"#e4e9f4",border:"1px solid #514383",borderRadius:9,width:200,fontSize:11}}));const edges:Edge[]=network.routes.map((r,i)=>({id:String(i),source:r.from,target:r.to,markerEnd:{type:MarkerType.ArrowClosed},style:{stroke:"#8b7cf6",strokeWidth:1+Math.log10(Math.max(1,r.count))},data:{count:r.count}}));return {nodes,edges}},[]);
 const location=network.locations.find(l=>l.id===selected);
 return <section className="card"><h2>Supply chain shipment network</h2><p>{network.locations.length} locations · {network.routes.length} observed routes · {network.total.toLocaleString()} shipment records. Select a location for details.</p><div style={{height:480,width:"100%"}}><ReactFlow nodes={nodes} edges={edges} fitView fitViewOptions={{padding:.12}} nodesDraggable={false} nodesConnectable={false} onNodeClick={(_,n)=>setSelected(n.id)} onPaneClick={()=>setSelected(null)}><Background/><Controls showInteractive={false}/></ReactFlow></div>{location&&<p role="status">{location.name} · {location.type} · {location.city}, {location.state} · {network.routes.filter(r=>r.from===selected||r.to===selected).reduce((a,r)=>a+r.count,0).toLocaleString()} connected shipments</p>}<p className="source-note">Edges represent observed origin/destination pairs, not live GPS or geographic routes.</p></section>
}
