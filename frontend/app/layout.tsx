import type { Metadata } from "next";
import "./globals.css";
import "./design-system.css";
import Providers from "../components/providers";
export const metadata: Metadata = { title: "Holiday Rush | Supply Chain Intelligence", description: "Warehouse command center" };
export default function RootLayout({children}: Readonly<{children:React.ReactNode}>) { return <html lang="en"><body><Providers>{children}</Providers></body></html>; }