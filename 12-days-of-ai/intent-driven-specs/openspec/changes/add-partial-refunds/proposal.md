# Add partial refunds

## Why

Merchants raise support tickets when they need to refund part of an order. Finance asked for self-service partial refunds in the Q4 planning discussion (link the issue or thread here).

## Outcome, and for whom

Merchants can refund part of a settled payment without contacting support. Finance sees each partial refund as its own ledger entry.

## How it fits the target shape

The change stays inside the refunds module and the ledger. No payment adapter changes.

## Principles it touches

- Money stays in integer cents.
- Each partial refund is a new ledger entry. Nothing is updated in place.

## Trade-offs

- We track the refundable amount by summing ledger entries, not by storing a running total. Reads are slower. We keep one source of truth.

## What changes

- ADDED: partial refunds on settled payments.
- ADDED: a rule that refunds cannot exceed the remaining refundable amount.

## Out of scope

- Refunds in a different currency from the original payment.
