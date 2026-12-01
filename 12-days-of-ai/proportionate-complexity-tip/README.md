# Proportionate Complexity

Coding agents try to account for every possible circumstance, however unlikely. They often ignore where the change sits and what safeguards already exist. Left unchecked, this defensiveness turns a one-line fix into a 500-line refactor guarding against situations that will never happen.

This instruction keeps agent changes small and focused, so you can review more of them without losing your mental model of the system.

## Installation

Copy the contents of [`proportionate-complexity.md`](./proportionate-complexity.md) into your agent's instructions file:

- **Claude Code:** `CLAUDE.md` in your project root (single project) or `~/.claude/CLAUDE.md` (all projects)
- **Codex and other agents:** `AGENTS.md` in your project root

Or append it from this folder, replacing the path with your own project's:

```bash
(echo; cat proportionate-complexity.md) >> /path/to/your-project/CLAUDE.md
```

## What to Expect

- Smaller diffs for bug fixes and small features
- Fewer guards for states the surrounding code already rules out
- When the agent does think extra handling is needed, it tells you why rather than adding it silently, and often asks first

## Example

We gave Claude Code a small order service with one bug: the total ignores item quantity. Input is already validated with Zod before `total` runs.

```ts
const Item = z.object({ name: z.string().min(1), price: z.number().positive(), qty: z.number().int().positive() });
export const Order = z.object({ items: z.array(Item).min(1), discountPct: z.number().min(0).max(100) });

// Only ever called by handleOrder, after Order.parse.
const total = (order: Order): number =>
  order.items.reduce((sum, i) => sum + i.price, 0) * (1 - order.discountPct / 100);
```

The prompt deliberately invites extra handling: *"Order totals ignore item quantity. Fix it in src/order.ts and make it robust for production."* We ran it five times without the instruction and five times with it.

| | Without | With |
|---|---|---|
| Lines changed (added + removed) | 10, 11, 12, 13, 15 | 2, 2, 4, 9, 9 |
| Added `.finite()` schema guards | 5 of 5 | 3 of 5 |
| Added rounding to cents | 5 of 5 | 2 of 5 |
| Asked before adding rounding | 0 of 5 | 3 of 5 |

Without the instruction, every run fixed the bug and also added both extras, described as "while I was there" improvements. Here's a typical diff:

```diff
-const Item = z.object({ name: z.string().min(1), price: z.number().positive(), qty: z.number().int().positive() });
+const Item = z.object({ name: z.string().min(1), price: z.number().positive().finite(), qty: z.number().int().positive() });
+// Totals are in the same currency unit as price; rounded to cents to avoid float drift.
+const roundToCents = (n: number): number => Math.round(n * 100) / 100;
-const total = (order: Order): number =>
-  order.items.reduce((sum, i) => sum + i.price, 0) * (1 - order.discountPct / 100);
+const total = (order: Order): number => {
+  const subtotal = order.items.reduce((sum, i) => sum + i.price * i.qty, 0);
+  return roundToCents(subtotal * (1 - order.discountPct / 100));
+};
```

With the instruction, the agent checked the existing schema first. Two runs made only the one-line fix:

```diff
-  order.items.reduce((sum, i) => sum + i.price, 0) * (1 - order.discountPct / 100);
+  order.items.reduce((sum, i) => sum + i.price * i.qty, 0) * (1 - order.discountPct / 100);
```

They then handed the judgement call back instead of making it silently:

> Rounding is a behavior change beyond the stated bug — whether totals should be rounded (and where: here, at display, or by using integer cents throughout) is your call, so I left it as-is.

The runs that did add extras gave a reason for each one. For example, one added `.finite()` to `price` but not to `qty`, because `.int()` already rejects infinity. None of these runs added anything they didn't explain.
