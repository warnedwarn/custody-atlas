import './globals.css';import type{Metadata}from'next';
export const metadata:Metadata={title:'Counterseal — Three-Party Delivery Proof',description:'Wallet-bound delivery acceptance on GenLayer'};
export default function RootLayout({children}:{children:React.ReactNode}){return <html lang="en"><body>{children}</body></html>}
