"use client";
import { useEffect, useState } from "react";
import { connect, read, write, EXPLORER } from "../lib/chain";
type T = {
  id: string;
  origin: string;
  destination: string;
  recordTitle: string;
  requirements: string[];
  status: string;
  owner: string;
};
type Receipt = {
  status: string;
  missing: string[];
  mismatched: string[];
  verified: string[];
  rationale: string;
  confidence: number;
  originWallet: string;
  recipientWallet: string;
  manifestSnapshot: string;
  attestationSnapshot: string;
};
const stops = [
  ["01", "Municipal Hall", "Manifest frozen"],
  ["02", "Harbour Depot", "Sources authenticated"],
  ["03", "Reading Room", "Receipt written"],
];
export default function Page() {
  const [wallet, setWallet] = useState("");
  const [active, setActive] = useState(0);
  const [transfer, setTransfer] = useState<T>();
  const [receipt, setReceipt] = useState<Receipt>();
  const [state, setState] = useState("");
  const [tx, setTx] = useState("");
  const refresh = async () => {
    try {
      const p: any = await read("get_transfers_page", [0, 20]);
      const latest = (p.items || []).slice(-1)[0];
      setTransfer(latest);
      if (latest?.status !== "IN_TRANSIT")
        setReceipt(await read("get_receipt", [latest.id]));
    } catch {}
  };
  useEffect(() => {
    refresh();
  }, []);
  const plot = async () => {
    setState("FREEZING MANIFEST");
    const id = "CA-" + Date.now();
    const base =
      "https://raw.githubusercontent.com/warnedwarn/custody-atlas/main/frontend/public/";
    const h = await write("plot_transfer", [
      id,
      "Rotterdam City Archive",
      "Delfshaven Public Reading Room",
      "Harbour Works Photographic Register",
      base + "origin-manifest.json",
      [
        "catalogue-checksum=sha256:7baf2d9c",
        "public-access=reading-room",
        "box-count=24",
      ],
    ]);
    setTx(h);
    setState("MANIFEST PLOTTED");
    setActive(1);
    await refresh();
  };
  const acknowledge = async () => {
    if (!transfer) return;
    const recipient = await connect();
    setWallet(recipient);
    if (recipient.toLowerCase() === transfer.owner.toLowerCase())
      throw Error("Switch to the independent recipient wallet before signing");
    setState("VALIDATORS COMPARING BOTH RECORDS");
    const h = await write("acknowledge_handoff", [
      transfer.id,
      "https://raw.githubusercontent.com/warnedwarn/custody-atlas/main/frontend/public/recipient-attestation.json",
    ]);
    setTx(h);
    setState("EXACT CUSTODY RECEIPT WRITTEN");
    setActive(2);
    await refresh();
  };
  return (
    <main>
      <header>
        <div className="mark">CA</div>
        <div>
          <b>CUSTODY ATLAS</b>
          <small>PUBLIC RECORD TRANSFER MAP</small>
        </div>
        <button onClick={async () => setWallet(await connect())}>
          {wallet
            ? wallet.slice(0, 6) + "…" + wallet.slice(-4)
            : "CONNECT CUSTODIAN"}
        </button>
      </header>
      <section className="folio">
        <p>ATLAS SHEET 07 · ROTTERDAM / DELFSHAVEN</p>
        <h1>
          Where public memory
          <br />
          changes hands.
        </h1>
        <div className="route">
          {stops.map((s, i) => (
            <button
              key={s[0]}
              onClick={() => setActive(i)}
              className={active === i ? "active" : ""}
            >
              <i>{s[0]}</i>
              <b>{s[1]}</b>
              <span>{s[2]}</span>
            </button>
          ))}
        </div>
        <div className="coordinates">
          51.9225° N <span>→</span> 4.4792° E
        </div>
      </section>
      <section className="fold">
        <aside>
          <p>CURRENT LEG</p>
          <h2>{stops[active][1]}</h2>
          <strong>{transfer?.status || stops[active][2]}</strong>
        </aside>
        <article>
          <p>
            {transfer?.recordTitle || "HARBOUR WORKS PHOTOGRAPHIC REGISTER"}
          </p>
          <h3>
            A custody path is complete only when two different wallets bind the
            manifest and recipient record to immutable on-chain snapshots.
          </h3>
          <div className="facts">
            <span>
              ORIGIN
              <br />
              <b>{transfer?.origin || "City Archive"}</b>
            </span>
            <span>
              DESTINATION
              <br />
              <b>{transfer?.destination || "Reading Room"}</b>
            </span>
            <span>
              VERDICT
              <br />
              <b>{receipt?.status || "UNWRITTEN"}</b>
            </span>
          </div>
          {!transfer ? (
            <button onClick={plot}>PLOT TRANSFER →</button>
          ) : transfer.status === "IN_TRANSIT" ? (
            <button onClick={acknowledge}>CONNECT RECIPIENT & VERIFY →</button>
          ) : (
            <>
              <p>{receipt?.rationale}</p>
              <small>ORIGIN SIGNER — {receipt?.originWallet}</small>
              <small>RECIPIENT SIGNER — {receipt?.recipientWallet}</small>
            </>
          )}
          {receipt?.verified?.map((x) => (
            <small key={x}>VERIFIED — {x}</small>
          ))}
          {receipt?.missing?.map((x) => (
            <small key={x}>MISSING — {x}</small>
          ))}
        </article>
      </section>
      {state && (
        <div className="notice">
          <b>{state}</b>
          {tx && (
            <a href={`${EXPLORER}/${tx}`} target="_blank">
              OPEN TRANSACTION ↗
            </a>
          )}
        </div>
      )}
      <footer>
        GENLAYER / STUDIONET · TWO-SIDED PUBLIC CUSTODY AUTHENTICATION
      </footer>
    </main>
  );
}
