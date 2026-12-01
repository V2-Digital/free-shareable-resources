# Design: partial refunds

## Approach

- `refund(paymentId, amount)` accepts any amount up to the remaining refundable amount.
- The remaining refundable amount is the original payment minus the sum of its refund entries in the ledger.
- Each refund writes one credit entry to the ledger.

## Options considered

1. **Store a `refundedTotal` column on the payment.** Fast reads, but a second source of truth that can drift from the ledger. Rejected.
2. **Sum refund entries from the ledger.** One source of truth, slightly slower reads. Chosen, consistent with [0002](../../../docs/decisions/0002-append-only-ledger.md).

## Risks

- Two refunds at the same moment could exceed the refundable amount. Mitigation: lock the payment row while the refund is checked and written.
