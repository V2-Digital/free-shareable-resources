# <Change title>

- Opened: YYYY-MM-DD
- Merged: <fill in when you archive it>
- Discussion: <link to the issue, pull request or thread>

Copy this file to `YYYY-MM-DD-<name>.md`, using today's date, before you write code. As the last step before the pull request merges, move it to `archive/`. After that, leave it as it is. It is the history.

For a small change, keep Why, Trade-offs and Spec updates, and delete the sections that don't apply.

## Why

<The problem, and who raised it.>

## Outcome, and for whom

<What is true once this ships, and who benefits.>

## How it fits the target shape

<Which parts of the system change, and which stay untouched. See ../intent.md.>

## Principles it touches

- <Which principles from ../intent.md apply, and how the change respects them.>

## Trade-offs

- <What you gave up, and what you got for it. Add a decision record if you chose between real options.>

## Spec updates

- <Which files in ../specs/ change, and what is added, changed or removed.>

## Out of scope

- <What this change deliberately does not do.>

## Tasks

- [ ] <Build step>
- [ ] Update the spec in ../specs/
- [ ] Run the lint and tests
- [ ] Fill in Merged and move this file to archive/
