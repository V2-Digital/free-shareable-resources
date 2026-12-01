# 0002 Append-only ledger

- Date: 2026-09-02
- Status: Accepted
- Discussion: link to the thread

## Context

Finance needs to reconstruct any balance at any point in time for audits.

## Decision

Ledger entries are never updated or deleted. Corrections are new reversing entries.

## Options rejected

- Mutable balance rows: faster and simpler, but no audit trail.

## Consequences

Balance reads need to sum entries. We accept the cost and add caching only if reads become slow. Enforce it with a test that blocks UPDATE and DELETE on the ledger.
