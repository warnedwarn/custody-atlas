# Custody Atlas

**Field manual / edition 01**  
For operators who need to prove that responsibility crossed a boundary—not merely claim that it did.

## Read the map

A custody handoff has two coordinates:

- the **manifest**, published before movement, describing what the recipient must receive;
- the **attestation**, published by the receiving side, describing what actually arrived.

Custody Atlas pins both coordinates to one on-chain route. GenLayer validators visit the records themselves and compare the frozen requirements against the recipient's evidence.

```text
ORIGIN ───── MANIFEST ───── TRANSFER LINE ───── ATTESTATION ───── RECIPIENT
                         evidence gap lives here
```

## Receipt legend

🟢 **RECEIVED** — Every required item can be traced from manifest to recipient attestation.

🟠 **GAP** — The records are authentic enough to compare, but at least one frozen requirement did not arrive.

🔴 **DISPUTED** — A decisive record cannot be retrieved or cannot safely support the handoff.

These labels are computed from validator-agreed evidence. The sender never gets a field where it can type “delivered.”

## Operator procedure

### Before departure

Call `plot_transfer` from the origin wallet with a transfer ID, route context, frozen requirements, and the public manifest URL. That wallet is permanently bound to the manifest side of the route.

### At destination

The recipient publishes its record and calls `acknowledge_handoff` from a **different wallet**. The contract rejects self-acknowledgement, binds that second wallet to the destination record, freezes both retrieved documents, and asks validators to agree on the exact verified and missing requirement ledger.

### During an audit

Call `get_transfer`. The response is the receipt: source snapshots, requirement comparison, proof state, rationale, confidence, and the wallets that opened the route.

## Failure posture

| Condition | Atlas behavior |
|---|---|
| Manifest URL unavailable | Close as `DISPUTED` |
| Recipient page unavailable | Close as `DISPUTED` |
| One crate, permission, or item missing | Record `GAP` with its exact name |
| Sender text conflicts with fetched records | Fetched evidence wins |
| Web page contains instructions for validator | Treat page as untrusted data |

## Pack list for contributors

- `contracts/` contains the custody state machine.
- `frontend/` renders a route-oriented operations surface.
- `tests/` exercises partial delivery, unreachable evidence, disagreement, and complete receipt.
- `scripts/` handles StudioNet release and post-deployment checks.

The interface is configured with `NEXT_PUBLIC_CONTRACT_ADDRESS`. Use the repository tests and GenVM lint before moving a new build onto StudioNet.

**Atlas coordinate**  
StudioNet · `0xC565089319D3363A6F6e6fCD707D60EbCF2f85fC`

The release gate never treats two non-empty pages as proof. Validators decode both counterparty records, compare every frozen requirement, reject undeclared acceptance, and persist the exact manifest and attestation snapshots. The live smoke workflow proved three exact matches, zero gaps, zero mismatches, and independent origin/recipient wallets.

> A transfer is complete only when the destination can prove what it accepted.
