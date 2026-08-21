# Chain of custody: route CA–07

```text
COLLECTION          PUBLIC MANIFEST          RECEIVING DESK
    ◇ --------------------┄----------------------- ◆
 origin                 evidence                 receipt
```

Custody Atlas is concerned with responsibility, not transport logistics. A route begins when one institution plots a public collection, its destination, the manifest URL, and the receipts required for acceptance.

GenLayer validators authenticate the manifest independently. That matters because a sender-written description cannot prove what the collection contains. Once the route is frozen, the destination acknowledges the handoff with named receipts. The contract compares those receipts with the original requirements and records the resulting gap.

### A complete route

- the origin and destination are explicit;
- the public manifest can be fetched;
- acceptance requirements were frozen before arrival;
- the destination supplies matching receipts;
- the final state can be reconstructed from contract reads.

### An incomplete route

A missing checksum, unsigned receiving note, or unavailable manifest does not disappear behind a green status. The atlas draws it as a break in the route. No asset is transferred by this contract; it records whether custody can be responsibly claimed.

The Bradbury location of this particular atlas is stored in `atlas-coordinate.json` as a coordinate, plot transaction, map, surveyor, and route rule.
