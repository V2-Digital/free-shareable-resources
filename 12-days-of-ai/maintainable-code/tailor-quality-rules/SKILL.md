---
name: tailor-quality-rules
description: >-
  Builds the maintainability rules for a project. Reads the repository. Asks the user about the stack and about quality problems the project has had. Drafts a "Development rules" section for CLAUDE.md. The section has a development loop, architecture rules, test rules, data rules and a "Checks" table. Proposes the check scripts that enforce each rule. Shows the draft. Writes nothing until the user agrees. Use this skill when the user wants to set up, tailor, adapt or update quality rules, coding standards or development rules. Use it when the user wants agent-written code to stay maintainable. Use it when the user wants to change a repeated review comment or an incident into a rule or a check script. Use it when the user says "set up maintainable code", "write our CLAUDE.md rules" or "what checks should this project have".
---

# Tailor quality rules

Agents write most of the code. The quality standard must be written down and enforced. Generic rules do not fit one project. This skill builds rules from the real stack and the real problems of the project. It puts the rules in `CLAUDE.md`. It proposes check scripts that fail the build when a rule is broken.

## Workflow

### 1. Read the repository first

Find what the repository already shows:

- The language, framework, package manager and test runner. Read the manifests, lockfiles and CI configuration.
- Existing `CLAUDE.md`, `AGENTS.md`, `.claude/rules/`, linter configuration and formatter configuration.
- The directory layout. It can show layers or modules.
- Existing check scripts, CI jobs and pre-commit hooks.
- Repeated fixes in the recent history. Run `git log --oneline -50`.

Ask the user only about what the repository does not show.

### 2. Interview the user

Ask one question at a time. Keep the questions short. Use the structured question tool of your harness if it has one. In Claude Code, use `AskUserQuestion`. Put your recommendation first.

Ask about these topics:

1. Past problems. Ask about incidents, regressions and review comments that repeat. These are the best source of rules. Ask for specific examples.
2. Architecture. Ask which layers or modules exist. Ask which direction dependencies can go. Ask what must never call what.
3. Tests. Ask what is enough testing. Ask what the tests can mock. Ask how long the test suite takes.
4. Data and environments. Ask which databases exist. Ask which systems the tests must never touch.
5. Enforcement. Ask which rules the project already enforces. Ask which rules are only a convention.

Stop when you can write one rule for each answer. Do not ask a question that does not lead to a rule.

### 3. Draft the rules

Write a `## Development rules` section for `CLAUDE.md`. Include only the parts that apply:

- Development loop. Plan and resolve all open decisions. Build with passing tests and checks. Do a maintainability review. If the `maintainability-review` skill is installed, use it. Keep this part close to the standard text.
- Architecture. State the layers and the allowed direction of calls. Add rules for class size and dependency injection. Add the rule for one source of truth for any rule, list or limit.
- Tests. Require tests for all new or changed behavior. Require that a test for a fix fails before the fix. Prefer real objects. Mock only at a boundary.
- Data. Add only the rules the project needs. An example is a scratch database for tests.
- Checks table. For each kind of change, state which command to run. Use the real commands of the project.

Write the reason for each rule in one short clause. If an incident caused the rule, name the incident.

Keep the section short. The agent loads every line on every task. Remove each rule that the agent follows without it.

### 4. Propose the check scripts

For each rule that a script can check, propose a script. Use the kinds that fit the project:

| Kind | Guards |
|---|---|
| Structure | Layer direction. No circular dependencies. |
| Coverage | Each class with logic has its own test. |
| Drift | A value or a document list that must match the code. |
| Schema | Declared indexes and constraints exist in the database. |
| Dependencies | Known security problems in packages. |
| Style | Formatting rules and lint rules. |

Use the existing tools of the project before you write a new script. Examples are the linter, an architecture-test library and the package auditor. In the header of each script, state the incident or rule that the script guards. Propose one command that runs all the scripts. An example name is `static-checks`.

Do not write the scripts in this run. If the user asks for them, write them. Otherwise, list each script with the rule that it enforces.

### 5. Show the draft, then write

Show the draft rules and the list of scripts together. Ask the user what to change. When the user agrees:

- If `CLAUDE.md` has no development rules, add the section.
- If `CLAUDE.md` has development rules, show the proposed changes as a diff. Merge only the changes that the user approves.

Tell the user where you put the section. Tell the user which scripts are still to be written.

## Rules

- Read the repository before you ask. Do not ask a question that the code answers.
- Take rules from the project, not from a template. Do not add a generic rule that the user has no reason to want.
- Write nothing without agreement. Draft the rules. Show them. Then write.
- Never overwrite existing rules. Merge the changes. Show what changes.
- Keep the section short. Long rules are skimmed. They also use context on every task.
