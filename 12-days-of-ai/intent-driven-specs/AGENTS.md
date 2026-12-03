# AGENTS.md

<!--
For maintainers: this file loads on every task. Keep it short. If a line does not help on most tasks, move it to `docs/`, or to an AGENTS.md inside the folder it applies to (with a one-line CLAUDE.md beside it that imports it).
-->

## Project

<One or two sentences: what this system does and for whom.>

## Commands

- Test: `<test command>`
- Lint: `<lint command>`

## Where things live

- `src/`: the code
- `docs/`: the intent behind it. Before changing behaviour, read `docs/intent.md`, the spec for each capability you touch, and any in-flight record in `docs/changes/` for the same work. A capability is a user-facing area such as `refunds` or `auth`, with one spec each at `docs/specs/<capability>.md`.
  - `docs/intent.md`: the outcome, the shape the design should grow into, and the principles it must not break
  - `docs/specs/`: how each capability should behave now (the live specification)
  - `docs/changes/`: in-flight changes and the reasoning behind them
  - `docs/changes/archive/`: shipped changes, kept as dated history (the change history)
  - `docs/decisions/`: trade-offs we accepted, when, and why

## Record intent with every change

Use this when a change alters what a spec says, or adds behaviour no spec covers yet. Refactors, and bug fixes that bring the code back in line with its spec, skip it.

1. Check `docs/changes/` for an in-flight record of this work. If one exists, continue it. Otherwise copy `docs/changes/_template.md` to `docs/changes/YYYY-MM-DD-<name>.md`, using today's date, and fill it in before writing code. For a small change, keep Why, Trade-offs and Spec updates, and delete the sections that don't apply.
2. Update the affected spec in `docs/specs/`, or copy `docs/specs/_template.md` to `docs/specs/<capability>.md` if none exists. Do it in the pull request that changes the behaviour.
3. If you chose between real options, add a decision record in `docs/decisions/`. If it affects the whole project or changes a principle, add or update the line in `docs/intent.md` after writing the decision record.
4. Where the reason behind code isn't obvious, add a `// Why:` comment pointing to the spec or decision record.
5. When every other task in the record is ticked, fill in Shipped, move the record to `docs/changes/archive/`, and link it from the Related section of each spec it touched. A change can span several pull requests. Its record stays in `docs/changes/` until then.

## Rules

- <A few rules the agent can act on, e.g. "Ask before adding a new dependency.">
- Add or update tests for every behaviour change.

Rules a machine can check belong in your linter and tests, not here.
