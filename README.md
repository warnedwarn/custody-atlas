# Counterseal

> A receipt proves that someone clicked. A counterseal proves who received, who inspected, and whether both signed the same delivery.

Counterseal is a three-party delivery gate on GenLayer StudioNet. An issuer freezes a delivery hash and its obligations, names one recipient wallet and one independent inspector wallet, then gives up control of the outcome.

## The pact

1. **Issuer** opens a pact with an immutable SHA-256 delivery fingerprint.
2. **Recipient** alone can freeze acceptance, the hash received, and exceptions.
3. **Inspector** alone can freeze inspection results and the hash observed.
4. **GenLayer validators** deterministically compare the three records under strict consensus.

The gate is fail-closed: a refusal, finding, missing signature, or hash mismatch cannot produce COUNTERSEALED. Statements cannot be overwritten, roles cannot overlap, and no mutable URL is trusted.

## Live system

- App: https://custody-atlas.pages.dev
- Network: GenLayer StudioNet
- Contract: 0xC1E6171B5130832b7565B5f05dAaC603B5750F3F
- Deployment transaction: 0xbfbad813a44ee63ffcdea339a028c01305d2fd9bcb55b1a9885768bf71a211df

## Run locally

    cd frontend
    npm install
    npm run dev

Contract rules are covered by pytest -q; the frontend is checked with npm run build.
