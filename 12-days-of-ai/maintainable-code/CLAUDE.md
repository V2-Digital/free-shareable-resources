# Development rules template section for CLAUDE.md

Copy the sections below into your project's `CLAUDE.md`, or let the `tailor-quality-rules` skill draft them for you.

How to tailor it:

- Keep the rules marked `UNIVERSAL`. They apply to almost any project.
- Replace the rules marked `EXAMPLE` with your own. They show the kind of rule to write, not what your project needs.
- Fill in the `PROMPT` lines with rules from your project's own history, then delete the prompts.
- Write the scripts that enforce your rules (for example, an architecture-test library for layer rules).
- Fill in the commands in the "Checks" table.

Delete the `<!-- ... -->` comments once you have tailored each section.
Every line you keep is loaded on every task, so cut any rule the agent would follow anyway.

## Development rules

### Development loop

<!-- UNIVERSAL -->

The steps for a new feature or bug fix are:

- Planning and designing: work with the developer on the up-front planning. Resolve all open decisions before building. Take the time to do this properly.
- Building: coding, testing and rule checks. Implement the design, verify it with tests and ensure the rules have not been broken. Iterate here until all the tests and rule checks pass.
- Maintainability: an extra step to ensure code health. Run an adversarial code review for maintainability and address all the issues. Verify again. Update your quality rules if appropriate. Now the loop is done.

### Architecture

<!-- UNIVERSAL -->

- Keep classes and modules small, and inject their dependencies.
- Guard a rule with a script when you can. A script fails the build.
  A written rule is only read. Write each script after an incident, and name the incident in the script header.
- Keep one source of truth. A rule, a field list or a limit lives in one place. Other code reads it.

<!-- EXAMPLE: replace with your project's layers and dependency direction -->

- Keep clean layers. For example: controller, service, repository, model.
- A layer calls only the layer below it.

<!-- PROMPT: add a rule for each architecture problem you have already had to fix.
     Good questions: What must never call what? Which module owns which data?
     Which past incident would a rule have prevented? -->

### Tests

<!-- UNIVERSAL -->

- Add tests for all new or changed behaviour. A test for a fix must fail before the fix.
- Use real objects. Mock only a boundary, such as a repository or a logger.
- A mock of a pure class must behave like the real class.

<!-- EXAMPLE: replace with the test-speed problems your project actually has -->

- Keep test time low. Find where the fixed cost goes before you add a cache.
  Measure the change. Keep the debugger and coverage tools off unless one command needs them.

<!-- PROMPT: add a rule for each testing problem you have hit.
     Good questions: What do you mock that you shouldn't? Which tests are slow or flaky,
     and why? What did a passing test fail to catch? -->

### Data

<!-- EXAMPLE: replace with the data and environment rules your project needs, or delete this section -->

- Use a scratch database. Never run tests against the development database.

<!-- PROMPT: add a rule for any data or environment that tests, scripts or the agent must not touch.
     Good questions: Which systems hold real data? What cannot be undone? -->

## Checks

<!-- EXAMPLE: replace each row with the commands your project uses. Keep the "When" column,
     which tells the agent how much checking each kind of change needs. -->

| When | Run |
|---|---|
| While you work | The test files you changed, and the formatter or linter |
| A change across several files | The full fast suite |
| A new class or module, or a change to a layer rule | The static checks (scripts and formatter, no tests) |
| End of a stage, or before a commit | The full verify (static checks and coverage) |
| A change to a migration or other data-sensitive code | The suite against a scratch database |
| A change to documentation only | Nothing |
