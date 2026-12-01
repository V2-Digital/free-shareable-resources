# CLAUDE.md

This file loads on every task. Keep it short. If a line does not help on most tasks, move it to the intent folders or to a CLAUDE.md inside the folder it applies to.

## Project

Payments service that lets merchants take payments, issue refunds and receive payouts. (Example project. Replace with yours.)

## Commands

- Test: `<test command>`
- Lint: `<lint command>`
- Validate specs: `openspec validate --strict`

## Where intent lives

Read these before changing behaviour. They explain why the code is the way it is.

- `openspec/project.md`: the outcome, the shape the design should grow into, and the principles it must not break
- `openspec/specs/`: how each capability should behave now (the live specification)
- `openspec/changes/`: in-flight changes and the reasoning behind them
- `openspec/changes/archive/`: shipped changes, kept with the date they landed
- `docs/decisions/`: trade-offs we accepted, when, and why

## Record intent with every change

When a change alters behaviour:

1. Open a change folder in `openspec/changes/` before writing code.
2. In the proposal, cover the outcome and who it is for, how it fits the target shape, the principles it touches, and the trade-offs you accepted.
3. If you chose between real options, add a decision record in `docs/decisions/`.
4. Commit the intent in the same pull request as the code.

## Rules

- Do not edit a spec in `openspec/specs/` directly. Change it through a change folder.
- Ask before adding a new dependency.
- Add or update tests for every behaviour change.

Rules a machine can check belong in your linter and tests, not here.
