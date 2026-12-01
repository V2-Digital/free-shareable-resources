// SAMPLE CODE: illustrative only, not production ready.
// Shows how code points back to the intent that explains it.
//
// Live spec: openspec/specs/ledger/spec.md
// Why append-only: docs/decisions/0002-append-only-ledger.md

import { money, type Money } from "../core/money";

export type Entry = {
  readonly paymentId: string;
  readonly kind: "payment" | "refund";
  readonly amount: Money;
  readonly at: Date;
};

const entries: Entry[] = [];

// Append-only: there is deliberately no update or delete.
// Corrections are recorded as new entries.
export function append(entry: Entry): void {
  entries.push(entry);
}

// Balances come from the ledger only. Nothing else keeps a running total.
export function refundedSoFar(paymentId: string): Money {
  const cents = entries
    .filter((e) => e.paymentId === paymentId && e.kind === "refund")
    .reduce((sum, e) => sum + e.amount.cents, 0);
  return money(cents);
}
