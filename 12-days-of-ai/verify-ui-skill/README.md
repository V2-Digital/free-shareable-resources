# Claude Code Verify UI Skill

UI development with AI typically requires significant manual effort, capturing screenshots and feeding them back to the agent to get it right.

A reusable UI verification skill automates this feedback loop and helps maintain UI quality as development speeds up.

It instructs the AI agent to use browser automation tools like Playwright to simulate user interactions, capture screenshots and analyse results automatically.

You can get started with Claude Code's built-in `/verify` skill or download my custom skill to quickly build a user interface that looks and behaves as expected!

## What It Does

- **Plans the checks first.** Claude reads the brief, the diff and any design references (a `DESIGN.md`, a design system, mock-ups, a design or brand skill), then writes a short checklist of what should be true. Requirements you stated are kept apart from expectations it inferred.
- **Acts as a user.** It clicks, types, scrolls and navigates, and checks what actually happened, not just that a click went through.
- **Checks what's easy to miss:** several screen widths including both sides of each breakpoint, loading, empty and error states, keyboard focus, accessible names, contrast, console and network errors, empty grid cells, uneven card heights, and status indicators that don't match what's shown.
- **Tries to break it.** At least one probe off the happy path, such as a very long value, a failed request or rapid repeated clicks.
- **Fixes and rechecks.** For each confirmed defect it makes the smallest fix, reloads without cache, confirms the fix is live, and reruns the affected checks. It stops after three rounds.
- **Saves the evidence.** Screenshots with descriptive names, the results and any scripts it wrote go in one run folder outside your repository. The report gives the folder's full path.

It never installs anything without asking, never gets around an app's security controls, and only uses local or test environments with sample data.

## Requirements

- Claude Code CLI.
- A browser Claude can drive. It uses the first of these it finds:
  1. A browser MCP or extension, such as the [Playwright MCP](https://github.com/microsoft/playwright-mcp) or Claude in Chrome.
  2. Your project's own Playwright, Puppeteer or Cypress.
  3. An installed Chrome or Chromium, driven through a small script Claude writes.

  If none is available, Claude stops and offers to set up the Playwright MCP. It only does this after you approve.

The Playwright MCP is recommended. It drives your own Chrome, and Claude doesn't have to write a new browser script for each run. To add it once for all projects:

```bash
claude mcp add playwright -s user -- npx @playwright/mcp@0.0.87
```

The command pins a version so everyone gets the same one. Check [npm](https://www.npmjs.com/package/@playwright/mcp) for a newer one.

## Installation

1. Copy the skill.

   For all projects:

   ```bash
   mkdir -p ~/.claude/skills
   cp -r verify-ui ~/.claude/skills/
   ```

   For a single project:

   ```bash
   mkdir -p .claude/skills
   cp -r verify-ui .claude/skills/
   ```

2. Add the instruction to your `CLAUDE.md`. **Don't skip this step:** with the skill alone, Claude rarely calls it by itself. Append it from this folder, replacing the path with your own project's:

   ```bash
   (echo; cat verify-ui-instructions.md) >> /path/to/your-project/CLAUDE.md
   ```

   Or use `~/.claude/CLAUDE.md` to apply it to all projects. If your `CLAUDE.md` has a "before you hand back" checklist, move the line into it.

3. Start a new Claude Code session.

## Usage

Work as normal. After any UI change, Claude runs the skill before it hands back.

To check something yourself, run `/verify-ui` with a scope, for example `/verify-ui the sign-up form on mobile`. To get a report with no fixes, say so: "verify the pricing page, report only".

## Check It Works

1. In a project with a web page, ask for a small UI change without mentioning verification, for example "make the page title larger".
2. Before Claude hands back, the transcript should show "Launching skill: verify-ui".
3. The final message should end with a PASS, PARTIAL or FAIL report that lists the browser used, the screen widths checked, each check with its result and the run folder's path.
4. Open the run folder. It should contain the screenshots named in the report.

## Pairs With

- Claude Code's built-in `/verify` checks that any change works when you run it, whether it's a CLI, an API or a UI, and reports without fixing. This skill goes deeper on UI: design references, screen widths, accessibility and repair rounds.
- [Advisor](../advisor-tip/) reviews the finished work with fresh eyes. This skill checks the UI before it gets that far.

## Limitations

- **Claude decides when a change is a UI change.** The `CLAUDE.md` line makes it reliable, but a change that only touches UI indirectly, such as a data change that alters what a page shows, may not trigger it. Run `/verify-ui` yourself for those.
- **Without the Playwright MCP, runs vary.** Claude writes its own browser script each time, which takes longer and uses more tokens.
- **A full run takes a few minutes.** Checks scale with the change, but a new page gets the full set: several widths, states, accessibility and repair rounds.
- **It catches broken things better than it judges taste.** It's reliable on overflow, clipping, focus, contrast and layout breaks. Without design references, its view of what looks good is only a suggestion, and it labels it as one.
- **Evidence goes to your system's temporary folder** unless your project or prompt names a location. On a Mac that's a hidden path under `/var/folders`; the report prints it.
- **Headless runs can't ask for approval.** In `claude -p` or scheduled runs it can't stop to offer setup or ask about a design conflict, so checks it can't complete are marked NOT RUN.
- **Limited accessibility checks.** Its focus and contrast checks don't amount to a WCAG audit.

## Further Reading

- [Claude Code skills documentation](https://code.claude.com/docs/en/skills)
- [Playwright MCP](https://github.com/microsoft/playwright-mcp)
