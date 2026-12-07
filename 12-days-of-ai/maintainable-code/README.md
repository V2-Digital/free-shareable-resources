# Maintainable Code

A way to keep agent-written code easy to change
write your quality rules down, enforce them with scripts and tests, and finish every feature with an adversarial maintainability review.
This folder has a `CLAUDE.md` rules template and two Claude Code skills that help you tailor the rules and run the review.

## The idea

Good-quality software is easier to evolve and maintain for humans and non-humans alike.
Our challenge is: how do we keep code quality high when we no longer author the code?
When we no longer have that deep understanding of it that comes from writing it ourselves.

Establish your project's quality measures early (the [`tailor-quality-rules`](#skills) skill can draft them).
Specify whatever makes sense for your project, eg. architecture, design, coding and testing.
Refine these measures as your project evolves.

_Encode them as rules and enforce them with tests._

Once they are in place, you can build a new feature with a standard development loop.
The key step is requirements and specification.
Use a skill such as [grill-me](https://github.com/mattpocock/skills/blob/main/skills/productivity/grill-me/SKILL.md).
Take your time and think deeply here as the return is clear.
If your model asks for a decision, ask it for more detail if it's not clear what you're deciding or what the impact might be.
Out of the specification comes the detailed build plan.

Then your model writes the code and tests (in stages if that's what your build plan calls for).
Compact your context after each stage.
The loop is done when all the new or modified tests pass and your quality checks pass.

There's one more step though.
Even with models writing good code and your quality checks, you will have accumulated some technical debt.
Run an adversarial code review for maintainability (the [`maintainability-review`](#skills) skill does this) and address all the issues.
Verify again.
Update your quality rules if appropriate.
Now you're done.

## Skills

Two Claude Code skills turn the idea into practice.

### Requirements

Claude Code CLI. No scripts or dependencies.

| Skill | Use it to |
|---|---|
| [`tailor-quality-rules`](tailor-quality-rules/SKILL.md) | Build your project's rules. Claude reads your repo, interviews you about what has gone wrong before, drafts a tailored `CLAUDE.md` section, and proposes the check scripts that would enforce it. Nothing is written until you agree. |
| [`maintainability-review`](maintainability-review/SKILL.md) | Run the adversarial review at the end of the loop. Claude reviews your changes against your own rules, ranks the findings, fixes the ones you pick, re-verifies, and asks whether a rule or check script should be added. |

Run `tailor-quality-rules` once, then `maintainability-review` at the end of each feature or stage. The review is only as good as the rules it checks against.

### Installation

For all projects:

```bash
mkdir -p ~/.claude/skills
cp -r tailor-quality-rules maintainability-review ~/.claude/skills/
```

For a single project:

```bash
mkdir -p .claude/skills
cp -r tailor-quality-rules maintainability-review .claude/skills/
```

Start a new Claude Code session, or run `/tailor-quality-rules` to check it loads.

### Usage

Say "set up quality rules for this project" or run `/tailor-quality-rules`. When a feature is built and the tests pass, say "run the maintainability review" or run `/maintainability-review`.

### Limitations

- The skills only suggest rules and check scripts. Writing and wiring up the scripts is still your job.
- The review is as strong as your written rules. With none, it falls back on general good practice.
- Claude loads a skill when a task matches its description, so you may need to invoke the slash command the first few times.

## Sample guidelines

[CLAUDE.md](CLAUDE.md) is a template for the rules section of your project's `CLAUDE.md`. Each rule is marked `UNIVERSAL` (keep it), `EXAMPLE` (replace it with your own) or `PROMPT` (a question to help you write a rule from your project's history). Tailor it by hand, or let `tailor-quality-rules` do it for you.

## Kinds of check scripts

Write one script for each kind that the project needs.
There may be other checks that are appropriate for your project.

| Kind | Guards | Example tools |
|---|---|---|
| Structure | Layer direction, with no circular dependencies between classes | ArchUnit (Java), dependency-cruiser (JS/TS), import-linter (Python) |
| Coverage | Each class with logic has its own test | A short script that maps source files to test files |
| Drift | A value or a document list that must match the code | A script that compares the two and fails on a difference |
| Schema | Declared indexes and constraints exist in the database | A test that queries the database's catalog |
| Dependencies | Known security problems in packages | `npm audit`, `pip-audit`, `osv-scanner` |
| Style | Formatting and lint rules | Your language's formatter and linter |

Group the scripts under one command (eg. `static-checks`) and run them at key moments.

## Pairs With

- [Intent-driven specs](../intent-driven-specs/) records why code exists. This resource keeps the code easy to change. Use them together.
- [Proportionate complexity](../proportionate-complexity-tip/) keeps individual agent changes small, which makes the review step shorter.
- [Clarify first](../clarify-first-tip/) front-loads the questions for the planning step of the loop.

## Further reading

- [Code quality affects AI token costs](https://codescene.com/blog/does-code-quality-affect-ai-token-costs)
