# Add refund flow

Archived 2026-11-14. Kept as history. Do not edit. Its spec changes are merged into `openspec/specs/refunds/spec.md`.

## Why

Refunds were done by hand in the database by the support team. Finance had no audit trail for them.

## Outcome, and for whom

Merchants can refund a settled payment in full from the dashboard. Every refund is a ledger entry finance can audit.

## How it fits the target shape

A new refunds module that writes to the ledger. The payments core is unchanged.

## Principles it touches

- Ledger writes are append-only. A refund is a new credit entry.

## Trade-offs

- Full refunds only in the first release. Partial refunds were deferred to keep the first change small.

## What changes

- ADDED: full refunds on settled payments.
- ADDED: refunds rejected for payments that have not settled.
