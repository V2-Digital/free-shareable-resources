# Maintable Code

## The idea

Good quality software is easier to evolve and maintain for humans and non-humans alike.
Our challenge is: how do we keep code quality high when we no longer author the code?
When we no longer have that deep understanding of it that comes from writing it ourselves.

By establishing your project's quality measures early.
Specify whatever makes sense for your project, eg. architecture, design, coding and testing.
Refine these measures as your project evolves.

_Encode them as rules and enforce them with tests._

Once they are in place, you can build a new feature with a standard development loop.
The key step is requirements / specification.
Use a skill such as [grill-me](https://github.com/mattpocock/skills/blob/main/skills/productivity/grill-me/SKILL.md).
Take your time and think deeply here as there is clear ROI.
If your model asks for a decision, ask it for more detail if it's not clear what you're deciding or what the impact might be.
Out of the specification comes the detailed build plan.

Then your model writes the code and tests (in stages if that's what your build plan calls for).
Compact your context after each stage.
The loop is done when all the new or modified tests pass and your quality checks pass.

There's one more step though.
Even with models writing good code and your quality checks, you will have accumulated some technical debt.
Run an adversarial code review for maintainability and address all the issues.
Verify again.
Update your quality rules if appropriate.
Now you're done.

## Sample guidelines

[CLAUDE.md](CLAUDE.md) contains some template guidelines that you can modify to suit your needs.

## Kinds of check script

Write one script for each kind that the project needs.
There may be other checks that are appropriate for your project.

| Kind | Guards |
|---|---|
| Structure | Layer direction, and no loops between classes |
| Coverage | Each class with logic has its own test |
| Drift | A value or a document list that must match the code |
| Schema | Declared indexes and constraints exist in the database |
| Dependencies | Known security problems in packages |
| Style | Run the appropriate linter and fix all issues |

Group the scripts under one command (eg. `static-checks`) and run them at key moments.

## Further Reading

- [Code quality affects AI token costs](https://codescene.com/blog/does-code-quality-affect-ai-token-costs)
