// SAMPLE CODE: illustrative only, not production ready.
// Shows how code points back to the intent that explains it.
//
// Why this exists: docs/decisions/0001-integers-for-money.md
// Principle: money values are integers in cents (openspec/project.md)

export type Money = { readonly cents: number };

export function money(cents: number): Money {
  if (!Number.isInteger(cents)) {
    throw new Error("Money must be whole cents. See docs/decisions/0001.");
  }
  return { cents };
}

export function subtract(a: Money, b: Money): Money {
  return money(a.cents - b.cents);
}
