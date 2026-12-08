---
name: maintainability-review
description: >-
  Does an adversarial maintainability review of recent work against the rules of the project. Reads the development rules in CLAUDE.md. Examines the diff, or the stage that was just built, for duplication, layer violations, dead code, missing or weak tests, drift from the rules, and complexity that is hard to change. Reports the findings, highest cost first. The user picks which findings to fix. Fixes them, verifies again, and asks if a rule or check script must be added. This is a review for maintainability. It is not a search for bugs. Use this skill at the end of a feature or stage, and before a commit or pull request. Use it when the user asks for a review of maintainability, technical debt or code health. Use it when the user says "run the maintainability step", "adversarial review" or "will this code be hard to change".
---

# Maintainability review

Agent-written code collects debt, even when the tests pass and the checks are green. Examples are near-duplicate code, a shortcut across a layer, a test that proves little, and a helper that nobody uses. This skill is the last step of the development loop. It takes an adversarial position. Assume that the code is harder to maintain than it looks. Find where.

## Workflow

### 1. Find the standard and the scope

- Read the development rules of the project. Look in `CLAUDE.md`, `AGENTS.md` and `.claude/rules/`. The code must meet these rules. If the project has no rules, tell the user. Review against general good practice. At the end, suggest the `tailor-quality-rules` skill.
- Find the scope. The scope is the uncommitted diff, the branch compared with its base, or the files from the stage that was just built. If the scope is not clear, ask the user.
- Run the checks of the project. The "Checks" table in `CLAUDE.md` lists them. Review only code that passes the checks. Then you spend your effort on what the checks cannot find.

### 2. Review the code adversarially

If your harness has subagents, start a new subagent for the review. A new subagent does not know how the code was written. Give it the rules, the scope and the list below. If your harness has no subagents, do the review yourself. Read the code as a person who has not seen it.

Look for these problems:

- Rule violations. Find code that breaks a written rule. Quote the rule.
- Duplication. Find logic that exists twice. Find a second source of truth for a rule, list or limit.
- Layering and coupling. Find calls across a layer. Find hidden dependencies. Find classes that do more than one job.
- Tests. Find new behavior without a test. Find tests that cannot fail. Find mocks that do not behave like the real object. Find tests that depend on implementation details.
- Dead and speculative code. Find unused functions. Find flags that nothing sets. Find protection against states that cannot occur.
- Readability. Find names that mislead. Find long functions. Find comments that explain what the code must say itself.
- Drift. Find documents, configuration or lists that no longer match the code.

Do not report bugs, unless a bug affects maintainability. Do not report matters of taste. Each finding must have a location (`file:line`), a description of the problem, and the future cost.

### 3. Report the findings

Put the findings in order of cost to maintain. Put the highest cost first. For each finding, give these items:

- The location.
- The problem.
- The rule that the code breaks, if there is one.
- The fix that you propose.

State the number of findings. If there are no findings, say so. Do not invent findings.

### 4. Fix the findings that the user picks

Ask the user which findings to fix. Use the structured question tool of your harness if it has one. In Claude Code, use `AskUserQuestion`. Include your recommendation. Fix only the findings that the user picks. Keep each change small. Then run the checks and the tests again.

### 5. Close the loop

Ask if a finding shows that a rule or a check script is missing. An example is duplication that a check can find. Another example is a layer rule that was only implied. Propose the rule or script. Add it only if the user agrees.

## Rules

- The rules of the project are the standard. Judge the code against the written rules. Do not use your own preferences.
- Review code that passes. Run the checks first. Do not report what the checks already find.
- Report first. Fix later. Do not change code until the user picks the findings.
- Do not add findings to fill the report. A review with no findings is a valid result.
- Verify after the fixes. Run the checks and the tests again before you say that the work is done.
