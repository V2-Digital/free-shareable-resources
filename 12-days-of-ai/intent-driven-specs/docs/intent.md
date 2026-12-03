# Project intent

Project-wide intent that every change should respect. Keep it to a page.

## Outcome, and for whom

<What the system exists to deliver, and to whom. One or two sentences.>

## The shape the design should grow into

- <e.g. "Each payment method plugs in as an adapter. New methods never add branches to the core.">

## Principles it must not break, even for a quick fix

- <e.g. "Money values are integer cents. Never use floats.">

Enforce these with lint rules or tests where you can. If one needs to change, write a decision record first.

## Trade-offs we accepted

One line per project-wide trade-off, linking the decision record that holds the detail. Trade-offs for a single change stay in its change record.

- <Trade-off in one line, linking its decision record in decisions/>
