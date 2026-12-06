# Clarify First

When I give Claude Cowork a complex task, most of the rework comes from what I left out of the prompt, such as the audience, the format, or what "done" looks like. Claude makes a sensible call on each one, and a sensible call can still be wrong for my situation.

So I get Claude to interview me before it starts. A few targeted questions up front take about a minute and save a full redo later. It also forces me to think about what I'm asking for, which often improves the brief more than the answers do.

Download the instruction file as a starting point, then add it to your Claude Cowork Instructions or CLAUDE.md file.

## Installation

Copy the contents of [`clarify-first-instructions.md`](./clarify-first-instructions.md) into your Instructions settings in Claude Cowork, or into your `CLAUDE.md` file.

## What to Expect

Before complex or multi-step work, Claude asks up to five questions about:

1. The audience and how the output will be used.
2. The format, length and level of detail.
3. What "done" looks like and how you will judge it.
4. Any sources, constraints or assumptions it is unsure about.

You answer, and Claude starts with a clearer brief. For simple or quick tasks it skips the questions. If you reply "just go", it proceeds and lists the assumptions it made at the end, so you can correct any that are wrong.

To try it before adding it to your settings, paste the instructions at the end of your next prompt.

## Extending

Add questions specific to your work to the same list. For example:

- **Brand:** which guidelines, templates or tone of voice apply.
- **Client context:** who the client is and what they already know.
- **Data sources:** which sources to prefer and which to avoid.
- **Review:** who will review the output and what they care about.

## Pairs With

The [advisor tip](../advisor-tip/) reviews the deliverable after the work is done. This tip checks the brief before the work starts. Both blocks can sit in the same instructions, and both skip simple tasks.

## Limitations

- Claude decides what counts as complex, so it will sometimes ask when you didn't want it to, or skip when you did. Say "just go" or "ask me first" to override it.
- The questions add a round trip before work starts, so the instructions limit them to five and to complex work.
- It needs someone to answer. For scheduled or unattended tasks, put the answers in the prompt instead.
