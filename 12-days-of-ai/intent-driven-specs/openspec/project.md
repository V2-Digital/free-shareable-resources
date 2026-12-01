# Project intent

Project-wide intent that every change should respect. Some OpenSpec versions and other frameworks keep this in a config file with a context section instead. The content is the same.

## Outcome, and for whom

Merchants get refunds settled within one business day, and finance teams get a full audit trail for every movement of money.

## The shape the design should grow into

- The payments core stays small and stable.
- Each payment method plugs in as an adapter. New methods never add branches to the core.
- The ledger is the single source of truth for balances. Other modules read from it and never keep their own totals.

## Principles it must not break, even for a quick fix

- Money values are integers in cents, wrapped in the `Money` type. Never use floats.
- Ledger writes are append-only. Corrections are new rows.
- The core never imports from an adapter.

Enforce these with lint rules or tests where you can. If one needs to change, write a decision record first.

## Trade-offs we accepted

- Append-only ledger: slower balance reads, in return for a complete audit trail. See [0002](../docs/decisions/0002-append-only-ledger.md).
- Adapters per payment method: more boilerplate, in return for a core that rarely changes. See [0003](../docs/decisions/0003-adapters-for-payment-methods.md).

## Conventions

- TypeScript, strict mode.
- Tests sit next to the code as `*.test.ts`.
