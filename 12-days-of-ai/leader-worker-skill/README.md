# Leader-Worker Skill

A Claude Code skill that plans multi-step work and agrees its size with you before any work starts. Claude asks the questions the work needs, shows a plan with an estimate and waits for your approval. The most capable model makes the design decisions and reviews the results, and two helpers on smaller, lower-cost models do the routine work.

Use it for tasks with several steps or more than one helper agent, so the cost of the work is a decision you make upfront. It is a set of instructions, not a spending limit. Claude can drift from instructions, so agents that run unattended still need cost limits enforced in code.

## What It Does

For each task it:

1. Thinks the problem through first. It weighs the factors, the constraints and more than one way to solve it. That includes approaches beyond what the session already has set up, unless you ask it to stay within the current setup.
2. Asks the questions it can foresee, one at a time, in a question box with options and a recommendation. You set the objective, the scope, the most helper agents it may start and when it must check back with you.
3. Shows the plan in the same layout every time and waits for you to read it. After you reply, it asks for approval in a question box. Large work is approved one phase at a time. The plan below is based on a real run that added Australian goods and services tax (GST) to a small shop's prices.

   > **Summary.** Add 10% GST to order totals, with one sonnet-worker working from a settled brief because every decision can be made upfront. Small size, 1 helper, lowest cost.
   >
   > **Pieces.**
   >
   > | # | Piece | Who (model) | Size | Done when |
   > |---|---|---|---|---|
   > | 1 | Write the brief | Leader (Opus) | Small | Every decision and test case is in the brief |
   > | 2 | Edit code, tests and README in a separate copy | sonnet-worker (Sonnet) | Small | The brief's acceptance criteria are met |
   > | 3 | Review and bring in | Leader (Opus) | Small | Tests and edge-case checks pass |
   >
   > **Needs your eye.**
   > - GST is worked out once on subtotal plus shipping. $29.95 gives $2.995 GST, which rounds to $3.00.
   > - Float inputs are converted with str() first, so 0.1 stays exactly 0.1.
   >
   > **Your answers.**
   > - Free shipping is judged on the subtotal before GST.
   > - Money values use Decimal, rounded half-up to cents.
   > - A new gst() function, with GST included in the total.
   > - Three files change, with one helper.

4. Gives each routine piece to a helper with a brief that settles every open decision and states the acceptance criteria. Smaller models are most reliable with a clear brief.
5. Checks each result against its acceptance criteria and runs the tests itself before the work counts as done.
6. Removes sonnet-worker's worktree and its branch at the end, after the changes are in your project.

Estimates are sizes (small, medium or large) and a relative cost (lowest, middle or highest). They are not prices, because token use is hard to predict.

## Helpers

| Helper | Model | Tools | Used for |
|---|---|---|---|
| haiku-worker | Haiku | Read, Grep, Glob | Finding and reading files and documents |
| sonnet-worker | Sonnet | Read, Grep, Glob, Edit, Write | Well-defined edits, in a separate copy of the project (a git worktree) |

Neither helper has a shell, so neither can run commands, push code or deploy. The leader runs the tests and checks. Design decisions, judgement calls and reviews stay with the leader.

## Requirements

- Claude Code
- A git repository, because sonnet-worker works in a git worktree
- Access to the Opus, Sonnet and Haiku models

## Installation

1. From the `leader-worker-skill` folder, copy the skill and the two helpers into your Claude Code folder:

   ```sh
   mkdir -p ~/.claude/skills ~/.claude/agents
   cp -r leader-worker ~/.claude/skills/
   cp agents/*.md ~/.claude/agents/
   ```

   The helpers are then available in every project, so Claude may also use them outside the skill.

   To install into a single project instead, run these commands from your project folder:

   ```sh
   git clone --depth 1 https://github.com/V2-Digital/free-shareable-resources.git /tmp/v2-resources
   mkdir -p .claude/skills .claude/agents
   cp -r /tmp/v2-resources/12-days-of-ai/leader-worker-skill/leader-worker .claude/skills/
   cp /tmp/v2-resources/12-days-of-ai/leader-worker-skill/agents/*.md .claude/agents/
   ```

2. Start a new Claude Code session, so the skill and the helpers are loaded.
3. Run `/model` and select the most capable model.

## Check It Works

Run each step one at a time.

1. List the helper files:

   ```sh
   ls ~/.claude/agents
   ```

   For a single-project install, run `ls .claude/agents` from your project folder instead. The list should include `haiku-worker.md` and `sonnet-worker.md`.

2. Type `/leader-worker` followed by a small task, for example `/leader-worker Add a CHANGELOG.md that lists the last three commits`.

   Claude should ask its first question in a question box, with the recommended option first.

3. Answer the questions until Claude shows the plan.

   The plan should open with a summary, then a table of pieces, then "Needs your eye". Claude should end its reply by asking you to reply once you have read the plan. After your reply, it should ask for approval in a question box and not start until you choose Approve.

4. Choose Approve and let the task finish.

   Claude should report that sonnet-worker made the changes in a separate copy, that it ran the checks itself, and that the worktree was removed. Run `git worktree list`. It should list only your project folder.

## Change the Models

Edit the `model:` line in each helper file. It accepts `haiku`, `sonnet`, `opus` or a full model ID.

If you change a model, rename the helper to match. Change the file name, the `name:` line in the file and the helper's name in `leader-worker/SKILL.md`.

## Limitations

This skill covers common scenarios and may not suit every task. Please try it on a few of your own tasks before adoption.

- The skill is a set of instructions. Claude can drift from them, and nothing in the skill enforces a spending limit.
- The planning and the reviews use the most capable model, so on a small task the skill can cost more than doing the work directly.

For agents that run unattended, enforce cost limits in code. The [glass box article](https://www.v2.ai/insights/scaling-agentic-ai-regulated-industries) describes one approach.

## License

MIT License. See [LICENSE](../../LICENSE).

## Further Reading

- [Claude Code subagents documentation](https://code.claude.com/docs/en/sub-agents)
- [Claude Code skills documentation](https://code.claude.com/docs/en/skills)
