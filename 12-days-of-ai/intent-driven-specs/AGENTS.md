# AGENTS.md

This file loads on every task. Keep it short. If a line does not help on most tasks, move it to `docs/` or to an AGENTS.md inside the folder it applies to.

## Project

<One or two sentences: what this system does and for whom.>

## Commands

- Test: `<test command>`
- Lint: `<lint command>`

## Where things live

- `src/`: the code
- `docs/`: the intent behind it. Read the relevant files before changing behaviour.
  - `docs/intent.md`: the outcome, the shape the design should grow into, and the principles it must not break
  - `docs/specs/`: how each capability should behave now (the live specification)
  - `docs/changes/`: in-flight changes and the reasoning behind them
  - `docs/changes/archive/`: shipped changes, kept as dated history (the change history)
  - `docs/decisions/`: trade-offs we accepted, when, and why

## Record intent with every change

When a change alters behaviour:

1. Copy `docs/changes/_template.md` to `docs/changes/YYYY-MM-DD-<name>.md`, using today's date, and fill it in before writing code.
2. Update the affected spec in `docs/specs/` in the same pull request.
3. If you chose between real options, add a decision record in `docs/decisions/`.
4. Where the reason behind code isn't obvious, add a `// Why:` comment pointing to the spec or decision record.
5. As the last step before the pull request merges, move its record to `docs/changes/archive/`.

## Rules

- <A few rules the agent can act on, e.g. "Ask before adding a new dependency.">
- Add or update tests for every behaviour change.

Rules a machine can check belong in your linter and tests, not here.
