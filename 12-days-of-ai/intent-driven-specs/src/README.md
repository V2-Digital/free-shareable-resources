# src

Your code lives here, next to `docs/` where its intent lives.

Where the reason behind a piece of code isn't obvious, point back to it in a comment:

```ts
// Why: docs/specs/refunds.md, docs/decisions/0002-derive-refundable-from-ledger.md
export function refund(paymentId: string, amount: Money) { ... }
```

Point to the spec or decision record, not the change record. The spec stays current. A change record describes one moment in time.
