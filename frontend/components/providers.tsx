"use client";
import {useState} from "react";
import {QueryClient,QueryClientProvider} from "@tanstack/react-query";
export default function Providers({children}:{children:React.ReactNode}){const [client]=useState(()=>new QueryClient({defaultOptions:{queries:{retry:false,staleTime:5*60*1000,refetchOnWindowFocus:false}}}));return <QueryClientProvider client={client}>{children}</QueryClientProvider>;}
