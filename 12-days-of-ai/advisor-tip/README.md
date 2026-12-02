# Advisor

Multiple automated reviews improve quality and save time when using Claude Cowork for complex tasks such as creating documents, presentations, spreadsheets or interactive HTML applications.

I use an independent advisor sub-agent as an additional review layer before I check the AI output. It can:

- Verify data, sources, calculations and citations.
- Identify inconsistencies, unsupported claims and potential hallucinations.
- Challenge assumptions and recommend improvements to the final deliverable.

The sub-agent approaches the work with a fresh perspective, not influenced by the main agent's previous research, assumptions or decisions, as it has its own context window.

I can't count the number of times the advisor agent has caught an error or inconsistency before it made its way into the final output.

Download the instruction file as a starting point. You can extend the instructions for visual design, data analysis, business requirements, or product specifications as per your requirements, then add it to your Claude Cowork Instructions or CLAUDE.md file.

## Installation

Copy the contents of [`advisor-instructions.md`](./advisor-instructions.md) into your Instructions settings in Claude Cowork, or into your `CLAUDE.md` file.

## What to Expect

After complex work, Claude hands the request, the deliverable and its sources to the advisor. The advisor returns:

1. A one-line call: "ready", "fix first" or "needs rework".
2. Errors, each with its location, evidence and fix.
3. Items it could not verify, and the source that would settle each one.
4. Up to five recommendations.

Claude fixes the errors, then tells you which recommendations it applied and anything still unverified. You review the result.

To try it before adding it to your settings, paste the instructions at the end of your next prompt.

## Extending

Add more reviewers in the same block, each with its own checklist. For example:

- **Visual design:** layout, hierarchy, readability and brand consistency.
- **Data analysis:** method, sample sizes, chart accuracy and whether conclusions follow from the data.
- **Business requirements:** coverage of each requirement and gaps in scope.
- **Product specifications:** completeness, testable acceptance criteria and conflicts between sections.

## Limitations

- The advisor only checks what it is given. If Claude leaves out a source, claims based on it come back as unverified.
- An extra Opus review adds time and cost, so the instructions limit it to complex work.
- The advisor runs on Opus only if the session can choose the sub-agent's model. Otherwise it uses the session's model.

