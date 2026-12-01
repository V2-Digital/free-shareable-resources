# 0003 Adapters for payment methods

- Date: 2026-10-21
- Status: Accepted
- Discussion: link to the thread

## Context

A second payment method was about to add branches across the payments core.

## Decision

Each payment method is an adapter behind one interface. The core never imports an adapter.

## Options rejected

- Branching in the core per method: quicker for the second method, but the core grows with every new one.

## Consequences

More boilerplate per method. The core changes rarely, and new methods are isolated. Enforce it with a lint rule that blocks imports from adapters into the core.
