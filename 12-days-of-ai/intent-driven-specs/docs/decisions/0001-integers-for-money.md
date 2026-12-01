# 0001 Integers for money

- Date: 2026-08-18
- Status: Accepted
- Discussion: link to the thread

## Context

Floating-point maths caused rounding errors in an early prototype of payouts.

## Decision

Store and calculate all money as integer cents, wrapped in a `Money` type.

## Options rejected

- Floats: simple, but they round incorrectly.
- A decimal library everywhere: correct, but slower and easy to mix with plain numbers.

## Consequences

Every boundary (API, database, display) converts to and from cents. Enforce it with a lint rule or test that blocks raw numbers in money fields.
