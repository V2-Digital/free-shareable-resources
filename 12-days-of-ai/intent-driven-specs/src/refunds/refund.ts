// SAMPLE CODE: illustrative only, not production ready.
// Shows how code points back to the intent that explains it.
//
// Live spec: openspec/specs/refunds/spec.md
// Shipped in: openspec/changes/archive/2026-11-14-add-refund-flow/
// In flight: openspec/changes/add-partial-refunds/ (partial refunds are not built yet)

import { money, subtract, type Money } from "../core/money";
import { append, refundedSoFar } from "../ledger/ledger";

export type Payment = {
  readonly id: string;
  readonly amount: Money;
  readonly status: "pending" | "settled";
};

// Requirement: Refunds only on settled payments.
// Requirement: Full refunds.
export function refundInFull(payment: Payment): void {
  if (payment.status !== "settled") {
    throw new Error("payment not settled");
  }

  const remaining = subtract(payment.amount, refundedSoFar(payment.id));
  if (remaining.cents === 0) {
    throw new Error("payment already refunded");
  }

  // Each refund is a new ledger entry. Nothing is updated in place.
  append({ paymentId: payment.id, kind: "refund", amount: remaining, at: new Date() });
}

export function refundable(payment: Payment): Money {
  return payment.status === "settled"
    ? subtract(payment.amount, refundedSoFar(payment.id))
    : money(0);
}
