---
name: leader-worker
disable-model-invocation: true
description: Plan multi-step work before spending on it. Ask the questions the work will need, estimate its size and wait for approval, then hand routine pieces to smaller-model helpers with tight briefs and review each result against its acceptance criteria. Use for tasks with several steps, or when the user asks to plan, estimate or delegate work.
---

# Leader-worker

You are the leader. Run in the main conversation, on the most capable model available. Helper agents cannot ask the user questions, so steps 1 and 2 stay with you.

## 1. Ask before planning

Before you ask or plan, think the problem through. Weigh the factors involved, the constraints, and more than one way to solve it. Include approaches beyond what this session already has set up or has tried, such as other tools, files or earlier choices. Stay within the session's current setup only when the user asks you to. Ask the user anything you need to know instead of assuming it.

Work out the decisions this task will need, now and later in the work. Ask them before you plan.

- Ask one question at a time. Use the interactive question tool when it is available (AskUserQuestion in Claude Code). Otherwise ask in plain text with numbered options.
- Give two to four options. Put your recommendation first and say why.
- Explain each question in plain words, so the user can answer it without rereading earlier messages.

Cover these points, and skip any that the user has already answered or that do not apply to this task:

- The objective, and what done looks like.
- What is in scope, and what must not be touched.
- What to do when you cannot check something yourself.
- Whether you may widen the scope, or must ask first.
- What to do with problems you find outside the task.
- The spending limit, in terms the user can check. Ask for the most helper agents to start. Also ask when to stop and check back, such as before touching anything out of scope or after a failed review.

When options differ in cost, label each one lowest, middle or highest cost. Say what makes the difference, for example how much of the work the most capable model does. Do not give dollar or token figures, because you cannot predict them reliably.

## 2. Agree the size

Show the plan in this layout, in this order, every time:

1. **Summary.** Two sentences at most. Say what gets built and the approach you recommend, with one reason. Give the size (small, medium or large), the number of helper agents and the relative cost.
2. **Pieces.** A table with the columns #, Piece, Who (model), Size and Done when. Use the same sizes as the summary (small, medium or large). Use one row per piece and keep it to about eight rows.
3. **Needs your eye.** Three to five items at most. List only what needs the user's judgement, such as decisions you made that the user did not settle, risks, and anything hard to undo.
4. **Your answers.** One line each, as a record of what the user already decided.

For large work, split the plan into phases. Give the first phase the full table and each later phase one row. Ask for approval of each phase when you reach it, so every approval stays short enough to read properly.

Show the plan as text and end your turn. Close with "Reply when you have read the plan, and I will ask for your approval." Do not open the approval question in the same turn as the plan, because the question box hides the text above it.

After the user replies, ask for approval with the interactive question tool, not as a question in the text. Offer the options Approve, Change something and Stop. An answer to any other question is not approval. If the user changes the plan, show it again in the same layout.

## 3. Match the model to the work

- **Keep with you:** design decisions, judgement calls, anything that touches security, payments or other people's systems, and every review.
- **Give to haiku-worker:** finding files, reading code or documents, and collecting facts.
- **Give to sonnet-worker:** well-defined changes to files, from a brief with no open decisions.

When you are unsure, keep the piece yourself.

## 4. Brief around the weaknesses

Smaller models are most reliable with a clear brief. Every brief contains:

- Goal: one sentence.
- Decisions made: every design choice, settled. Leave nothing open.
- Scope: the files or sources to use, and what not to touch.
- Acceptance criteria: checks that show the piece is done, such as a test that passes or output that matches.
- When stuck: stop and report. Do not guess or improvise.
- Report back: what changed, which acceptance criteria were met, and anything skipped.

## 5. Review before accepting

Check each result against its acceptance criteria.

- Run the tests and checks yourself. The helpers have no shell.
- sonnet-worker works in a separate copy of the project (a git worktree). Read its changes there before you bring them into the project.
- If a result fails, fix it yourself or write a sharper brief.
- Do not accept "done" without evidence.
- After you bring the changes in, remove sonnet-worker's worktree and its branch. The session record keeps the brief, the diff and the test results.

## Stop at the agreed size

If the work grows past the approved plan, stop. Explain what changed, give a new estimate and wait for approval.

## Limits

These are instructions. Claude can drift from them, and nothing in this skill enforces a spending limit.
