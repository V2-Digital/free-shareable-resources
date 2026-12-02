# Add refund flow

- Date: 2026-11-14
- Discussion: <link to the issue, pull request or thread>

An example of a shipped change. It moved to `archive/` when it merged, and stays here as the record of why refunds work the way they do.

## Why

Merchants had no way to refund a customer. Support issued refunds by hand through the payment provider's dashboard, so the ledger and the provider drifted apart.

## Outcome, and for whom

Merchants can refund a settled payment in full themselves. Finance sees every refund in the ledger.

## How it fits the target shape

A new refunds module that writes to the ledger. No payment adapter changes.

## Principles it touches

- Money stays in integer cents.
- A refund is a new ledger entry. The original payment is never edited.

## Trade-offs

- Full refunds only for now. Partial refunds need concurrency handling, so we left them for a later change.

## Spec updates

- Added `specs/refunds.md` with two rules: full refunds on settled payments, and no refunds on pending payments.

## Out of scope

- Partial refunds.
- Refunds in a different currency from the original payment.

## Tasks

- [x] Add `refund()` for settled payments
- [x] Reject refunds on pending payments
- [x] Add `specs/refunds.md`
- [x] Run the lint and tests
