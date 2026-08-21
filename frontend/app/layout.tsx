import './globals.css';import type{Metadata}from'next';
export const metadata:Metadata={title:'Custody Atlas',description:'A GenLayer civic chain-of-custody map'};
export default function RootLayout({children}:{children:React.ReactNode}){return <html lang="en"><body>{children}</body></html>}

