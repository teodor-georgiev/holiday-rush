"use client";
import {Button} from "./ui/button";
import {Input} from "./ui/input";
import {Badge} from "./ui/badge";
import {motion,useReducedMotion} from "framer-motion";
import {useEffect,useRef,useState} from "react";
import {Sparkles,Send,X,LoaderCircle,CheckCircle2} from "lucide-react";
type Message={role:"user"|"assistant";text:string;steps?:string[]};
export default function AgentPanel({onClose}:{onClose:()=>void}){
 const reduceMotion=useReducedMotion();const [messages,setMessages]=useState<Message[]>([{role:"assistant",text:"Ask me to analyze the official contest dataset, compare supplier performance, review inventory risks or explain allocation results."}]);
 const [mode,setMode]=useState("Verified data tools");const [query,setQuery]=useState("");const [busy,setBusy]=useState(false);
 const active=useRef<AbortController|null>(null);const bottom=useRef<HTMLDivElement>(null);
 useEffect(()=>{const c=new AbortController();fetch("/api/assistant",{signal:c.signal}).then(r=>r.json()).then(x=>setMode(x.mode==="muse-local"?"Muse Ember · CommandCode":"Verified data tools · model not connected")).catch(()=>{});return()=>{c.abort();active.current?.abort()}},[]);
 useEffect(()=>{bottom.current?.scrollIntoView({block:"nearest"})},[messages]);
 async function send(value:string){const q=value.trim();if(!q||active.current)return;const c=new AbortController();active.current=c;setBusy(true);setQuery("");setMessages(m=>[...m,{role:"user",text:q},{role:"assistant",text:"",steps:[]}]);
 const update=(fn:(m:Message)=>Message)=>setMessages(m=>m.map((v,i)=>i===m.length-1?fn(v):v));
 try{const res=await fetch("/api/assistant",{method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify({question:q}),signal:c.signal});if(!res.ok||!res.body)throw Error("Request failed");
 const reader=res.body.getReader(),decoder=new TextDecoder();let buffer="",answered=false;
 const parse=(line:string)=>{if(!line.trim())return;const e=JSON.parse(line);if(e.type==="progress")update(m=>({...m,steps:[...(m.steps||[]),e.text]}));else if(e.type==="answer"||e.type==="error"){answered=true;update(m=>({...m,text:e.text}));}};
 while(true){const {value,done}=await reader.read();if(done)break;buffer+=decoder.decode(value,{stream:true});const lines=buffer.split("\n");buffer=lines.pop()||"";lines.forEach(parse);}buffer+=decoder.decode();if(buffer.trim())parse(buffer);if(!answered)throw Error("No response");
 }catch{update(m=>({...m,text:c.signal.aborted?"Analysis stopped.":"Unable to complete analysis. Please retry."}));}finally{if(active.current===c){active.current=null;setBusy(false);}}
 }
 return <aside className="assistant"><div className="assistant-title"><Sparkles size={20} className="violet"/><h2>AI Supply Chain Assistant</h2><button className="icon-btn" aria-label="Close assistant" onClick={onClose}><X size={17}/></button></div><p>{mode} <Badge variant="outline">Read-only</Badge></p><div className="messages" aria-live="polite">{messages.map((m,i)=><div className={"bubble "+m.role} key={i}>{m.steps?.length? <div className="agent-steps" aria-label="Tool activity">{m.steps.map((s,j)=><motion.div key={j} initial={reduceMotion?false:{opacity:0,y:4}} animate={{opacity:1,y:0}} transition={{duration:.18}}>{busy&&i===messages.length-1&&j===m.steps!.length-1?<LoaderCircle className="agent-spin" size={13}/>:<CheckCircle2 size={13}/>}<span>{s}</span></motion.div>)}</div>:null}{m.text&&<div className="agent-answer">{m.text}</div>}{busy&&i===messages.length-1&&!m.text&&<small>Analyzing…</small>}</div>)}<div ref={bottom}/></div><div className="suggestions">{["Summarize demand","Inventory risks","Compare allocation","Top products","Supplier performance"].map(q=><button key={q} disabled={busy} onClick={()=>send(q)}>{q}</button>)}</div><form className="chat-form" onSubmit={e=>{e.preventDefault();send(query)}}><Input aria-label="Ask the assistant" placeholder="Ask a question..." value={query} maxLength={500} onChange={e=>setQuery(e.target.value)}/>{busy?<button type="button" className="icon-btn" onClick={()=>active.current?.abort()} aria-label="Stop analysis"><X size={18}/></button>:<Button type="submit" variant="ghost" size="icon" className="icon-btn" aria-label="Send message" disabled={!query.trim()}><Send size={18}/></Button>}</form></aside>
}
