# Development rules template section for CLAUDE.md

Copy the sections below into your project's `CLAUDE.md`.
Adjust the subsections, rules and reasons to suit your needs.
Write the rule-enforcement scripts, eg. use ArchUnit for architecture.
Fill in the commands in the "Checks" table.

## Development rules

### Development loop

The steps for a new feature or bug fix are:

- Planning and designing: work with the developer on the up-front planning. Resolve all open decisions before building. Take the time to do this properly.
- Building: coding, testing and rule checks. Implement the design, verify it with tests and ensure the rules have not been broken. Iterate here until all the tests and rule checks pass.
- Maintainability: an extra step to ensure code health. Run an adversarial code review for maintainability and address all the issues. Verify again. Update your quality rules if appropriate. Now the loop is done.

### Architecture

- Keep clean layers. Use controller, service, repository, model.
- A layer calls only the layer below it.
- Keep classes small, and inject their dependencies.
- Guard a rule with a script when you can. A script fails the build.
  A written rule is only read. Write each script after an incident, and name
  the incident in the script header.
- Keep one source of truth. A rule, a field list or a limit lives in one
  place. Other code reads it.
- ...

### Tests

- Add tests for all new or changed behaviour. A test for a fix must fail before the fix.
- Use real objects. Mock only a boundary, such as a repository or a logger.
- A mock of a pure class must behave like the real class.
- Keep test time low. Find where the fixed cost goes before you add a cache.
  Measure the change. Keep the debugger and coverage tools off unless one command needs them.
- ...

### Databases

- Use a scratch database. Never run tests against the development database.
- ...

## Checks

| When | Run |
|---|---|
| While you work | The test files you changed, and the formatter or linter |
| A change across several files | The full fast suite |
| A new class, enum or trait, or a change to a layer rule | The static checks (scripts and formatter, no tests) |
| End of a stage, or before a commit | The full verify (static checks and coverage) |
| A change to the importer, a migration or an owner column | The suite on the production engine, on a scratch database |
| A change to documentation only | Nothing |
